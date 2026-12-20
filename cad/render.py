import numpy as np
from build123d import Compound, Plane, Pos, Solid, Vector
from PIL import Image, ImageDraw, ImageFont

import math

import assembly
import layout as L
import printed
import purchased
from layout import box, cyl_z

BACKGROUND = np.array([255, 255, 255], dtype=np.float32)
MARGIN = 6.0
BIG = 400.0
SMALL_TRIANGLE = 8
ARROW = np.array([40, 40, 40], dtype=np.float32)
ARROW_HEAD = 6.0


def mesh(shape):
    # The mesh tolerance is relative to the size of each face.
    vertices, triangles = shape.tessellate(0.002, 0.2)
    points = np.array([(v.X, v.Y, v.Z) for v in vertices], dtype=np.float64)
    return points, np.array(triangles, dtype=np.int64)


def camera(forward, up):
    forward = np.array(forward, dtype=np.float64)
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, np.array(up, dtype=np.float64))
    right /= np.linalg.norm(right)
    return right, np.cross(right, forward), forward


def covered_pixels(corners, depths, first_x, first_y, size):
    """Pixels inside each triangle. Every triangle gets a window of size x size pixels from its first pixel."""
    offsets = np.arange(size)
    pixel_x, pixel_y = np.broadcast_arrays(
        first_x[:, None, None] + offsets[None, None, :], first_y[:, None, None] + offsets[None, :, None]
    )
    centre_x = pixel_x + 0.5
    centre_y = pixel_y + 0.5
    a, b, c = corners[:, 0, :, None, None], corners[:, 1, :, None, None], corners[:, 2, :, None, None]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    weight_a = ((b[:, 0] - centre_x) * (c[:, 1] - centre_y) - (b[:, 1] - centre_y) * (c[:, 0] - centre_x)) / area
    weight_b = ((c[:, 0] - centre_x) * (a[:, 1] - centre_y) - (c[:, 1] - centre_y) * (a[:, 0] - centre_x)) / area
    weight_c = 1 - weight_a - weight_b
    inside = (weight_a >= -1e-6) & (weight_b >= -1e-6) & (weight_c >= -1e-6)
    depth = weight_a * depths[:, 0, None, None] + weight_b * depths[:, 1, None, None] + weight_c * depths[:, 2, None, None]
    triangle = np.broadcast_to(np.arange(len(corners))[:, None, None], inside.shape)
    return pixel_x[inside], pixel_y[inside], depth[inside], triangle[inside]


