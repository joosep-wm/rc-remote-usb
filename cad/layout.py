import math
import tomllib
from pathlib import Path

from build123d import Box, Cylinder, Plane, Polygon, Pos, Rot, extrude

ROOT = Path(__file__).parent.parent
OUT = ROOT / "build" / "cad"
PARTS = tomllib.loads((ROOT / "components" / "components.toml").read_text())


def spring_preload(part, opening):
    """The angle that the seat winds the spring. The legs of the seated spring are opening degrees apart.

    The catalog gives the leg position from a straight line, so the legs of the free spring are 180 - leg_position apart.
    """
    return 180 - part["leg_position_deg"] - opening


def spring_length(part, opening):
    return (part["total_coils"] + spring_preload(part, opening) / 360 + 1) * part["wire_diameter_mm"]


def spring_outer_radius(part):
    return part["inner_diameter_mm"] / 2 + part["wire_diameter_mm"]


# Axes: X points forward, Y points left, Z points up. The split plane is Y = 0.

WALL = 2.4
SENSOR_WALL = 1.2
MAGNET_AIR_GAP = 0.5
# Each steel part stays this far from each magnet, at each end of the axial play.
MAGNET_STEEL_GAP = 3.0
FIT = 0.1

# Head. Each outline corner is (x, z, corner radius).
HEAD_HALF_WIDTH = 25.0
HEAD_EDGE = 3.4
HEAD_OUTLINE = [(-54, 0, 8), (66, 0, 10), (66, 46, 14), (30, 58, 40), (-54, 58, 9)]
HEAD_TOP = 58.0
HEAD_BACK = -54.0

# Grip. The grip frame has its origin at the top of the grip and its Z axis along the grip.
GRIP_TOP_X = -20.0
GRIP_ANGLE = 15.0
GRIP_LENGTH = 110.0
# Each section is (z in the grip frame, half depth, half width).
GRIP_SECTIONS = [(25, 25.0, 17.5), (0, 25.0, 17.5), (-40, 25.5, 18.0), (-85, 24.5, 17.5), (-110, 27.0, 19.0)]
GRIP_BOTTOM_RADIUS = 3.0
# OCC gives a rough mesh for one lofted surface, so the grip is a stack of ruled bands of this height.
GRIP_BAND = 2.5
# Finger grooves on the front of the grip, for the middle, the ring, and the little finger. Each value is z in the grip frame.
FINGER_GROOVES = [-44.0, -65.0, -86.0]
FINGER_GROOVE_WIDTH = 21.0
FINGER_GROOVE_DEPTH = 2.0
# The span is z in the grip frame.
PALM_NOTCH_SPAN = (-92.0, -14.0)
PALM_NOTCH_PITCH = 3.0
PALM_NOTCH_WIDTH = 1.2
PALM_NOTCH_DEPTH = 0.6
GRIP = Pos(GRIP_TOP_X, 0, 0) * Rot(0, GRIP_ANGLE, 0)

CORD_SECTION = math.pi * (PARTS["gasket_oring"]["diameter_mm"] / 2) ** 2
GROOVE_WIDTH = 2.5
GROOVE_DEPTH = 1.5
CORD_WIDTH = CORD_SECTION / GROOVE_DEPTH
SEAM_LIP = 1.5
GASKET_INSET = SEAM_LIP + GROOVE_WIDTH / 2
GASKET_BEND_RADIUS = 4.0
SCREW_EDGE = 5.0
SCREW_KEEPOUT = 6.0
SCREW_HEAD_SEAT_Y = 6.0
SCREW_WELL_RADIUS = 3.1
SCREW_HOLE_RADIUS = 1.7
INSERT_HOLE_DEPTH = PARTS["heat_set_insert"]["length_mm"] + PARTS["heat_set_insert"]["hole_extra_depth_mm"] + 0.03
INSERT_BOSS_RADIUS = PARTS["heat_set_insert"]["hole_top_diameter_mm"] / 2 + WALL
INSERT_BOSS_DEPTH = INSERT_HOLE_DEPTH + WALL
# The gasket loop stays above this height, in the head. The grip is outside the sealed volume.
SEAL_BOTTOM = 0.0
# Screw targets in world (x, z). Each one snaps to the line that is SCREW_EDGE inside the seam outline of the head.
# Their heads are on the left side of the head.
HEAD_SCREW_TARGETS = [(-41, 53), (25.5, 53), (61, 28), (22.5, 14.5), (8, 4), (-49, 5)]
# The hand covers the grip from the head to this distance along the grip. No screw is under the fingers in this zone.
HAND_WIDTH = 97.0
# Screw positions in the grip frame (x, z). Their heads are on the right side.
GRIP_SCREWS = [(18, -103), (-18, -103), (-19, -52)]
# Pegs of the left half sit in holes of the right half. They hold the two halves in line where no screw is.
PEG_RADIUS = 2.5
PEG_LENGTH = 4.0
PEG_FIT = 0.2
NOSE_PEG = (59.5, 9.0)
# Peg positions in the grip frame (x, z).
GRIP_PEGS = [(19.5, -54.5)]

