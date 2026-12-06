"""Blender 5.0 render: KiCad 10 Flight Computer PCB wired end-to-end with real crimp housings to PDB, Motor Driver, and CAN Transceiver."""

from pathlib import Path
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
cad_dir = Path(__file__).resolve().parent
S = 0.01  # 1 mm = 0.01 Blender units


def k2b(kx_mm, ky_mm, kz_mm=0.0):
    return ((kx_mm - 32.0) * S, (24.0 - ky_mm) * S, kz_mm * S)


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


mat_ic = make_mat("IC_Epoxy", (0.04, 0.042, 0.048), metallic=0.05, roughness=0.38)
mat_silver = make_mat("Solder_Silver", (0.82, 0.84, 0.88), metallic=0.92, roughness=0.22)
mat_gold = make_mat("Pin_Gold", (0.90, 0.70, 0.22), metallic=0.95, roughness=0.20)
mat_header = make_mat("Header_Black", (0.06, 0.06, 0.07), metallic=0.0, roughness=0.55)
mat_housing = make_mat("Crimp_Housing", (0.10, 0.11, 0.13), metallic=0.0, roughness=0.45)
mat_jst = make_mat("JST_White", (0.92, 0.91, 0.88), metallic=0.0, roughness=0.35)
mat_cap_tan = make_mat("SMD_Cap", (0.68, 0.48, 0.24), metallic=0.0, roughness=0.35)
mat_pcb_red = make_mat("PCB_Red", (0.55, 0.07, 0.08), metallic=0.1, roughness=0.30, coat=0.4)
mat_pcb_blue = make_mat("PCB_Blue", (0.05, 0.18, 0.46), metallic=0.1, roughness=0.30, coat=0.4)
mat_pcb_teal = make_mat("PCB_Teal", (0.04, 0.34, 0.36), metallic=0.1, roughness=0.30, coat=0.4)
mat_tray = make_mat("Bench_Tray", (0.12, 0.14, 0.17), metallic=0.1, roughness=0.70)

mat_wire_red = make_mat("Wire_Red_5V", (0.92, 0.12, 0.10), metallic=0.05, roughness=0.35)
mat_wire_yel = make_mat("Wire_Yel_3V3", (0.95, 0.78, 0.08), metallic=0.05, roughness=0.35)
mat_wire_blk = make_mat("Wire_Blk_GND", (0.04, 0.04, 0.05), metallic=0.05, roughness=0.45)
mat_wire_org = make_mat("Wire_Org_PWM", (0.95, 0.46, 0.06), metallic=0.05, roughness=0.35)
mat_wire_cyn = make_mat("Wire_Cyn_SPI", (0.06, 0.78, 0.92), metallic=0.05, roughness=0.35)
mat_wire_grn = make_mat("Wire_Grn_CAN", (0.12, 0.85, 0.32), metallic=0.05, roughness=0.35)


def add_box(name, size_mm, k_xyz_mm, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=k2b(*k_xyz_mm))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = [v * S for v in size_mm]
    obj.data.materials.append(mat)
    return obj


def add_cyl(name, r_mm, h_mm, k_xyz_mm, mat, segs=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r_mm * S, depth=h_mm * S, location=k2b(*k_xyz_mm))
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_wire(name, k_pts_mm, r_mm, mat):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = r_mm * S
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(k_pts_mm) - 1)
    for i, pt in enumerate(k_pts_mm):
        bx, by, bz = k2b(*pt)
        spline.points[i].co = (bx, by, bz, 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(k_pts_mm))
    obj = bpy.data.objects.new(name, curve_data)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_header_with_plug(prefix, kx, ky_start, count, z_base):
    cy = ky_start + (count - 1) * 2.54 * 0.5
    add_box(f"{prefix}_Base", (2.6, count * 2.54 + 0.6, 2.5), (kx, cy, z_base + 1.25), mat_header)
    for i in range(count):
        add_box(f"{prefix}_Pin_{i}", (0.65, 0.65, 4.0), (kx, ky_start + i * 2.54, z_base + 3.2), mat_gold)
    # Female Dupont/JST crimp housing seated over the pins
    add_box(f"{prefix}_Plug", (2.8, count * 2.54 + 0.8, 7.0), (kx, cy, z_base + 7.2), mat_housing)


# Base mounting plate
add_box("Avionics_Mounting_Plate", (165, 105, 3.0), (32.0, 24.0, -2.5), mat_tray)

import re


