import itertools
import math
import sys

import numpy as np
from build123d import GeomType, Plane, Pos, Rot, Solid, Vector, section
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.ops import unary_union

import assembly
import layout as L
import printed
from layout import box, cyl_y, cyl_z
from printed import BUTTON_PLACES, to_shapely

TOUCH = 0.05
HELD = 0.5
SCREW_SPACING = 40.0
INSERT_WALL = 2.0
COUNTERSINK_RIM = 0.8
LOOP_GAP = 6.0
NUT_TOOL_WALL = 1.0
USB_TOOL_WALL = 2.0
RELAX = 4.0
WIRE_EDGE = 0.1
WELL_WALL = 0.8
STEEL_GAP = 1.0
PIT_AREA = 1.5
LAYER = 0.2
BRIDGE = 25.0
SAMPLE = 0.4
MESH_ERROR = 0.15
failures = []


def report(name, passed, detail):
    print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}")
    if not passed:
        failures.append(name)


def boxes_overlap(a, b):
    low_a, high_a, low_b, high_b = a.min, a.max, b.min, b.max
    return (
        low_a.X < high_b.X
        and low_b.X < high_a.X
        and low_a.Y < high_b.Y
        and low_b.Y < high_a.Y
        and low_a.Z < high_b.Z
        and low_b.Z < high_a.Z
    )


def mesh_volume(shape):
    """OCC gives a wrong volume for a solid with a long spline face, so the mesh gives the volume."""
    vertices, triangles = shape.tessellate(0.0005, 0.1)
    points = np.array([(v.X, v.Y, v.Z) for v in vertices])
    corners = points[np.array(triangles)]
    return abs(np.einsum("ij,ij->i", corners[:, 0], np.cross(corners[:, 1], corners[:, 2])).sum() / 6)


def overlap(a, b):
    """OCC gives a wrong result for a small solid against a whole housing half, so the large solid is cut down first."""
    small, large = sorted([a, b], key=lambda shape: shape.bounding_box().diagonal)
    low, high = small.bounding_box().min, small.bounding_box().max
    near = box(low.X - 1, high.X + 1, low.Y - 1, high.Y + 1, low.Z - 1, high.Z + 1)
    return sum(mesh_volume(solid) for solid in small.intersect(large & near).solids())


def worst_overlap(moving, fixed, fixed_boxes):
    worst = (0.0, "")
    for (moving_name, moving_shape), (fixed_name, fixed_shape) in itertools.product(moving.items(), fixed.items()):
        if boxes_overlap(moving_shape.bounding_box(), fixed_boxes[fixed_name]):
            worst = max(worst, (overlap(moving_shape, fixed_shape), f"{moving_name} and {fixed_name}"))
    return worst


def xyz(vector):
    return (vector.X, vector.Y, vector.Z)


def material_length(shape, probe, radius):
    return overlap(probe, shape) / (math.pi * radius**2)


def surface_points(shell):
    """Points on a shell, about SAMPLE apart."""
    # The mesh tolerance is relative to the size of each face.
    vertices, triangles = shell.tessellate(0.0005, 0.1)
    points = np.array([(v.X, v.Y, v.Z) for v in vertices])
    corners = points[np.array(triangles)]
    edge_a = corners[:, 1] - corners[:, 0]
    edge_b = corners[:, 2] - corners[:, 0]
    area = np.linalg.norm(np.cross(edge_a, edge_b), axis=1) / 2
    count = np.ceil(area / SAMPLE**2).astype(int) + 1
    index = np.repeat(np.arange(len(corners)), count)
    random = np.random.default_rng(0)
    u, v = random.random(len(index)), random.random(len(index))
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    samples = corners[index, 0] + u[:, None] * edge_a[index] + v[:, None] * edge_b[index]
    return np.concatenate([samples, points])


def samples(wire):
    count = max(8, round(wire.length / LAYER))
    return [wire.position_at(index / count) for index in range(count)]


def ring(wire):
    return [(point.X, point.Y) for point in samples(wire)]


def layer(shape, z):
    """The material of the shape on the plane at height z."""
    faces = section(shape, section_by=Plane.XY.offset(z)).faces()
    outlines = [ShapelyPolygon(ring(face.outer_wire()), [ring(wire) for wire in face.inner_wires()]) for face in faces]
    return unary_union([outline.buffer(0) for outline in outlines])


