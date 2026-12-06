---
name: robot-simulation
description: Lightweight 2D/3D robot kinematics, sensor raycasting, and Webots/MuJoCo simulation tuned for 8 GB RAM laptops.
---

# Robot Simulation

## Hardware-Aware Rules (8 GB RAM)
- Prefer lightweight Python 2D physics + multi-ray sensor cones, **MuJoCo 4.0** (`~/Robotics-Lab/.venv`), or **Webots** with simple worlds.
- Avoid running full Gazebo / Isaac Sim alongside Blender and KiCad.

## Simulation Design
1. Model realistic sensor beamwidths (e.g., 3-ray `±20°` cone for HC-SR04 ultrasonic sensors, not zero-width rays).
2. Validate rigid-body dynamics (pitch stability `< 2°`, steady-state velocity, differential turn rate, and CoG balance) in **MuJoCo** before hardware assembly.
3. Enforce exact collision accounting (`collisions == 0` over 300+ steps) in `tests/test_rover.py`.
4. Keep telemetry JSON identical to the ESP32 serial format so the web dashboard works with both simulated and real hardware.
