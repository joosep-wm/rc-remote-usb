import math

from build123d import (
    Cone,
    EllipticalCenterArc,
    Face,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    RegularPolygon,
    ThreePointArc,
    Circle,
    Rot,
    Spline,
    Vector,
    Wire,
    chamfer,
    extrude,
    fillet,
    loft,
    offset,
    section,
)
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Point
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry import box as rectangle
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points, unary_union

import layout as L
from layout import box, cyl_y, cyl_z, flatted_cylinder, prism_xz, sector_xy, sector_xz

INSERT = L.PARTS["heat_set_insert"]
BIG = 400.0


def rounded_outline(points):
    sketch = Plane.XZ * Polygon(*[(x, z) for x, z, _ in points], align=None)
    for x, z, radius in points:
        corner = sketch.vertices().sort_by_distance(Vector(x, 0, z))[0]
        sketch = fillet(corner, radius)
    return sketch


def slab(sketch, half_width, edge):
    solid = extrude(sketch, amount=half_width, both=True)
    side_edges = solid.edges().filter_by(lambda edge: abs(abs(edge.center().Y) - half_width) < 1e-6)
    return chamfer(side_edges, edge)


section_z = [z for z, _, _ in reversed(L.GRIP_SECTIONS)]
grip_half_depth = PchipInterpolator(section_z, [half_depth for _, half_depth, _ in reversed(L.GRIP_SECTIONS)])
grip_half_width = PchipInterpolator(section_z, [half_width for _, _, half_width in reversed(L.GRIP_SECTIONS)])


def finger_groove(z):
    """The depth of the finger grooves at one height. Each groove is one period of a cosine."""
    depth = 0.0
    for centre in L.FINGER_GROOVES:
        offset = (z - centre) / L.FINGER_GROOVE_WIDTH
        if abs(offset) < 0.5:
            depth += L.FINGER_GROOVE_DEPTH * (1 + math.cos(2 * math.pi * offset)) / 2
    return depth


def grip_loft(shrink):
    bottom = -L.GRIP_LENGTH + shrink
    top = section_z[-1]
    count = round((top - bottom) / L.GRIP_BAND)
    sections = []
    for index in range(count + 1):
        z = bottom + (top - bottom) * index / count
        back = float(grip_half_depth(z)) - shrink
        front = back - finger_groove(z)
        half_width = float(grip_half_width(z)) - shrink
        # The two arcs meet at the sides of the grip, so the seam of the surface is out of the split plane.
        front_arc = EllipticalCenterArc((0, 0), front, half_width, start_angle=-90, arc_size=180)
        back_arc = EllipticalCenterArc((0, 0), back, half_width, start_angle=90, arc_size=180)
        sections.append(Pos(0, 0, z) * Face(Wire([front_arc, back_arc])))
    return loft(sections, ruled=True)


head_outline = rounded_outline(L.HEAD_OUTLINE)
head = slab(head_outline, L.HEAD_HALF_WIDTH, L.HEAD_EDGE)
# This chamfer is one wall inside the outer chamfer.
head_inner_edge = L.HEAD_EDGE - L.WALL * (2 - math.sqrt(2))
head_inner = slab(offset(head_outline, amount=-L.WALL), L.HEAD_HALF_WIDTH - L.WALL, head_inner_edge)

grip = grip_loft(0)
grip = fillet(grip.edges().filter_by(lambda edge: abs(edge.center().Z + L.GRIP_LENGTH) < 1e-6), L.GRIP_BOTTOM_RADIUS)
notch_start, notch_end = L.PALM_NOTCH_SPAN
for index in range(round((notch_end - notch_start) / L.PALM_NOTCH_PITCH) + 1):
    z = notch_start + index * L.PALM_NOTCH_PITCH
    floor = -float(grip_half_depth(z)) + L.PALM_NOTCH_DEPTH
    grip -= box(-BIG, floor, -BIG, BIG, z - L.PALM_NOTCH_WIDTH / 2, z + L.PALM_NOTCH_WIDTH / 2)

body = head + L.GRIP * grip
inner = head_inner + L.GRIP * grip_loft(L.WALL)


stop_angle = L.TRIGGER_STOP_HALF_ANGLE
slot = box(L.SLOT_REAR_X, L.SLOT_FRONT_X, -L.SLOT_HALF_WIDTH, L.SLOT_HALF_WIDTH, -2, L.SLOT_REAR_TOP)
slot += box(L.PIVOT_X, L.SLOT_FRONT_X, -L.SLOT_HALF_WIDTH, L.SLOT_HALF_WIDTH, 0, L.SLOT_FRONT_TOP)
slot += cyl_y(L.PIVOT_X, L.PIVOT_Z, L.HUB_CLEARANCE_RADIUS, -L.SLOT_HALF_WIDTH, L.SLOT_HALF_WIDTH)
slot += L.TRIGGER * sector_xz(
    0,
    L.TRIGGER_STOP_RADIUS + 0.4,
    -stop_angle - L.TRIGGER_PUSH,
    stop_angle + L.TRIGGER_PULL,
    -L.SLOT_HALF_WIDTH,
    L.SLOT_HALF_WIDTH,
)
slot += L.TRIGGER * sector_xz(0, L.NECK_SWEEP_RADIUS, 205, 250, -L.SLOT_HALF_WIDTH, L.SLOT_HALF_WIDTH)

