import itertools
import math
import sys

import numpy as np
import shapely
from build123d import Compound, GeomType, Plane, Pos, Rot, Solid, Vector, Vertex, section
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry import box as rectangle
from shapely.ops import nearest_points, unary_union

import assembly
import layout as L
import printed
from layout import box, cyl_y, cyl_z
from printed import BUTTON_PLACES, to_shapely

TOUCH = 0.05
# OCC gives an empty result when a face of the cut box lies on a face of the housing. This margin is not a round number.
NEAR = 1.37
MOVING_GAP = 0.3
# The data sheet of the AS5600 allows this distance between the magnet axis and the centre of the chip.
CHIP_OFFSET = 0.25
LIFT_STEP = 0.05
TILT_STEP = 0.05
# The legs of the wheel spring are pressed together by this angle each when the upper ring half goes on.
LEG_SQUEEZE = 4.0
HELD = 0.5
SCREW_SPACING = 70.0
# The 2 mm cord of 60 Shore A presses with about this force on each mm of its length at 25 % squeeze.
CORD_LOAD = 0.7
PETG_MODULUS = 2000.0
# A seam wall between two screws can bend by this part of the squeeze of the cord.
SQUEEZE_LOSS = 0.05
INSERT_WALL = 2.0
COUNTERSINK_RIM = 0.8
LOOP_GAP = 6.0
NUT_TOOL_WALL = 1.0
RELAX = 4.0
WIRE_EDGE = 0.1
WELL_WALL = 0.8
PIT_AREA = 1.5
LAYER = 0.2
BRIDGE = 25.0
SAMPLE = 0.4
MESH_ERROR = 0.15
STL_ERROR = 0.05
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


def stl_error(shape):
    """The largest distance from the middle of a triangle to the true surface, for the 300 largest triangles.

    OCC gives some wrong triangles on a long spline face that has an edge of a pocket on it. The mesh has the tolerances of export_stl.
    """
    vertices, triangles = shape.tessellate(0.001, 0.1)
    points = np.array([(v.X, v.Y, v.Z) for v in vertices])
    corners = points[np.array(triangles)]
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1)
    largest = corners[np.argsort(-area)[:300]]
    surface = Compound(shape.faces())
    return max(surface.distance_to(Vertex(*centre)) for centre in largest.mean(axis=1))


def overlap(a, b):
    """OCC gives a result that is too small for some pairs, with a whole housing half or with a cut piece of it.

    The larger of the two results counts.
    """
    small, large = sorted([a, b], key=lambda shape: shape.bounding_box().diagonal)
    low, high = small.bounding_box().min, small.bounding_box().max
    near = box(low.X - NEAR, high.X + NEAR, low.Y - NEAR, high.Y + NEAR, low.Z - NEAR, high.Z + NEAR)
    with_whole = sum(mesh_volume(solid) for solid in small.intersect(large).solids())
    with_piece = sum(mesh_volume(solid) for solid in small.intersect(large & near).solids())
    return max(with_whole, with_piece)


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


def mandrel(shape, z):
    """The smallest and the largest diameter of the material around the Z axis, on the plane at height z."""
    outlines = [ShapelyPolygon(ring(face.outer_wire())) for face in section(shape, section_by=Plane.XY.offset(z)).faces()]
    around_axis = [outline for outline in outlines if outline.contains(Point(0, 0))]
    core = min(around_axis, key=lambda outline: outline.area)
    radii = [math.hypot(x, y) for x, y in core.exterior.coords]
    return 2 * min(radii), 2 * max(radii)


def edge_gap(leg, lift, stops):
    """The largest distance from a stop to one of the two edges of the leg. The lift is one wire along the coil axis."""
    edges = [leg & (lift * leg), leg & (lift.inverse() * leg)]
    return max(edge.distance_to(stop) for edge in edges for stop in stops)


parts = assembly.parts()
boxes = {name: shape.bounding_box() for name, shape in parts.items()}

