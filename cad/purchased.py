import math

from build123d import Circle, Cone, Cylinder, FilletPolyline, Plane, Pos, RegularPolygon, Rot, extrude, sweep

from layout import (
    PARTS,
    SENSOR_FAR_HOLES,
    SENSOR_NEAR_HOLE,
    box,
    cyl_z,
    flatted_cylinder,
    spring_length,
    spring_outer_radius,
)


def bearing():
    part = PARTS["wheel_bearing"]
    return cyl_z(0, 0, part["outer_diameter_mm"] / 2, 0, part["width_mm"]) - cyl_z(
        0, 0, part["bore_mm"] / 2, 0, part["width_mm"]
    )


def magnet():
    part = PARTS["magnet"]
    return cyl_z(0, 0, part["diameter_mm"] / 2, 0, part["thickness_mm"])


def sensor_chip():
    part = PARTS["angle_sensor"]
    return box(
        -part["chip_width_mm"] / 2,
        part["chip_width_mm"] / 2,
        -part["chip_length_mm"] / 2,
        part["chip_length_mm"] / 2,
        0,
        part["chip_height_mm"],
    )


def sensor_board():
    """+X points to the near end of the board. +Z points from the board to the chip."""
    part = PARTS["angle_sensor"]
    near = part["chip_from_near_end_mm"]
    far = near - part["pcb_length_mm"]
    half_width = part["pcb_width_mm"] / 2
    thickness = part["pcb_thickness_mm"]
    holes = SENSOR_FAR_HOLES + [SENSOR_NEAR_HOLE]
    board = box(far, near, -half_width, half_width, -thickness, 0)
    for x, y in holes:
        board += cyl_z(x, y, part["ear_radius_mm"], -thickness, 0)
    for x, y in holes:
        board -= cyl_z(x, y, part["hole_diameter_mm"] / 2, -thickness, 0)
    for x, y in [(0, half_width), (0, -half_width), (far, 0)]:
        board -= cyl_z(x, y, part["notch_radius_mm"], -thickness, 0)
    connector_near = -part["connector_near_edge_from_chip_mm"]
    board += box(
        connector_near - part["connector_length_mm"],
        connector_near,
        -part["connector_width_mm"] / 2,
        part["connector_width_mm"] / 2,
        -thickness - part["connector_height_mm"],
        -thickness,
    )
    for x0, x1, y0, y1, height in [part["regulator_box_mm"], part["switch_box_mm"]]:
        board += box(x0, x1, y0, y1, -thickness - height, -thickness)
    return board


def sensor_plug():
    """The plug of the cable, in the frame of the sensor board. The mouth of the connector faces the far end of the board."""
    part = PARTS["angle_sensor"]
    mouth = -part["connector_near_edge_from_chip_mm"] - part["connector_length_mm"]
    thickness = part["pcb_thickness_mm"]
    return box(
        mouth - part["plug_length_mm"],
        mouth,
        -part["plug_width_mm"] / 2,
        part["plug_width_mm"] / 2,
        -thickness - part["plug_height_mm"],
        -thickness,
    )


def dev_board():
    """+X points from the LED end to the USB socket."""
    part = PARTS["mcu_board"]
    length = part["pcb_length_mm"]
    half_width = part["pcb_width_mm"] / 2
    top = part["pcb_thickness_mm"]
    board = box(0, length, -half_width, half_width, 0, top)
    usb_end = length + part["usb_overhang_mm"]
    board += box(
        usb_end - part["usb_length_mm"],
        usb_end,
        -part["usb_width_mm"] / 2,
        part["usb_width_mm"] / 2,
        top,
        top + part["usb_height_mm"],
    )
    shield_start = part["shield_from_led_end_mm"]
    board += box(
        shield_start,
        shield_start + part["shield_length_mm"],
        -part["shield_width_mm"] / 2,
        part["shield_width_mm"] / 2,
        top,
        top + part["shield_height_mm"],
    )
    led_x = part["led_from_end_mm"]
    board += box(
        led_x - part["led_length_mm"] / 2,
        led_x + part["led_length_mm"] / 2,
        -part["led_width_mm"] / 2,
        part["led_width_mm"] / 2,
        top,
        top + part["led_height_mm"],
    )
    return board


def usb_plug():
    board = PARTS["mcu_board"]
    part = PARTS["usb_plug"]
    start = board["pcb_length_mm"] + board["usb_overhang_mm"] + 0.3
    centre_z = board["pcb_thickness_mm"] + board["usb_height_mm"] / 2
    return box(
        start,
        start + part["plug_length_mm"],
        -part["plug_width_mm"] / 2,
        part["plug_width_mm"] / 2,
        centre_z - part["plug_thickness_mm"] / 2,
        centre_z + part["plug_thickness_mm"] / 2,
    )