def reaches_support(point, direction, this, below):
    """The distance from the point to the material below, along the direction, if the layer has no gap on that way."""
    ray = LineString([point, (point[0] + direction[0] * BRIDGE, point[1] + direction[1] * BRIDGE)])
    hit = ray.intersection(below)
    if hit.is_empty:
        return None
    distance = Point(point).distance(hit)
    span = LineString([point, ray.interpolate(distance).coords[0]])
    if this.buffer(0.05).contains(span):
        return distance


def is_bridge(piece, this, below):
    """A bridge has one direction in which each of its points lies between two supports.

    The two directions of the smallest rectangle around the piece are the candidates.
    """
    low_x, low_y, high_x, high_y = piece.bounds
    grid = [(x, y) for x in np.arange(low_x, high_x, 0.5) for y in np.arange(low_y, high_y, 0.5)]
    points = [point for point in grid if piece.contains(Point(point))] + [piece.representative_point().coords[0]]
    corners = list(piece.minimum_rotated_rectangle.exterior.coords)
    for start, end in [(corners[0], corners[1]), (corners[1], corners[2])]:
        length = math.dist(start, end)
        direction = ((end[0] - start[0]) / length, (end[1] - start[1]) / length)
        back = (-direction[0], -direction[1])
        spans = [(reaches_support(point, direction, this, below), reaches_support(point, back, this, below)) for point in points]
        if all(a is not None and b is not None and a + b <= BRIDGE for a, b in spans):
            return True
    return False


def overhangs(print_shape):
    """The area that needs support, and its height. A 45 degree face and a bridge need no support."""
    low, high = print_shape.bounding_box().min.Z, print_shape.bounding_box().max.Z
    # The planes stay off the faces of the part, which lie on multiples of 0.05 mm.
    first = low + 0.07
    below = layer(print_shape, first)
    worst = (0.0, 0.0)
    for z in np.arange(first + LAYER, high, LAYER):
        this = layer(print_shape, z)
        free = this.difference(below.buffer(LAYER + 0.02))
        pieces = [free] if free.geom_type == "Polygon" else list(free.geoms)
        pieces = [piece for piece in pieces if not piece.buffer(-0.025).is_empty]
        area = sum(piece.area for piece in pieces if not is_bridge(piece, this, below))
        worst = max(worst, (area, z - low))
        below = this
    return worst


def edge_gap(leg, lift, stops):
    """The largest distance from a stop to one of the two edges of the leg. The lift is one wire along the coil axis."""
    edges = [leg & (lift * leg), leg & (lift.inverse() * leg)]
    return max(edge.distance_to(stop) for edge in edges for stop in stops)


parts = assembly.parts()
boxes = {name: shape.bounding_box() for name, shape in parts.items()}

for name, (shape, print_shape) in assembly.PRINTED.items():
    report(f"{name} is one valid solid", shape.is_valid and len(shape.solids()) == 1, f"{mesh_volume(shape) / 1000:.1f} cm3")
    size = print_shape.bounding_box().size
    fits = max(size.X, size.Y, size.Z) <= L.PRINT_VOLUME
    report(f"{name} fits the print volume", fits, f"{size.X:.0f} x {size.Y:.0f} x {size.Z:.0f} mm")

bay_reach = printed.bay_reach
bay = box(printed.board_far, printed.board_near, -bay_reach, bay_reach, printed.bay_back, printed.bay_top + L.SENSOR_WALL)
bay += box(
    -L.BAY_SLIDE, printed.board_far, -bay_reach, bay_reach, printed.bay_back, printed.bay_top + L.BAY_ENTRY_SLOPE
)
fin = box(L.FIN_X[0] - 1, L.FIN_X[1] + 1, 0, L.HEAD_HALF_WIDTH, printed.fin_bottom - 1, L.HEAD_TOP)
finger_base = L.TRIGGER_BOARD * box(
    printed.finger_rear - 1,
    printed.finger_front + 1,
    L.FINGER_SPAN[0] - 1,
    L.FINGER_SPAN[1] + 1,
    printed.split,
    printed.split + L.HEAD_HALF_WIDTH,
)
no_support = {name: assembly.PRINTED[name][1] for name in ["wheel", "ring_upper", "ring_lower"]}
no_support["trigger bay"] = assembly.OUTER_RIGHT_DOWN * (printed.housing_right & (L.TRIGGER_BOARD * bay))
no_support["fin of the left half"] = assembly.OUTER_LEFT_DOWN * (printed.housing_left & fin)
no_support["finger of the left half"] = assembly.OUTER_LEFT_DOWN * (printed.housing_left & finger_base)
for name, print_shape in no_support.items():
    area, height = overhangs(print_shape)
    report(f"the {name} prints with no support", area < 0.5, f"{area:.1f} mm2 of overhang at {height:.1f} mm above its base")