def draw(meshes, forward, up, scale, cut_depth=None, highlights=()):
    """Orthographic image of the meshes. Each mesh is (points, triangles, colour)."""
    right, up, forward = camera(forward, up)
    all_points = np.concatenate([points for points, _, _ in meshes])
    screen_x = all_points @ right
    screen_y = all_points @ up
    min_x = screen_x.min() - MARGIN
    max_y = screen_y.max() + MARGIN
    width = int((screen_x.max() + MARGIN - min_x) * scale)
    height = int((max_y - screen_y.min() + MARGIN) * scale)

    depth_buffer = np.full(width * height, np.inf)
    colour_buffer = np.tile(BACKGROUND, (width * height, 1))
    shade_buffer = np.ones(width * height, dtype=np.float32)
    part_buffer = np.full(width * height, -1, dtype=np.int64)
    light = right * 0.35 + up * 0.55 - forward * 0.75
    light /= np.linalg.norm(light)

    for part_index, (points, triangles, colour) in enumerate(meshes):
        corners_world = points[triangles]
        normal = np.cross(corners_world[:, 1] - corners_world[:, 0], corners_world[:, 2] - corners_world[:, 0])
        normal /= np.linalg.norm(normal, axis=1)[:, None] + 1e-12
        shade = 0.45 + 0.55 * np.abs(normal @ light)
        corners = np.stack(
            [(corners_world @ right - min_x) * scale, (max_y - corners_world @ up) * scale], axis=2
        )
        depths = corners_world @ forward
        flat_area = np.abs(
            (corners[:, 1, 0] - corners[:, 0, 0]) * (corners[:, 2, 1] - corners[:, 0, 1])
            - (corners[:, 1, 1] - corners[:, 0, 1]) * (corners[:, 2, 0] - corners[:, 0, 0])
        )
        visible = flat_area > 1e-9
        corners, depths, shade = corners[visible], depths[visible], shade[visible]
        first = np.floor(corners.min(axis=1)).astype(np.int64)
        extent = np.ceil(corners.max(axis=1)).astype(np.int64) - first
        longest = extent.max(axis=1)

        found = []
        small = longest <= SMALL_TRIANGLE
        found.append(
            covered_pixels(corners[small], depths[small], first[small, 0], first[small, 1], SMALL_TRIANGLE + 1)
            + (shade[small],)
        )
        for index in np.nonzero(~small)[0]:
            found.append(
                covered_pixels(
                    corners[index : index + 1],
                    depths[index : index + 1],
                    first[index : index + 1, 0],
                    first[index : index + 1, 1],
                    longest[index] + 1,
                )
                + (shade[index : index + 1],)
            )
        for pixel_x, pixel_y, depth, triangle, triangle_shade in found:
            on_image = (pixel_x >= 0) & (pixel_x < width) & (pixel_y >= 0) & (pixel_y < height)
            pixel = (pixel_y * width + pixel_x)[on_image]
            depth = depth[on_image]
            pixel_shade = triangle_shade[triangle[on_image]]
            order = np.lexsort((depth, pixel))
            pixel, depth, pixel_shade = pixel[order], depth[order], pixel_shade[order]
            nearest = np.ones(len(pixel), dtype=bool)
            nearest[1:] = pixel[1:] != pixel[:-1]
            pixel, depth, pixel_shade = pixel[nearest], depth[nearest], pixel_shade[nearest]
            closer = depth < depth_buffer[pixel]
            pixel = pixel[closer]
            depth_buffer[pixel] = depth[closer]
            shade_buffer[pixel] = pixel_shade[closer]
            colour_buffer[pixel] = colour
            part_buffer[pixel] = part_index

    image = colour_buffer * shade_buffer[:, None]
    depth_image = np.where(np.isinf(depth_buffer), 1e6, depth_buffer).reshape(height, width)
    part_image = part_buffer.reshape(height, width)
    image = image.reshape(height, width, 3)
    if cut_depth is not None:
        on_cut = np.abs(depth_image - cut_depth) < 0.02
        image[on_cut] = colour_buffer.reshape(height, width, 3)[on_cut]
        image[~on_cut & (part_image >= 0)] *= 0.62
        image[~on_cut & (part_image >= 0)] += 0.38 * 235

    # The second difference of the depth is zero on a flat face at each slope, and large at a step.
    edge = np.zeros((height, width), dtype=bool)
    edge[:, 1:-1] |= np.abs(np.diff(depth_image, n=2, axis=1)) > 0.5
    edge[1:-1, :] |= np.abs(np.diff(depth_image, n=2, axis=0)) > 0.5
    edge[:, 1:] |= part_image[:, 1:] != part_image[:, :-1]
    edge[1:, :] |= part_image[1:, :] != part_image[:-1, :]
    image[edge] *= 0.3
    result = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(result)
    for point, radius, colour in highlights:
        x = (np.dot(point, right) - min_x) * scale
        y = (max_y - np.dot(point, up)) * scale
        pen.circle((x, y), radius * scale, outline=colour, width=4)
    return result


def meshes_of(parts):
    return [mesh(shape) + (np.array(assembly.color(name), dtype=np.float32),) for name, shape in parts.items()]


def cut(parts, keep):
    """The part of each solid that is inside the keep box."""
    result = {}
    for name, shape in parts.items():
        piece = shape & keep
        if piece.volume > 1e-6:
            result[name] = piece
    return result