for name, (shape, print_shape) in assembly.PRINTED.items():
    # A shape keeps its finest mesh, so this call comes before each finer mesh of the shape.
    error = stl_error(shape)
    report(f"{name} is one valid solid", shape.is_valid and len(shape.solids()) == 1, f"{mesh_volume(shape) / 1000:.1f} cm3")
    size = print_shape.bounding_box().size
    fits = max(size.X, size.Y, size.Z) <= L.PRINT_VOLUME
    report(f"{name} fits the print volume", fits, f"{size.X:.0f} x {size.Y:.0f} x {size.Z:.0f} mm")
    report(f"the STL mesh of {name} is on the true surface", error <= STL_ERROR, f"largest error {error:.3f} mm")

bay_reach = printed.bay_reach
bay = box(printed.board_far, printed.board_near, -bay_reach, bay_reach, printed.bay_back, printed.bay_top + L.SENSOR_WALL)
bay += box(
    -L.BAY_SLIDE, printed.board_far, -bay_reach, bay_reach, printed.bay_back, printed.bay_top + L.BAY_ENTRY_SLOPE
)
fin = box(L.FIN_X[0] - 1, L.FIN_X[1] + 1, 0, L.HEAD_HALF_WIDTH, printed.fin_bottom - 1, L.HEAD_TOP)
# Each finger zone goes from the side wall of the left half, across the split plane, to the far side of the board.
finger_zone = L.TRIGGER_BOARD * box(
    printed.finger_rear - 1,
    printed.finger_front + 1,
    L.FINGER_SPAN[0] - 1,
    L.FINGER_SPAN[1] + 1,
    -printed.pcb,
    printed.split + L.HEAD_HALF_WIDTH,
)
wheel_finger_zone = L.WHEEL_BOARD * box(
    printed.wheel_finger_rear - 1,
    printed.wheel_toe_end + 1,
    L.WHEEL_FINGER_SPAN[0] - 1,
    L.WHEEL_FINGER_SPAN[1] + 1,
    printed.wheel_split - L.HEAD_HALF_WIDTH,
    0,
)
no_support = {name: assembly.PRINTED[name][1] for name in ["wheel", "ring_upper", "ring_lower"]}
# The bearing shoulder of the cup prints on support.
cup = cyl_y(L.WHEEL_X, L.WHEEL_Z, L.CUP_BORE_RADIUS + 0.5, -L.HEAD_HALF_WIDTH, 0)
no_support["trigger bay"] = assembly.OUTER_RIGHT_DOWN * (printed.housing_right & (L.TRIGGER_BOARD * bay) - cup)
no_support["fin of the left half"] = assembly.OUTER_LEFT_DOWN * (printed.housing_left & fin)
no_support["finger of the left half"] = assembly.OUTER_LEFT_DOWN * (printed.housing_left & finger_zone)
no_support["wheel board finger of the left half"] = assembly.OUTER_LEFT_DOWN * (printed.housing_left & wheel_finger_zone)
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
housing = {name: parts[name] for name in ["housing_left", "housing_right"]}
housing_boxes = {name: boxes[name] for name in housing}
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

worst = (0.0, "")
for lift in range(1, 16):
    volume = overlap(Pos(0, lift, 0) * parts["housing_left"], parts["trigger"])
    worst = max(worst, (volume, f"{lift} mm before the halves are closed"))
report("the left half closes over the trigger on a free path", worst[0] <= TOUCH, f"{worst[0]:.2f} mm3 {worst[1]}, 15 steps")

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

# The hub also touches each leg, so each lug is tested alone, outside the hub.
trigger_hub = cyl_y(0, 0, L.TRIGGER_HUB_RADIUS, -L.TRIGGER_HALF_WIDTH, L.TRIGGER_HALF_WIDTH)
opened = assembly.trigger_spring_legs(0, RELAX)
for name, lug, leg in [("upper", printed.upper_lug, opened["resting"]), ("lower", printed.lower_lug, opened["moving"])]:
    held = overlap(leg, parts["trigger"] & (L.TRIGGER * (lug - trigger_hub)))
    report(
        f"the {name} lug of the trigger holds its spring leg",
        held > TOUCH,
        f"{held:.2f} mm3 of overlap when the legs open by {RELAX} degrees",
    )

