# Robotics Lab — ShelfGuard Rover

Robotics engineering lab covering the full product path: firmware, parametric CAD, electronics, simulation, telemetry and a control app.

The flagship build is **ShelfGuard**, a compact autonomous differential-drive patrol robot for small warehouses, server closets and lab benches — designed to a ~$58 bill of materials.

## What is in here

| Area | Path | What it contains |
|---|---|---|
| Firmware | `projects/shelfguard-rover/firmware/` | PlatformIO ESP32 C++ controller: differential-drive kinematics, PID velocity loop, obstacle-avoidance state machine |
| Mechanical | `projects/shelfguard-rover/cad/` | Parametric OpenSCAD chassis, sensor mounts, motor brackets, FreeCAD assemblies and renders |
| Electronics | `projects/shelfguard-rover/cad/` | KiCad flight computer, motor driver, power distribution and CAN radio boards |
| Simulation | `projects/shelfguard-rover/simulation/` | Pure-Python 2D physics and ultrasonic raycast simulator for validating control laws before flashing hardware |
| Telemetry | `projects/shelfguard-rover/app/` | Zero-dependency Python HTTP + SSE server with a browser dashboard |
| Tests | `projects/shelfguard-rover/tests/` | Unit and integration tests for kinematics, PID stability and collision-free navigation |
| Engineering skills | `.agents/` | Reusable CAD, embedded, PCB, ROS 2, simulation and validation workflows used to build the project |

## Quick start

```bash
cd projects/shelfguard-rover
python3 -m unittest discover -s tests -v
python3 app/server.py          # dashboard at http://127.0.0.1:8080
```

Full hardware notes, bill of materials and firmware instructions live in the
[ShelfGuard project README](projects/shelfguard-rover/README.md).

## Design notes

- Control laws are validated in the Python simulator before firmware changes.
- The chassis is parametric: dimensions, sensor cutouts and standoffs are regenerated from source, not hand-edited meshes.
- Every board is DRC-clean and exported to 3D for mechanical fit checks.
