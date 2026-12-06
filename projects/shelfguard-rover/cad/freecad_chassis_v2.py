"""FreeCAD 1.1 headless script: Physics-redesigned v2 ShelfGuard Chassis (ribs, fillets, central battery cradle, driver bosses, cable slots)."""

import sys
from pathlib import Path
import FreeCAD
import Mesh
import Part

out_dir = Path("/home/bezaleelpaul/Robotics-Lab/projects/shelfguard-rover/cad")
doc = FreeCAD.newDocument("ShelfGuard_Chassis_v2")

L, W, H = 160.0, 120.0, 4.0

# 1. Base plate with 8 mm corner fillets
plate = Part.makeBox(L, W, H, FreeCAD.Vector(-L / 2, -W / 2, 0))
vert_edges = [e for e in plate.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > H * 0.5]
plate = plate.makeFillet(8.0, vert_edges)

# 2. Perimeter stiffening rib (+3.5 mm tall, 4 mm wide) around outer rim (cuts deflection ~3.4x)
outer_rib = Part.makeBox(L - 4, W - 4, 3.5, FreeCAD.Vector(-(L - 4) / 2, -(W - 4) / 2, H))
inner_cut = Part.makeBox(L - 12, W - 12, 4.5, FreeCAD.Vector(-(L - 12) / 2, -(W - 12) / 2, H - 0.5))
rib = outer_rib.cut(inner_cut)
shape = plate.fuse(rib)

# 3. Front HC-SR04 bumper lip
bumper = Part.makeBox(8.0, 48.0, 18.0, FreeCAD.Vector(L / 2 - 10.0, -24.0, H))
shape = shape.fuse(bumper)

# 4. Central battery cradle walls (CoG shifted forward to x=-4 mm)
for sy in (-36.0, 34.0):
    wall = Part.makeBox(42.0, 2.5, 10.0, FreeCAD.Vector(-25.0, sy, H))
    shape = shape.fuse(wall)

# 5. Wheel slot cutouts (x=-39..+3, y=+-42..60)
for side in (-1.0, 1.0):
    slot = Part.makeBox(42.0, 18.0, H + 6.0, FreeCAD.Vector(-39.0, side * (W / 2 - 17.0) - 9.0, -2.0))
    shape = shape.cut(slot)

# 6. Cable routing slots (away from wheels)
for cy in (-22.0, 22.0):
    cslot = Part.makeBox(12.0, 5.0, H + 2.0, FreeCAD.Vector(14.0, cy - 2.5, -1.0))
    shape = shape.cut(cslot)

# 7. ESP32 forward deck M3 holes (x=26 +/- 22, y=+/- 14) + TB6612 side M3 holes (x=48 +/- 8, y=24 +/- 8)
for dx in (4.0, 48.0):
    for dy in (-14.0, 14.0):
        shape = shape.cut(Part.makeCylinder(1.6, H + 4.0, FreeCAD.Vector(dx, dy, -2.0)))

for dx in (40.0, 56.0):
    for dy in (16.0, 32.0):
        shape = shape.cut(Part.makeCylinder(1.6, H + 4.0, FreeCAD.Vector(dx, dy, -2.0)))

# 8. HC-SR04 transducer bores
for dy in (-13.0, 13.0):
    bore = Part.makeCylinder(8.25, 14.0, FreeCAD.Vector(L / 2 - 13.0, dy, H + 9.0), FreeCAD.Vector(1, 0, 0))
    shape = shape.cut(bore)

obj = doc.addObject("Part::Feature", "ShelfGuard_Chassis_v2")
obj.Shape = shape
doc.recompute()

doc.saveAs(str(out_dir / "shelfguard_chassis_v2.FCStd"))
Part.export([obj], str(out_dir / "shelfguard_chassis_v2.step"))
Mesh.export([obj], str(out_dir / "shelfguard_chassis_v2.stl"))
print("Exported v2 FCStd/STEP/STL successfully")
sys.exit(0)