# Steering wheel. The wheel frame has its origin on the right face of the head and its Z axis points out.
WHEEL_X = 34.0
WHEEL_Z = 38.0
WHEEL = Pos(WHEEL_X, -HEAD_HALF_WIDTH, WHEEL_Z) * Rot(90, 0, 0)
WHEEL_RADIUS = 25.0
WHEEL_TRAVEL = 35.0
BEARING = PARTS["wheel_bearing"]
MAGNET = PARTS["magnet"]
CUP_BORE_RADIUS = BEARING["outer_diameter_mm"] / 2 + FIT / 2
CUP_DEPTH = 2 * BEARING["width_mm"]
CUP_RELIEF_RADIUS = 7.0
CUP_RELIEF_DEPTH = 1.0
COLLAR_PLAY = 0.5
# The bearings are steel. A pull on the wheel moves the magnet towards the inner bearing by the axial play.
WHEEL_MAGNET_TO_BEARING = MAGNET_STEEL_GAP + COLLAR_PLAY + 0.1
# The end of the shaft with the magnet turns in a well beyond the bearings.
CUP_WELL_RADIUS = 5.6
CUP_FLOOR = CUP_DEPTH + WHEEL_MAGNET_TO_BEARING + MAGNET["thickness_mm"] + MAGNET_AIR_GAP
DRAIN_WIDTH = 2.0
DRAIN_DEPTH = 1.0
CUP_WALL = WALL + DRAIN_DEPTH
CUP_RADIUS = CUP_BORE_RADIUS + CUP_WALL
SHAFT_RADIUS = BEARING["bore_mm"] / 2 - FIT / 4
# The collar lies on the inner ring of the outer bearing. The wheel spring slides over the collar.
COLLAR_RADIUS = 5.5
# The collar is a cylinder with a 45 degree cone on the hub side. The cone prints with no support.
COLLAR_RIM = 0.6
RING_THICKNESS = 5.0
RING_RADIUS = 18.5
RING_TOP_CUT = 12.5
RING_HOLE_RADIUS = 4.9
# The pocket has the shape of the collar. The two cones are COLLAR_PLAY apart along the axis.
RING_POCKET_RADIUS = COLLAR_RADIUS + COLLAR_PLAY
RING_SPLIT_GAP = 0.2
# A ring half goes along the shaft this far off the axis, so its hole passes the collar. Then it slides to the axis.
RING_SLIDE = 2.5
RING_BOLT_RADIUS = 14.0
RING_SCREW_ANGLES = [70, -70, 110, -110]
RING_COUNTERSINK_RADIUS = 3.2
HUB_RADIUS = 8.0
HUB_START = 13.5
WEB_START = 26.5
WHEEL_WIDTH = 28.0
WHEEL_GAP = 1.5
WHEEL_END = WHEEL_GAP + WHEEL_WIDTH
RIM_INNER_RADIUS = 22.0
KNURL_COUNT = 36
STOP_RIB_HALF_ANGLE = 8.0
STOP_BLOCK_ANGLE = 13.0
STOP_INNER_RADIUS = 11.5
STOP_OUTER_RADIUS = 17.5
STOP_BLOCK_HEIGHT = 6.0
RIB_START = RING_THICKNESS + 0.6
WHEEL_SPRING = PARTS["wheel_spring"]
# The legs of the seated spring point up. Each leg leans out by this angle, so the legs make a V.
WHEEL_LEG_LEAN = 10.0
WHEEL_SPRING_OPENING = 2 * WHEEL_LEG_LEAN
# The legs of the catalog spring are cut to this length, from the coil.
WHEEL_LEG_LENGTH = 18.5
# The shoulder keeps the lower spring leg above the lower end of the wheel prongs when the wheel is pulled out.
RING_SHOULDER = RIB_START - RING_THICKNESS + COLLAR_PLAY + 0.1
WHEEL_SPRING_START = RING_THICKNESS + RING_SHOULDER
# The legs press outward. Each post and each prong has its face on the outer side of a leg.
WHEEL_LEG_OUTER = spring_outer_radius(WHEEL_SPRING)
RING_SHOULDER_RADIUS = WHEEL_LEG_OUTER + 0.75
# The coil turns on this part of the shaft. It is the smallest mandrel of the catalog.
SPRING_ARBOR_RADIUS = WHEEL_SPRING["mandrel_min_mm"] / 2
SPRING_POST_WIDTH = 3.0
# Each span is along the leg, from the coil. The posts stay clear of the ring screws.
RING_POST_SPAN = (9.5, 12.5)
RING_POST_TOP = HUB_START + COLLAR_PLAY + 0.1
# The prongs start 1 mm beyond the posts of a ring half that is RING_SLIDE off the axis.
WHEEL_PRONG_SPAN = (RING_POST_SPAN[1] + RING_SLIDE + 1.0, 22.0)

