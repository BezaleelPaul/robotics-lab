"""Real rigid-body physics, structural mechanics, motor torque & MuJoCo 3D simulation for ShelfGuard Rover v1 vs v2."""

import math
from pathlib import Path
import json
import mujoco
import numpy as np


def compute_cog(components: list[tuple[str, float, float, float, float]]) -> tuple[float, tuple[float, float, float]]:
    """Compute total mass (kg) and Center of Gravity (mm) from (name, mass_g, x, y, z)."""
    total_g = sum(c[1] for c in components)
    cx = sum(c[1] * c[2] for c in components) / total_g
    cy = sum(c[1] * c[3] for c in components) / total_g
    cz = sum(c[1] * c[4] for c in components) / total_g
    return total_g / 1000.0, (cx, cy, cz)


def analyze_mechanics():
    # Component mass budget: (name, mass_g, x_mm, y_mm, z_mm)
    v1_parts = [
        ("Chassis_PETG_4mm", 82.0, 0.0, 0.0, 24.0),
        ("Battery_2S_LiIon", 98.0, -48.0, 0.0, 35.5),  # Far rear in v1
        ("ESP32_DevKit", 14.0, 0.0, 0.0, 37.0),
        ("TB6612_Driver", 6.0, 38.0, 0.0, 29.0),
        ("N20_Motors_x2", 42.0, -20.0, 0.0, 27.0),
        ("Wheels_x2", 48.0, -20.0, 0.0, 27.0),
        ("HCSR04_Sensor", 10.0, 79.0, 0.0, 36.0),
        ("Caster_Hardware", 24.0, 58.0, 0.0, 15.0),
    ]

    v2_parts = [
        ("Chassis_PETG_CF_Ribbed", 94.0, 0.0, 0.0, 25.0),
        ("Battery_2S_Central", 98.0, -4.0, 0.0, 35.5),   # Moved forward over drive axle / CoG
        ("ESP32_DevKit", 14.0, 26.0, 0.0, 37.0),         # Forward deck
        ("TB6612_Driver", 6.0, 48.0, 24.0, 30.0),        # Dedicated side boss
        ("N20_Motors_x2", 42.0, -18.0, 0.0, 27.0),
        ("Wheels_x2", 48.0, -18.0, 0.0, 27.0),
        ("HCSR04_Sensor", 10.0, 79.0, 0.0, 36.0),
        ("Caster_Hardware", 24.0, 58.0, 0.0, 15.0),
    ]

    m1, cog1 = compute_cog(v1_parts)
    m2, cog2 = compute_cog(v2_parts)

    # Axle at x=-18/-20 mm, front caster at x=+58 mm (wheelbase = 76 mm)
    # Normal force distribution between rear drive wheels and front caster
    wb_v1 = 58.0 - (-20.0)
    rear_pct_v1 = (58.0 - cog1[0]) / wb_v1 * 100.0
    wb_v2 = 58.0 - (-18.0)
    rear_pct_v2 = (58.0 - cog2[0]) / wb_v2 * 100.0

    # Structural bending stiffness (I = b*h^3/12): 4mm flat vs 4mm + 3mm perimeter ribs (effective h_eq ~ 6.2mm)
    # PETG E=2.1 GPa vs PETG-CF E=3.8 GPa
    stiffness_ratio = (3.8 / 2.1) * ((6.2 / 4.0) ** 3)

    # Motor torque & incline climb (wheel r = 0.027m, mu_roll = 0.03)
    g = 9.81
    r_w = 0.027
    incline_results = {}
    for deg in (0, 15, 25):
        rad = math.radians(deg)
        f_total = m2 * g * (math.sin(rad) + 0.03 * math.cos(rad))
        tau_per_wheel_nm = (f_total * 0.5) * r_w
        tau_kgcm = tau_per_wheel_nm * 10.1972
        incline_results[f"{deg}deg"] = {
            "total_force_N": round(f_total, 3),
            "torque_per_wheel_Nm": round(tau_per_wheel_nm, 4),
            "torque_per_wheel_kgcm": round(tau_kgcm, 3),
        }

    # Battery runtime (2S 18650 2500mAh @ 7.4V = 18.5 Wh; cruise power ~3.2W)
    runtime_h = (18.5 * 0.85) / 3.2

    return {
        "v1": {"mass_kg": round(m1, 3), "cog_mm": [round(v, 2) for v in cog1], "rear_axle_load_pct": round(rear_pct_v1, 1)},
        "v2": {"mass_kg": round(m2, 3), "cog_mm": [round(v, 2) for v in cog2], "rear_axle_load_pct": round(rear_pct_v2, 1)},
        "bending_stiffness_gain_x": round(stiffness_ratio, 2),
        "incline_dynamics_v2": incline_results,
        "estimated_runtime_hours": round(runtime_h, 2),
    }


