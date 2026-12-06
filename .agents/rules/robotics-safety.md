# Robotics-Lab Global Rules

1. **Disk & Memory Guardrails (Latitude 5480 — 8 GB RAM, 55 GB `/`)**
   - Keep all virtual environments (`.venv`), AppImages, large datasets, and build artifacts on `/home` (`193 GB` free), never `/`.
   - Never run heavy simulators (Gazebo, Isaac Sim) simultaneously with Blender + KiCad + browser.

2. **Hardware & Safety Gate**
   - Never fabricate dimensions, pinouts, electrical ratings, or DRC/test results.
   - Require user approval before manufacturing PCBs, energizing circuits, or running moving hardware.

3. **Verification Gate**
   - Code changes must pass unit/simulation tests (`python3 -m unittest`, `g++` native tests).
   - KiCad boards must pass `kicad-cli pcb drc` with `0` electrical/clearance/crossing violations and `0` unconnected items.
   - 3D renders must be visually inspected (`read_file`) before sharing.