# Throttle trigger. The trigger frame has its origin on the pivot axis in the split plane.
PIVOT_X = 36.0
PIVOT_Z = 14.0
TRIGGER = Pos(PIVOT_X, 0, PIVOT_Z)
TRIGGER_PULL = 25.0
TRIGGER_PUSH = 12.0
TRIGGER_HALF_WIDTH = 7.0
SLOT_HALF_WIDTH = 7.3
SLOT_REAR_X = 12.0
SLOT_FRONT_X = 53.0
SLOT_REAR_TOP = 9.5
SLOT_FRONT_TOP = 19.5
HUB_CLEARANCE_RADIUS = 8.0
NECK_SWEEP_RADIUS = 9.6
TRIGGER_HUB_RADIUS = 7.0
TRIGGER_STOP_RADIUS = 10.0
TRIGGER_STOP_HALF_ANGLE = 15.0
JOURNAL_RADIUS = 5.0
JOURNAL_LENGTH = 3.0
SOCKET_RADIUS = JOURNAL_RADIUS + 0.3
TRIGGER_PLAY = SLOT_HALF_WIDTH - TRIGGER_HALF_WIDTH
TRIGGER_SPRING = PARTS["trigger_spring"]
SPRING_POCKET_RADIUS = 5.25
SPRING_POCKET_FLOOR = 0.1
# The legs of the seated spring point forward. The upper leg is level and the lower leg points down by this angle.
TRIGGER_SPRING_OPENING = 15.0
# The legs of the catalog spring are cut to this length, from the coil.
TRIGGER_LEG_LENGTH = 14.5
# The legs press outward. Each lug and each rib has its face on the outer side of a leg.
TRIGGER_LEG_OUTER = spring_outer_radius(TRIGGER_SPRING)
# The boss of the left half keeps the upper spring leg below the top of the upper lug when the trigger is at the right.
SPRING_BOSS_RADIUS = 4.4
SPRING_BOSS_FACE = TRIGGER_HALF_WIDTH - TRIGGER_PLAY - 0.1
# The coil turns on a sleeve of the left half around the pin. It is the smallest mandrel of the catalog.
SPRING_SLEEVE_RADIUS = TRIGGER_SPRING["mandrel_min_mm"] / 2
SPRING_SLEEVE_END = SPRING_POCKET_FLOOR + TRIGGER_PLAY + 0.3
TRIGGER_LUG_X = (4.6, 8.0)
TRIGGER_LUG_THICKNESS = 1.2
TRIGGER_WINDOW_END = TRIGGER_HUB_RADIUS + 5.0
# The upper lug is short, because the slot has room above it only in the relief of the left half.
UPPER_LUG_START = (
    SPRING_POCKET_FLOOR + spring_length(TRIGGER_SPRING, TRIGGER_SPRING_OPENING) - TRIGGER_SPRING["wire_diameter_mm"] - 0.2
)
SPRING_RELIEF_START = UPPER_LUG_START - TRIGGER_PLAY - 0.3
SPRING_RELIEF_TOP = 7.6
SPRING_RELIEF_X = (4.5, 9.2)
# The upper lug passes below the slot ceiling of the left half with this gap when the halves close.
LUG_ENTRY_GAP = 0.3
TRIGGER_RIB_X = (10.0, 14.5)
LOWER_RIB_THICKNESS = 3.0
LOWER_RIB_END = SPRING_POCKET_FLOOR - TRIGGER_PLAY - 0.3
PIN = PARTS["trigger_pin"]
PIN_SLIP = 0.15
# The pin is steel. A move of the trigger to the left moves the magnet towards the pin by the axial play.
PIN_END_Y = -TRIGGER_HALF_WIDTH - JOURNAL_LENGTH + MAGNET["thickness_mm"] + MAGNET_STEEL_GAP + TRIGGER_PLAY + 0.1
# The pin lies on the bottom of its hole in the left half.
PIN_HOLE_DEPTH = PIN_END_Y + PIN["length_mm"] - SLOT_HALF_WIDTH
# The finger lies on a concave pull face. Each point is (x, z) in the trigger frame: the top, the finger contact, and the tip.
PULL_FACE = [(-6.0, -20.0), (-5.0, -32.0), (2.5, -46.0)]
TRIGGER_FINGER_GAP = 30.0
# The front hook is open below, in front of the finger. The roof joins it to the blade. The gap takes a finger in a winter glove.
HOOK_BAR = 5.0
HOOK_TOP = -20.0
HOOK_TIP = -44.0
HOOK_INNER_RADIUS = 7.0
HOOK_OUTER_RADIUS = HOOK_INNER_RADIUS + HOOK_BAR
HOOK_END_RADIUS = 2.4
NECK_HALF_WIDTH = 5.0
NECK_TOP = -5.5
NECK_CORNER_RADIUS = 0.8
TRIGGER_EDGE_RADIUS = 1.8

