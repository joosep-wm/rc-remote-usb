from build123d import Plane, Pos, Rot, Solid

import layout as L
import printed
import purchased
from layout import box, cyl_z

# Print orientation of each printed part: the face that lies on the bed points to -Z.
OUTER_LEFT_DOWN = Rot(-90, 0, 0)
OUTER_RIGHT_DOWN = Rot(90, 0, 0)
WEB_DOWN = Rot(180, 0, 0)
BACK_DOWN = Rot(0, 0, 0)

PRINTED = {
    "housing_left": (printed.housing_left, OUTER_LEFT_DOWN * printed.housing_left),
    "housing_right": (printed.housing_right, OUTER_RIGHT_DOWN * printed.housing_right),
    "wheel": (L.WHEEL * printed.wheel, WEB_DOWN * printed.wheel),
    "ring_upper": (L.WHEEL * printed.ring_upper, BACK_DOWN * printed.ring_upper),
    "ring_lower": (L.WHEEL * printed.ring_lower, BACK_DOWN * printed.ring_lower),
    "trigger": (L.TRIGGER * printed.trigger, OUTER_LEFT_DOWN * printed.trigger),
}

# The first key that is part of the name gives the colour.
COLORS = {
    "thread": (220, 40, 40),
    "chip": (25, 25, 30),
    "sensor_plug": (235, 235, 220),
    "sensor": (30, 120, 70),
    "magnet": (150, 70, 190),
    "spring": (40, 170, 190),
    "pin": (60, 60, 200),
    "wire": (225, 195, 60),
    "insert": (205, 165, 60),
    "screw": (95, 100, 110),
    "bearing": (120, 130, 145),
    "button": (45, 45, 50),
    "cable_seal": (40, 40, 40),
    "usb_plug": (70, 70, 75),
    "usb": (70, 70, 75),
    "dev_board": (30, 90, 160),
    "cord": (235, 90, 150),
    "housing_left": (150, 170, 195),
    "housing_right": (200, 205, 212),
    "ring": (90, 170, 100),
    "wheel": (235, 140, 50),
    "trigger": (215, 70, 60),
}

TO_LEFT = Rot(-90, 0, 0)
TO_RIGHT = Rot(90, 0, 0)
half = L.TRIGGER_HALF_WIDTH
shaft_end = -(L.CUP_FLOOR - L.MAGNET_AIR_GAP)
cable_y = sum(L.TUNNEL_Y) / 2
usb_place = L.GRIP * Pos(0, 0, L.USB_PANEL_TOP)
usb_cable_top = L.TUNNEL_TOP + 6
usb = usb_place * purchased.usb_receptacle(L.USB_PANEL, cable_y, usb_cable_top - L.USB_PANEL_TOP)
cable_seal_height = L.CABLE_SEAL["diameter_mm"]
cable_seals = [
    L.GRIP * cyl_z(0, cable_y, L.CABLE_BORE_RADIUS, z - cable_seal_height / 2, z + cable_seal_height / 2) - usb
    for z in L.CABLE_SEAL_HEIGHTS
]
# The legs of the trigger spring point forward. The coil lies on the floor of the pocket.
trigger_spring_place = L.TRIGGER * Pos(0, L.SPRING_POCKET_FLOOR, 0) * Rot(0, 90, 0) * TO_LEFT
# The legs of the wheel spring point up. The coil lies on the shoulder of the ring.
wheel_spring_place = L.WHEEL * Pos(0, 0, L.WHEEL_SPRING_START) * Rot(0, 0, 180)