def run_mujoco_sim() -> dict:
    """Simulate v2 differential-drive rover in MuJoCo 3D rigid-body physics."""
    xml = """
    <mujoco model="shelfguard_v2">
      <option timestep="0.001" gravity="0 0 -9.81"/>
      <worldbody>
        <geom name="floor" type="plane" size="5 5 0.1" friction="0.9 0.005 0.0001"/>
        <body name="chassis" pos="0 0 0.035">
          <freejoint/>
          <inertial pos="0.01 0 0" mass="0.288" diaginertia="0.0005 0.0008 0.0011"/>
          <geom type="box" size="0.08 0.06 0.004" rgba="0.1 0.45 0.7 1"/>
          <geom name="caster" type="sphere" pos="0.058 0 -0.025" size="0.010" friction="0.02 0.001 0.0001"/>
          <body name="wheel_left" pos="-0.018 0.068 -0.008">
            <joint name="j_left" type="hinge" axis="0 1 0" damping="0.0005"/>
            <inertial pos="0 0 0" mass="0.024" diaginertia="5e-5 5e-5 5e-5"/>
            <geom type="cylinder" fromto="0 -0.008 0 0 0.008 0" size="0.027" friction="1.1 0.005 0.0001"/>
          </body>
          <body name="wheel_right" pos="-0.018 -0.068 -0.008">
            <joint name="j_right" type="hinge" axis="0 1 0" damping="0.0005"/>
            <inertial pos="0 0 0" mass="0.024" diaginertia="5e-5 5e-5 5e-5"/>
            <geom type="cylinder" fromto="0 -0.008 0 0 0.008 0" size="0.027" friction="1.1 0.005 0.0001"/>
          </body>
        </body>
      </worldbody>
      <actuator>
        <velocity name="m_left" joint="j_left" kv="0.005"/>
        <velocity name="m_right" joint="j_right" kv="0.005"/>
      </actuator>
    </mujoco>
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)

    # Phase 1: Straight drive (target wheel omega = 11 rad/s -> ~0.30 m/s) for 2.0s
    data.ctrl[0] = 11.0
    data.ctrl[1] = 11.0
    max_pitch_deg = 0.0
    for _ in range(2000):
        mujoco.mj_step(model, data)
        qw, qx, qy, qz = data.qpos[3:7]
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, 2.0 * (qw * qy - qz * qx)))))
        max_pitch_deg = max(max_pitch_deg, abs(pitch))

    x_after_straight = float(data.qpos[0])
    vx_steady = float(data.qvel[0])

    # Phase 2: Differential turn in place for 1.0s
    data.ctrl[0] = -8.0
    data.ctrl[1] = 8.0
    for _ in range(1000):
        mujoco.mj_step(model, data)

    qw, qx, qy, qz = data.qpos[3:7]
    yaw_deg = math.degrees(math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz)))

    return {
        "mujoco_version": mujoco.__version__,
        "straight_distance_2s_m": round(x_after_straight, 3),
        "steady_linear_vel_mps": round(vx_steady, 3),
        "max_pitch_oscillation_deg": round(max_pitch_deg, 2),
        "yaw_after_1s_turn_deg": round(yaw_deg, 1),
    }


if __name__ == "__main__":
    report = {
        "mechanics_and_power": analyze_mechanics(),
        "mujoco_3d_simulation": run_mujoco_sim(),
    }
    out_path = Path(__file__).resolve().parent / "physics_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