# Sensors. The frame of a sensor board has its origin under the chip centre, +X to the near end, and +Z to the chip.
SENSOR = PARTS["angle_sensor"]
MAGNET_POCKET_RADIUS = MAGNET["diameter_mm"] / 2 + 0.05
MAGNET_POCKET_DEPTH = MAGNET["thickness_mm"] + 0.1
SENSOR_FAR_HOLES = [
    (-SENSOR["far_holes_from_chip_mm"], SENSOR["far_holes_from_centre_line_mm"]),
    (-SENSOR["far_holes_from_chip_mm"], -SENSOR["far_holes_from_centre_line_mm"]),
]
SENSOR_NEAR_HOLE = (SENSOR["near_hole_from_chip_mm"], 0)
WHEEL_CHIP_GAP = 0.2
# The trigger sensor wall prints as a bridge between two 45 degree faces. A bridge can sag.
TRIGGER_CHIP_GAP = 0.4
WHEEL_WALL_INNER_Y = -HEAD_HALF_WIDTH + CUP_FLOOR + SENSOR_WALL
WHEEL_BOARD_Y = WHEEL_WALL_INNER_Y + WHEEL_CHIP_GAP + SENSOR["chip_height_mm"]
# The far end of the wheel board points to the rear and down, into the open part of the cavity.
WHEEL_BOARD_TURN = 15.0
WHEEL_BOARD = Pos(WHEEL_X, WHEEL_BOARD_Y, WHEEL_Z) * Rot(90, 0, 0) * Rot(0, 0, WHEEL_BOARD_TURN)
# The wheel board lies down in the open cavity, this far behind its seat. Then it slides forward under the seam wall.
WHEEL_BOARD_SLIDE = 23.0
# OCC gives an open cavity shell with 0.2 mm here.
WHEEL_BOARD_CLEARANCE = 0.25
WHEEL_BOARD_ENTRY = 30.0
# The seam wall above the board is thinner by this gap, so the board slides below it.
WHEEL_SHELF_GAP = 0.6
# The chip slides to its well in a channel in the back of the cup.
CHIP_CHANNEL_HALF_WIDTH = SENSOR["chip_length_mm"] / 2 + 0.5
CHIP_WELL_RADIUS = 4.5
CHIP_WELL_DEPTH = WALL - SENSOR_WALL
# The air gap is larger than the axial play of the trigger, so the magnet does not touch the sensor wall.
SOCKET_FLOOR_Y = -TRIGGER_HALF_WIDTH - JOURNAL_LENGTH - MAGNET_AIR_GAP
BAY_WALL_Y = SOCKET_FLOOR_Y - SENSOR_WALL
TRIGGER_BOARD_Y = BAY_WALL_Y - TRIGGER_CHIP_GAP - SENSOR["chip_height_mm"]
# The far end of the trigger board points up by this angle. The wall under the lower ear stays thick.
TRIGGER_BOARD_TILT = 7.0
TRIGGER_BOARD = Pos(PIVOT_X, TRIGGER_BOARD_Y, PIVOT_Z) * Rot(-90, 0, 0) * Rot(0, 0, TRIGGER_BOARD_TILT)
POST_RADIUS = 2.5
BAY_CLEARANCE = 0.3
BAY_ROOF_LAND = 0.6
# The roof closes the bay where the housing has no material above it. It stays below the wheel board.
BAY_ROOF = 0.6
BAY_ENTRY = 80.0
BAY_ENTRY_SLOPE = 7.0
# The trigger board is free to lift out when it is this far back along the bay.
BAY_SLIDE = 47.0
BAY_EAR_END = -SENSOR["far_holes_from_chip_mm"] + SENSOR["ear_radius_mm"] + 1.1
BAY_PARTS_END = SENSOR["switch_box_mm"][1] + 1.0
BAY_ROOM_HALF_WIDTH = 9.5
# The front face of the bay frame is this far inside the seam wall. A face on the cavity outline leaves a void of no width.
BAY_FRAME_FRONT = 0.5
BAY_NEAR_ROOM_HALF_WIDTH = 7.0
BAY_NEAR_LAND = 1.5
FINGER_THICKNESS = 3.0
FINGER_GAP = 0.2
# The finger, across the trigger board, from the upper side to the lower side.
FINGER_SPAN = (-5.5, 7.5)
# The part of the finger in the right half is shorter, so its end is inside the cavity outline.
FINGER_TIP_SPAN = (-5.5, 3.4)
# The finger of the wheel board, across the board. It stands beside the connector, so the plug of the cable is free.
WHEEL_FINGER_SPAN = (6.6, 10.0)
# The finger is long along the board, so it is stiff.
WHEEL_FINGER_LENGTH = 10.0
# The toe of the finger lies over the board.
WHEEL_TOE_LENGTH = 2.2