def exploded(parts):
    along_grip = (L.GRIP * Pos(0, 0, -1)).position - (L.GRIP * Pos(0, 0, 0)).position
    moves = {
        "housing_left": (0, 75, 0),
        "housing_insert_grip": (0, 75, 0),
        "button_0": (0, 75, 0),
        "housing_screw": (0, 150, 0),
        "housing_screw_grip": (0, -150, 0),
        "cord": (0, 22, 0),
        "trigger_pin": (0, 60, 0),
        "trigger_spring": (0, 50, 0),
        "trigger": (0, 38, 0),
        "trigger_magnet": (0, 30, 0),
        "trigger_sensor": (-48, 0, 0),
        "wheel_sensor": (0, 18, 0),
        "dev_board": (0, 14, 0),
        "usb_plug": (0, 14, 0),
        "usb": (along_grip.X * 50, along_grip.Y * 50, along_grip.Z * 50),
        "bearing_inner": (0, -14, 0),
        "bearing_outer": (0, -22, 0),
        "ring_upper": (0, -34, 6),
        "ring_lower": (0, -34, -6),
        "ring_screw": (0, -48, 0),
        "wheel_spring": (0, -52, 0),
        "wheel_magnet": (0, -28, 0),
        "wheel": (0, -70, 0),
    }
    result = {}
    for name, shape in parts.items():
        keys = [key for key in sorted(moves, key=len, reverse=True) if name.startswith(key)]
        if keys:
            shape = Pos(*moves[keys[0]]) * shape
        result[name] = shape
    return result


parts = assembly.parts()
whole = meshes_of(parts)
left_only = meshes_of({"housing_left": parts["housing_left"]})
right_only = meshes_of({"housing_right": parts["housing_right"]})
left_names = ["housing_left", "housing_insert_grip_0", "housing_insert_grip_1", "housing_insert_grip_2", "button_0", "trigger_pin", "usb", "cable_seal"]
right_names = [name for name in parts if name not in left_names and "housing_screw" not in name]
right_names = [name for name in right_names if name not in ["wheel", "wheel_magnet", "wheel_spring", "trigger_spring"]]
left_equipped = meshes_of({name: parts[name] for name in left_names})
right_equipped = meshes_of({name: parts[name] for name in right_names if "ring" not in name})

seam_y = -L.GROOVE_DEPTH / 2
seam_cut = cut(parts, box(-BIG, BIG, -BIG, seam_y, -BIG, BIG))
wheel_detail = box(L.WHEEL_X - 45, L.WHEEL_X, -70, 30, L.WHEEL_Z - 32, L.WHEEL_Z + 30)
trigger_detail = box(L.PIVOT_X - 45, L.PIVOT_X, -30, 30, L.PIVOT_Z - 50, L.PIVOT_Z + 24)

Z = (0, 0, 1)


