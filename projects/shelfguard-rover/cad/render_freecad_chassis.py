"""Blender 5.0 EEVEE render of the FreeCAD 1.1 parametric chassis STL."""

import math
from pathlib import Path
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cad_dir = Path("/home/bezaleelpaul/Robotics-Lab/projects/shelfguard-rover/cad")

bpy.ops.wm.stl_import(filepath=str(cad_dir / "shelfguard_chassis_cad.stl"))
obj = bpy.context.active_object
obj.name = "FreeCAD_Chassis"
obj.scale = (0.01, 0.01, 0.01)  # mm -> 0.01 units

mat = bpy.data.materials.new("PETG_Slate")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.08, 0.42, 0.68, 1.0)
bsdf.inputs["Metallic"].default_value = 0.15
bsdf.inputs["Roughness"].default_value = 0.30
if "Coat Weight" in bsdf.inputs:
    bsdf.inputs["Coat Weight"].default_value = 0.35
obj.data.materials.append(mat)

# Studio floor
bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 0, -0.002))
floor = bpy.context.active_object
fmat = bpy.data.materials.new("Floor")
fmat.use_nodes = True
fmat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.11, 0.13, 0.17, 1.0)
floor.data.materials.append(fmat)

world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.10, 0.12, 0.16, 1.0)
bg.inputs["Strength"].default_value = 0.9

for name, loc, energy in [("Key", (2.0, -2.0, 2.2), 180.0), ("Fill", (-2.0, 2.0, 1.8), 90.0)]:
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = 1.6
    lo = bpy.data.objects.new(name=name, object_data=ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new(type="TRACK_TO")
    c.target = obj
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 52
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (1.85, -1.75, 1.35)
c = cam.constraints.new(type="TRACK_TO")
c.target = obj
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1024
scene.render.resolution_y = 640

out_png = cad_dir / "shelfguard_chassis_freecad_3d.png"
scene.render.filepath = str(out_png)
bpy.ops.render.render(write_still=True)
print("Rendered FreeCAD chassis:", out_png)
