# Robotics Build & Verify Workflow

Run this end-to-end verification sequence for any project in `~/Robotics-Lab/projects/<project>/`:

1. **Firmware Unit Tests:**
   ```bash
   g++ -std=c++17 -O2 firmware/test/test_kinematics.cpp -o /tmp/test_kin && /tmp/test_kin && rm -f /tmp/test_kin
   ```
2. **Simulation & Telemetry Tests:**
   ```bash
   python3 -m unittest discover -s tests -v
   ```
3. **KiCad 10 DRC & VRML Export:**
   ```bash
   for f in electronics/*.kicad_pcb; do
     kicad-cli pcb drc --format json "$f" -o /tmp/drc.json
     kicad-cli pcb export vrml --units mm "$f" -o "cad/kicad_$(basename "$f" .kicad_pcb).wrl"
   done
   ```
4. **Blender EEVEE Render & GLB Export:**
   ```bash
   blender --background --python cad/render_pcb_closeup.py
   ```
5. **Archify Diagram Check:**
   ```bash
   archify render architecture .archify/architecture.json .archify/architecture.html --quality showcase
   archify check .archify/architecture.html
   ```
