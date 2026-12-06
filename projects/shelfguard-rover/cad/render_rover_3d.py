"""Blender 5.0 headless script: detailed ShelfGuard Rover with bevels, hardware details, STL/GLB export, and studio render."""

import math
from pathlib import Path
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
S = 0.01  # 1 Blender unit = 100 mm


def make_mat(name, color, metallic=0.0, roughness=0.45, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


mat_petg = make_mat("PETG_Carbon", (0.07, 0.09, 0.12), metallic=0.08, roughness=0.32, coat=0.15)
mat_tire = make_mat("Rubber_Tire", (0.03, 0.032, 0.036), metallic=0.0, roughness=0.88)
mat_rim = make_mat("Anodized_Cyan", (0.04, 0.52, 0.88), metallic=0.45, roughness=0.28)
mat_pcb = make_mat("PCB_Emerald", (0.02, 0.26, 0.13), metallic=0.1, roughness=0.35, coat=0.25)
mat_pcb_red = make_mat("Driver_Red", (0.58, 0.06, 0.08), metallic=0.1, roughness=0.35, coat=0.25)
mat_metal = make_mat("Brushed_Alu", (0.76, 0.78, 0.82), metallic=0.92, roughness=0.22)
mat_dark_metal = make_mat("Dark_Steel", (0.20, 0.22, 0.25), metallic=0.88, roughness=0.30)
mat_gold = make_mat("Brass_Gold", (0.88, 0.68, 0.22), metallic=0.92, roughness=0.24)
mat_bat = make_mat("LiIon_Blue", (0.06, 0.25, 0.72), metallic=0.12, roughness=0.36, coat=0.2)
mat_floor = make_mat("Studio_Floor", (0.11, 0.13, 0.17), metallic=0.05, roughness=0.65)


def add_bevel(obj, width_mm=0.8, segments=3):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width_mm * S
    mod.segments = segments
    mod.limit_method = "ANGLE"


def add_box(name, size_mm, loc_mm, mat, bevel_mm=0.6):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=[v * S for v in loc_mm])
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = [v * S for v in size_mm]
    obj.data.materials.append(mat)
    if bevel_mm > 0:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        add_bevel(obj, bevel_mm, 3)
    return obj


def add_cyl(name, r_mm, h_mm, loc_mm, rot_deg, mat, segs=48, bevel_mm=0.4):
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


# 1. Main chassis plate (160 x 120 x 4 mm)
z_plate = 24.0
add_box("Chassis_Plate", (160, 120, 4), (0, 0, z_plate), mat_petg, bevel_mm=1.2)

# 2. Front ultrasonic bumper lip
add_box("Front_Bumper_Lip", (8, 52, 20), (74, 0, z_plate + 12), mat_petg, bevel_mm=0.8)

# 3. HC-SR04 Ultrasonic Sensor PCB + Twin Transducers + Rings
add_box("HCSR04_PCB", (2.2, 45, 20), (79, 0, z_plate + 13), mat_pcb, bevel_mm=0.3)
for side in (-13, 13):
    add_cyl(f"Ultrasonic_Can_{side}", 8.0, 12.0, (85, side, z_plate + 13), (0, 90, 0), mat_metal, bevel_mm=0.5)
    add_cyl(f"Ultrasonic_Core_{side}", 6.2, 12.4, (85.2, side, z_plate + 13), (0, 90, 0), mat_dark_metal, bevel_mm=0.2)

# 4. Left & Right Wheels + Tread Ribs + Hubs + N20 Motors
for side in (-1, 1):
    y_wheel = side * 66.0
    add_cyl(f"Tire_{side}", 27.0, 16.0, (-20, y_wheel, 27.0), (90, 0, 0), mat_tire, segs=64, bevel_mm=1.2)
    add_cyl(f"Rim_{side}", 17.5, 16.6, (-20, y_wheel, 27.0), (90, 0, 0), mat_rim, segs=48, bevel_mm=0.8)
    add_cyl(f"Hub_Cap_{side}", 6.0, 18.0, (-20, y_wheel, 27.0), (90, 0, 0), mat_metal, segs=24, bevel_mm=0.4)
    add_box(f"Motor_{side}", (26, 12, 10), (-20, side * 46.0, 27.0), mat_metal, bevel_mm=0.5)
    add_box(f"Motor_Bracket_{side}", (14, 14, 14), (-20, side * 46.0, 27.0), mat_petg, bevel_mm=0.6)