pits = []
pit_sections = 0
for name, start in [("housing_right", -L.HEAD_HALF_WIDTH), ("housing_left", 0.0)]:
    for y in np.arange(start + 0.37, start + L.HEAD_HALF_WIDTH, 1.0):
        pit_sections += 1
        for face in section(parts[name], section_by=Plane.XZ.offset(-y)).faces():
            for wire in face.inner_wires():
                area = ShapelyPolygon([(point.X, point.Z) for point in samples(wire)]).buffer(0).area
                if area < PIT_AREA:
                    centre = wire.center()
                    pits.append(f"{name} {area:.2f} mm2 at ({centre.X:.1f}, {y:.1f}, {centre.Z:.1f})")
report(
    f"no section of a housing half has a void below {PIT_AREA} mm2",
    not pits,
    "; ".join(pits[:4]) or f"{pit_sections} sections",
)

clashes = []
for (name_a, shape_a), (name_b, shape_b) in itertools.combinations(parts.items(), 2):
    if boxes_overlap(boxes[name_a], boxes[name_b]):
        volume = overlap(shape_a, shape_b)
        if volume > TOUCH:
            clashes.append(f"{name_a} and {name_b} {volume:.2f} mm3")
report("no two parts intersect at rest", not clashes, "; ".join(clashes) or f"{len(parts)} parts")

# The springs deform, so they are not in the motion checks.
fixed = {name: shape for name, shape in assembly.FIXED.items() if name not in assembly.SPRINGS}
STOP_STEP = 0.5
motions = [
    ("wheel", assembly.wheel_parts, -L.WHEEL_TRAVEL, L.WHEEL_TRAVEL, assembly.trigger_parts(0)),
    ("trigger", assembly.trigger_parts, -L.TRIGGER_PUSH, L.TRIGGER_PULL, assembly.wheel_parts(0)),
]
for name, place, low, high, other in motions:
    obstacles = fixed | other
    obstacle_boxes = {key: shape.bounding_box() for key, shape in obstacles.items()}
    for angle in np.linspace(low, high, 9):
        volume, pair = worst_overlap(place(angle), obstacles, obstacle_boxes)
        report(f"{name} is free at {angle:+.1f} degrees", volume <= TOUCH, f"{volume:.2f} mm3 {pair}")
    for stop, beyond in [(low, low - STOP_STEP), (high, high + STOP_STEP)]:
        volume, pair = worst_overlap(place(beyond), obstacles, obstacle_boxes)
        report(f"{name} is stopped at {stop:+.1f} degrees", volume > 0.5, f"{volume:.2f} mm3 at {beyond:+.1f}, {pair}")

housing = {name: parts[name] for name in ["housing_left", "housing_right"]}
housing_boxes = {name: boxes[name] for name in housing}
worst_moving = (0.0, "")
worst_resting = (0.0, "")
for angle in np.linspace(-L.TRIGGER_PUSH, L.TRIGGER_PULL, 9):
    legs = assembly.trigger_spring_legs(angle)
    volume, pair = worst_overlap({"moving leg": legs["moving"]}, housing, housing_boxes)
    worst_moving = max(worst_moving, (volume, f"{pair} at {angle:+.1f} degrees"))
    volume = overlap(legs["resting"], assembly.trigger_parts(angle)["trigger"])
    worst_resting = max(worst_resting, (volume, f"at {angle:+.1f} degrees"))
