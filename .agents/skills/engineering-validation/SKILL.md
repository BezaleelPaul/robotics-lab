---
name: engineering-validation
description: Independent verification gate for robotics projects covering C++ tests, Python simulation, KiCad DRC, visual inspection, and Archify diagrams.
---

# Engineering Validation Gate

Never declare a robotics task complete until every applicable gate exits `0`:

1. **Firmware / Kinematics:** `g++ -std=c++17 -O2 firmware/test/*.cpp -o /tmp/t && /tmp/t`
2. **Simulation / API:** `python3 -m unittest discover -s tests -v`
3. **KiCad DRC:** `kicad-cli pcb drc --format json <board.kicad_pcb> -o /tmp/drc.json` → `0` electrical/clearance/crossing violations, `0` unconnected items.
4. **3D Visual Inspection:** Read every rendered PNG via `read_file` to verify zero grain, no clipped frames, and accurate alignment.
5. **Architecture Diagram:** `archify check .archify/architecture.html` → `status: "pass"`, `errors: 0`.