def import_kicad_board(name, wrl_filename, origin_kx_mm, origin_ky_mm, expected_w_mm):
    """Parse KiCad VRML (.wrl) Shape/IndexedFaceSet geometry and materials directly into Blender."""
    text = (cad_dir / wrl_filename).read_text(encoding="utf-8", errors="ignore")
    parent = bpy.data.objects.new(name, None)
    scene.collection.objects.link(parent)

    shape_re = re.compile(
        r"diffuseColor\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+).*?"
        r"point\s*\[\s*(.*?)\s*\].*?"
        r"coordIndex\s*\[\s*(.*?)\s*\]",
        re.S,
    )
    mat_cache = {}
    min_x, max_x = 1e9, -1e9
    min_y, max_y = 1e9, -1e9
    for idx, m in enumerate(shape_re.finditer(text)):
        r, g, b = float(m.group(1)), float(m.group(2)), float(m.group(3))
        col_key = (round(r, 3), round(g, 3), round(b, 3))
        if col_key not in mat_cache:
            is_metal = (r > 0.5 and g > 0.35 and b < 0.3) or (r > 0.7 and g > 0.7 and b > 0.7)
            mat_cache[col_key] = make_mat(
                f"{name}_Mat_{len(mat_cache)}",
                col_key,
                metallic=0.85 if is_metal else 0.05,
                roughness=0.25 if is_metal else 0.35,
                coat=0.3 if not is_metal else 0.0,
            )

        pts_raw = m.group(4).replace(",", " ").split()
        verts = [
            (float(pts_raw[i]), float(pts_raw[i + 1]), float(pts_raw[i + 2]))
            for i in range(0, len(pts_raw) - 2, 3)
        ]
        idx_raw = [int(x) for x in m.group(5).replace(",", " ").split() if x.strip()]
        faces = []
        cur = []
        for vi in idx_raw:
            if vi == -1:
                if len(cur) >= 3:
                    faces.append(tuple(cur))
                cur = []
            else:
                cur.append(vi)

        if not verts or not faces:
            continue
        for vx, vy, _ in verts:
            min_x, max_x = min(min_x, vx), max(max_x, vx)
            min_y, max_y = min(min_y, vy), max(max_y, vy)
        mesh = bpy.data.meshes.new(f"{name}_Mesh_{idx}")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(f"{name}_Shape_{idx}", mesh)
        obj.data.materials.append(mat_cache[col_key])
        scene.collection.objects.link(obj)
        obj.parent = parent

    raw_w = max(max_x - min_x, 1e-6)
    unit_scale = (expected_w_mm * S) / raw_w
    parent.scale = (unit_scale, unit_scale, unit_scale)
    # Place board top-left (min_x, max_y) at k2b(origin_kx_mm, origin_ky_mm, 0)
    ox, oy, oz = k2b(origin_kx_mm, origin_ky_mm, 0.0)
    parent.location = (ox - min_x * unit_scale, oy - max_y * unit_scale, oz)
    return parent


# 1. Real KiCad 10 Flight Computer PCB (64 x 48 mm) at X:[0..64], Y:[0..48]
import_kicad_board("KiCad_Flight_Computer", "kicad_flight_computer.wrl", 0.0, 0.0, 64.0)

z_top = 0.82
add_box("U1_LQFP64_Body", (10.0, 10.0, 1.6), (32.0, 24.0, z_top + 0.8), mat_ic)
for dy in (-3.5, -2.5, -1.5, -0.5, 1.5, 2.5):
    add_box(f"U1_Lead_L_{dy}", (1.4, 0.35, 0.4), (26.3, 24.0 + dy, z_top + 0.2), mat_silver)
    add_box(f"U1_Lead_R_{dy}", (1.4, 0.35, 0.4), (37.7, 24.0 + dy, z_top + 0.2), mat_silver)
for idx, (cx, cy) in enumerate([(27.0, 17.5), (37.0, 17.5), (27.0, 30.5), (37.0, 30.5)]):
    add_box(f"C_0805_{idx}", (2.0, 1.25, 1.0), (cx, cy, z_top + 0.5), mat_cap_tan)
for mx, my in [(3.0, 3.0), (61.0, 3.0), (3.0, 45.0), (61.0, 45.0)]:
    add_cyl(f"M3_Nut_{mx}_{my}", 2.4, 1.8, (mx, my, z_top + 0.9), mat_gold, segs=6)

add_header_with_plug("FC_J1_PWM", 6.0, 14.0, 4, z_top)
add_header_with_plug("FC_J2_CAN", 58.0, 14.0, 4, z_top)
add_header_with_plug("FC_J3_PWR", 6.0, 32.0, 3, z_top)