# The moving part turns by a small angle. A leg that stays in its seat position then intersects it, so the part pushes this leg.
# The other leg does not intersect the moving part, so it stays on its fixed stop.
pushes = {"wheel": (assembly.wheel_spring_legs, assembly.wheel_parts), "trigger": (assembly.trigger_spring_legs, assembly.trigger_parts)}
for name, (legs, place) in pushes.items():
    # At 0 degrees, "moving" is the leg that a negative angle pushes.
    seat = legs(0)
    pushed = []
    for angle, pushed_leg, other_leg in [(-RELAX, "moving", "resting"), (RELAX, "resting", "moving")]:
        mover = place(angle)[name]
        pushed.append((overlap(seat[pushed_leg], mover), overlap(seat[other_leg], mover)))
    report(
        f"the {name} pushes one spring leg towards the other leg from each side of the centre",
        all(moving > TOUCH and resting <= TOUCH for moving, resting in pushed),
        "; ".join(f"{moving:.2f} mm3 on the pushed leg, {resting:.2f} mm3 on the other leg" for moving, resting in pushed),
    )


def turn(before, after):
    """The angle from one point to the other around the Z axis, counterclockwise."""
    return math.degrees(math.atan2(before.X * after.Y - before.Y * after.X, before.X * after.X + before.Y * after.Y))


# In the frame of the spring model, the wire runs from the tip of the first leg, around the coil, to the tip of the second leg.
# The wire of a right-hand coil turns counterclockwise on its way up. A leg that moves on in that sense adds to the coil.
spring_seats = {
    "wheel": (L.WHEEL_SPRING, L.WHEEL_LEG_LENGTH, L.WHEEL_LEG_LEAN, L.WHEEL_LEG_LEAN, [L.WHEEL_TRAVEL]),
    "trigger": (L.TRIGGER_SPRING, L.TRIGGER_LEG_LENGTH, L.TRIGGER_SPRING_OPENING, 0, [L.TRIGGER_PULL, L.TRIGGER_PUSH]),
}
# Each mandrel is measured on the printed part, at the middle of the coil. The part has its coil axis on Z.
sleeve_side = Rot(90, 0, 0) * L.TRIGGER.inverse() * (printed.housing_left & pivot_zone)
mandrels = {
    "wheel": mandrel(printed.wheel, L.WHEEL_SPRING_START + L.spring_length(L.WHEEL_SPRING, L.WHEEL_SPRING_OPENING) / 2),
    "trigger": mandrel(sleeve_side, L.SPRING_POCKET_FLOOR + L.spring_length(L.TRIGGER_SPRING, L.TRIGGER_SPRING_OPENING) / 2),
}
for name, (part, leg_length, first_lean, second_lean, travels) in spring_seats.items():
    free_lean = (180 - part["leg_position_deg"]) / 2
    free_first, free_second = assembly.purchased.torsion_spring_legs(part, leg_length, free_lean, free_lean)
    first, second = assembly.purchased.torsion_spring_legs(part, leg_length, first_lean, second_lean)
    into_coil = turn(first.center(), Vector(first.center().X, 0, 0))
    out_of_coil = turn(Vector(second.center().X, 0, 0), second.center())
    right_hand = into_coil > 0 and out_of_coil > 0 and second.center().Z > first.center().Z
    wound = turn(free_second.center(), second.center()) - turn(free_first.center(), first.center())
    preload = L.spring_preload(part, first_lean + second_lean)
    report(
        f"the seat of the {name} spring winds the {part['winding']}-hand coil",
        right_hand == (part["winding"] == "right") and wound > 0 and abs(wound - preload) < 0.01,
        f"the seat winds the free legs by {wound:.1f} degrees",
    )
    rate = part["max_torque_nmm"] / part["max_angle_deg"]
    for travel in travels:
        angle = preload + travel
        report(
            f"the {name} spring stays inside the catalog limit at {travel:.0f} degrees of travel",
            angle <= part["max_angle_deg"],
            f"{angle:.0f} of {part['max_angle_deg']:.0f} degrees, {preload * rate:.0f} N mm in the seat,"
            f" {angle * rate:.0f} of {part['max_torque_nmm']:.0f} N mm at the end",
        )
    coil_bore = part["inner_diameter_mm"] * part["total_coils"] / (part["total_coils"] + part["max_angle_deg"] / 360)
    smallest, largest = mandrels[name]
    report(
        f"the mandrel of the {name} spring is inside the catalog range",
        part["mandrel_min_mm"] <= round(smallest, 3) and round(largest, 3) <= part["mandrel_max_mm"] and largest < coil_bore,
        f"{smallest:.2f} to {largest:.2f} mm on the printed part, {part['mandrel_min_mm']} to {part['mandrel_max_mm']} mm in the catalog",
    )