usb_recess = cyl_z(0, 0, L.USB_RECESS_RADIUS, -L.GRIP_LENGTH - 5, L.USB_PANEL_BOTTOM)
usb_hole = cyl_z(0, 0, L.USB_HOLE_RADIUS, L.USB_PANEL_BOTTOM, L.USB_PANEL_TOP) & box(
    -10, 10, -L.USB_HOLE_FLAT / 2, L.USB_HOLE_FLAT / 2, L.USB_PANEL_BOTTOM, L.USB_PANEL_TOP
)
usb_nut_pocket = Pos(0, 0, L.USB_PANEL_TOP) * extrude(
    RegularPolygon(L.USB_NUT_POCKET, 6, major_radius=False), amount=L.USB_NUT_POCKET_HEIGHT
)
usb_chamber = usb_nut_pocket + box(
    -L.CHAMBER_HALF_DEPTH,
    L.CHAMBER_HALF_DEPTH,
    -L.CHAMBER_HALF_WIDTH,
    L.CHAMBER_HALF_WIDTH,
    L.USB_PANEL_TOP,
    L.CHAMBER_TOP,
)
usb_cut = L.GRIP * (usb_recess + usb_hole + usb_chamber)

shell = body - slot - usb_cut


def to_shapely(wire):
    count = round(wire.length / 0.5)
    points = [wire.position_at(index / count) for index in range(count)]
    return ShapelyPolygon([(point.X, point.Z) for point in points])


def largest(shape):
    if shape.geom_type == "Polygon":
        return shape
    return max(shape.geoms, key=lambda polygon: polygon.area)


def spline_wire(polygon):
    """A smooth closed wire along the outline. OCC gives a wrong volume for a solid with such a long spline face."""
    ring = orient(polygon).exterior
    count = round(ring.length / 0.5)
    points = [ring.interpolate(i / count, normalized=True) for i in range(count)]
    return Wire([Spline(*[(point.x, 0, point.y) for point in points], periodic=True)])


def spline_face(polygon):
    return Face(spline_wire(polygon))


def prism(polygon):
    return extrude(spline_face(polygon), amount=BIG / 2, both=True)


def band(polygon, width, y0, y1):
    """A closed strip that follows the outline of the polygon, between two Y planes."""
    outer = spline_wire(polygon.buffer(width / 2, quad_segs=16))
    inner = spline_wire(polygon.buffer(-width / 2, quad_segs=16))
    return Pos(0, (y0 + y1) / 2, 0) * extrude(Face(outer, [inner]), amount=(y1 - y0) / 2, both=True)


def grip_to_world(x, z):
    position = (L.GRIP * Pos(x, 0, z)).position
    return (position.X, position.Z)


seam_face = max(section(shell, section_by=Plane.XZ).faces(), key=lambda face: face.area)
seam = to_shapely(seam_face.outer_wire())

head_seam = seam.intersection(rectangle(-BIG, L.SEAL_BOTTOM, BIG, BIG))

screw_line = head_seam.buffer(-L.SCREW_EDGE, quad_segs=16).boundary
HEAD_SCREWS = []
for target in L.HEAD_SCREW_TARGETS:
    snapped = nearest_points(screw_line, Point(target))[0]
    HEAD_SCREWS.append((snapped.x, snapped.y))
GRIP_SCREWS = [grip_to_world(x, z) for x, z in L.GRIP_SCREWS]
PEGS = [L.NOSE_PEG] + [grip_to_world(x, z) for x, z in L.GRIP_PEGS]

bend = L.GASKET_BEND_RADIUS
keepouts = unary_union([Point(screw).buffer(L.SCREW_KEEPOUT, quad_segs=16) for screw in HEAD_SCREWS])
gasket_region = head_seam.buffer(-L.GASKET_INSET, quad_segs=16).difference(keepouts)
gasket_region = largest(gasket_region.buffer(-bend, quad_segs=16).buffer(bend, quad_segs=16))
gasket_region = gasket_region.buffer(bend, quad_segs=16).buffer(-bend, quad_segs=16)

cavity_outline = gasket_region.buffer(-L.GASKET_INSET - 2, quad_segs=16).buffer(2, quad_segs=16)

groove = band(gasket_region, L.GROOVE_WIDTH, -L.GROOVE_DEPTH, 0)
cord = band(gasket_region, L.CORD_WIDTH, -L.GROOVE_DEPTH, 0)