def panel_row(panels):
    """Keep the views in a row at the same scale, with a caption above each."""
    width = max(image.width for _, image in panels)
    height = max(image.height for _, image in panels)
    row = Image.new("RGB", (width * len(panels), height + 52), "white")
    pen = ImageDraw.Draw(row)
    font = ImageFont.load_default(size=24)
    for index, (caption, image) in enumerate(panels):
        x = index * width + width // 2
        pen.text((x, 26), caption, fill="#192d45", font=font, anchor="mm")
        row.paste(image, (x - image.width // 2, 52 + (height - image.height) // 2))
    return row


def preparation_views():
    orange = "#d94b00"
    blue = "#006bc7"
    grip = [((x, 0, z), 5, orange) for x, z in printed.GRIP_SCREWS]
    head = [((x, 0, z), 5, orange) for x, z in printed.HEAD_SCREWS]
    cup = ((L.WHEEL_X, 0, L.WHEEL_Z), L.CUP_BORE_RADIUS + 2, blue)
    usb = (L.GRIP * Pos(0, 0, L.USB_PANEL_BOTTOM - 6)).position
    seam = right_only + [mesh(printed.cord) + (np.array([0, 173, 125]),)]
    outside = (0, 1, 0)
    inside = (0, -1, 0)
    panel_row([
        ("Right outside", draw(right_only, outside, Z, 3, highlights=grip + [cup])),
        ("Left outside", draw(left_only, inside, Z, 3, highlights=head)),
        ("Right inside", draw(seam, inside, Z, 3, highlights=[(tuple(usb), 12, blue)])),
    ]).save(L.OUT / "guide/a1_supports.png")

    # Highlight the actual bearing contact face. The drain interrupts the ledge.
    x, z = L.WHEEL_X, L.WHEEL_Z
    seat_y = -L.HEAD_HALF_WIDTH + L.CUP_DEPTH
    detail = printed.housing_right & box(x - 15, x + 15, -L.HEAD_HALF_WIDTH - 1, seat_y + 9, z - 17, z + 15)
    seat = [face for face in detail.faces() if face.bounding_box().size.Y < 0.001 and abs(face.center().Y - seat_y) < 0.001]
    highlight = mesh(Pos(0, -0.02, 0) * Compound(seat)) + (np.array([255, 115, 0]),)
    close_up = meshes_of({"housing_right": detail}) + [highlight]
    panel_row([
        ("Bearing cup", draw(close_up, outside, Z, 11)),
        ("View into the recess", draw(close_up, (0.32, 1, -0.22), Z, 11)),
    ]).save(L.OUT / "guide/a2_shoulder.png")

    rows = []
    for name, label, direction in [
        ("wheel", "Wheel shaft", (-0.55, -1, -0.35)),
        ("trigger", "Trigger pivot", (0.45, 1, -0.3)),
    ]:
        magnet = name + "_magnet"
        empty = meshes_of({name: parts[name]})
        fitted = empty + meshes_of({magnet: parts[magnet]})
        target = (tuple(parts[magnet].center()), 6, blue)
        rows.append(panel_row([
            (label + " · empty", draw(empty, direction, Z, 8, highlights=[target])),
            (label + " · magnet fitted", draw(fitted, direction, Z, 8)),
        ]))
    page = Image.new("RGB", (max(row.width for row in rows), sum(row.height for row in rows)), "white")
    top = 0
    for row in rows:
        page.paste(row, ((page.width - row.width) // 2, top))
        top += row.height
    page.save(L.OUT / "guide/a4_magnets.png")


views = {
    "view_right": (whole, (0, 1, 0), Z, 6, None),
    "view_left": (whole, (0, -1, 0), Z, 6, None),
    "view_front": (whole, (-1, 0, 0), Z, 6, None),
    "view_back": (whole, (1, 0, 0), Z, 6, None),
    "view_top": (whole, (0, 0, -1), (1, 0, 0), 6, None),
    "view_bottom": (whole, (0, 0, 1), (1, 0, 0), 6, None),
    "view_iso_front_right": (whole, (-1, 1, -0.7), Z, 6, None),
    "view_iso_back_left": (whole, (1, -1, -0.7), Z, 6, None),
    "exploded": (meshes_of(exploded(parts)), (-1, 0.55, -0.6), Z, 4, None),
    "section_wheel_axis": (meshes_of(cut(parts, wheel_detail)), (-1, 0, 0), Z, 12, -L.WHEEL_X),
    "section_trigger_pivot": (meshes_of(cut(parts, trigger_detail)), (-1, 0, 0), Z, 12, -L.PIVOT_X),
    "section_split_plane": (meshes_of(seam_cut), (0, -1, 0), Z, 8, -seam_y),
    "half_left_inner": (left_only, (0, 1, 0), Z, 7, None),
    "half_right_inner": (right_only, (0, -1, 0), Z, 7, None),
    "half_left_equipped": (left_equipped, (0, 1, 0), Z, 7, None),
    "half_right_equipped": (right_equipped, (0, -1, 0), Z, 7, None),
}



def arrow(start, end):
    direction = (end - start).normalized()
    shaft = Solid.make_cylinder(0.9, (end - start).length - ARROW_HEAD, Plane(origin=start, z_dir=direction))
    tip = Solid.make_cone(2.6, 0, ARROW_HEAD, Plane(origin=end - direction * ARROW_HEAD, z_dir=direction))
    return shaft + tip


def named(*prefixes):
    return [name for name in parts if name.startswith(prefixes)]


def step(done, groups, keep, removed=()):
    """The done parts are pale and cut to the keep box. Each group of new parts is moved out of its place, with an arrow to its place."""
    done_parts = {n: parts[n] for n in done}
    if keep is not None:
        done_parts = cut(done_parts, keep)
    pale = [(points, triangles, 0.35 * colour + 0.65 * 255) for points, triangles, colour in meshes_of(done_parts)]
    moved = {}
    arrows = []
    for names, move in groups:
        move = Vector(*move)
        for name in names:
            moved[name] = Pos(move) * parts[name]
        if move.length > 0:
            centre = Compound([parts[name] for name in names]).bounding_box().center()
            arrows.append(arrow(centre + move * 0.75, centre + move * 0.15))
    for names, move in removed:
        move = Vector(*move)
        for name in names:
            moved[name] = Pos(move) * parts[name]
        centre = Compound([parts[name] for name in names]).bounding_box().center()
        arrows.append(arrow(centre + move * 0.15, centre + move * 0.75))
    return pale + meshes_of(moved) + [mesh(shape) + (ARROW,) for shape in arrows]


def each(names, move):
    return [([name], move) for name in names]


nut_ring = cyl_z(0, 0, L.BUTTON["nut_diameter_mm"] / 2, -L.PANEL - L.BUTTON["nut_thickness_mm"], -L.PANEL)
nut_ring -= cyl_z(0, 0, L.BUTTON["body_diameter_mm"] / 2, -BIG, BIG)
parts["toggle_button_nut"] = printed.BUTTON_PLACES[1] * nut_ring
parts["toggle_button"] = parts["button_1"] - parts["toggle_button_nut"]
back_corner = box(L.HEAD_BACK - 15, -15, -BIG, BIG, -10, 50)
trigger_corner = box(L.PIVOT_X - 30, BIG, -BIG, BIG, -BIG, 40)
crops = {"toggle_button": back_corner, "trigger_done": trigger_corner}
close_ups = {"toggle_button": 8, "trigger_done": 8, "tie_spring": 12, "wheel_spring": 7, "ring": 7, "cut_thread": 7}

# The thread holds the legs 16.5 mm apart at 15.5 mm from the coil.
tie_distance = 15.5
leg_x = L.spring_outer_radius(L.WHEEL_SPRING) - L.WHEEL_SPRING["wire_diameter_mm"] / 2
tied_lean = math.degrees(math.asin((16.5 / 2 - leg_x) / tie_distance))
tied_length = L.spring_length(L.WHEEL_SPRING, 2 * tied_lean)
thread_x = leg_x * math.cos(math.radians(tied_lean)) + tie_distance * math.sin(math.radians(tied_lean)) + 0.8
thread_y = leg_x * math.sin(math.radians(tied_lean)) - tie_distance * math.cos(math.radians(tied_lean))
thread = box(-thread_x - 0.4, thread_x + 0.4, thread_y - 0.3, thread_y + 0.3, -0.6, tied_length + 0.6)
thread -= box(-thread_x, thread_x, -BIG, BIG, -0.2, tied_length + 0.2)
tied_spring = purchased.torsion_spring(L.WHEEL_SPRING, L.WHEEL_LEG_LENGTH, tied_lean, tied_lean)
parts["tied_wheel_spring"] = assembly.wheel_spring_place * tied_spring
parts["thread"] = assembly.wheel_spring_place * thread
BACK_LEFT = (0.6, -1, -0.5)
FRONT_LEFT = (-0.6, -1, -0.5)
FRONT_RIGHT = (-0.6, 1, -0.5)
right_inserts = named("housing_right", "housing_insert_head", "ring_insert")
left_jack = named("housing_left", "housing_insert_grip", "trigger_pin", "usb", "cable_seal")
left_jack = [name for name in left_jack if name not in ("usb_cable", "usb_joint", "usb_plug")]
right_sensors = right_inserts + named("trigger_sensor", "wheel_sensor")
trigger_unit = ["trigger", "trigger_magnet", "trigger_spring"]
right_buttons = right_sensors + ["button_1"] + trigger_unit
right_board = right_buttons + named("dev_board", "usb_plug", "usb_cable", "usb_joint", "wire_")
left_buttons = left_jack + named("button_0")
closed = right_board + named("cord") + left_buttons
screwed = closed + named("housing_screw")
wheel_unit = named("wheel", "ring_upper", "ring_lower")
wheel_unit = [name for name in wheel_unit if not name.startswith("wheel_sensor")]
along_grip = (L.GRIP * Pos(0, 0, -1)).position - (L.GRIP * Pos(0, 0, 0)).position
guide = {
    "head_inserts": (["housing_right"], each(named("housing_insert_head"), (0, 25, 0)), FRONT_LEFT),
    "ring_inserts": (["housing_right"] + named("housing_insert_head"), each(named("ring_insert"), (0, -25, 0)), FRONT_RIGHT),
    "grip_inserts": (["housing_left"], each(named("housing_insert_grip"), (0, -25, 0)), FRONT_RIGHT),
    "pin_and_jack": (
        named("housing_left", "housing_insert_grip"),
        [(["trigger_pin"], (0, -30, 0)), (["usb"], tuple(along_grip * 45)), (["cable_seal"], tuple(along_grip * 25))],
        FRONT_RIGHT,
    ),
    "sensors": (
        right_inserts,
        [(named("trigger_sensor"), (-47, 0, 0)), (named("wheel_sensor"), (-23, 0, 0))],
        FRONT_LEFT,
    ),
    "toggle_button": (
        right_sensors + ["wire_toggle"],
        [(["toggle_button"], (-35, 0, 0)), (["toggle_button_nut"], (18, 0, 0))],
        BACK_LEFT,
    ),
    "trigger": (right_sensors + ["button_1"], [(trigger_unit, (0, 35, 0))], FRONT_LEFT),
    "trigger_done": (right_sensors + ["button_1"], [(trigger_unit, (0, 0, 0))], FRONT_LEFT),
    "left_buttons": (left_jack, [(["button_0"], (-35, 0, 0))], FRONT_RIGHT),
    "dev_board": (
        right_buttons,
        [(named("dev_board", "usb_plug"), (0, 30, 0)), (named("usb_cable", "usb_joint", "wire_"), (0, 0, 0))],
        FRONT_LEFT,
    ),
    "cord": (right_board, [(["cord"], (0, 20, 0))], FRONT_LEFT),
    "close": (right_board + ["cord"], [(left_buttons, (0, 70, 0))], (-1, -0.35, -0.45)),
    "head_screws": (closed, each(named("housing_screw_head"), (0, 25, 0)), FRONT_LEFT),
    "grip_screws": (closed + named("housing_screw_head"), each(named("housing_screw_grip"), (0, -25, 0)), FRONT_RIGHT),
    "bearings": (screwed, [(["bearing_inner", "bearing_outer"], (0, -35, 0))], FRONT_RIGHT),
    "tie_spring": ([], [(["tied_wheel_spring", "thread"], (0, 0, 0))], FRONT_LEFT),
    "wheel_spring": (["wheel", "wheel_magnet"], [(["tied_wheel_spring", "thread"], (0, 25, 0))], FRONT_LEFT),
    "ring": (
        ["wheel", "wheel_magnet", "tied_wheel_spring", "thread"],
        [(["ring_upper"], (0, 25, 8)), (["ring_lower"], (0, 25, -8))],
        FRONT_LEFT,
    ),
    "cut_thread": (["wheel", "wheel_magnet", "wheel_spring", "ring_upper", "ring_lower"], [], FRONT_LEFT),
    "wheel": (screwed + named("bearing"), [(wheel_unit, (0, -80, 0))], (-1, 0.5, -0.4)),
    "ring_screws": (screwed + named("bearing") + wheel_unit, each(named("ring_screw"), (0, -25, 0)), FRONT_RIGHT),
}
for number, (name, (done, groups, forward)) in enumerate(guide.items(), start=1):
    scale = close_ups.get(name, 4)
    removed = [(["thread"], (0, 70, 10))] if name == "cut_thread" else []
    views[f"guide/{number:02d}_{name}"] = (step(done, groups, crops.get(name), removed), forward, Z, scale, None)

(L.OUT / "guide").mkdir(parents=True, exist_ok=True)
preparation_views()
for name, (meshes, forward, up, scale, cut_depth) in views.items():
    draw(meshes, forward, up, scale, cut_depth).save(L.OUT / f"{name}.png")
    print(L.OUT / f"{name}.png")
