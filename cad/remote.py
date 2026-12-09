import tomllib
from pathlib import Path

from build123d import (
    Align,
    Box,
    Compound,
    Cylinder,
    Pos,
    Rot,
    export_step,
    export_stl,
    fillet,
)

ROOT = Path(__file__).parent.parent
OUT = ROOT / "build" / "cad"

components = tomllib.loads((ROOT / "components" / "components.toml").read_text())
magnet = components["magnet"]
button = components["button"]

# Axes: X points forward, Y points to the wheel side, Z points up.
WALL = 2.4
SENSOR_WALL = 1.2
MAGNET_CLEARANCE = 0.2

HEAD_LENGTH = 80.0
HEAD_WIDTH = 40.0
HEAD_HEIGHT = 50.0
GRIP_LENGTH = 38.0
GRIP_HEIGHT = 100.0
EDGE_RADIUS = 4.0

WHEEL_DIAMETER = 50.0
WHEEL_WIDTH = 30.0
WHEEL_GAP = 1.0

TRIGGER_LENGTH = 12.0
TRIGGER_WIDTH = 14.0
TRIGGER_HEIGHT = 35.0
TRIGGER_GAP = 1.0

BUTTON_PITCH = 18.0

grip_x = -HEAD_LENGTH / 2 + GRIP_LENGTH / 2
magnet_pocket_diameter = magnet["diameter_mm"] + MAGNET_CLEARANCE

head = Box(HEAD_LENGTH, HEAD_WIDTH, HEAD_HEIGHT)
grip = Pos(grip_x, 0, -HEAD_HEIGHT / 2) * Box(
    GRIP_LENGTH, HEAD_WIDTH, GRIP_HEIGHT, align=(Align.CENTER, Align.CENTER, Align.MAX)
)
housing = head + grip
housing = fillet(housing.edges(), radius=EDGE_RADIUS)

housing -= Box(HEAD_LENGTH - 2 * WALL, HEAD_WIDTH - 2 * WALL, HEAD_HEIGHT - 2 * WALL)
housing -= Pos(grip_x, 0, -HEAD_HEIGHT / 2 + WALL) * Box(
    GRIP_LENGTH - 2 * WALL,
    HEAD_WIDTH - 2 * WALL,
    GRIP_HEIGHT,
    align=(Align.CENTER, Align.CENTER, Align.MAX),
)

sensor_pocket_depth = WALL - SENSOR_WALL
housing -= Pos(0, HEAD_WIDTH / 2 - WALL, 0) * Rot(90, 0, 0) * Cylinder(
    radius=magnet["diameter_mm"],
    height=sensor_pocket_depth,
    align=(Align.CENTER, Align.CENTER, Align.MAX),
)

button_x_positions = [-1.5 * BUTTON_PITCH, -0.5 * BUTTON_PITCH, 0.5 * BUTTON_PITCH, 1.5 * BUTTON_PITCH]
for button_x in button_x_positions:
    housing -= Pos(button_x, 0, HEAD_HEIGHT / 2) * Cylinder(
        radius=button["thread_diameter_mm"] / 2,
        height=WALL,
        align=(Align.CENTER, Align.CENTER, Align.MAX),
    )

wheel = Rot(90, 0, 0) * Cylinder(
    radius=WHEEL_DIAMETER / 2,
    height=WHEEL_WIDTH,
    align=(Align.CENTER, Align.CENTER, Align.MAX),
)
wheel -= Rot(90, 0, 0) * Cylinder(
    radius=magnet_pocket_diameter / 2,
    height=magnet["thickness_mm"],
    align=(Align.CENTER, Align.CENTER, Align.MAX),
)
wheel = Pos(0, HEAD_WIDTH / 2 + WHEEL_GAP, 0) * wheel

trigger = Pos(grip_x + GRIP_LENGTH / 2 + TRIGGER_GAP, 0, -HEAD_HEIGHT / 2 - TRIGGER_GAP) * Box(
    TRIGGER_LENGTH,
    TRIGGER_WIDTH,
    TRIGGER_HEIGHT,
    align=(Align.MIN, Align.CENTER, Align.MAX),
)

housing.label = "housing"
wheel.label = "wheel"
trigger.label = "trigger"
remote = Compound(label="remote", children=[housing, wheel, trigger])

OUT.mkdir(parents=True, exist_ok=True)
for part in [housing, wheel, trigger]:
    export_step(part, OUT / f"{part.label}.step")
    export_stl(part, OUT / f"{part.label}.stl")
export_step(remote, OUT / "remote.step")
