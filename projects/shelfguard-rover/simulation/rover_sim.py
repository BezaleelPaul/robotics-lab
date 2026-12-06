"""ShelfGuard Rover 2D differential-drive physics & ultrasonic raycast simulator."""

from dataclasses import dataclass, field
import math
from typing import List, Tuple


@dataclass
class Obstacle:
    x: float
    y: float
    radius: float


@dataclass
class RoverConfig:
    wheel_base_m: float = 0.14
    rover_radius_m: float = 0.09
    max_wheel_mps: float = 0.60
    stop_dist_m: float = 0.15
    avoid_dist_m: float = 0.38
    sensor_max_m: float = 2.0
    arena_half_m: float = 1.5


@dataclass
class RoverState:
    x: float = 0.0
    y: float = 0.0
    theta: float = 0.0
    v_left: float = 0.0
    v_right: float = 0.0
    front_dist_m: float = 2.0
    mode: str = "PATROL"
    battery_pct: float = 100.0
    temp_c: float = 24.5
    collisions: int = 0
    trail: List[Tuple[float, float]] = field(default_factory=list)


class RoverSimulator:
    def __init__(self, config: RoverConfig | None = None, obstacles: List[Obstacle] | None = None):
        self.cfg = config or RoverConfig()
        self.obstacles = obstacles if obstacles is not None else [
            Obstacle(0.65, 0.10, 0.14),
            Obstacle(-0.45, 0.55, 0.16),
            Obstacle(0.20, -0.60, 0.15),
        ]
        self.state = RoverState()
        self.state.trail.append((self.state.x, self.state.y))

    def _cast_ray(self, angle: float) -> float:
        dx = math.cos(angle)
        dy = math.sin(angle)
        min_d = self.cfg.sensor_max_m

        lim = self.cfg.arena_half_m
        if abs(dx) > 1e-6:
            tx = ((lim if dx > 0 else -lim) - self.state.x) / dx
            if tx > 0:
                min_d = min(min_d, tx)
        if abs(dy) > 1e-6:
            ty = ((lim if dy > 0 else -lim) - self.state.y) / dy
            if ty > 0:
                min_d = min(min_d, ty)

        for obs in self.obstacles:
            ox = obs.x - self.state.x
            oy = obs.y - self.state.y
            proj = ox * dx + oy * dy
            if proj < 0:
                continue
            perp2 = (ox * ox + oy * oy) - proj * proj
            r2 = (obs.radius + self.cfg.rover_radius_m) ** 2
            if perp2 <= r2:
                hit_d = proj - math.sqrt(max(0.0, r2 - perp2))
                if hit_d > 0:
                    min_d = min(min_d, hit_d)

        return max(0.0, min_d - self.cfg.rover_radius_m)

    def measure_front_distance(self) -> float:
        """Simulate HC-SR04 40-degree ultrasonic cone using 3 rays."""
        return min(
            self._cast_ray(self.state.theta + offset)
            for offset in (-0.35, 0.0, 0.35)
        )

    def _twist_to_wheels(self, v_mps: float, w_radps: float) -> Tuple[float, float]:
        half_b = self.cfg.wheel_base_m * 0.5
        vl = v_mps - w_radps * half_b
        vr = v_mps + w_radps * half_b
        peak = max(abs(vl), abs(vr))
        if peak > self.cfg.max_wheel_mps and peak > 0:
            s = self.cfg.max_wheel_mps / peak
            vl *= s
            vr *= s
        return vl, vr

    def step(self, dt_s: float = 0.05) -> RoverState:
        dist = self.measure_front_distance()
        self.state.front_dist_m = dist

        if dist <= self.cfg.stop_dist_m:
            self.state.mode = "EMERGENCY_STOP"
            v_cmd, w_cmd = -0.06, 2.2
        elif dist <= self.cfg.avoid_dist_m:
            self.state.mode = "AVOID_TURN"
            v_cmd, w_cmd = 0.0, 2.2
        else:
            self.state.mode = "PATROL"
            v_cmd, w_cmd = 0.28, 0.0

        vl, vr = self._twist_to_wheels(v_cmd, w_cmd)
        self.state.v_left = vl
        self.state.v_right = vr

        v = 0.5 * (vl + vr)
        w = (vr - vl) / self.cfg.wheel_base_m
        self.state.theta = (self.state.theta + w * dt_s + math.pi) % (2 * math.pi) - math.pi
        self.state.x += v * math.cos(self.state.theta) * dt_s
        self.state.y += v * math.sin(self.state.theta) * dt_s

        # Check collisions with obstacles or walls
        lim = self.cfg.arena_half_m - self.cfg.rover_radius_m
        if abs(self.state.x) > lim or abs(self.state.y) > lim:
            self.state.collisions += 1
            self.state.x = max(-lim, min(lim, self.state.x))
            self.state.y = max(-lim, min(lim, self.state.y))
        for obs in self.obstacles:
            if math.hypot(self.state.x - obs.x, self.state.y - obs.y) < (obs.radius + self.cfg.rover_radius_m * 0.6):
                self.state.collisions += 1

        self.state.battery_pct = max(0.0, self.state.battery_pct - 0.002 * dt_s)
        self.state.trail.append((round(self.state.x, 3), round(self.state.y, 3)))
        if len(self.state.trail) > 120:
            self.state.trail.pop(0)
        return self.state

    def to_dict(self) -> dict:
        return {
            "x": round(self.state.x, 3),
            "y": round(self.state.y, 3),
            "theta": round(self.state.theta, 3),
            "v_left": round(self.state.v_left, 3),
            "v_right": round(self.state.v_right, 3),
            "front_dist_m": round(self.state.front_dist_m, 3),
            "mode": self.state.mode,
            "battery_pct": round(self.state.battery_pct, 2),
            "temp_c": self.state.temp_c,
            "collisions": self.state.collisions,
            "trail": self.state.trail,
            "obstacles": [{"x": o.x, "y": o.y, "r": o.radius} for o in self.obstacles],
            "arena_half_m": self.cfg.arena_half_m,
        }