wheel_wire = L.WHEEL_SPRING["wire_diameter_mm"]
wheel_lift = assembly.moved(L.WHEEL, Pos(0, 0, wheel_wire - WIRE_EDGE))
worst = (0.0, "")
for pull in [0, L.COLLAR_PLAY]:
    stops = [parts["ring_upper"], assembly.moved(L.WHEEL, Pos(0, 0, pull)) * parts["wheel"]]
    for rise in [0, L.HUB_START + pull - L.WHEEL_SPRING_START - L.spring_length(L.WHEEL_SPRING, L.WHEEL_SPRING_OPENING)]:
        up = assembly.moved(L.WHEEL, Pos(0, 0, rise))
        for leg in assembly.wheel_spring_legs(0).values():
            worst = max(worst, (edge_gap(up * leg, wheel_lift, stops), f"wheel out by {pull} mm, coil up by {rise:.1f} mm"))
report("the stops of the wheel spring hold the full wire of each leg over the axial play", worst[0] < TOUCH, f"largest gap {worst[0]:.2f} mm, {worst[1]}")

trigger_wire = L.TRIGGER_SPRING["wire_diameter_mm"]
trigger_lift = Pos(0, trigger_wire - WIRE_EDGE, 0)
worst = (0.0, "")
for shift in [-L.TRIGGER_PLAY, L.TRIGGER_PLAY]:
    stops = [parts["housing_left"] & pivot_zone, Pos(0, shift, 0) * parts["trigger"]]
    coil_room = L.SPRING_BOSS_FACE - L.SPRING_POCKET_FLOOR - L.spring_length(L.TRIGGER_SPRING, L.TRIGGER_SPRING_OPENING)
    for rise in [shift, coil_room]:
        for leg in assembly.trigger_spring_legs(0).values():
            gap = edge_gap(Pos(0, rise, 0) * leg, trigger_lift, stops)
            worst = max(worst, (gap, f"trigger at {shift:+.1f} mm, coil at {rise:+.1f} mm"))
report("the stops of the trigger spring hold the full wire of each leg over the axial play", worst[0] < TOUCH, f"largest gap {worst[0]:.2f} mm, {worst[1]}")

loop = printed.trigger & box(-60, 60, -20, 20, -80, L.HOOK_TOP)
grip = (L.GRIP * printed.grip) & box(-200, 200, -200, 200, -200, -6)
loop_gap = (L.TRIGGER * Rot(0, L.TRIGGER_PULL, 0) * loop).distance_to(grip)
report(f"the pulled trigger stays {LOOP_GAP} mm from the grip", loop_gap >= LOOP_GAP, f"{loop_gap:.1f} mm")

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

worst = (0.0, "")
for shift in [-L.TRIGGER_PLAY + 0.05, L.TRIGGER_PLAY - 0.05]:
    for angle in [-L.TRIGGER_PUSH, 0, L.TRIGGER_PULL]:
        shifted = {key: Pos(0, shift, 0) * shape for key, shape in assembly.trigger_parts(angle).items()}
        volume, pair = worst_overlap(shifted, fixed, boxes)
        worst = max(worst, (volume, f"{pair} at {shift:+.2f} mm and {angle:+.0f} degrees"))