FIXED = {
    "housing_left": printed.housing_left,
    "housing_right": printed.housing_right,
    "ring_upper": L.WHEEL * printed.ring_upper,
    "ring_lower": L.WHEEL * printed.ring_lower,
    "bearing_outer": L.WHEEL * Pos(0, 0, -L.BEARING["width_mm"]) * purchased.bearing(),
    "bearing_inner": L.WHEEL * Pos(0, 0, -2 * L.BEARING["width_mm"]) * purchased.bearing(),
    "wheel_sensor": L.WHEEL_BOARD * purchased.sensor_board(),
    "wheel_sensor_chip": L.WHEEL_BOARD * purchased.sensor_chip(),
    "wheel_sensor_plug": L.WHEEL_BOARD * purchased.sensor_plug(),
    "trigger_sensor": L.TRIGGER_BOARD * purchased.sensor_board(),
    "trigger_sensor_chip": L.TRIGGER_BOARD * purchased.sensor_chip(),
    "trigger_sensor_plug": L.TRIGGER_BOARD * purchased.sensor_plug(),
    "dev_board": L.XIAO_PLACE * purchased.dev_board(),
    "usb_plug": L.XIAO_PLACE * purchased.usb_plug(),
    "usb": usb,
    "cable_seal_0": cable_seals[0],
    "cable_seal_1": cable_seals[1],
    "cord": printed.cord,
    "wheel_spring": wheel_spring_place
    * purchased.torsion_spring(L.WHEEL_SPRING, L.WHEEL_LEG_LENGTH, L.WHEEL_LEG_LEAN, L.WHEEL_LEG_LEAN),
    "trigger_spring": trigger_spring_place
    * purchased.torsion_spring(L.TRIGGER_SPRING, L.TRIGGER_LEG_LENGTH, L.TRIGGER_SPRING_OPENING, 0),
    "trigger_pin": L.TRIGGER * Pos(0, L.PIN_END_Y, 0) * TO_LEFT * purchased.pin(),
}
for index, place in enumerate(printed.BUTTON_PLACES):
    FIXED[f"button_{index}"] = place * purchased.button(L.PANEL)
for index, (x, z) in enumerate(printed.HEAD_SCREWS):
    FIXED[f"housing_screw_head_{index}"] = Pos(x, L.SCREW_HEAD_SEAT_Y, z) * TO_LEFT * purchased.cap_screw()
    FIXED[f"housing_insert_head_{index}"] = Pos(x, 0, z) * TO_LEFT * purchased.insert(L.INSERT_HOLE_DEPTH)
for index, (x, z) in enumerate(printed.GRIP_SCREWS):
    FIXED[f"housing_screw_grip_{index}"] = Pos(x, -L.SCREW_HEAD_SEAT_Y, z) * TO_RIGHT * purchased.cap_screw()
    FIXED[f"housing_insert_grip_{index}"] = Pos(x, 0, z) * TO_RIGHT * purchased.insert(L.INSERT_HOLE_DEPTH)
for index, (x, y) in enumerate(printed.RING_SCREWS):
    FIXED[f"ring_screw_{index}"] = L.WHEEL * Pos(x, y, L.RING_THICKNESS) * purchased.countersunk_screw()
    FIXED[f"ring_insert_{index}"] = L.WHEEL * Pos(x, y, 0) * purchased.insert(L.INSERT_HOLE_DEPTH)


def point(place, x, y, z):
    position = (place * Pos(x, y, z)).position
    return (position.X, position.Y, position.Z)


def along(start, end, distance):
    """The point at the distance from the start, on the line to the end."""
    length = sum((b - a) ** 2 for a, b in zip(start, end)) ** 0.5
    return tuple(a + (b - a) * distance / length for a, b in zip(start, end))