# 2. Real KiCad 10 Power Distribution Board (32 x 32 mm) at X:[-38..-6], Y:[26..58]
import_kicad_board("KiCad_PDB", "kicad_pdb.wrl", -38.0, 26.0, 32.0)
add_box("PDB_Inductor", (8.0, 8.0, 4.0), (-38.0 + 12.0, 26.0 + 20.0, z_top + 2.0), mat_ic)
add_cyl("PDB_BulkCap", 4.0, 9.0, (-38.0 + 12.0, 26.0 + 9.0, z_top + 4.5), mat_header, segs=20)
add_header_with_plug("PDB_Out_PWR", -38.0 + 28.0, 26.0 + 8.0, 3, z_top)

# 3. Real KiCad 10 TB6612 Dual Motor Driver (32 x 28 mm) at X:[-38..-6], Y:[-8..20]
import_kicad_board("KiCad_MotorDriver", "kicad_motor_driver.wrl", -38.0, -8.0, 32.0)
add_box("TB6612_IC", (7.0, 7.0, 1.4), (-38.0 + 16.0, -8.0 + 14.0, z_top + 0.7), mat_ic)
add_header_with_plug("DRV_In_PWM", -38.0 + 28.0, -8.0 + 10.0, 4, z_top)

# 4. Real KiCad 10 CAN / Telemetry Transceiver (30 x 32 mm) at X:[72..102], Y:[6..38]
import_kicad_board("KiCad_CAN_Radio", "kicad_can_radio.wrl", 72.0, 6.0, 30.0)
add_box("CAN_Transceiver_IC", (5.0, 5.0, 1.5), (72.0 + 18.0, 6.0 + 16.0, z_top + 0.75), mat_ic)
add_header_with_plug("CAN_In_Bus", 72.0 + 4.0, 6.0 + 8.0, 4, z_top)

# 5. End-to-End Physical Wiring Harnesses (Plug-to-Plug!)
z_plug = z_top + 10.5
# Power harness: FC_J3_PWR (6, 32..37.08) -> PDB_Out_PWR (-10, 34..39.08)
for i, wmat in enumerate([mat_wire_red, mat_wire_yel, mat_wire_blk]):
    y0 = 32.0 + i * 2.54
    y1 = 34.0 + i * 2.54
    add_wire(f"Wire_PWR_{i}", [(6.0, y0, z_plug), (2.0, y0, z_plug + 5.0), (-6.0, y1, z_plug + 5.0), (-10.0, y1, z_plug)], 0.75, wmat)

# PWM harness: FC_J1_PWM (6, 14..21.62) -> DRV_In_PWM (-10, 2..9.62)
for i in range(4):
    y0 = 14.0 + i * 2.54
    y1 = 2.0 + i * 2.54
    add_wire(f"Wire_PWM_{i}", [(6.0, y0, z_plug), (1.0, y0 - 2.0, z_plug + 6.0), (-5.0, y1 + 2.0, z_plug + 6.0), (-10.0, y1, z_plug)], 0.65, mat_wire_org)

# CAN + SPI harness: FC_J2_CAN (58, 14..21.62) -> CAN_In_Bus (76, 14..21.62)
for i, wmat in enumerate([mat_wire_grn, mat_wire_grn, mat_wire_cyn, mat_wire_cyn]):
    y0 = 14.0 + i * 2.54
    add_wire(f"Wire_BUS_{i}", [(58.0, y0, z_plug), (63.0, y0, z_plug + 5.5), (71.0, y0, z_plug + 5.5), (76.0, y0, z_plug)], 0.65, wmat)

# Export populated multi-board GLB for F3D
out_glb = cad_dir / "kicad_flight_computer_populated.glb"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB")

# Studio lighting & camera
world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.09, 0.11, 0.14, 1.0)
bg.inputs["Strength"].default_value = 0.85

for name, loc, energy in [("Key", (0.7, -0.8, 1.0), 32.0), ("Fill", (-0.8, 0.7, 0.9), 18.0)]:
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = 0.8
    lo = bpy.data.objects.new(name=name, object_data=ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new(type="TRACK_TO")
    c.target = bpy.data.objects["U1_LQFP64_Body"]
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 48
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.05, -1.25, 1.08)
c = cam.constraints.new(type="TRACK_TO")
c.target = bpy.data.objects["U1_LQFP64_Body"]
c.track_axis = "TRACK_NEGATIVE_Z"
c.up_axis = "UP_Y"
scene.camera = cam

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1280
scene.render.resolution_y = 800

out_png = cad_dir / "kicad_flight_computer_3d.png"
scene.render.filepath = str(out_png)
bpy.ops.render.render(write_still=True)
print("Exported GLB:", out_glb)
print("Rendered PNG:", out_png)