def button(panel):
    """The outer face of the panel is at z = 0 and the cap points to +Z."""
    part = PARTS["button"]
    body_end = -part["body_length_mm"]
    solid = cyl_z(0, 0, part["bezel_diameter_mm"] / 2, 0, part["bezel_height_mm"])
    solid += cyl_z(0, 0, part["cap_diameter_mm"] / 2, part["bezel_height_mm"], part["height_above_panel_mm"])
    solid += flatted_cylinder(part["body_diameter_mm"], part["body_flat_width_mm"], body_end, 0)
    solid += cyl_z(0, 0, part["nut_diameter_mm"] / 2, -panel - part["nut_thickness_mm"], -panel)
    solid += box(-3.5, 3.5, -1.2, 1.2, body_end - part["terminal_length_mm"], body_end)
    return solid


def usb_receptacle(panel, cable_offset_y, cable_top):
    """The inner face of the panel is at z = 0. The socket opens to -Z and the cable leaves to +Z."""
    part = PARTS["usb_receptacle"]
    flange_bottom = -panel - part["flange_thickness_mm"]
    body_top = -panel + part["thread_length_mm"]
    cable_radius = part["cable_diameter_mm"] / 2
    bend_top = body_top + 2 * abs(cable_offset_y)
    solid = cyl_z(0, 0, part["flange_diameter_mm"] / 2, flange_bottom, -panel)
    thread_flat = part["thread_flat_width_mm"] / 2
    solid += cyl_z(0, 0, part["thread_diameter_mm"] / 2, -panel, body_top) & box(
        -10, 10, -thread_flat, thread_flat, -panel, body_top
    )
    nut = RegularPolygon(part["nut_across_flats_mm"] / 2, 6, major_radius=False)
    solid += extrude(nut, amount=part["nut_thickness_mm"])
    bend_length = math.hypot(cable_offset_y, bend_top - body_top)
    bend_angle = math.degrees(math.atan2(cable_offset_y, bend_top - body_top))
    solid += Pos(0, cable_offset_y / 2, (body_top + bend_top) / 2) * Rot(-bend_angle, 0, 0) * Cylinder(
        cable_radius, bend_length + cable_radius
    )
    solid += cyl_z(0, cable_offset_y, cable_radius, bend_top, cable_top)
    return solid


def cable_path(points, bend_radius):
    return FilletPolyline(*points, radius=bend_radius)


def cable(points, diameter, bend_radius):
    """A round cable along the points. Each corner has the bend radius."""
    path = cable_path(points, bend_radius)
    profile = Plane(origin=path @ 0, z_dir=path % 0) * Circle(diameter / 2)
    return sweep(profile, path)


def insert(depth):
    """The open end of the hole is at z = 0 and the insert goes to -Z. It has the shape of the hole."""
    part = PARTS["heat_set_insert"]
    top_radius = part["hole_top_diameter_mm"] / 2
    bottom_radius = part["hole_bottom_diameter_mm"] / 2
    length = part["length_mm"]
    end_radius = top_radius + (bottom_radius - top_radius) * length / depth
    return Pos(0, 0, -length / 2) * Cone(end_radius, top_radius, length) - cyl_z(0, 0, 1.5, -length, 0)


def cap_screw():
    """The seat under the head is at z = 0 and the thread goes to -Z."""
    part = PARTS["housing_screw"]
    return cyl_z(0, 0, part["head_diameter_mm"] / 2, 0, part["head_height_mm"]) + cyl_z(
        0, 0, part["thread_diameter_mm"] / 2, -part["length_mm"], 0
    )


def countersunk_screw():
    """The top of the head is at z = 0 and the thread goes to -Z."""
    part = PARTS["ring_screw"]
    head = Pos(0, 0, -part["head_height_mm"] / 2) * Cone(
        part["thread_diameter_mm"] / 2, part["head_diameter_mm"] / 2, part["head_height_mm"]
    )
    return head + cyl_z(0, 0, part["thread_diameter_mm"] / 2, -part["length_mm"], 0)


def pin():
    part = PARTS["trigger_pin"]
    return cyl_z(0, 0, part["diameter_mm"] / 2, 0, part["length_mm"])


def torsion_spring_legs(part, leg_length, first_lean, second_lean):
    """The coil is on Z from z = 0. Each leg is tangent to the coil. With no lean, both legs point to -Y.

    Each leg leans out, away from the other leg, by its angle. The coil is right-hand, so a smaller lean winds it.
    """
    wire = part["wire_diameter_mm"]
    length = spring_length(part, first_lean + second_lean)
    leg_x = spring_outer_radius(part) - wire / 2
    first = box(leg_x - wire / 2, leg_x + wire / 2, -leg_length, 0, 0, wire)
    second = box(-leg_x - wire / 2, -leg_x + wire / 2, -leg_length, 0, length - wire, length)
    return Rot(0, 0, first_lean) * first, Rot(0, 0, -second_lean) * second


def torsion_spring(part, leg_length, first_lean, second_lean):
    wire = part["wire_diameter_mm"]
    outer_radius = spring_outer_radius(part)
    length = spring_length(part, first_lean + second_lean)
    first, second = torsion_spring_legs(part, leg_length, first_lean, second_lean)
    coil = cyl_z(0, 0, outer_radius, 0, length) - cyl_z(0, 0, outer_radius - wire, 0, length)
    return coil + first + second
