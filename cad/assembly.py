from build123d import Pos, Rot

import layout as L
import printed
import purchased
from layout import box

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
    "chip": (25, 25, 30),
    "sensor": (30, 120, 70),
    "magnet": (150, 70, 190),
    "spring": (40, 170, 190),
    "pin": (60, 60, 200),
    "insert": (205, 165, 60),
    "screw": (95, 100, 110),
    "bearing": (120, 130, 145),
    "button": (45, 45, 50),
    "potting": (150, 110, 70),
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
half = L.TRIGGER_HALF_WIDTH
shaft_end = -(L.CUP_FLOOR - L.MAGNET_AIR_GAP)
cable_y = sum(L.TUNNEL_Y) / 2
usb_place = L.GRIP * Pos(0, 0, L.USB_PANEL_TOP)
usb = usb_place * purchased.usb_receptacle(L.USB_PANEL, cable_y, L.TUNNEL_TOP - L.USB_PANEL_TOP + 6)
potting_top = L.CHAMBER_TOP + 2 * L.GASKET_INSET
potting = L.GRIP * box(*L.TUNNEL_X, *L.TUNNEL_Y, L.CHAMBER_TOP, potting_top) - usb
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
    "trigger_sensor": L.TRIGGER_BOARD * purchased.sensor_board(),
    "trigger_sensor_chip": L.TRIGGER_BOARD * purchased.sensor_chip(),
    "dev_board": L.XIAO_PLACE * purchased.dev_board(),
    "usb_plug": L.XIAO_PLACE * purchased.usb_plug(),
    "usb": usb,
    "potting": potting,
    "cord": printed.cord,
    "wheel_spring": wheel_spring_place * purchased.torsion_spring(L.WHEEL_SPRING),
    "trigger_spring": trigger_spring_place * purchased.torsion_spring(L.TRIGGER_SPRING),
    "trigger_pin": L.TRIGGER * Pos(0, L.PIN_END_Y, 0) * TO_LEFT * purchased.pin(),
}
for index, place in enumerate(printed.BUTTON_PLACES):
    FIXED[f"button_{index}"] = place * purchased.button(L.PANEL)
for index, (x, z) in enumerate(printed.SCREWS):
    FIXED[f"housing_screw_{index}"] = Pos(x, L.SCREW_HEAD_SEAT_Y, z) * TO_LEFT * purchased.cap_screw()
    FIXED[f"housing_insert_{index}"] = Pos(x, 0, z) * TO_LEFT * purchased.insert(L.INSERT_HOLE_DEPTH)
for index, (x, y) in enumerate(printed.RING_SCREWS):
    FIXED[f"ring_screw_{index}"] = L.WHEEL * Pos(x, y, L.RING_THICKNESS) * purchased.countersunk_screw()
    FIXED[f"ring_insert_{index}"] = L.WHEEL * Pos(x, y, 0) * purchased.insert(L.INSERT_HOLE_DEPTH)

SPRINGS = ["wheel_spring", "trigger_spring"]
# Parts that can be magnetic. The bearings are plastic, so they are not in this list.
STEEL = ["wheel_spring", "trigger_spring", "trigger_pin", "ring_screw", "housing_screw"]


def moved(place, step):
    """The move in world axes of a part that makes the step in the frame of the place."""
    return place * step * place.inverse()


# Each path is a list of moves of the seated part, from the free position to the seat.
LIFTS = [30, 20, 10, 5, 0]
bay_start = moved(L.TRIGGER_BOARD, Pos(-L.BAY_SLIDE, 0, 0))
ear_tip = Pos(L.SENSOR_NEAR_HOLE[0] + L.SENSOR["ear_radius_mm"], 0, 0)
wheel_board_tilts = [
    moved(L.WHEEL_BOARD * ear_tip, Rot(0, -tilt, 0)) for tilt in range(int(L.WHEEL_BOARD_TILT), -1, -1)
]
wheel_board_start = wheel_board_tilts[0] * moved(L.WHEEL_BOARD, Pos(-L.WHEEL_BOARD_SLIDE, 0, 0))
plug_low = Pos(-L.PLUG_ENTRY, 0, -L.PLUG_DROP)
# The order is the assembly order. Each part goes in past the housing and the parts before it.
INSERTION = {
    "trigger_sensor": [Pos(0, lift, 0) * bay_start for lift in LIFTS]
    + [moved(L.TRIGGER_BOARD, Pos(-slide, 0, 0)) for slide in range(int(L.BAY_SLIDE), -1, -1)],
    "wheel_sensor": [Pos(0, lift, 0) * wheel_board_start for lift in LIFTS]
    + [
        wheel_board_tilts[0] * moved(L.WHEEL_BOARD, Pos(-slide, 0, 0))
        for slide in range(int(L.WHEEL_BOARD_SLIDE), -1, -1)
    ]
    + wheel_board_tilts,
    "dev_board": [Pos(0, lift, 0) for lift in LIFTS],
    "usb_plug": [Pos(0, lift, 0) * plug_low for lift in LIFTS]
    + [Pos(-L.PLUG_ENTRY, 0, -drop) for drop in range(int(L.PLUG_DROP), -1, -1)]
    + [Pos(-entry, 0, 0) for entry in range(int(L.PLUG_ENTRY), -1, -1)],
}
SEALING = ["housing_left", "housing_right", "usb", "potting", "cord", "button_0", "button_1", "button_2"]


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


def trigger_spring_legs(angle, opening=0):
    """A lug of the trigger pushes the upper leg down on a pull and the lower leg up on a push.

    The other leg stays on its rib of the left half.
    """
    lower_leg, upper_leg = purchased.torsion_spring_legs(L.TRIGGER_SPRING, opening)
    turned = L.TRIGGER * Rot(0, angle, 0) * L.TRIGGER.inverse() * trigger_spring_place
    if angle > 0:
        return {"moving": turned * upper_leg, "resting": trigger_spring_place * lower_leg}
    return {"moving": turned * lower_leg, "resting": trigger_spring_place * upper_leg}


def wheel_spring_legs(angle, opening=0):
    """A prong of the wheel pushes the right leg in on a positive angle and the left leg in on a negative angle.

    The other leg stays on its post of the upper ring half.
    """
    left_leg, right_leg = purchased.torsion_spring_legs(L.WHEEL_SPRING, opening)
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