side = L.HEAD_HALF_WIDTH
pcb = L.SENSOR["pcb_thickness_mm"]
board_near = L.SENSOR["chip_from_near_end_mm"]
board_far = board_near - L.SENSOR["pcb_length_mm"]
half_board = L.SENSOR["pcb_width_mm"] / 2
ear_radius = L.SENSOR["ear_radius_mm"]
ear_reach = L.SENSOR["far_holes_from_centre_line_mm"] + ear_radius
near_hole_x, near_hole_y = L.SENSOR_NEAR_HOLE


def bay_roof(x0, x1, half_width, height):
    """A prism along X with 45 degree sides that end in a short upright face. Its base is on z = 0."""
    slope = height - L.BAY_ROOF_LAND
    top = half_width - slope
    profile = Polygon(
        (-half_width, 0), (half_width, 0), (top, slope), (top, height), (-top, height), (-top, slope), align=None
    )
    return Pos(x0, 0, 0) * extrude(Plane.YZ * profile, amount=x1 - x0)


# Trigger bay, in the frame of the trigger board. The board slides in along +X.
clear = L.BAY_CLEARANCE
bay_back = -(side + L.TRIGGER_BOARD_Y)
bay_top = L.SENSOR["chip_height_mm"] + L.TRIGGER_CHIP_GAP
slot_back = -pcb - clear
trigger_bay = box(-L.BAY_ENTRY, L.BAY_EAR_END, -ear_reach - clear, ear_reach + clear, slot_back, 0)
trigger_bay += box(L.BAY_EAR_END, board_near, -half_board - clear, half_board + clear, slot_back, 0)
trigger_bay += cyl_z(near_hole_x, near_hole_y, ear_radius + clear, slot_back, bay_top)
# The room above the board has 45 degree sides, so its ceiling prints as a bridge between them.
trigger_bay += bay_roof(-L.BAY_ENTRY, L.BAY_EAR_END, ear_reach + clear, bay_top)
trigger_bay += bay_roof(L.BAY_EAR_END, board_near, half_board + clear, bay_top)
trigger_bay += box(
    -L.BAY_ENTRY, L.BAY_PARTS_END, -L.BAY_ROOM_HALF_WIDTH, L.BAY_ROOM_HALF_WIDTH, bay_back, slot_back
)
trigger_bay += box(
    L.BAY_PARTS_END,
    board_near - L.BAY_NEAR_LAND,
    -L.BAY_NEAR_ROOM_HALF_WIDTH,
    L.BAY_NEAR_ROOM_HALF_WIDTH,
    bay_back,
    slot_back,
)
trigger_bay = L.TRIGGER_BOARD * trigger_bay
# The lower 45 degree side of the bay goes on above the bay, so the seam wall over the bay entry prints with no support.
slope_start = ear_reach + clear - bay_top + L.BAY_ROOF_LAND
entry_slope = Polygon(
    (slope_start, bay_top),
    (slope_start - L.BAY_ENTRY_SLOPE, bay_top + L.BAY_ENTRY_SLOPE),
    (slope_start - L.BAY_ENTRY_SLOPE, bay_top),
    align=None,
)
entry_slope = L.TRIGGER_BOARD * Pos(-L.BAY_ENTRY, 0, 0) * extrude(Plane.YZ * entry_slope, amount=L.BAY_ENTRY + board_far)
bay_reach = ear_reach + clear + L.WALL
bay_frame = L.TRIGGER_BOARD * box(
    board_far, board_near + bay_reach - half_board + L.BAY_FRAME_FRONT, -bay_reach, bay_reach, bay_back, bay_top + L.BAY_ROOF
)

# Wheel board pocket, in the frame of the wheel board. The board slides in along +X, below the seam wall.
gap = L.WHEEL_BOARD_CLEARANCE
pocket_top = -pcb - L.WHEEL_SHELF_GAP
wheel_pocket = box(-L.WHEEL_BOARD_ENTRY + board_far, board_near, -half_board - gap, half_board + gap, pocket_top, 0)
wheel_pocket += box(-L.WHEEL_BOARD_ENTRY + board_far, L.BAY_EAR_END, -ear_reach - gap, ear_reach + gap, pocket_top, 0)
wheel_pocket += cyl_z(near_hole_x, near_hole_y, ear_radius + gap, pocket_top, 0)
wheel_pocket = L.WHEEL_BOARD * wheel_pocket
chip_channel = L.WHEEL_BOARD * box(
    -L.WHEEL_BOARD_ENTRY,
    0,
    -L.CHIP_CHANNEL_HALF_WIDTH,
    L.CHIP_CHANNEL_HALF_WIDTH,
    0,
    L.SENSOR["chip_height_mm"] + L.WHEEL_CHIP_GAP,
)

xiao_front = L.XIAO_X
xiao_rear = L.XIAO_X - L.XIAO["pcb_length_mm"]
xiao_top = L.XIAO_Z + L.XIAO["pcb_thickness_mm"]
xiao_edge = L.XIAO_Y + L.XIAO["pcb_width_mm"] / 2 + 0.2

