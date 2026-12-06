"""Blender 5.0 EEVEE render: Redesigned v2 FreeCAD chassis with exact component placement & wiring."""

import math
from pathlib import Path
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cad_dir = Path("/home/bezaleelpaul/Robotics-Lab/projects/shelfguard-rover/cad")
S = 0.01  # 1 mm = 0.01 Blender units


def make_mat(name, color, metallic=0.0, roughness=0.4, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


mat_cf_petg = make_mat("PETG_CF_Matte", (0.10, 0.11, 0.13), metallic=0.08, roughness=0.42, coat=0.15)
mat_tire = make_mat("Rubber_Tire", (0.03, 0.03, 0.035), metallic=0.0, roughness=0.85)
mat_rim = make_mat("Rim_Cyan", (0.04, 0.55, 0.88), metallic=0.45, roughness=0.28)
mat_metal = make_mat("Brushed_Alu", (0.76, 0.78, 0.82), metallic=0.9, roughness=0.22)
mat_gold = make_mat("Brass_Gold", (0.88, 0.68, 0.22), metallic=0.92, roughness=0.24)
mat_pcb = make_mat("PCB_Emerald", (0.02, 0.30, 0.15), metallic=0.1, roughness=0.30, coat=0.35)
mat_pcb_teal = make_mat("PCB_Teal", (0.04, 0.34, 0.36), metallic=0.1, roughness=0.30, coat=0.35)
mat_bat = make_mat("LiIon_Blue", (0.06, 0.28, 0.78), metallic=0.1, roughness=0.36, coat=0.2)
mat_ic = make_mat("IC_Epoxy", (0.04, 0.04, 0.05), metallic=0.05, roughness=0.38)
mat_wire_red = make_mat("Wire_Red", (0.92, 0.12, 0.10), roughness=0.35)
mat_wire_org = make_mat("Wire_Org", (0.95, 0.46, 0.06), roughness=0.35)


def add_box(name, size_mm, loc_mm, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=[v * S for v in loc_mm])
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = [v * S for v in size_mm]
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, r_mm, h_mm, loc_mm, rot_deg, mat, segs=36):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs,
        radius=r_mm * S,
        depth=h_mm * S,
        location=[v * S for v in loc_mm],
        rotation=[math.radians(a) for a in rot_deg],
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_wire(name, pts_mm, r_mm, mat):
    cd = bpy.data.curves.new(name=name, type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = r_mm * S
    sp = cd.splines.new("NURBS")
    sp.points.add(len(pts_mm) - 1)
    for i, pt in enumerate(pts_mm):
        sp.points[i].co = (pt[0] * S, pt[1] * S, pt[2] * S, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts_mm))
    obj = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# 1. Import FreeCAD v2 Chassis STL raised 24 mm above ground
z_plate = 24.0
bpy.ops.wm.stl_import(filepath=str(cad_dir / "shelfguard_chassis_v2.stl"))
chassis = bpy.context.active_object
chassis.name = "Chassis_v2_PETG_CF"
chassis.scale = (S, S, S)
chassis.location = (0, 0, z_plate * S)
chassis.data.materials.append(mat_cf_petg)

# 2. Central 2S Li-Ion Battery Pack in Cradle (x=-4 mm)
add_box("Battery_2S_Central", (38, 66, 19), (-4, 0, z_plate + 4 + 9.5), mat_bat)

# 3. Forward ESP32 Flight Computer on M3 Brass Standoffs (x=+26 mm)
for dx in (4.0, 48.0):
    for dy in (-14.0, 14.0):
        add_cyl(f"Standoff_FC_{dx}_{dy}", 2.2, 8.0, (dx, dy, z_plate + 8), (0, 0, 0), mat_gold, segs=6)
add_box("ESP32_Flight_PCB", (50, 34, 1.8), (26, 0, z_plate + 13), mat_pcb)
add_box("ESP32_Module", (18, 16, 3.2), (34, 0, z_plate + 15.5), mat_metal)

# 4. Side TB6612 Motor Driver on M3 Standoffs (x=+48, y=+24)
add_box("TB6612_PCB", (20, 20, 1.6), (48, 24, z_plate + 9), mat_pcb_teal)
add_box("TB6612_IC", (6, 6, 1.2), (48, 24, z_plate + 10.4), mat_ic)

# 5. Drive Wheels & N20 Motors at x=-18 mm
for side in (-1, 1):
    yw = side * 66.0
    add_cyl(f"Tire_{side}", 27.0, 16.0, (-18, yw, 27.0), (90, 0, 0), mat_tire, segs=48)
    add_cyl(f"Rim_{side}", 17.0, 16.6, (-18, yw, 27.0), (90, 0, 0), mat_rim, segs=32)
    add_box(f"Motor_N20_{side}", (26, 12, 10), (-18, side * 46.0, 27.0), mat_metal)

# 6. Front Caster at x=+58 mm & HC-SR04 Sensor at x=+79 mm
add_cyl("Caster_Mount", 10.0, 14.0, (58, 0, 15.0), (0, 0, 0), mat_cf_petg)
bpy.ops.mesh.primitive_uv_sphere_add(radius=8.0 * S, location=(58 * S, 0, 8.0 * S))
bpy.context.active_object.data.materials.append(mat_metal)

add_box("HCSR04_PCB", (2.2, 45, 20), (79, 0, z_plate + 13), mat_pcb)
for side in (-13, 13):
    add_cyl(f"Ultrasonic_Can_{side}", 8.0, 12.0, (85, side, z_plate + 13), (0, 90, 0), mat_metal)

# 7. Wires routed cleanly through cable slots
add_wire("Power_Cable", [(-4, 24, z_plate + 14), (14, 22, z_plate + 10), (22, 12, z_plate + 14)], 1.2, mat_wire_red)
add_wire("Motor_Harness", [(48, 24, z_plate + 10), (14, 22, z_plate + 4), (-18, 42, 27.0)], 1.1, mat_wire_org)

# Studio floor & lights
bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0, 0, 0))
floor = bpy.context.active_object
fmat = bpy.data.materials.new("Floor")
fmat.use_nodes = True
fmat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.12, 0.14, 0.18, 1.0)
floor.data.materials.append(fmat)

world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.10, 0.12, 0.16, 1.0)
bg.inputs["Strength"].default_value = 0.85

for name, loc, energy in [("Key", (2.4, -2.2, 2.6), 220.0), ("Fill", (-2.2, 2.4, 2.0), 110.0)]:
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = 1.8
    lo = bpy.data.objects.new(name=name, object_data=ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new(type="TRACK_TO")
    c.target = chassis
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 50
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (2.15, -2.05, 1.65)
c = cam.constraints.new(type="TRACK_TO")
c.target = chassis
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1280
scene.render.resolution_y = 800

out_png = cad_dir / "shelfguard_v2_assembled.png"
scene.render.filepath = str(out_png)
bpy.ops.render.render(write_still=True)
print("Rendered v2 assembled:", out_png)