# Dev board. It sits under the top wall of the right half with the USB socket to the rear.
XIAO = PARTS["mcu_board"]
USB = PARTS["usb_receptacle"]
USB_PLUG = PARTS["usb_plug"]
XIAO_X = 17.0
XIAO_WALL_GAP = 0.2
XIAO_Y = -(HEAD_HALF_WIDTH - WALL) + XIAO_WALL_GAP + XIAO["pcb_width_mm"] / 2
XIAO_CEILING = HEAD_TOP - WALL
PLUG_TOP = XIAO["pcb_thickness_mm"] + XIAO["usb_height_mm"] / 2 + USB_PLUG["plug_thickness_mm"] / 2
# The board and the plug stay below the seam wall, so the board goes straight in.
XIAO_Z = HEAD_TOP - 2 * GASKET_INSET - 0.3 - PLUG_TOP
XIAO_PLACE = Pos(XIAO_X, XIAO_Y, XIAO_Z) * Rot(0, 0, 180)
XIAO_LEDGE = 1.5
# The window stands upright in the print, so it is 3 lines of a 0.4 mm nozzle.
LED_WINDOW = 1.2
LED_WINDOW_BOTTOM = XIAO_Z + XIAO["pcb_thickness_mm"] + XIAO["shield_height_mm"] + 0.3
LED_DIMPLE_RADIUS = 2.0
# The dimple is a cone, so the LED shows from the side.
LED_DIMPLE_TOP_RADIUS = 5.0
LED_BOSS_RADIUS = LED_DIMPLE_TOP_RADIUS + WALL
# The fin is behind the nut pocket of the top button.
FIN_X = (XIAO_X - XIAO["pcb_length_mm"] + 0.4, XIAO_X - XIAO["pcb_length_mm"] + 2.4)

# Buttons. Each one is (x, y, z) of the hole centre on the outer face.
BUTTON = PARTS["button"]
BUTTON_Y = 12.0
PANEL = 3.0
BUTTON_HOLE_FIT = 0.1
PANEL_MARGIN = 0.3
# A tube with a wall of 1 mm goes around the nut.
NUT_POCKET_RADIUS = BUTTON["nut_diameter_mm"] / 2 + 1.1
NUT_POCKET_DEPTH = 9.0
BACK_BUTTONS = [(HEAD_BACK, BUTTON_Y, 22.0), (HEAD_BACK, -BUTTON_Y, 22.0)]
TOP_BUTTON = (8.0, BUTTON_Y, HEAD_TOP)