# 5. Rear ball caster
add_cyl("Caster_Mount", 10.0, 14.0, (58, 0, 15.0), (0, 0, 0), mat_petg, bevel_mm=0.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=8.0 * S, location=(58 * S, 0, 8.0 * S))
caster = bpy.context.active_object
caster.name = "Caster_Ball"
caster.data.materials.append(mat_metal)

# 6. ESP32-WROOM-32 DevKit on M3 Brass Standoffs + Screw Heads + USB-C + Header Pins
for dx in (-22, 22):
    for dy in (-14, 14):
        add_cyl(f"Standoff_{dx}_{dy}", 2.5, 10.0, (dx, dy, z_plate + 7), (0, 0, 0), mat_gold, segs=6, bevel_mm=0.2)
        add_cyl(f"Screw_{dx}_{dy}", 2.8, 1.8, (dx, dy, z_plate + 14.8), (0, 0, 0), mat_dark_metal, segs=16, bevel_mm=0.2)

add_box("ESP32_PCB", (52, 28, 2.0), (0, 0, z_plate + 13), mat_pcb, bevel_mm=0.3)
add_box("ESP32_RF_Shield", (18, 16, 3.5), (12, 0, z_plate + 15.5), mat_metal, bevel_mm=0.4)
add_box("ESP32_USBC", (7, 9, 3.2), (-23, 0, z_plate + 15.2), mat_metal, bevel_mm=0.3)
for i in range(8):
    px = -16 + i * 4.5
    for py in (-11.5, 11.5):
        add_cyl(f"Pin_{i}_{py}", 0.45, 5.0, (px, py, z_plate + 15.5), (0, 0, 0), mat_gold, segs=8, bevel_mm=0.0)

# 7. TB6612FNG Motor Driver Board
add_box("TB6612_PCB", (20, 20, 1.8), (38, 0, z_plate + 4.5), mat_pcb_red, bevel_mm=0.3)
add_box("TB6612_IC", (6, 6, 1.4), (38, 0, z_plate + 6.0), mat_dark_metal, bevel_mm=0.1)

# 8. 2S Li-Ion Battery Pack + Strap
add_box("Battery_2S", (38, 68, 19), (-48, 0, z_plate + 11.5), mat_bat, bevel_mm=2.0)
add_box("Battery_Strap", (40, 10, 20), (-48, 0, z_plate + 11.5), mat_petg, bevel_mm=0.5)

# Export STL & GLB before adding studio floor/lights
out_dir = Path(__file__).resolve().parent
stl_path = out_dir / "shelfguard_rover.stl"
glb_path = out_dir / "shelfguard_rover.glb"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.wm.stl_export(filepath=str(stl_path))
bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")

# Studio World Shader (soft gradient environment for realistic metallic reflections)
world = bpy.data.worlds.new("Studio_World")
scene.world = world
world.use_nodes = True
wnodes = world.node_tree.nodes
wlinks = world.node_tree.links
wnodes.clear()
w_out = wnodes.new("ShaderNodeOutputWorld")
w_bg = wnodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.08, 0.10, 0.14, 1.0)
w_bg.inputs["Strength"].default_value = 0.8
wlinks.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Studio floor
bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0, 0, 0))
floor = bpy.context.active_object
floor.data.materials.append(mat_floor)

# 3-point studio lighting with warm/cool contrast
def add_light(name, loc, energy, size, color):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new(type="TRACK_TO")
    c.target = bpy.data.objects["Chassis_Plate"]
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return lo

add_light("Key_Warm", (2.4, -2.1, 2.5), 220.0, 1.8, (1.0, 0.96, 0.90))
add_light("Fill_Cool", (-2.2, 2.4, 1.9), 110.0, 2.4, (0.85, 0.93, 1.0))
add_light("Rim_Cyan", (-1.4, -2.4, 1.6), 140.0, 1.2, (0.75, 0.90, 1.0))

# Camera
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 55
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
cam.location = (2.45, -2.25, 1.55)
c = cam.constraints.new(type="TRACK_TO")
c.target = bpy.data.objects["Chassis_Plate"]
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

# Render Cycles
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1024
scene.render.resolution_y = 640

png_path = out_dir / "shelfguard_rover_3d.png"
scene.render.filepath = str(png_path)
bpy.ops.render.render(write_still=True)
print("Exported STL:", stl_path)
print("Exported GLB:", glb_path)
print("Rendered PNG:", png_path)