BUTTON_PLACES = [Pos(*position) * Rot(0, -90, 0) for position in L.BACK_BUTTONS] + [Pos(*L.TOP_BUTTON)]
nut_pocket = cyl_z(0, 0, L.NUT_POCKET_RADIUS, -L.PANEL - L.NUT_POCKET_DEPTH, -L.PANEL)
nut_pockets = [place * nut_pocket for place in BUTTON_PLACES]

tunnel = L.GRIP * box(*L.TUNNEL_X, *L.TUNNEL_Y, L.CABLE_BORE_TOP, L.TUNNEL_TOP)
tunnel += L.GRIP * cyl_z(0, sum(L.TUNNEL_Y) / 2, L.CABLE_BORE_RADIUS, L.CHAMBER_TOP - 0.5, L.CABLE_BORE_TOP)


pockets = trigger_bay + entry_slope + wheel_pocket + tunnel
for pocket in nut_pockets:
    pockets += pocket
cavity = inner & (prism(cavity_outline) + pockets)


wheel_x = L.WHEEL_X
wheel_z = L.WHEEL_Z
RING_SCREWS = [
    (L.RING_BOLT_RADIUS * math.sin(math.radians(angle)), L.RING_BOLT_RADIUS * math.cos(math.radians(angle)))
    for angle in L.RING_SCREW_ANGLES
]
wheel_board_back = L.WHEEL_BOARD_Y + side

cup_back = L.WHEEL_WALL_INNER_Y + L.CHIP_WELL_DEPTH
keep = cyl_y(wheel_x, wheel_z, L.CUP_RADIUS, -side, cup_back)
keep -= cyl_y(wheel_x, wheel_z, L.CHIP_WELL_RADIUS, L.WHEEL_WALL_INNER_Y, cup_back)
# Two blocks join the cup to the wall below it and to the seam wall above it, so no narrow pit stays beside the cup.
keep += box(wheel_x - 10, wheel_x + 9, -side, cup_back, wheel_z - L.CUP_RADIUS - 1.5, wheel_z - 7)
keep += box(wheel_x - 2, wheel_x + 6, -side, cup_back, wheel_z + 10, wheel_z + L.CUP_RADIUS + 3)
keep -= chip_channel
for x, z in RING_SCREWS:
    keep += cyl_y(wheel_x + x, wheel_z + z, L.INSERT_BOSS_RADIUS, -side, -side + L.INSERT_BOSS_DEPTH)
# A bar joins the cup to the two bosses on each side of it.
keep += box(wheel_x - 13, wheel_x + 13, -side, -side + L.INSERT_BOSS_DEPTH, wheel_z - 1, wheel_z + 1)
for x, y in L.SENSOR_FAR_HOLES:
    keep += L.WHEEL_BOARD * cyl_z(x, y, L.POST_RADIUS, 0, wheel_board_back)
# The pad is wider than the board, so it joins the seam wall with no slit.
keep += L.WHEEL_BOARD * box(
    L.CHIP_WELL_RADIUS + 0.7, board_near + 3, -half_board - 3, half_board + 3, 0, wheel_board_back
)
keep += bay_frame
for x, z in HEAD_SCREWS:
    keep += cyl_y(x, z, L.INSERT_BOSS_RADIUS, -L.INSERT_BOSS_DEPTH, 0)
    keep += cyl_y(x, z, L.SCREW_WELL_RADIUS + L.WALL, 0, side)

ledge_bottom = L.XIAO_Z - L.XIAO_LEDGE
front_bracket_y = L.WHEEL_BOARD_Y - 0.6
keep += box(xiao_front - 2.5, xiao_front + 1.8, -side, front_bracket_y, ledge_bottom, L.XIAO_Z)
keep += box(xiao_front + 0.2, xiao_front + 1.8, -side, front_bracket_y, ledge_bottom, L.LED_WINDOW_BOTTOM)
keep += box(xiao_rear - 0.9, xiao_rear + 2.5, -side, xiao_edge, ledge_bottom, L.XIAO_Z)
keep += box(xiao_rear - 0.9, xiao_rear - 0.1, -side, xiao_edge, L.XIAO_Z, xiao_top - 0.1)
# The fin is a 45 degree gusset under the top wall, so it prints with no support.
fin_bottom = L.XIAO_Z - 0.3
fin_height = L.XIAO_CEILING - fin_bottom
fin = Polygon((0, fin_bottom), (fin_height, L.XIAO_CEILING), (0, L.XIAO_CEILING), align=None)
keep += Pos(L.FIN_X[0], 0, 0) * extrude(Plane.YZ * fin, amount=L.FIN_X[1] - L.FIN_X[0])
led_x = L.XIAO_X - L.XIAO["led_from_end_mm"]
keep += cyl_z(led_x, L.XIAO_Y, L.LED_BOSS_RADIUS, L.LED_WINDOW_BOTTOM, L.XIAO_CEILING + 1)
keep += box(
    led_x - L.LED_BOSS_RADIUS, led_x + L.LED_BOSS_RADIUS, -side, L.XIAO_Y, L.LED_WINDOW_BOTTOM, L.XIAO_CEILING + 1
)
fin_tip = box(*L.FIN_X, xiao_edge, 0, fin_bottom, xiao_top + 1.5)

