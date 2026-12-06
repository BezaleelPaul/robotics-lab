"""Blender 5.0 headless script: Cutaway Mars Space Rover with internal PCBs & 3D color-coded wiring harnesses."""

import math
from pathlib import Path
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
S = 0.01  # 1 Blender unit = 100 mm


def make_mat(name, color, metallic=0.0, roughness=0.45, coat=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat


mat_white_paint = make_mat("Rover_White", (0.86, 0.87, 0.89), metallic=0.1, roughness=0.35, coat=0.2)
mat_glass_hatch = make_mat("Cutaway_Acrylic", (0.75, 0.88, 0.96), metallic=0.05, roughness=0.08, coat=0.9, alpha=0.22)
mat_gold_foil = make_mat("Gold_MLI", (0.92, 0.68, 0.14), metallic=0.95, roughness=0.22)
mat_titanium = make_mat("Titanium_Tube", (0.62, 0.64, 0.68), metallic=0.90, roughness=0.28)
mat_dark_alu = make_mat("Dark_Anodized", (0.14, 0.15, 0.18), metallic=0.85, roughness=0.32)
mat_wheel = make_mat("Mars_Wheel_Alu", (0.28, 0.30, 0.34), metallic=0.88, roughness=0.35)
mat_lens = make_mat("Optics_Glass", (0.04, 0.18, 0.35), metallic=0.1, roughness=0.05, coat=0.8)
mat_rtg = make_mat("RTG_Black", (0.06, 0.06, 0.07), metallic=0.4, roughness=0.55)
mat_mars = make_mat("Mars_Regolith", (0.48, 0.21, 0.11), metallic=0.0, roughness=0.92)

# Circuit & Wiring Materials
mat_pcb_main = make_mat("PCB_Flight", (0.02, 0.30, 0.15), metallic=0.1, roughness=0.28, coat=0.45)
mat_pcb_pdb = make_mat("PCB_PDB", (0.55, 0.07, 0.08), metallic=0.1, roughness=0.28, coat=0.45)
mat_pcb_rf = make_mat("PCB_RF", (0.06, 0.18, 0.48), metallic=0.1, roughness=0.28, coat=0.45)
mat_smd_tan = make_mat("SMD_Cap_Tan", (0.68, 0.48, 0.24), metallic=0.0, roughness=0.35)
mat_smd_blk = make_mat("SMD_Res_Black", (0.05, 0.05, 0.06), metallic=0.05, roughness=0.4)
mat_jst_wht = make_mat("JST_Shroud", (0.92, 0.91, 0.88), metallic=0.0, roughness=0.35)


def make_textured_pcb_mat(name, albedo_path: Path, bump_path: Path):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.26
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    img_alb = nt.nodes.new("ShaderNodeTexImage")
    img_alb.image = bpy.data.images.load(str(albedo_path))
    img_bmp = nt.nodes.new("ShaderNodeTexImage")
    img_bmp.image = bpy.data.images.load(str(bump_path))
    img_bmp.image.colorspace_settings.name = "Non-Color"

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.002

    nt.links.new(tex_coord.outputs["Generated"], img_alb.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Generated"], img_bmp.inputs["Vector"])
    nt.links.new(img_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(img_bmp.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat
mat_wire_pwr = make_mat("Wire_Power_Red", (0.92, 0.12, 0.10), metallic=0.05, roughness=0.35)
mat_wire_pwm = make_mat("Wire_Motor_Orange", (0.95, 0.48, 0.05), metallic=0.05, roughness=0.35)
mat_wire_bus = make_mat("Wire_Sensor_Cyan", (0.06, 0.78, 0.92), metallic=0.05, roughness=0.35)
mat_wire_rf = make_mat("Wire_RF_Green", (0.12, 0.85, 0.32), metallic=0.05, roughness=0.35)
mat_wire_arm = make_mat("Wire_Arm_Purple", (0.72, 0.22, 0.92), metallic=0.05, roughness=0.35)


def add_bevel(obj, width_mm=0.8, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width_mm * S
    mod.segments = segments
    mod.limit_method = "ANGLE"


def add_box(name, size_mm, loc_mm, mat, rot_deg=(0, 0, 0), bevel_mm=0.6):
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=[v * S for v in loc_mm],
        rotation=[math.radians(a) for a in rot_deg],
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = [v * S for v in size_mm]
    obj.data.materials.append(mat)
    if bevel_mm > 0:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        add_bevel(obj, bevel_mm, 2)
    return obj


def add_cyl(name, r_mm, h_mm, loc_mm, rot_deg, mat, segs=36, bevel_mm=0.4):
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
    if bevel_mm > 0:
        add_bevel(obj, bevel_mm, 2)
    return obj


def add_strut(name, p1_mm, p2_mm, r_mm, mat):
    dx = p2_mm[0] - p1_mm[0]
    dy = p2_mm[1] - p1_mm[1]
    dz = p2_mm[2] - p1_mm[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid = [(p1_mm[i] + p2_mm[i]) * 0.5 for i in range(3)]
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=r_mm * S,
        depth=length * S,
        location=[v * S for v in mid],
    )
    obj = bpy.context.active_object
    obj.name = name
    from mathutils import Vector
    vec = Vector((dx, dy, dz)).normalized()
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = vec.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    return obj


def add_wire(name, pts_mm, r_mm, mat):
    """Create a smooth 3D NURBS wiring harness along waypoints."""
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = r_mm * S
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts_mm) - 1)
    for i, pt in enumerate(pts_mm):
        spline.points[i].co = (pt[0] * S, pt[1] * S, pt[2] * S, 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(pts_mm))
    obj = bpy.data.objects.new(name, curve_data)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# 1. Cutaway Warm Electronics Box (WEB) Frame + Clear Inspection Deck
z_body = 78.0
add_box("WEB_Base_Tray", (140, 96, 6), (0, 0, z_body - 20), mat_white_paint, bevel_mm=1.2)
for sy in (-46.0, 46.0):
    add_box(f"WEB_Side_Rail_{sy}", (140, 4, 38), (0, sy, z_body + 2), mat_gold_foil, bevel_mm=0.6)
add_box("WEB_Clear_Deck", (144, 100, 3), (0, 0, z_body + 24), mat_glass_hatch, bevel_mm=0.8)

# 2. Internal Avionics PCBs (REAL KiCad 10 GLB imported + 3D SMD Parts + PDB + RF)
cad_dir = Path(__file__).resolve().parent
mat_pdb_tex = make_textured_pcb_mat("KiCad_PDB_Mat", cad_dir / "pcb_pdb_albedo.png", cad_dir / "pcb_pdb_bump.png")

kicad_glb = cad_dir / "kicad_flight_computer.glb"
before_objs = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(kicad_glb))
imported_pcb_objs = [o for o in bpy.data.objects if o not in before_objs]
# KiCad exports in meters (0.064 x 0.048); scene uses S=0.01 (0.64 x 0.48), so scale 10x
pcb_parent = bpy.data.objects.new("KiCad_Flight_Computer", None)
scene.collection.objects.link(pcb_parent)
for obj in imported_pcb_objs:
    if obj.parent is None:
        obj.parent = pcb_parent
# KiCad board spans X:[0, 0.064], Y:[-0.048, 0] -> center at (0.032, -0.024)
pcb_parent.scale = (10.0, 10.0, 10.0)
pcb_parent.location = ((22 - 32) * S, 24 * S, (z_body - 10) * S)

add_box("Flight_CPU_SoC", (10, 10, 2.2), (22, 0, z_body - 7.3), mat_dark_alu, bevel_mm=0.3)
# QFP gull-wing pins around Flight CPU
for k in range(-3, 4):
    add_box(f"QFP_Pin_X1_{k}", (3.0, 0.9, 1.0), (22 + k * 2.1, -9.2, z_body - 8.4), mat_titanium, bevel_mm=0.0)
    add_box(f"QFP_Pin_X2_{k}", (3.0, 0.9, 1.0), (22 + k * 2.1, 9.2, z_body - 8.4), mat_titanium, bevel_mm=0.0)
    add_box(f"QFP_Pin_Y1_{k}", (0.9, 3.0, 1.0), (22 - 9.2, k * 2.1, z_body - 8.4), mat_titanium, bevel_mm=0.0)
    add_box(f"QFP_Pin_Y2_{k}", (0.9, 3.0, 1.0), (22 + 9.2, k * 2.1, z_body - 8.4), mat_titanium, bevel_mm=0.0)

# SMD 0805 capacitors & resistors + JST-GH connectors on Flight Computer
for sx, sy in [(8, -14), (12, -14), (34, -14), (38, -14), (8, 14), (12, 14)]:
    add_box(f"SMD_Cap_{sx}_{sy}", (2.4, 1.4, 1.2), (sx, sy, z_body - 8.2), mat_smd_tan, bevel_mm=0.1)
for jx, jy, rotz in [(48, -12, 0), (48, 12, 0), (-4, -18, 90), (-4, 18, 90)]:
    add_box(f"JST_FC_{jx}_{jy}", (6.5, 10.0, 5.0), (jx, jy, z_body - 6.3), mat_jst_wht, rot_deg=(0, 0, rotz), bevel_mm=0.3)

add_box("PDB_Power_Board", (46, 56, 2.4), (-38, 0, z_body - 10), mat_pdb_tex, bevel_mm=0.3)
add_box("PDB_Inductor_1", (10, 10, 4.5), (-32, -14, z_body - 6.5), mat_smd_blk, bevel_mm=0.4)
add_box("PDB_Inductor_2", (10, 10, 4.5), (-32, 14, z_body - 6.5), mat_smd_blk, bevel_mm=0.4)
add_cyl("PDB_Cap_1", 4.5, 10.0, (-48, -16, z_body - 4), (0, 0, 0), mat_dark_alu, segs=18)
add_cyl("PDB_Cap_2", 4.5, 10.0, (-48, 16, z_body - 4), (0, 0, 0), mat_dark_alu, segs=18)
for jx, jy in [(-24, -18), (-24, 18), (-52, 0)]:
    add_box(f"JST_PDB_{jx}_{jy}", (6.5, 11.0, 5.2), (jx, jy, z_body - 6.3), mat_jst_wht, bevel_mm=0.3)

add_box("RF_Telemetry_PCB", (30, 26, 2.2), (-28, 28, z_body + 2), mat_pcb_rf, bevel_mm=0.3)

# 3. 6-Wheel Rocker-Bogie Suspension + Wheel Hub Motors
wheel_x = (-72.0, 0.0, 72.0)
wheel_r = 25.0
for side in (-1, 1):
    y_w = side * 72.0
    y_piv = side * 52.0
    for idx, wx in enumerate(wheel_x):
        add_cyl(f"Wheel_Rim_{side}_{idx}", wheel_r, 20.0, (wx, y_w, wheel_r), (90, 0, 0), mat_wheel, segs=36, bevel_mm=0.6)
        add_cyl(f"Wheel_Hub_{side}_{idx}", 10.0, 22.0, (wx, y_w, wheel_r), (90, 0, 0), mat_gold_foil, segs=24, bevel_mm=0.4)
        add_cyl(f"Wheel_Axle_{side}_{idx}", 4.5, 16.0, (wx, y_w - side * 12, wheel_r), (90, 0, 0), mat_titanium, segs=16, bevel_mm=0.2)

    piv_main = (18.0, y_piv, z_body - 4.0)
    piv_bogie = (-36.0, y_piv, 54.0)
    add_cyl(f"Rocker_Pivot_{side}", 7.0, 14.0, piv_main, (90, 0, 0), mat_dark_alu, segs=24)
    add_strut(f"Rocker_Front_{side}", piv_main, (72.0, y_w - side * 10, wheel_r), 3.6, mat_titanium)
    add_strut(f"Rocker_Mid_{side}", piv_main, piv_bogie, 3.6, mat_titanium)
    add_strut(f"Bogie_Mid_{side}", piv_bogie, (0.0, y_w - side * 10, wheel_r), 3.2, mat_titanium)
    add_strut(f"Bogie_Rear_{side}", piv_bogie, (-72.0, y_w - side * 10, wheel_r), 3.2, mat_titanium)

    # 3D Motor PWM Wiring Harnesses routed along the Rocker-Bogie struts
    add_wire(f"Wire_Front_Motor_{side}", [(-30, side * 18, z_body - 8), (18, y_piv, z_body - 4), (48, y_w - side * 14, 46), (72, y_w - side * 12, wheel_r)], 1.6, mat_wire_pwm)
    add_wire(f"Wire_Mid_Motor_{side}", [(-38, side * 18, z_body - 8), piv_bogie, (-15, y_w - side * 14, 40), (0, y_w - side * 12, wheel_r)], 1.6, mat_wire_pwm)
    add_wire(f"Wire_Rear_Motor_{side}", [(-44, side * 18, z_body - 8), piv_bogie, (-56, y_w - side * 14, 40), (-72, y_w - side * 12, wheel_r)], 1.6, mat_wire_pwm)

add_strut("Diff_Bar", (18.0, -52.0, z_body + 28.0), (18.0, 52.0, z_body + 28.0), 3.0, mat_titanium)

# 4. Remote Sensing Mast & Mastcam-Z Head + Cyan Sensor Bus Harness
mast_base = (48.0, -24.0, z_body + 26.0)
mast_top = (48.0, -24.0, z_body + 86.0)
add_strut("Mast_Tube", mast_base, mast_top, 4.2, mat_titanium)
add_box("Mastcam_Head", (24, 42, 18), (52.0, -24.0, z_body + 94.0), mat_white_paint, bevel_mm=1.2)
for ly in (-35.0, -13.0):
    add_cyl(f"Cam_Bezel_{ly}", 5.2, 6.0, (65.0, ly, z_body + 94.0), (0, 90, 0), mat_dark_alu, segs=24)
    add_cyl(f"Cam_Lens_{ly}", 4.0, 6.4, (65.2, ly, z_body + 94.0), (0, 90, 0), mat_lens, segs=24, bevel_mm=0.0)
add_cyl("SuperCam_Cyclops", 7.0, 6.0, (65.0, -24.0, z_body + 96.0), (0, 90, 0), mat_gold_foil, segs=24)
add_wire("Wire_Mast_Sensors", [(32, -12, z_body - 8), (48, -24, z_body + 10), (52, -24, z_body + 56), (52, -24, z_body + 88)], 1.8, mat_wire_bus)

# 5. High-Gain Parabolic Dish Antenna + Green RF Coax Cable
add_cyl("HGA_Mast", 3.0, 26.0, (-34.0, 26.0, z_body + 38.0), (0, 0, 0), mat_titanium)
add_cyl("HGA_Dish", 22.0, 3.0, (-36.0, 26.0, z_body + 54.0), (0, -28, 15), mat_white_paint, segs=48, bevel_mm=0.5)
add_cyl("HGA_Feed", 2.5, 12.0, (-42.0, 24.0, z_body + 60.0), (0, -28, 15), mat_gold_foil, segs=16)
add_wire("Wire_RF_Coax", [(-28, 28, z_body + 4), (-34, 26, z_body + 28), (-36, 26, z_body + 52)], 1.5, mat_wire_rf)

# 6. MMRTG Nuclear Power Unit + Red Main Power Bus to PDB & Flight Computer
add_cyl("RTG_Core", 15.0, 46.0, (-84.0, 0.0, z_body + 6.0), (0, 62, 0), mat_rtg, segs=24, bevel_mm=0.8)
for a in range(0, 360, 45):
    rad = math.radians(a)
    fy = math.sin(rad) * 16.5
    fz = math.cos(rad) * 16.5
    add_box(f"RTG_Fin_{a}", (42, 2.0, 6.0), (-84.0, fy, z_body + 6.0 + fz * 0.4), mat_dark_alu, rot_deg=(a, 62, 0), bevel_mm=0.2)
add_wire("Wire_RTG_Power", [(-74, -4, z_body + 2), (-58, -4, z_body - 6), (-42, -4, z_body - 9), (10, -4, z_body - 9)], 2.2, mat_wire_pwr)

# 7. Front Robotic Sample Arm (5-DOF) + Purple Arm Control Harness
arm_p0 = (72.0, 14.0, z_body - 4.0)
arm_p1 = (104.0, 22.0, z_body + 10.0)
arm_p2 = (122.0, 8.0, z_body - 18.0)
add_strut("Arm_Upper", arm_p0, arm_p1, 3.6, mat_titanium)
add_strut("Arm_Forearm", arm_p1, arm_p2, 3.2, mat_titanium)
add_cyl("Arm_Elbow", 6.0, 10.0, arm_p1, (90, 0, 0), mat_gold_foil, segs=20)
add_cyl("Arm_Turret", 12.0, 16.0, arm_p2, (0, 75, 0), mat_dark_alu, segs=24, bevel_mm=0.6)
add_cyl("Drill_Bit", 2.5, 16.0, (arm_p2[0] + 12, arm_p2[1], arm_p2[2] - 4), (0, 75, 0), mat_titanium, segs=16)
add_wire("Wire_Arm_Bus", [(40, 12, z_body - 8), arm_p0, (arm_p1[0], arm_p1[1] + 5, arm_p1[2] + 4), arm_p2], 1.6, mat_wire_arm)

# Export STL & GLB
out_dir = Path(__file__).resolve().parent
stl_path = out_dir / "space_rover_kicad.stl"
glb_path = out_dir / "space_rover_kicad.glb"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.wm.stl_export(filepath=str(stl_path))
bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")

# Martian Regolith Terrain
bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0, 0, 0))
floor = bpy.context.active_object
floor.data.materials.append(mat_mars)

world = bpy.data.worlds.new("Mars_World")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()
w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.34, 0.22, 0.16, 1.0)
w_bg.inputs["Strength"].default_value = 0.75
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])


def add_light(name, loc, energy, size, color):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new(type="TRACK_TO")
    c.target = bpy.data.objects["Flight_CPU_SoC"]
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return lo


add_light("Mars_Sun", (3.0, -2.3, 3.1), 360.0, 1.5, (1.0, 0.92, 0.82))
add_light("Sky_Fill", (-2.6, 2.8, 2.4), 140.0, 3.0, (0.80, 0.88, 1.0))

cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
cam.location = (2.35, -2.05, 1.85)
c = cam.constraints.new(type="TRACK_TO")
c.target = bpy.data.objects["Flight_CPU_SoC"]
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1024
scene.render.resolution_y = 640

png_path = out_dir / "space_rover_kicad_3d.png"
scene.render.filepath = str(png_path)
bpy.ops.render.render(write_still=True)
print("Exported STL:", stl_path)
print("Exported GLB:", glb_path)
print("Rendered PNG:", png_path)