report(f"the trigger is free over {L.TRIGGER_PLAY:.1f} mm of axial play to each side", worst[0] <= TOUCH, f"{worst[0]:.2f} mm3 {worst[1]}")
for shift, name in [(-L.TRIGGER_PLAY - 0.1, "housing_right"), (L.TRIGGER_PLAY + 0.1, "housing_left")]:
    volume = overlap(Pos(0, shift, 0) * parts["trigger"], parts[name])
    report(f"the slot wall of {name} stops the trigger after {L.TRIGGER_PLAY:.1f} mm", volume > HELD, f"{volume:.2f} mm3 at {shift:+.1f} mm")
wall_gap = (Pos(0, -L.TRIGGER_PLAY, 0) * parts["trigger_magnet"]).distance_to(parts["housing_right"])
report("the trigger magnet stays 0.1 mm off the sensor wall at the end of the axial play", wall_gap >= 0.1, f"{wall_gap:.2f} mm")

moving_gaps = []
for moving, neighbours in [("wheel", ["ring_upper", "ring_lower", "housing_right"]), ("trigger", ["housing_left", "housing_right"])]:
    for neighbour in neighbours:
        moving_gaps.append((round(parts[moving].distance_to(parts[neighbour]), 3), f"{moving} and {neighbour}"))
report(
    f"each moving printed part is {MOVING_GAP} mm from each fixed printed part",
    min(moving_gaps)[0] >= MOVING_GAP,
    f"smallest gap {min(moving_gaps)[0]} mm, {min(moving_gaps)[1]}",
)

# A ring half comes along the shaft from its end, RING_SLIDE off the axis. Then it slides to the axis.
# The wheel spring is on the wheel, and its legs lie on the prongs or are pressed together.
squeezed = assembly.wheel_spring_legs(0, -2 * LEG_SQUEEZE)
on_wheel = {"wheel": parts["wheel"], "wheel_magnet": parts["wheel_magnet"], "moving leg": squeezed["moving"], "resting leg": squeezed["resting"]}
on_wheel_boxes = {key: shape.bounding_box() for key, shape in on_wheel.items()}
for name, side in [("ring_upper", 1), ("ring_lower", -1)]:
    path = [Pos(0, side * L.RING_SLIDE, -lift) for lift in range(20, 0, -1)]
    path += [Pos(0, side * slide, 0) for slide in np.arange(L.RING_SLIDE, 0, -0.5)]
    worst = (0.0, "")
    for step, move in enumerate(path):
        volume, pair = worst_overlap({name: assembly.moved(L.WHEEL, move) * parts[name]}, on_wheel, on_wheel_boxes)
        worst = max(worst, (volume, f"{pair} at step {step}"))
    report(f"{name} goes on along the shaft, {L.RING_SLIDE} mm off the axis", worst[0] <= TOUCH, f"{worst[0]:.2f} mm3 {worst[1]}, {len(path)} steps")


def lifted(place, lift, tilt):
    """The move of a sensor board that goes away from the sensor wall by the lift and then tilts.

    The far end stays under the toe of the wheel board finger, so the board tilts around the edge of the toe.
    """
    edge = printed.wheel_toe_end
    return assembly.moved(place, Pos(0, 0, -lift) * Pos(edge, 0, 0) * Rot(0, tilt, 0) * Pos(-edge, 0, 0))