# The finger of the left half stands behind the trigger board when the halves close.
finger_rear = board_far - L.FINGER_GAP - L.FINGER_THICKNESS
finger_front = board_far - L.FINGER_GAP
split = -L.TRIGGER_BOARD_Y
# The base of the finger is a rib from the side wall of the left half, so it prints with no support.
keep += L.TRIGGER_BOARD * box(finger_rear, finger_front, *L.FINGER_SPAN, split, split + side)
finger = L.TRIGGER_BOARD * box(finger_rear, finger_front, *L.FINGER_TIP_SPAN, -pcb + 0.3, split)

# The finger of the left half stands behind the wheel board when the halves close. Its toe lies over the board.
wheel_finger_rear = board_far - L.FINGER_GAP - L.WHEEL_FINGER_LENGTH
wheel_finger_front = board_far - L.FINGER_GAP
wheel_split = L.WHEEL_BOARD_Y
wheel_toe_end = board_far + L.WHEEL_TOE_LENGTH
# The base of the finger and of its toe is a rib from the side wall of the left half, so it prints with no support.
keep += L.WHEEL_BOARD * box(wheel_finger_rear, wheel_toe_end, *L.WHEEL_FINGER_SPAN, wheel_split - side, wheel_split)
wheel_finger = box(wheel_finger_rear, wheel_finger_front, *L.WHEEL_FINGER_SPAN, wheel_split, -L.FINGER_GAP)
wheel_finger += box(wheel_finger_front, wheel_toe_end, *L.WHEEL_FINGER_SPAN, wheel_split, -pcb - L.FINGER_GAP)
wheel_finger = L.WHEEL_BOARD * wheel_finger

cavity -= keep - trigger_bay


def insert_hole(depth):
    """Axis on Z. The open end is at z = 0 and the hole goes to -Z."""
    return Pos(0, 0, -depth / 2) * Cone(INSERT["hole_bottom_diameter_mm"] / 2, INSERT["hole_top_diameter_mm"] / 2, depth)


TO_LEFT = Rot(-90, 0, 0)
TO_RIGHT = Rot(90, 0, 0)

cup_end = -side + L.CUP_DEPTH
right_cuts = cyl_y(wheel_x, wheel_z, L.CUP_BORE_RADIUS, -side - 1, cup_end)
right_cuts += cyl_y(wheel_x, wheel_z, L.CUP_RELIEF_RADIUS, cup_end - 0.1, cup_end + L.CUP_RELIEF_DEPTH)
right_cuts += cyl_y(wheel_x, wheel_z, L.CUP_WELL_RADIUS, cup_end, -side + L.CUP_FLOOR)
right_cuts += box(
    wheel_x - L.DRAIN_WIDTH / 2,
    wheel_x + L.DRAIN_WIDTH / 2,
    -side - 1,
    -side + L.CUP_FLOOR,
    wheel_z - L.CUP_BORE_RADIUS - L.DRAIN_DEPTH,
    wheel_z - L.CUP_WELL_RADIUS + 0.5,
)
for x, z in RING_SCREWS:
    right_cuts += L.WHEEL * Pos(x, z, 0) * insert_hole(L.INSERT_HOLE_DEPTH)
for x, z in HEAD_SCREWS:
    right_cuts += Pos(x, 0, z) * TO_LEFT * insert_hole(L.INSERT_HOLE_DEPTH)
for x, z in GRIP_SCREWS:
    right_cuts += cyl_y(x, z, L.SCREW_WELL_RADIUS, -side - 5, -L.SCREW_HEAD_SEAT_Y)
    right_cuts += cyl_y(x, z, L.SCREW_HOLE_RADIUS, -L.SCREW_HEAD_SEAT_Y - 0.1, 0.1)
for x, z in PEGS:
    right_cuts += cyl_y(x, z, L.PEG_RADIUS + L.PEG_FIT, -L.PEG_LENGTH - 0.5, 0.1)
right_cuts += cyl_y(L.PIVOT_X, L.PIVOT_Z, L.SOCKET_RADIUS, L.SOCKET_FLOOR_Y, -L.SLOT_HALF_WIDTH + 0.1)
dimple_bottom = L.LED_WINDOW_BOTTOM + L.LED_WINDOW
right_cuts += Pos(led_x, L.XIAO_Y, (dimple_bottom + L.HEAD_TOP) / 2) * Cone(
    L.LED_DIMPLE_RADIUS, L.LED_DIMPLE_TOP_RADIUS, L.HEAD_TOP - dimple_bottom
)
right_cuts += groove