sensor = L.SENSOR
plug_end = -sensor["connector_near_edge_from_chip_mm"] - sensor["connector_length_mm"] - sensor["plug_length_mm"]
plug_middle = -sensor["pcb_thickness_mm"] - sensor["plug_height_mm"] / 2
usb_plug_end = L.XIAO["pcb_length_mm"] + L.XIAO["usb_overhang_mm"] + 0.3 + L.USB_PLUG["plug_length_mm"]
usb_plug_middle = L.XIAO["pcb_thickness_mm"] + L.XIAO["usb_height_mm"] / 2
button_end = -L.BUTTON["body_length_mm"] - L.BUTTON["terminal_length_mm"]
row_z = L.WIRE_ROW_Z
row_end = L.XIAO_X - L.XIAO["pcb_length_mm"] + 8.0
# Each route is a list of corner points in world axes, from the part to the dev board.
wheel_plug = point(L.WHEEL_BOARD, plug_end, 0, plug_middle)
trigger_plug = point(L.TRIGGER_BOARD, plug_end, 0, plug_middle)
brake_end = point(printed.BUTTON_PLACES[0], 0, 0, button_end)
toggle_end = point(printed.BUTTON_PLACES[1], 0, 0, button_end)
spare_end = point(printed.BUTTON_PLACES[2], 0, 0, button_end)
usb_plug_exit = point(
    L.XIAO_PLACE, usb_plug_end - L.USB_PLUG["cable_diameter_mm"], -L.USB_PLUG["plug_width_mm"] / 2, usb_plug_middle
)
tunnel_exit = point(L.GRIP, 0, cable_y, usb_cable_top)
WIRE_ROUTES = {
    "wire_steering": (
        L.GROVE_BUNDLE,
        [
            wheel_plug,
            point(L.WHEEL_BOARD, plug_end - 9, 0, plug_middle),
            (row_end - 16, L.XIAO_Y + 7.0, row_z),
            (row_end, L.XIAO_Y + 7.0, row_z),
        ],
    ),
    "wire_throttle": (
        L.GROVE_BUNDLE,
        [
            trigger_plug,
            point(L.TRIGGER_BOARD, plug_end - 9, 0, plug_middle),
            (row_end - 16, L.XIAO_Y - 5.0, row_z),
            (row_end, L.XIAO_Y - 5.0, row_z),
        ],
    ),
    "wire_brake": (
        L.PAIR_BUNDLE,
        [
            brake_end,
            (brake_end[0] + 8, brake_end[1], brake_end[2]),
            (brake_end[0] + 8, brake_end[1] - 2, row_z),
            (row_end - 24, L.XIAO_Y + 3.0, row_z),
            (row_end, L.XIAO_Y + 3.0, row_z),
        ],
    ),
    "wire_toggle": (
        L.PAIR_BUNDLE,
        [
            toggle_end,
            (toggle_end[0] + 8, toggle_end[1], toggle_end[2]),
            (toggle_end[0] + 8, L.XIAO_Y - 1.0, row_z),
            (row_end, L.XIAO_Y - 1.0, row_z),
        ],
    ),
    # The wires of the top button leave its terminals to the side, above the finger of the wheel sensor board.
    "wire_spare": (
        L.PAIR_BUNDLE,
        [
            (spare_end[0], spare_end[1] - 2.7, spare_end[2] + 1.4),
            (spare_end[0], 0.0, spare_end[2] + 1.4),
            (spare_end[0] - 6, L.XIAO_Y + 11.0, spare_end[2] + 1.4),
        ],
    ),
}
above_tunnel = along(tunnel_exit, point(L.GRIP, 0, cable_y, usb_cable_top + 10), 6.0)
behind_plug = (usb_plug_exit[0], cable_y, usb_plug_exit[2])
USB_CABLE_ROUTE = [usb_plug_exit, behind_plug, above_tunnel, tunnel_exit]
usb_joint_middle = along(above_tunnel, behind_plug, 2.0 + L.USB_JOINT_LENGTH / 2)
usb_joint_start = along(above_tunnel, behind_plug, 2.0)
usb_joint_axis = tuple(b - a for a, b in zip(usb_joint_start, usb_joint_middle))
FIXED["usb_joint"] = Solid.make_cylinder(
    L.USB_JOINT_DIAMETER / 2, L.USB_JOINT_LENGTH, Plane(origin=usb_joint_start, z_dir=usb_joint_axis)
)
FIXED["usb_cable"] = purchased.cable(USB_CABLE_ROUTE, L.USB_PLUG["cable_diameter_mm"], L.USB_CABLE_BEND) - FIXED["usb_joint"]
for name, (diameter, route) in WIRE_ROUTES.items():
    FIXED[name] = purchased.cable(route, diameter, L.WIRE_BEND)

