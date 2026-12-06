---
name: robotics-orchestrator
description: End-to-end robotics engineering orchestrator coordinating mechanical CAD, KiCad PCB design, ESP32/ROS2 firmware, simulation, and verification gates.
---

# Robotics Orchestrator

Coordinate multi-disciplinary robotics builds in `~/Robotics-Lab/` using the standard pipeline:
`REQUIREMENTS -> MECHANICAL/CAD -> ELECTRONICS/PCB -> FIRMWARE -> SIMULATION -> VERIFY -> ARCHIFY`

## Delegation Map
- **3D Mechanical & Renders:** `cad-engineering` (OpenSCAD, Blender 5.0 EEVEE, F3D)
- **Schematics & PCBs:** `pcb-engineering` (KiCad 10.0.8 CLI, DRC, VRML export)
- **Firmware & Control:** `embedded-engineering` (PlatformIO, ESP32 C++, PID, kinematics)
- **Physics & Autonomy:** `robot-simulation` & `ros2-engineering`
- **Final Gate:** `engineering-validation` (tests, DRC, visual inspection, `archify`)

## Completion Criteria
A robotics project is complete only when:
1. Firmware/kinematics tests pass (`g++` / `pio test`).
2. Simulation tests pass collision-free (`python3 -m unittest`).
3. Every `.kicad_pcb` passes `kicad-cli pcb drc` (`0` real violations, `0` unconnected).
4. `.archify/architecture.html` is rendered and passes `archify check`.