left_cuts = cyl_y(
    L.PIVOT_X,
    L.PIVOT_Z,
    L.PIN["diameter_mm"] / 2,
    L.SPRING_SLEEVE_END - 0.1,
    L.SLOT_HALF_WIDTH + L.PIN_HOLE_DEPTH,
)
slot_front_top = L.SLOT_FRONT_TOP - L.PIVOT_Z
left_cuts += L.TRIGGER * box(
    *L.SPRING_RELIEF_X, L.SPRING_RELIEF_START, L.SLOT_HALF_WIDTH, slot_front_top - 0.1, L.SPRING_RELIEF_TOP
)
for x, z in HEAD_SCREWS:
    left_cuts += cyl_y(x, z, L.SCREW_WELL_RADIUS, L.SCREW_HEAD_SEAT_Y, side + 5)
    left_cuts += cyl_y(x, z, L.SCREW_HOLE_RADIUS, -0.1, L.SCREW_HEAD_SEAT_Y + 0.1)
for x, z in GRIP_SCREWS:
    left_cuts += Pos(x, 0, z) * TO_RIGHT * insert_hole(L.INSERT_HOLE_DEPTH)

button_hole = flatted_cylinder(
    L.BUTTON["cutout_diameter_mm"] + 2 * L.BUTTON_HOLE_FIT,
    L.BUTTON["cutout_flat_width_mm"] + 2 * L.BUTTON_HOLE_FIT,
    -L.PANEL - 4,
    1,
)
button_holes = [place * button_hole for place in BUTTON_PLACES]

trigger_leg = L.TRIGGER_LEG_OUTER
# The lower leg points down, so its rib and its lug turn with it around the pivot.
LOWER_LEG = Rot(0, L.TRIGGER_SPRING_OPENING, 0)
spring_seat = LOWER_LEG * box(
    *L.TRIGGER_RIB_X, L.LOWER_RIB_END, L.SLOT_HALF_WIDTH, -trigger_leg - L.LOWER_RIB_THICKNESS, -trigger_leg
)
spring_seat += box(*L.TRIGGER_RIB_X, L.SPRING_RELIEF_START, L.SLOT_HALF_WIDTH, trigger_leg, slot_front_top)
spring_seat += cyl_y(0, 0, L.SPRING_BOSS_RADIUS, L.SPRING_BOSS_FACE, L.SLOT_HALF_WIDTH)
spring_seat += cyl_y(0, 0, L.SPRING_SLEEVE_RADIUS, L.SPRING_SLEEVE_END, L.SPRING_BOSS_FACE)
spring_seat = L.TRIGGER * spring_seat
left_cuts += L.TRIGGER * box(
    L.SPRING_RELIEF_X[0],
    L.TRIGGER_LUG_X[1] + L.LUG_ENTRY_GAP,
    -0.1,
    L.SPRING_RELIEF_START,
    slot_front_top - 0.1,
    trigger_leg + L.TRIGGER_LUG_THICKNESS + L.LUG_ENTRY_GAP,
)

pegs = cyl_y(PEGS[0][0], PEGS[0][1], L.PEG_RADIUS, -L.PEG_LENGTH, 0)
for x, z in PEGS[1:]:
    pegs += cyl_y(x, z, L.PEG_RADIUS, -L.PEG_LENGTH, 0)

housing = shell - cavity
for hole in button_holes:
    housing -= hole

housing_left = (housing & box(-BIG, BIG, 0, BIG, -BIG, BIG)) + spring_seat - left_cuts
housing_left += fin_tip + finger + wheel_finger + pegs
housing_right = (housing & box(-BIG, BIG, -BIG, 0, -BIG, BIG)) - right_cuts


shaft_end = -(L.CUP_FLOOR - L.MAGNET_AIR_GAP)
collar_cone = L.COLLAR_RADIUS - L.SPRING_ARBOR_RADIUS
wheel_leg = L.WHEEL_LEG_OUTER
post_end = wheel_leg + L.SPRING_POST_WIDTH
# Each leg of the wheel spring leans out, so its post and its prong turn with it around the axis.
RIGHT_LEG = Rot(0, 0, -L.WHEEL_LEG_LEAN)
LEFT_LEG = Rot(0, 0, L.WHEEL_LEG_LEAN)
rib = L.STOP_RIB_HALF_ANGLE