probe_radius = L.MAGNET["diameter_mm"] / 2
steel = {key: shape for key, shape in parts.items() if any(key.startswith(kind) for kind in assembly.STEEL)}
pulled_out = assembly.moved(L.WHEEL, Pos(0, 0, L.COLLAR_PLAY))
to_left = Pos(0, L.TRIGGER_PLAY, 0)
to_right = Pos(0, -L.TRIGGER_PLAY, 0)
# Each sensor has the move of its magnet to each end of the axial play. The last move is away from the chip.
sensors = [
    ("wheel", parts["wheel_magnet"], L.WHEEL_BOARD, L.WHEEL_X, L.WHEEL_Z, [Pos(0, 0, 0), pulled_out]),
    ("trigger", parts["trigger_magnet"], L.TRIGGER_BOARD, L.PIVOT_X, L.PIVOT_Z, [to_right, to_left]),
]
for name, magnet, place, x, z, play in sensors:
    board = parts[f"{name}_sensor"]
    chip = parts[f"{name}_sensor_chip"]
    gap = magnet.distance_to(chip)
    report(f"{name} magnet to chip gap is 0.5 to 3 mm", 0.5 <= gap <= 3.0, f"{gap:.2f} mm")
    # The board is loose in its seat. It lifts until the housing stops it, and then it tilts until the housing stops it.
    lift = 0.0
    while worst_overlap({"board": lifted(place, lift + LIFT_STEP, 0) * board}, housing, housing_boxes)[0] <= TOUCH:
        lift += LIFT_STEP
    tilt = 0.0
    while worst_overlap({"board": lifted(place, lift, tilt + TILT_STEP) * board}, housing, housing_boxes)[0] <= TOUCH:
        tilt += TILT_STEP
    far_gap = (play[-1] * magnet).distance_to(lifted(place, lift, tilt) * chip)
    # Reserve 0.3 mm of the wheel's gap budget for print and assembly variation.
    gap_limit = 2.7 if name == "wheel" else 3.0
    report(
        f"{name} magnet to chip gap is {gap_limit:g} mm at most at the end of the axial play, with the board loose in its seat",
        far_gap <= gap_limit,
        f"{far_gap:.2f} mm, board {lift:.2f} mm off its seat and tilted by {tilt:.2f} degrees",
    )
    ends = sorted([magnet.center().Y, chip.center().Y])
    probe = cyl_y(x, z, probe_radius, ends[0], ends[1])
    wall = material_length(parts["housing_right"], probe, probe_radius)
    report(f"{name} sensor wall is {L.SENSOR_WALL} mm", abs(wall - L.SENSOR_WALL) < 0.01, f"{wall:.3f} mm")
    offset = math.hypot(chip.center().X - magnet.center().X, chip.center().Z - magnet.center().Z)
    report(f"{name} chip is on the magnet axis", offset < 0.05, f"{offset:.3f} mm off")
    steel_gap, nearest_steel = min(((move * magnet).distance_to(shape), key) for move in play for key, shape in steel.items())
    report(
        f"each steel part is {L.MAGNET_STEEL_GAP} mm from the {name} magnet at each end of the axial play",
        steel_gap >= L.MAGNET_STEEL_GAP,
        f"{nearest_steel} is the nearest, {steel_gap:.2f} mm away",
    )

AXES = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
off_axis = []
for axis in ["+x", "-x", "+y", "-y"]:
    step = [(CHIP_OFFSET + 0.05) * part for part in AXES[axis]]
    volume, _ = worst_overlap({"board": assembly.moved(L.WHEEL_BOARD, Pos(*step)) * parts["wheel_sensor"]}, housing, housing_boxes)
    if volume <= TOUCH:
        off_axis.append(axis)
report(
    f"the housing holds the wheel chip within {CHIP_OFFSET} mm of the magnet axis",
    not off_axis,
    "; ".join(off_axis) or f"a board that moves {CHIP_OFFSET + 0.05} mm along its face collides",
)

BOARDS = {"trigger_sensor": L.TRIGGER_BOARD, "wheel_sensor": L.WHEEL_BOARD, "dev_board": L.XIAO_PLACE}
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
    # The plug of the cable does not hold a board.
    group = {key: shape for key, shape in parts.items() if key.startswith(name) and not key.endswith("_plug")}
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
}
chamber_point = xyz((L.GRIP * Pos(0, -4, L.CHAMBER_TOP - 4)).position)
sealed = [void for void in voids if void.is_inside(inside_points["dev board"])]
report("the closed housing has a sealed cavity", len(sealed) == 1, f"{len(voids)} closed voids")
if not sealed:
    sys.exit(1)
