"""FreeCAD 1.1 headless script: parametric B-Rep ShelfGuard Rover chassis (.FCStd, .step, .stl)."""

from pathlib import Path
import FreeCAD
import Mesh
import Part

out_dir = Path("/home/bezaleelpaul/Robotics-Lab/projects/shelfguard-rover/cad")
doc = FreeCAD.newDocument("ShelfGuard_Chassis")

L, W, H = 160.0, 120.0, 4.0

# 1. Base plate centered in X/Y, Z:[0..4]
plate = Part.makeBox(L, W, H, FreeCAD.Vector(-L / 2, -W / 2, 0))
# Fillet the 4 vertical outer edges (R = 8 mm)
vert_edges = [e for e in plate.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > H * 0.5]
plate = plate.makeFillet(8.0, vert_edges)

# 2. Front ultrasonic bumper lip (8 x 48 x 18 mm)
bumper = Part.makeBox(8.0, 48.0, 18.0, FreeCAD.Vector(L / 2 - 10.0, -24.0, H))
shape = plate.fuse(bumper)

# 3. Wheel slot cutouts (left & right)
for side in (-1.0, 1.0):
    slot = Part.makeBox(42.0, 18.0, H + 4.0, FreeCAD.Vector(-41.0, side * (W / 2 - 17.0) - 9.0, -2.0))
    shape = shape.cut(slot)

# 4. M3 standoff holes (3.2 mm dia)
for dx in (-22.0, 22.0):
    for dy in (-14.0, 14.0):
        hole = Part.makeCylinder(1.6, H + 4.0, FreeCAD.Vector(dx, dy, -2.0))
        shape = shape.cut(hole)

# 5. HC-SR04 transducer bores (16.5 mm dia)
for dy in (-13.0, 13.0):
    bore = Part.makeCylinder(8.25, 14.0, FreeCAD.Vector(L / 2 - 13.0, dy, H + 9.0), FreeCAD.Vector(1, 0, 0))
    shape = shape.cut(bore)

obj = doc.addObject("Part::Feature", "ShelfGuard_Chassis")
obj.Shape = shape
doc.recompute()

fcstd_path = out_dir / "shelfguard_chassis.FCStd"
step_path = out_dir / "shelfguard_chassis.step"
stl_path = out_dir / "shelfguard_chassis_cad.stl"

doc.saveAs(str(fcstd_path))
Part.export([obj], str(step_path))
Mesh.export([obj], str(stl_path))
print("Exported FCStd:", fcstd_path)
print("Exported STEP:", step_path)
print("Exported STL:", stl_path)
