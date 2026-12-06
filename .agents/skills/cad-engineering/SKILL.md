---
name: cad-engineering
description: Parametric mechanical CAD, Blender 5.0 EEVEE studio rendering, KiCad VRML integration, and F3D 3D viewing.
---

# CAD & 3D Visualization Engineering

## Toolchain
- **Blender:** `blender 5.0.1` (headless `--background --python`)
- **3D Viewer:** `~/.local/bin/f3d` (`F3D 4.0.1`, default handler for `.stl`, `.glb`, `.gltf`, `.obj`, `.step`)
- **Parametric CAD:** OpenSCAD (`.scad`), Python (`build123d` / `cadquery` in `~/Robotics-Lab/.venv`)

## Mandatory Rules
0. **Analyze Component Dimensions & Clearances BEFORE Designing:**
   Measure/define every component's exact `L × W × H` envelope, mounting hole pattern, connector keep-out zone, and FDM print tolerance (`±0.2–0.3 mm`), and run a 3D bounding-box fit check (`>= 1.5 mm` clearance) **before** writing FreeCAD/OpenSCAD geometry.
1. **Use `BLENDER_EEVEE` (`taa_render_samples = 32`) for final renders:**
   Ubuntu's Blender 5.0 build does not include OpenImageDenoise; low-sample Cycles produces grain. Use `BLENDER_EEVEE` for crisp, grain-free PBR output.
2. **Import KiCad `.wrl` with exact bounding-box normalization:**
   Parse `Shape` / `IndexedFaceSet` + `diffuseColor` from KiCad `.wrl` and scale by `(expected_width_mm * S) / raw_width` so 3D components and crimp-housed wires align 1:1 with KiCad pads.
3. **Always export `.glb` + `.stl` and visually inspect PNGs:**
   Read rendered PNGs with `read_file` before presenting them to the user.
