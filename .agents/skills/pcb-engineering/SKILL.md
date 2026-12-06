---
name: pcb-engineering
description: KiCad 10 PCB design, automated DRC verification, and 3D VRML export for robotics electronics.
---

# PCB Engineering (KiCad 10.0.8)

## Toolchain
- **Binary:** `~/.local/bin/kicad-cli` (wraps `/home/bezaleelpaul/Downloads/kicad-10.0.8-x86_64.AppImage kicad-cli`)
- **Desktop GUI:** `~/.local/bin/pcbnew` / `~/.local/bin/kicad`

## Mandatory Rules
1. **Run DRC on every board before exporting:**
   ```bash
   kicad-cli pcb drc --format json <board.kicad_pcb> -o /tmp/drc.json
   ```
   Require `0` electrical/clearance/crossing/silkscreen violations and `0` unconnected items.
2. **Route power & ground cleanly:** Put signal buses on `F.Cu`, ground (`GND`) and secondary rails on `B.Cu` with `0.8 mm` vias, and keep silkscreen (`F.SilkS`) clear of solder mask openings.
3. **Export VRML (`.wrl`) for Blender — NOT `.glb`:**
   `kicad-cli pcb export glb` omits copper traces, pads, and silkscreen. Always use:
   ```bash
   kicad-cli pcb export vrml --units mm <board.kicad_pcb> -o <board.wrl>
   ```
   And use `kicad-cli pcb export gerbers` + `drill` for manufacturing.