wheel = cyl_z(0, 0, L.SHAFT_RADIUS, shaft_end, 0)
wheel += cyl_z(0, 0, L.COLLAR_RADIUS, 0, L.COLLAR_RIM)
wheel += Pos(0, 0, L.COLLAR_RIM + collar_cone / 2) * Cone(L.COLLAR_RADIUS, L.SPRING_ARBOR_RADIUS, collar_cone)
wheel += cyl_z(0, 0, L.SPRING_ARBOR_RADIUS, 0, L.HUB_START)
wheel += cyl_z(0, 0, L.HUB_RADIUS, L.HUB_START, L.WEB_START)
wheel += cyl_z(0, 0, L.WHEEL_RADIUS, L.WEB_START, L.WHEEL_END)
wheel += cyl_z(0, 0, L.WHEEL_RADIUS, L.WHEEL_GAP, L.WEB_START) - cyl_z(
    0, 0, L.RIM_INNER_RADIUS, L.WHEEL_GAP, L.WEB_START
)
wheel += sector_xy(12, L.RIM_INNER_RADIUS + 0.5, 180 - rib, 180 + rib, L.RIB_START, L.WEB_START)
wheel += RIGHT_LEG * box(wheel_leg, post_end, *L.WHEEL_PRONG_SPAN, L.RIB_START, L.WEB_START)
wheel += LEFT_LEG * box(-post_end, -wheel_leg, *L.WHEEL_PRONG_SPAN, L.RIB_START, L.WEB_START)
wheel -= cyl_z(0, 0, L.MAGNET_POCKET_RADIUS, shaft_end, shaft_end + L.MAGNET_POCKET_DEPTH)
for x, y in RING_SCREWS:
    wheel -= cyl_z(x, y, 3.2, L.WEB_START - 1, L.WHEEL_END + 1)
knurl = cyl_z(0, L.WHEEL_RADIUS + 0.4, 1.0, L.WHEEL_GAP - 1, L.WHEEL_END + 1)
for index in range(L.KNURL_COUNT):
    wheel -= Rot(0, 0, index * 360 / L.KNURL_COUNT) * knurl

# The ring lies on the flat part of the side face only. It does not reach the chamfer of the head.
flat_face = L.WHEEL.inverse() * extrude(offset(head_outline, amount=-L.HEAD_EDGE), amount=BIG / 2, both=True)
ring = cyl_z(0, 0, L.RING_RADIUS, 0, L.RING_THICKNESS) & box(
    -L.RING_RADIUS, L.RING_RADIUS, -L.RING_RADIUS, L.RING_TOP_CUT, 0, L.RING_THICKNESS
)
ring &= flat_face
ring -= cyl_z(0, 0, L.RING_HOLE_RADIUS, 0, L.RING_THICKNESS)
pocket_cone = L.RING_POCKET_RADIUS - L.RING_HOLE_RADIUS
ring -= cyl_z(0, 0, L.RING_POCKET_RADIUS, 0, L.COLLAR_RIM)
ring -= Pos(0, 0, L.COLLAR_RIM + pocket_cone / 2) * Cone(L.RING_POCKET_RADIUS, L.RING_HOLE_RADIUS, pocket_cone)
countersink_depth = L.RING_COUNTERSINK_RADIUS - L.SCREW_HOLE_RADIUS
for x, y in RING_SCREWS:
    ring -= cyl_z(x, y, L.SCREW_HOLE_RADIUS, 0, L.RING_THICKNESS)
    ring -= Pos(x, y, L.RING_THICKNESS - countersink_depth / 2) * Cone(
        L.SCREW_HOLE_RADIUS, L.RING_COUNTERSINK_RADIUS, countersink_depth
    )

shoulder_top = L.RING_THICKNESS + L.RING_SHOULDER
ring += cyl_z(0, 0, L.RING_SHOULDER_RADIUS, L.RING_THICKNESS, shoulder_top) - cyl_z(
    0, 0, L.RING_HOLE_RADIUS, L.RING_THICKNESS, shoulder_top
)

ring_upper = ring & box(-BIG, BIG, L.RING_SPLIT_GAP / 2, BIG, 0, BIG)
ring_upper += RIGHT_LEG * box(wheel_leg, post_end, *L.RING_POST_SPAN, L.RING_THICKNESS, L.RING_POST_TOP)
ring_upper += LEFT_LEG * box(-post_end, -wheel_leg, *L.RING_POST_SPAN, L.RING_THICKNESS, L.RING_POST_TOP)

block_start = rib + L.WHEEL_TRAVEL
block_end = block_start + L.STOP_BLOCK_ANGLE
block_top = L.RING_THICKNESS + L.STOP_BLOCK_HEIGHT
ring_lower = ring & box(-BIG, BIG, -BIG, -L.RING_SPLIT_GAP / 2, 0, BIG)
ring_lower += sector_xy(
    L.STOP_INNER_RADIUS, L.STOP_OUTER_RADIUS, 180 - block_end, 180 - block_start, L.RING_THICKNESS, block_top
)
ring_lower += sector_xy(
    L.STOP_INNER_RADIUS, L.STOP_OUTER_RADIUS, 180 + block_start, 180 + block_end, L.RING_THICKNESS, block_top
)
ring_lower -= box(-L.DRAIN_WIDTH / 2, L.DRAIN_WIDTH / 2, -L.RING_RADIUS, -L.RING_HOLE_RADIUS + 0.1, 0, L.DRAIN_DEPTH)


