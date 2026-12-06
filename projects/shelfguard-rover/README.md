# ShelfGuard Rover — Autonomous Micro-Patrol & Telemetry Robot

A compact, low-cost (~$58 BOM) autonomous differential-drive patrol robot designed for small warehouses, server closets, and lab benches. It combines ESP32 motor/sensor control, 3D-printable parametric CAD, a physics-based Python simulator, and a live browser telemetry dashboard.

## Product Architecture

- **Firmware (`firmware/`)**: PlatformIO ESP32 C++ controller with differential-drive kinematics, PID velocity loop, and obstacle-avoidance state machine (`PATROL`, `AVOID_TURN`, `EMERGENCY_STOP`).
- **Mechanical (`cad/`)**: Parametric OpenSCAD 3D-printable chassis, ultrasonic sensor mount, and motor brackets.
- **Simulation (`simulation/`)**: Pure-Python 2D differential-drive physics & ultrasonic raycast simulator for validating control laws before flashing hardware.
- **Telemetry Dashboard (`app/`)**: Zero-dependency Python HTTP + SSE/JSON telemetry server and browser UI.
- **Tests (`tests/`)**: Automated unit and integration tests for kinematics, PID stability, and collision-free navigation.

## Bill of Materials (Target Retail Product)

| Component | Qty | Est. Cost (USD) |
|---|---:|---:|
| ESP32-WROOM-32 DevKit | 1 | $6.50 |
| TB6612FNG Dual Motor Driver | 1 | $3.50 |
| N20 Micro Metal Gearmotors + Wheels | 2 | $14.00 |
| HC-SR04 / VL53L0X Distance Sensor | 1 | $3.00 |
| BME280 Temp/Humidity/Pressure Sensor | 1 | $4.50 |
| 2S Li-Ion Battery Pack + BMS + Buck 5V | 1 | $14.50 |
| 3D-Printed PETG Chassis + Fasteners | 1 | $12.00 |
| **Total Prototype BOM** | | **$58.00** |

## Quick Start

```bash
# Run automated test suite
python3 -m unittest discover -s tests -v

# Run 2D simulation + live web dashboard (http://127.0.0.1:8080)
python3 app/server.py
```