cavity = sealed[0]
for name, point in inside_points.items():
    report(f"the sealed cavity holds the {name}", cavity.is_inside(point), f"cavity {mesh_volume(cavity) / 1000:.0f} cm3")
report("the USB chamber is outside the sealed cavity", not cavity.is_inside(chamber_point), "the potting closes the tunnel")
lowest = cavity.bounding_box().min.Z
report("the sealed cavity is in the head", lowest >= L.SEAL_BOTTOM, f"its lowest point is {lowest:.1f} mm above the bottom of the head")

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
left_faces = section(parts["housing_left"], section_by=Plane.XZ.offset(-0.02)).faces()
left_face = unary_union(
    [ShapelyPolygon(to_shapely(face.outer_wire()).exterior, [to_shapely(wire).exterior for wire in face.inner_wires()]).buffer(0) for face in left_faces]
)
open_groove = loop_outer.difference(loop_inner).difference(left_face).area
report("the left half has a flat face over the whole gasket groove", open_groove < 0.5, f"{open_groove:.2f} mm2 of the groove has no face above it")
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
report(
    f"neighbour screws along the gasket are at most {SCREW_SPACING:.0f} mm apart",
    max(spans) <= SCREW_SPACING,
    f"largest span {max(spans):.1f} mm, {len(in_order)} screws",
)


def seam_wall_stiffness(half, point, along):
    """The second moment of area of the seam wall of one half, for a bend away from the split plane.

    The seam wall is the part of the section that is within the width of the seam from the outline.
    """
    edge = nearest_points(printed.head_seam.exterior, Point(point.X, point.Z))[0]
    outward = Vector(edge.x - point.X, 0, edge.y - point.Z)
    plane = Plane(origin=(point.X, 0, point.Z), x_dir=outward.normalized(), z_dir=along)
    outlines = []
    for face in section(half, section_by=plane).faces():
        corners = [plane.to_local_coords(corner) for corner in samples(face.outer_wire())]
        outlines.append(ShapelyPolygon([(corner.X, corner.Y) for corner in corners]).buffer(0))
    wall = unary_union(outlines).intersection(
        rectangle(outward.length - 2 * L.GASKET_INSET, -L.HEAD_HALF_WIDTH, outward.length, L.HEAD_HALF_WIDTH)
    )
    cell = 0.1
    low_x, low_y, high_x, high_y = wall.bounds
    grid_x, grid_y = np.meshgrid(np.arange(low_x, high_x, cell), np.arange(low_y, high_y, cell))
    filled = grid_y[shapely.contains_xy(wall, grid_x, grid_y)]
    return ((filled - filled.mean()) ** 2).sum() * cell**2


# The seam wall between two screws is a beam on two supports. The cord loads it along its length.
widest = max(range(len(spans)), key=lambda index: spans[index])
span_start = in_order[widest]
span_end = in_order[(widest + 1) % len(in_order)]
stiffness = min(
    (seam_wall_stiffness(parts[name], span_start + (span_end - span_start) * part, (span_end - span_start).normalized()), name, part)
    for name in housing
    for part in [0.25, 0.5, 0.75]
)
bend = 5 * CORD_LOAD * max(spans) ** 4 / (384 * PETG_MODULUS * stiffness[0])
squeeze = L.PARTS["gasket_oring"]["diameter_mm"] - L.GROOVE_DEPTH
report(
    f"the seam wall bends at most {SQUEEZE_LOSS * 100:.0f} % of the cord squeeze over the largest span",
    bend <= SQUEEZE_LOSS * squeeze,
    f"{bend:.3f} mm of {squeeze} mm squeeze, weakest section {stiffness[0]:.0f} mm4 in {stiffness[1]} at {stiffness[2] * 100:.0f} % of the span",
)

hand = []
for name, shape in parts.items():
    if name.startswith("housing_screw"):
        head = shape.bounding_box()
        in_grip = (L.GRIP.inverse() * Pos(*xyz(shape.center()))).position
        along_grip = in_grip.Z
        in_head = head.min.Z >= L.SEAL_BOTTOM
        below_hand = along_grip + L.SCREW_WELL_RADIUS <= -L.HAND_WIDTH
        at_back = in_grip.X + L.SCREW_WELL_RADIUS <= -L.PALM_ZONE
        if not in_head and not below_hand and not at_back:
            hand.append(f"{name} at {along_grip:.0f} mm along the grip")