# USB port, in the grip frame.
USB_FACE_DEPTH = 10.0
USB_PANEL = 4.0
USB_PANEL_BOTTOM = -GRIP_LENGTH + USB_FACE_DEPTH + USB["flange_thickness_mm"]
USB_PANEL_TOP = USB_PANEL_BOTTOM + USB_PANEL
USB_RECESS_RADIUS = 9.0
USB_HOLE_RADIUS = USB["thread_diameter_mm"] / 2 + 0.1
USB_HOLE_FLAT = USB["thread_flat_width_mm"] + 0.2
USB_NUT_POCKET = USB["nut_across_flats_mm"] / 2 + 0.2
USB_NUT_POCKET_HEIGHT = USB["nut_thickness_mm"] + 0.3
CHAMBER_HALF_DEPTH = 6.5
CHAMBER_HALF_WIDTH = 9.0
# The chamber ends below the head, so the gasket loop of the head goes across the grip above it.
CHAMBER_TOP = -8.0
TUNNEL_X = (-3.5, 3.5)
TUNNEL_Y = (3.0, 9.0)
# The grip leans, so the tunnel is longer than the wall that it goes through.
TUNNEL_TOP = CHAMBER_TOP + 18.0
CABLE_SEAL = PARTS["cable_seal"]
CABLE_SEAL_SQUEEZE = 0.2
# The two O-rings on the cable seal in a round bore at the chamber end of the tunnel.
CABLE_BORE_RADIUS = USB["cable_diameter_mm"] / 2 + CABLE_SEAL["diameter_mm"] * (1 - CABLE_SEAL_SQUEEZE)
CABLE_BORE_TOP = CHAMBER_TOP + 10.0
# The upper ring closes the bore at its top, so the sealed cavity stays above the bottom of the head.
CABLE_SEAL_HEIGHTS = (CHAMBER_TOP + 5.0, CABLE_BORE_TOP - CABLE_SEAL["diameter_mm"] / 2)
USB_CABLE_BEND = 8.0
# The pigtail of the jack needs this length beyond the joint, for the JST plug that is cut off and for the splice.
USB_SPLICE_LENGTH = 20.0
USB_JOINT_DIAMETER = 7.0
USB_JOINT_LENGTH = 18.0
# A screw this far behind the grip axis is under the palm.
PALM_ZONE = 14.0
# Each wire bundle is a round stand-in: 4 wires of a Grove cable, or 2 wires of a button.
GROVE_BUNDLE = 3.5
PAIR_BUNDLE = 2.8
WIRE_BEND = 6.0
# The wire bundles end below the dev board, at this height, in rows along the board.
WIRE_ROW_Z = XIAO_Z - XIAO_LEDGE - 2.25

PRINT_VOLUME = 256.0


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_y(x, z, radius, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(radius, y1 - y0)


def cyl_z(x, y, radius, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(radius, z1 - z0)


def flatted_cylinder(diameter, flat_width, z0, z1):
    """Cylinder on Z with one flat that faces +Y. The flat is flat_width away from the far side of the cylinder."""
    return cyl_z(0, 0, diameter / 2, z0, z1) & box(-diameter, diameter, -diameter, flat_width - diameter / 2, z0, z1)


def sector_points(inner_radius, outer_radius, start_angle, end_angle):
    """Corner points of a ring sector, counterclockwise. Angles are in degrees from the second axis towards the first."""
    steps = max(2, round(abs(end_angle - start_angle) / 3))
    angles = [math.radians(start_angle + (end_angle - start_angle) * i / steps) for i in range(steps + 1)]
    outer = [(outer_radius * math.sin(a), outer_radius * math.cos(a)) for a in reversed(angles)]
    if inner_radius == 0:
        return outer + [(0, 0)]
    inner = [(inner_radius * math.sin(a), inner_radius * math.cos(a)) for a in angles]
    return outer + inner


def prism_xz(points, y0, y1):
    """Prism along Y. Each point is (x, z). The points go counterclockwise."""
    face = Plane.XZ * Polygon(*points, align=None)
    return Pos(0, y1, 0) * extrude(face, amount=y1 - y0)


def sector_xz(inner_radius, outer_radius, start_angle, end_angle, y0, y1):
    """Ring sector around the Y axis. Angles run from +Z towards +X."""
    return prism_xz(sector_points(inner_radius, outer_radius, start_angle, end_angle), y0, y1)


def sector_xy(inner_radius, outer_radius, start_angle, end_angle, z0, z1):
    """Ring sector around the Z axis. Angles run from +Y towards +X."""
    face = Polygon(*sector_points(inner_radius, outer_radius, start_angle, end_angle), align=None)
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)