SPRINGS = ["wheel_spring", "trigger_spring"]
# Parts that can be magnetic.
STEEL = ["bearing", "wheel_spring", "trigger_spring", "trigger_pin", "ring_screw", "housing_screw"]


def moved(place, step):
    """The move in world axes of a part that makes the step in the frame of the place."""
    return place * step * place.inverse()


# Each path is a list of moves of the seated part, from the free position to the seat. Each step is 1 mm.
# Each part comes straight down into the open right half. A sensor board then makes one straight slide into its seat.
DOWN = [Pos(0, lift, 0) for lift in range(30, 0, -1)]
bay_slides = [moved(L.TRIGGER_BOARD, Pos(-slide, 0, 0)) for slide in range(int(L.BAY_SLIDE), -1, -1)]
wheel_board_slides = [moved(L.WHEEL_BOARD, Pos(-slide, 0, 0)) for slide in range(int(L.WHEEL_BOARD_SLIDE), -1, -1)]
# The order is the assembly order. Each part goes in past the housing and the parts before it.
# The plug is in the socket of the dev board when the dev board goes in.
INSERTION = {
    "trigger_sensor": [down * bay_slides[0] for down in DOWN] + bay_slides,
    "wheel_sensor": [down * wheel_board_slides[0] for down in DOWN] + wheel_board_slides,
    "dev_board": DOWN + [Pos(0, 0, 0)],
    "usb_plug": DOWN + [Pos(0, 0, 0)],
}
SEALING = ["housing_left", "housing_right", "usb", "cable_seal_0", "cable_seal_1", "cord", "button_0", "button_1", "button_2"]


def wheel_parts(angle):
    place = L.WHEEL * Rot(0, 0, angle)
    return {
        "wheel": place * printed.wheel,
        "wheel_magnet": place * Pos(0, 0, shaft_end) * purchased.magnet(),
    }


def trigger_parts(angle):
    """A positive angle pulls the trigger towards the grip."""
    place = L.TRIGGER * Rot(0, angle, 0)
    return {
        "trigger": place * printed.trigger,
        "trigger_magnet": place * Pos(0, -half - L.JOURNAL_LENGTH, 0) * TO_LEFT * purchased.magnet(),
    }


def trigger_spring_legs(angle, relax=0):
    """A lug of the trigger pushes the upper leg down on a pull and the lower leg up on a push.

    The other leg stays on its rib of the left half. The relax angle opens the legs towards their free position.
    """
    lower_leg, upper_leg = purchased.torsion_spring_legs(
        L.TRIGGER_SPRING, L.TRIGGER_LEG_LENGTH, L.TRIGGER_SPRING_OPENING + relax / 2, relax / 2
    )
    turned = L.TRIGGER * Rot(0, angle, 0) * L.TRIGGER.inverse() * trigger_spring_place
    if angle > 0:
        return {"moving": turned * upper_leg, "resting": trigger_spring_place * lower_leg}
    return {"moving": turned * lower_leg, "resting": trigger_spring_place * upper_leg}


def wheel_spring_legs(angle, relax=0):
    """A prong of the wheel pushes the right leg in on a positive angle and the left leg in on a negative angle.

    The other leg stays on its post of the upper ring half. The relax angle opens the legs towards their free position.
    """
    lean = L.WHEEL_LEG_LEAN + relax / 2
    left_leg, right_leg = purchased.torsion_spring_legs(L.WHEEL_SPRING, L.WHEEL_LEG_LENGTH, lean, lean)
    turned = L.WHEEL * Rot(0, 0, angle) * L.WHEEL.inverse() * wheel_spring_place
    if angle > 0:
        return {"moving": turned * right_leg, "resting": wheel_spring_place * left_leg}
    return {"moving": turned * left_leg, "resting": wheel_spring_place * right_leg}


def parts(wheel_angle=0, trigger_angle=0):
    return FIXED | wheel_parts(wheel_angle) | trigger_parts(trigger_angle)


def color(name):
    for key, value in COLORS.items():
        if key in name:
            return value