report(
    f"no housing screw is under the fingers in the {L.HAND_WIDTH:.0f} mm of the grip that the hand covers",
    not hand,
    "; ".join(hand) or f"{len(screws)} screws",
)
grip_heads = [shape.center().Y for name, shape in parts.items() if name.startswith("housing_screw_grip")]
report("the grip screws have their heads on the right side", all(y < 0 for y in grip_heads), f"{len(grip_heads)} screws")

peg = cyl_y(0, 0, L.PEG_RADIUS, -L.PEG_LENGTH, 0)
loose = []
for x, z in printed.PEGS:
    for dx, dz in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        held = overlap(Pos(x + dx, 0, z + dz) * peg, parts["housing_right"])
        if held < HELD:
            loose.append(f"peg at ({x:.0f}, {z:.0f}) {held:.2f} mm3")
report("each peg of the left half is held in its hole of the right half", not loose, "; ".join(loose) or f"{len(printed.PEGS)} pegs")

cutout_radius = L.BUTTON["cutout_diameter_mm"] / 2
# The rim goes through the panel to the end of the nut pocket.
rim_depth = L.PANEL + L.NUT_POCKET_DEPTH
rim = cyl_z(0, 0, cutout_radius + 2.0, -rim_depth, 0) - cyl_z(0, 0, cutout_radius + 0.2, -rim_depth, 0)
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

jack_body_top = L.USB_PANEL_BOTTOM + L.USB["thread_length_mm"]
pigtail = (assembly.usb_cable_top - jack_body_top) + math.dist(assembly.tunnel_exit, assembly.above_tunnel) + math.dist(assembly.above_tunnel, assembly.usb_joint_middle) + L.USB_SPLICE_LENGTH
report(
    "the pigtail of the USB jack reaches the joint in the head",
    pigtail <= L.USB["cable_length_mm"],
    f"{pigtail:.0f} mm of {L.USB['cable_length_mm']:.0f} mm",
)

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
# A head screw has its insert in the right half. A grip screw is the other way round.
flip = Rot(0, 0, 180)
housing_screws = [
    (f"head_{index}", x, z, "housing_right", "housing_left", Pos(x, 0, z))
    for index, (x, z) in enumerate(printed.HEAD_SCREWS)
]
housing_screws += [
    (f"grip_{index}", x, z, "housing_left", "housing_right", Pos(x, 0, z) * flip)
    for index, (x, z) in enumerate(printed.GRIP_SCREWS)
]
for key, x, z, insert_half, well_half, place in housing_screws:
    label = f"screw {key} at ({x:.0f}, {z:.0f})"
    filled = overlap(place * insert_wall, parts[insert_half]) / insert_wall_volume
    thinnest_wall = min(thinnest_wall, (filled, label))
    filled = overlap(place * well_wall, parts[well_half]) / well_wall_volume
    thinnest_well = min(thinnest_well, (filled, label))
    screw = parts[f"housing_screw_{key}"]
    outside_body = mesh_volume(screw) - overlap(screw, printed.body)
    proud = max(proud, (outside_body, label))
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
exempt.append(((L.WHEEL_X, L.WHEEL_WALL_INNER_Y, L.WHEEL_Z), L.CUP_WELL_RADIUS + 2.0))
exempt.append(((L.PIVOT_X, L.BAY_WALL_Y, L.PIVOT_Z), L.SOCKET_RADIUS + L.WALL))
exempt.append(((led_x, L.XIAO_Y, L.LED_WINDOW_BOTTOM), L.LED_DIMPLE_RADIUS + L.WALL))
exempt.append((xyz((L.GRIP * Pos(0, sum(L.TUNNEL_Y) / 2, (L.CHAMBER_TOP + L.CABLE_BORE_TOP) / 2)).position), 11.0))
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