report("the moving leg of the trigger spring is free of the housing", worst_moving[0] <= TOUCH, f"{worst_moving[0]:.2f} mm3 {worst_moving[1]}")
report("the resting leg of the trigger spring is free of the trigger", worst_resting[0] <= TOUCH, f"{worst_resting[0]:.2f} mm3 {worst_resting[1]}")

ring_side = {name: shape for name, shape in fixed.items() if name.startswith("ring_") or name == "housing_right"}
ring_side_boxes = {name: shape.bounding_box() for name, shape in ring_side.items()}
worst_moving = (0.0, "")
worst_resting = (0.0, "")
for angle in np.linspace(-L.WHEEL_TRAVEL, L.WHEEL_TRAVEL, 9):
    legs = assembly.wheel_spring_legs(angle)
    volume, pair = worst_overlap({"moving leg": legs["moving"]}, ring_side, ring_side_boxes)
    worst_moving = max(worst_moving, (volume, f"{pair} at {angle:+.1f} degrees"))
    volume = overlap(legs["resting"], assembly.wheel_parts(angle)["wheel"])
    worst_resting = max(worst_resting, (volume, f"at {angle:+.1f} degrees"))
report("the moving leg of the wheel spring is free of the ring and the housing", worst_moving[0] <= TOUCH, f"{worst_moving[0]:.2f} mm3 {worst_moving[1]}")
report("the resting leg of the wheel spring is free of the wheel", worst_resting[0] <= TOUCH, f"{worst_resting[0]:.2f} mm3 {worst_resting[1]}")
pivot_zone = L.TRIGGER * box(-20, 20, -20, 20, -20, 20)
spring_stops = {
    "wheel": (assembly.wheel_spring_legs, [parts["ring_upper"], parts["wheel"]]),
    "trigger": (assembly.trigger_spring_legs, [parts["housing_left"] & pivot_zone, parts["trigger"]]),
}
for name, (legs, stops) in spring_stops.items():
    pressed = min(overlap(leg, stop) for leg in legs(0, RELAX).values() for stop in stops)
    report(
        f"each leg of the {name} spring presses on its two stops",
        pressed > TOUCH,
        f"{pressed:.2f} mm3 of overlap when the legs open by {RELAX} degrees",
    )

wheel_wire = L.WHEEL_SPRING["wire_diameter_mm"]
wheel_lift = assembly.moved(L.WHEEL, Pos(0, 0, wheel_wire - WIRE_EDGE))
worst = (0.0, "")
for pull in [0, L.COLLAR_PLAY]:
    stops = [parts["ring_upper"], assembly.moved(L.WHEEL, Pos(0, 0, pull)) * parts["wheel"]]
    for rise in [0, L.HUB_START + pull - L.WHEEL_SPRING_START - L.spring_length(L.WHEEL_SPRING)]:
        up = assembly.moved(L.WHEEL, Pos(0, 0, rise))
        for leg in assembly.wheel_spring_legs(0).values():
            worst = max(worst, (edge_gap(up * leg, wheel_lift, stops), f"wheel out by {pull} mm, coil up by {rise:.1f} mm"))
report("the stops of the wheel spring hold the full wire of each leg over the axial play", worst[0] < TOUCH, f"largest gap {worst[0]:.2f} mm, {worst[1]}")

trigger_wire = L.TRIGGER_SPRING["wire_diameter_mm"]
trigger_lift = Pos(0, trigger_wire - WIRE_EDGE, 0)
worst = (0.0, "")
for shift in [-L.TRIGGER_PLAY, L.TRIGGER_PLAY]:
    stops = [parts["housing_left"] & pivot_zone, Pos(0, shift, 0) * parts["trigger"]]
    for rise in [shift, L.SPRING_BOSS_FACE - L.SPRING_POCKET_FLOOR - L.spring_length(L.TRIGGER_SPRING)]:
        for leg in assembly.trigger_spring_legs(0).values():
            gap = edge_gap(Pos(0, rise, 0) * leg, trigger_lift, stops)
            worst = max(worst, (gap, f"trigger at {shift:+.1f} mm, coil at {rise:+.1f} mm"))
report("the stops of the trigger spring hold the full wire of each leg over the axial play", worst[0] < TOUCH, f"largest gap {worst[0]:.2f} mm, {worst[1]}")

