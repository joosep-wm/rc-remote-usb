import copy

from build123d import Compound, export_step, export_stl

import assembly
import layout as L
import printed

L.OUT.mkdir(parents=True, exist_ok=True)

# Each STEP file is in the assembly position. Each STL file is in the print orientation.
for name, (placed, print_oriented) in assembly.PRINTED.items():
    export_step(placed, L.OUT / f"{name}.step")
    export_stl(print_oriented, L.OUT / f"{name}.stl")

reach_test = printed.body + L.TRIGGER * printed.trigger
export_stl(assembly.OUTER_LEFT_DOWN * reach_test, L.OUT / "reach_test.stl")

children = []
for name, shape in assembly.parts().items():
    child = copy.copy(shape)
    child.label = name
    children.append(child)
export_step(Compound(label="remote", children=children), L.OUT / "remote.step")