half = L.TRIGGER_HALF_WIDTH
pull_top, contact, pull_tip = L.PULL_FACE
pull_arc = ThreePointArc(pull_top, contact, pull_tip)
pull_centre = pull_arc.arc_center
pull_radius = pull_arc.radius
roof_inner = L.HOOK_TOP - L.HOOK_BAR
hook_inner = contact[0] + L.TRIGGER_FINGER_GAP
hook_outer = hook_inner + L.HOOK_BAR
blade_back = pull_top[0] - L.HOOK_BAR

blade = Pos(pull_centre.X, pull_centre.Y) * (Circle(pull_radius + L.HOOK_BAR) - Circle(pull_radius))
blade &= Pos((blade_back - 10 + pull_centre.X) / 2, (pull_tip[1] + L.HOOK_TOP) / 2) * Rectangle(
    pull_centre.X - blade_back + 10, L.HOOK_TOP - pull_tip[1]
)
roof = Pos((blade_back + hook_outer) / 2, L.HOOK_TOP - L.HOOK_BAR / 2) * Rectangle(hook_outer - blade_back, L.HOOK_BAR)
front_hook = Pos(hook_inner + L.HOOK_BAR / 2, (L.HOOK_TIP + L.HOOK_TOP) / 2) * Rectangle(L.HOOK_BAR, L.HOOK_TOP - L.HOOK_TIP)
neck = Pos(0, (L.HOOK_TOP - 2 + L.NECK_TOP) / 2) * Rectangle(2 * L.NECK_HALF_WIDTH, L.NECK_TOP - L.HOOK_TOP + 2)
profile = blade + roof + front_hook + neck


def corners(x, z):
    return profile.vertices().filter_by(lambda vertex: abs(vertex.X - x) < 1e-3 and abs(vertex.Y - z) < 1e-3)


profile = fillet(corners(hook_inner, roof_inner), L.HOOK_INNER_RADIUS)
profile = fillet(corners(hook_outer, L.HOOK_TOP), L.HOOK_OUTER_RADIUS)
profile = fillet(corners(hook_inner, L.HOOK_TIP) + corners(hook_outer, L.HOOK_TIP), L.HOOK_END_RADIUS)
tip_vertices = profile.vertices().filter_by(lambda vertex: abs(vertex.Y - pull_tip[1]) < 1e-3)
profile = fillet(tip_vertices, L.HOOK_END_RADIUS)
neck_vertices = profile.vertices().filter_by(
    lambda vertex: abs(vertex.Y - L.HOOK_TOP) < 1e-3 and abs(abs(vertex.X) - L.NECK_HALF_WIDTH) < 1e-3
)
profile = fillet(neck_vertices, L.NECK_CORNER_RADIUS)
trigger = extrude(Plane.XZ * profile, amount=half, both=True)
# The left side lies on the bed, so it has a chamfer.
trigger = chamfer(trigger.edges().filter_by(lambda edge: abs(edge.center().Y - half) < 1e-6), L.TRIGGER_EDGE_RADIUS)
trigger = fillet(trigger.edges().filter_by(lambda edge: abs(edge.center().Y + half) < 1e-6), L.TRIGGER_EDGE_RADIUS)

trigger += cyl_y(0, 0, L.TRIGGER_HUB_RADIUS, -half, half)
trigger += cyl_y(0, 0, L.JOURNAL_RADIUS, -half - L.JOURNAL_LENGTH, -half)
trigger -= cyl_y(0, 0, L.MAGNET_POCKET_RADIUS, -half - L.JOURNAL_LENGTH, -half - L.JOURNAL_LENGTH + L.MAGNET_POCKET_DEPTH)
trigger -= cyl_y(0, 0, L.SPRING_POCKET_RADIUS, L.SPRING_POCKET_FLOOR, half + 1)
# The two sides of the window hold the legs of the spring. The lower side points down with the lower leg.
lean = math.radians(L.TRIGGER_SPRING_OPENING)
window_end = L.TRIGGER_WINDOW_END
window = [
    (-trigger_leg * math.sin(lean), -trigger_leg * math.cos(lean)),
    (window_end * math.cos(lean) - trigger_leg * math.sin(lean), -window_end * math.sin(lean) - trigger_leg * math.cos(lean)),
    (window_end, trigger_leg),
    (0, trigger_leg),
]
trigger -= prism_xz(window, L.SPRING_POCKET_FLOOR, half + 1)
trigger += sector_xz(L.TRIGGER_HUB_RADIUS - 0.5, L.TRIGGER_STOP_RADIUS, -stop_angle, stop_angle, -half, half)
lug_end = trigger_leg + L.TRIGGER_LUG_THICKNESS
lower_lug = LOWER_LEG * box(*L.TRIGGER_LUG_X, L.SPRING_POCKET_FLOOR, half, -lug_end, -trigger_leg)
upper_lug = box(*L.TRIGGER_LUG_X, L.UPPER_LUG_START, half, trigger_leg, lug_end)
trigger += lower_lug + upper_lug
trigger -= cyl_y(0, 0, L.PIN["diameter_mm"] / 2 + L.PIN_SLIP, L.PIN_END_Y - L.TRIGGER_PLAY - 0.1, half + 1)