loop = printed.trigger & box(-60, 60, -20, 20, -80, L.LOOP_CENTER[1] + L.LOOP_OUTER[1] / 2)
grip = (L.GRIP * printed.grip) & box(-200, 200, -200, 200, -200, -6)
loop_gap = (L.TRIGGER * Rot(0, L.TRIGGER_PULL, 0) * loop).distance_to(grip)
report(f"the pulled trigger loop stays {LOOP_GAP} mm from the grip", loop_gap >= LOOP_GAP, f"{loop_gap:.1f} mm")

free_play = assembly.moved(L.WHEEL, Pos(0, 0, L.COLLAR_PLAY - 0.05))
past_play = assembly.moved(L.WHEEL, Pos(0, 0, L.COLLAR_PLAY + 0.1))
rings = {name: parts[name] for name in ["ring_upper", "ring_lower"]}
ring_boxes = {name: boxes[name] for name in rings}
free_volume, _ = worst_overlap({"wheel": free_play * parts["wheel"]}, rings, ring_boxes)
past_volume, _ = worst_overlap({"wheel": past_play * parts["wheel"]}, rings, ring_boxes)
report(
    f"the ring stops the wheel after {L.COLLAR_PLAY} mm of axial play",
    free_volume <= TOUCH and past_volume > TOUCH,
    f"{free_volume:.2f} mm3 before, {past_volume:.2f} mm3 after",
)

probe_radius = L.MAGNET["diameter_mm"] / 2
sensors = [
    ("wheel", parts["wheel_magnet"], parts["wheel_sensor_chip"], L.WHEEL_X, L.WHEEL_Z),
    ("trigger", parts["trigger_magnet"], parts["trigger_sensor_chip"], L.PIVOT_X, L.PIVOT_Z),
]
for name, magnet, chip, x, z in sensors:
    gap = magnet.distance_to(chip)
    report(f"{name} magnet to chip gap is 0.5 to 3 mm", 0.5 <= gap <= 3.0, f"{gap:.2f} mm")
    if name == "wheel":
        far_gap = gap + L.COLLAR_PLAY
        report("wheel magnet to chip gap is 3 mm at most with the wheel pulled out", far_gap <= 3.0, f"{far_gap:.2f} mm")
    ends = sorted([magnet.center().Y, chip.center().Y])
    probe = cyl_y(x, z, probe_radius, ends[0], ends[1])
    wall = material_length(parts["housing_right"], probe, probe_radius)
    report(f"{name} sensor wall is {L.SENSOR_WALL} mm", abs(wall - L.SENSOR_WALL) < 0.01, f"{wall:.3f} mm")
    offset = math.hypot(chip.center().X - magnet.center().X, chip.center().Z - magnet.center().Z)
    report(f"{name} chip is on the magnet axis", offset < 0.05, f"{offset:.3f} mm off")
    steel = {key: shape for key, shape in parts.items() if any(key.startswith(kind) for kind in assembly.STEEL)}
    steel_gap, nearest_steel = min((magnet.distance_to(shape), key) for key, shape in steel.items())
    report(f"no steel part is within {STEEL_GAP} mm of the {name} magnet", steel_gap >= STEEL_GAP, f"{steel_gap:.2f} mm to {nearest_steel}")

BOARDS = {"trigger_sensor": L.TRIGGER_BOARD, "wheel_sensor": L.WHEEL_BOARD, "dev_board": L.XIAO_PLACE}
AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
seated = {"housing_right": parts["housing_right"]}
for name, path in assembly.INSERTION.items():
    seated_boxes = {key: shape.bounding_box() for key, shape in seated.items()}
    group = {key: shape for key, shape in parts.items() if key.startswith(name)}
    worst = (0.0, "")
    for step, move in enumerate(path[:-1]):
        volume, pair = worst_overlap({key: move * shape for key, shape in group.items()}, seated, seated_boxes)
        worst = max(worst, (volume, f"{pair} at step {step}"))
    report(f"{name} goes in on a free path", worst[0] <= TOUCH, f"{worst[0]:.2f} mm3 {worst[1]}, {len(path)} steps")
    seated |= group
