---
name: embedded-engineering
description: PlatformIO and ESP32/STM32 C++ embedded firmware with hardware-agnostic kinematics, PID loops, and native unit tests.
---

# Embedded Engineering

## Toolchain
- **PlatformIO:** `~/.local/bin/pio`
- **Native C++ Tests:** `g++ -std=c++17 -O2`

## Mandatory Rules
1. **Separate pure control math from Arduino HAL:**
   Keep kinematics, PID controllers, and state machines in header-only/pure C++ (`include/*.h`) guarded by `#ifdef ARDUINO` in `src/main.cpp` so they can be unit-tested natively with `g++` or `pio test -e native`.
2. **Clamp actuators & fail safe:**
   Saturate wheel speeds to `max_wheel_mps`, clamp PID integrals/outputs, and enforce `EMERGENCY_STOP` below `stop_dist_m`.
3. **Structured telemetry:**
   Emit newline-delimited JSON over `Serial` (`115200` baud) matching the Python simulator schema.
