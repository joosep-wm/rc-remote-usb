import copy

from build123d import Compound, export_step, export_stl

import assembly
import layout as L
import printed
from layout import box

L.OUT.mkdir(parents=True, exist_ok=True)

# Each STEP file is in the assembly position. Each STL file is in the print orientation.
for name, (placed, print_oriented) in assembly.PRINTED.items():
    export_step(placed, L.OUT / f"{name}.step")
    export_stl(print_oriented, L.OUT / f"{name}.stl")

reach_test = printed.body + L.TRIGGER * printed.trigger
export_stl(assembly.OUTER_LEFT_DOWN * reach_test, L.OUT / "reach_test.stl")

wheel_zone = box(L.WHEEL_X - 30, L.WHEEL_X + 22, -L.HEAD_HALF_WIDTH, 0, L.WHEEL_Z - 22, L.HEAD_TOP)
trigger_zone = box(0, 70, -L.HEAD_HALF_WIDTH, L.HEAD_HALF_WIDTH, -5, 34)
export_stl(assembly.OUTER_RIGHT_DOWN * (printed.housing_right & wheel_zone), L.OUT / "wheel_test.stl")
export_stl(assembly.OUTER_RIGHT_DOWN * (printed.housing_right & trigger_zone), L.OUT / "trigger_test_right.stl")
export_stl(assembly.OUTER_LEFT_DOWN * (printed.housing_left & trigger_zone), L.OUT / "trigger_test_left.stl")

# Keep the tunnel in its actual print orientation for an adhesion and leak test.
tunnel_zone = L.GRIP * box(-8, 8, 0, 14, L.CHAMBER_TOP - 3, L.TUNNEL_TOP + 1)
export_stl(assembly.OUTER_LEFT_DOWN * (printed.housing_left & tunnel_zone), L.OUT / "tunnel_test.stl")

children = []
for name, shape in assembly.parts().items():
    child = copy.copy(shape)
    child.label = name
    children.append(child)
export_step(Compound(label="remote", children=children), L.OUT / "remote.step")