for name, place in BOARDS.items():
    group = {key: shape for key, shape in parts.items() if key.startswith(name)}
    loose = []
    for axis, direction in AXES.items():
        move = assembly.moved(place, Pos(*direction))
        volume, _ = worst_overlap({key: move * shape for key, shape in group.items()}, housing, housing_boxes)
        if volume < HELD:
            loose.append(f"{axis} {volume:.2f} mm3")
    report(f"the closed housing holds the {name} in each direction", not loose, "; ".join(loose) or "6 directions, 1 mm each")

closed = parts[assembly.SEALING[0]]
for name in assembly.SEALING[1:]:
    closed += parts[name]
closed_solid = max(closed.solids(), key=lambda solid: solid.bounding_box().diagonal)
shells = sorted(closed_solid.shells(), key=lambda shell: shell.bounding_box().diagonal)
outer_shell = shells[-1]
voids = [Solid(shell) for shell in shells[:-1]]
dev_board_centre = parts["dev_board"].bounding_box().center()
inside_points = {
    "dev board": (dev_board_centre.X, dev_board_centre.Y, dev_board_centre.Z - 3),
    "wheel sensor": xyz(parts["wheel_sensor_chip"].center() + Vector(0, 6, 6)),
    "trigger sensor": xyz(parts["trigger_sensor_chip"].center() + Vector(0, -4, 6)),
    "grip": xyz((L.GRIP * Pos(0, 0, -30)).position),
}
chamber_point = xyz((L.GRIP * Pos(8, -8, L.CHAMBER_TOP - 4)).position)
sealed = [void for void in voids if void.is_inside(inside_points["grip"])]
report("the closed housing has a sealed cavity", len(sealed) == 1, f"{len(voids)} closed voids")
if not sealed:
    sys.exit(1)
cavity = sealed[0]
for name, point in inside_points.items():
    report(f"the sealed cavity holds the {name}", cavity.is_inside(point), f"cavity {mesh_volume(cavity) / 1000:.0f} cm3")
report("the USB chamber is outside the sealed cavity", not cavity.is_inside(chamber_point), "potting closes the tunnel")

right = parts["housing_right"]
floors = [
    face
    for face in right.faces()
    if face.geom_type == GeomType.PLANE and abs(face.center().Y + L.GROOVE_DEPTH) < 1e-4 and abs(abs(face.normal_at().Y) - 1) < 1e-6
]
one_loop = len(floors) == 1 and len(floors[0].inner_wires()) == 1
report("the gasket groove is one closed loop", one_loop, f"{len(floors)} floor faces")
if not one_loop:
    sys.exit(1)
loop_outer = to_shapely(floors[0].outer_wire())
loop_inner = to_shapely(floors[0].inner_wires()[0])
centre_line = loop_outer.buffer(-L.GROOVE_WIDTH / 2).exterior
width = (loop_outer.area - loop_inner.area) / centre_line.length
report("the gasket groove is 2.5 mm wide", abs(width - L.GROOVE_WIDTH) < 0.05, f"{width:.2f} mm, {centre_line.length:.0f} mm long")
screws = [shape.center() for name, shape in parts.items() if name.startswith("housing_screw")]
outside = [loop_outer.buffer(L.SEAM_LIP - 0.01).disjoint(Point(s.X, s.Z).buffer(L.SCREW_WELL_RADIUS)) for s in screws]
report("every screw is outside the gasket loop", all(outside), f"{sum(outside)} of {len(screws)} screws")
cavity_section = section(cavity, section_by=Plane.XZ)
cavity_outline = [to_shapely(face.outer_wire()) for face in cavity_section.faces()]
within = all(loop_inner.buffer(-L.SEAM_LIP + 0.05).contains(outline) for outline in cavity_outline)
report("the sealed cavity is inside the gasket loop on the split plane", within, f"{len(cavity_outline)} outlines")
at_gasket = [s for s in screws if centre_line.distance(Point(s.X, s.Z)) < L.SCREW_KEEPOUT + 3]
in_order = sorted(at_gasket, key=lambda s: centre_line.project(Point(s.X, s.Z)))
spans = [(b - a).length for a, b in zip(in_order, in_order[1:] + in_order[:1])]
along = [centre_line.project(Point(s.X, s.Z)) for s in in_order]
paths = [b - a for a, b in zip(along, along[1:] + [along[0] + centre_line.length])]
report(
    "neighbour screws along the gasket are at most 40 mm apart",
    max(spans) <= SCREW_SPACING,
    f"largest span {max(spans):.1f} mm, {len(in_order)} screws, largest gasket path between screws {max(paths):.1f} mm",
)

cutout_radius = L.BUTTON["cutout_diameter_mm"] / 2
rim = cyl_z(0, 0, cutout_radius + 2.0, -20, 0) - cyl_z(0, 0, cutout_radius + 0.2, -20, 0)
rim_area = math.pi * ((cutout_radius + 2.0) ** 2 - (cutout_radius + 0.2) ** 2)
for index, place in enumerate(BUTTON_PLACES):
    in_left = overlap(place * rim, parts["housing_left"]) / rim_area
    in_right = overlap(place * rim, parts["housing_right"]) / rim_area
    one_half = min(in_left, in_right) < 1e-6
    panel = max(in_left, in_right)
    report(f"button hole {index} is in one half", one_half, f"left {in_left:.2f} mm, right {in_right:.2f} mm of panel")
    thickest = L.BUTTON["panel_thickness_max_mm"] - L.PANEL_MARGIN
    flat = L.WALL <= panel <= thickest
    report(f"button hole {index} has a flat panel of {L.WALL} to {thickest} mm", flat, f"{panel:.2f} mm")
    tool_radius = L.BUTTON["nut_diameter_mm"] / 2 + NUT_TOOL_WALL
    tool = place * cyl_z(0, 0, tool_radius, -L.PANEL - L.NUT_POCKET_DEPTH + 0.5, -L.PANEL - 0.05)
    blocked, pair = worst_overlap({"tool": tool}, housing, housing_boxes)
    report(f"a tube with a {NUT_TOOL_WALL} mm wall fits around the nut of button {index}", blocked <= TOUCH, f"{blocked:.2f} mm3 {pair}")

usb_tool_radius = L.USB["nut_across_corners_mm"] / 2 + USB_TOOL_WALL
usb_tool = L.GRIP * cyl_z(0, 0, usb_tool_radius, -L.GRIP_LENGTH - 5, L.USB_PANEL_BOTTOM - 0.05)
blocked, pair = worst_overlap({"tool": usb_tool}, housing, housing_boxes)
report(f"a socket with a {USB_TOOL_WALL} mm wall fits around the USB nut", blocked <= TOUCH, f"{blocked:.2f} mm3 {pair}")

insert_radius = L.PARTS["heat_set_insert"]["hole_top_diameter_mm"] / 2
insert_wall = cyl_y(0, 0, insert_radius + INSERT_WALL, -L.INSERT_HOLE_DEPTH, -0.05) - cyl_y(
    0, 0, insert_radius + 0.05, -L.INSERT_HOLE_DEPTH, -0.05
)
insert_wall_volume = mesh_volume(insert_wall)
well_wall = cyl_y(0, 0, L.SCREW_WELL_RADIUS + WELL_WALL, L.SCREW_HEAD_SEAT_Y, L.SCREW_HEAD_SEAT_Y + 1.0) - cyl_y(
    0, 0, L.SCREW_WELL_RADIUS + 0.05, L.SCREW_HEAD_SEAT_Y, L.SCREW_HEAD_SEAT_Y + 1.0
)
well_wall_volume = mesh_volume(well_wall)
thinnest_wall = (1.0, "")
thinnest_well = (1.0, "")
proud = (0.0, "")
for index, (x, z) in enumerate(printed.SCREWS):
    filled = overlap(Pos(x, 0, z) * insert_wall, parts["housing_right"]) / insert_wall_volume
    thinnest_wall = min(thinnest_wall, (filled, f"screw {index} at ({x:.0f}, {z:.0f})"))
    filled = overlap(Pos(x, 0, z) * well_wall, parts["housing_left"]) / well_wall_volume
    thinnest_well = min(thinnest_well, (filled, f"screw {index} at ({x:.0f}, {z:.0f})"))
    screw = parts[f"housing_screw_{index}"]
    outside_body = mesh_volume(screw) - overlap(screw, printed.body)
    proud = max(proud, (outside_body, f"screw {index} at ({x:.0f}, {z:.0f})"))
for index, (x, z) in enumerate(printed.RING_SCREWS):
    place = Pos(L.WHEEL_X + x, -L.HEAD_HALF_WIDTH + L.INSERT_HOLE_DEPTH, L.WHEEL_Z + z)
    filled = overlap(place * insert_wall, parts["housing_right"]) / insert_wall_volume
    thinnest_wall = min(thinnest_wall, (filled, f"ring screw {index}"))
report(
    f"each insert has {INSERT_WALL} mm of plastic around it",
    thinnest_wall[0] > 0.99,
    f"{thinnest_wall[0] * 100:.1f} % at {thinnest_wall[1]}",
)
report(
    f"each screw well has {WELL_WALL} mm of plastic around the screw head",
    thinnest_well[0] > 0.99,
    f"{thinnest_well[0] * 100:.1f} % at {thinnest_well[1]}",
)
report("each housing screw head is inside the outer shape", proud[0] <= TOUCH, f"{proud[0]:.2f} mm3 at {proud[1]}")

ring_union = parts["ring_upper"] + parts["ring_lower"]
rim_top = L.RING_THICKNESS - 0.05
rim = cyl_z(0, 0, L.RING_COUNTERSINK_RADIUS + COUNTERSINK_RIM, rim_top - 0.5, rim_top) - cyl_z(
    0, 0, L.RING_COUNTERSINK_RADIUS + 0.05, rim_top - 0.5, rim_top
)
rim_volume = mesh_volume(rim)
whole = [overlap(L.WHEEL * Pos(x, y, 0) * rim, ring_union) / rim_volume for x, y in printed.RING_SCREWS]
report(
    f"each ring countersink has a rim of {COUNTERSINK_RIM} mm",
    min(whole) > 0.99,
    f"{min(whole) * 100:.1f} % of the rim at the worst screw",
)

led_x = L.XIAO_X - L.XIAO["led_from_end_mm"]
window = material_length(right, cyl_z(led_x, L.XIAO_Y, 1.5, L.XIAO_Z + 2, L.HEAD_TOP + 1), 1.5)
report(f"the LED window is {L.LED_WINDOW} mm", abs(window - L.LED_WINDOW) < 0.01, f"{window:.3f} mm")

# Each exempt zone has its own check above.
wet_shells = [outer_shell] + [shell for shell, void in zip(shells[:-1], voids) if void.is_inside(chamber_point)]
wet = np.concatenate([surface_points(shell) for shell in wet_shells])
dry = surface_points(cavity.shells()[0])
exempt = [(xyz(place.position), 13.0) for place in BUTTON_PLACES]
exempt.append(((L.WHEEL_X, L.WHEEL_WALL_INNER_Y, L.WHEEL_Z), L.CHIP_WELL_RADIUS + 1.0))
exempt.append(((L.PIVOT_X, L.BAY_WALL_Y, L.PIVOT_Z), L.SOCKET_RADIUS + L.WALL))
exempt.append(((led_x, L.XIAO_Y, L.LED_WINDOW_BOTTOM), L.LED_DIMPLE_RADIUS + L.WALL))
exempt.append((xyz((L.GRIP * Pos(0, sum(L.TUNNEL_Y) / 2, L.CHAMBER_TOP + 3)).position), 11.0))
checked = np.ones(len(dry), dtype=bool)
for centre, radius in exempt:
    checked &= np.linalg.norm(dry - np.array(centre), axis=1) > radius
distance, nearest = cKDTree(wet).query(dry[checked])
thinnest = dry[checked][np.argmin(distance)]
outside = wet[nearest[np.argmin(distance)]]
report(
    f"the wall of the sealed volume is at least {L.WALL - MESH_ERROR:.2f} mm on the mesh",
    distance.min() >= L.WALL - MESH_ERROR,
    f"thinnest {distance.min():.2f} mm from ({thinnest[0]:.0f}, {thinnest[1]:.0f}, {thinnest[2]:.0f})"
    f" to ({outside[0]:.0f}, {outside[1]:.0f}, {outside[2]:.0f})",
)

print(f"{len(failures)} failed")
sys.exit(1 if failures else 0)
