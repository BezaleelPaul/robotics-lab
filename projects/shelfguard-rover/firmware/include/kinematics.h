#pragma once
#include <algorithm>
#include <cmath>

namespace shelfguard {

struct WheelSpeeds {
    double left_mps;
    double right_mps;
};

struct RoverParams {
    double wheel_base_m = 0.14;      // 140 mm track width
    double max_wheel_mps = 0.60;     // 0.60 m/s max wheel speed
    double stop_dist_m = 0.15;       // Emergency stop threshold
    double avoid_dist_m = 0.35;      // Obstacle avoidance threshold
};

enum class PatrolState {
    PATROL,
    AVOID_TURN,
    EMERGENCY_STOP
};

inline WheelSpeeds twist_to_wheels(double linear_mps, double angular_radps, const RoverParams& params) {
    double half_b = params.wheel_base_m * 0.5;
    double v_l = linear_mps - angular_radps * half_b;
    double v_r = linear_mps + angular_radps * half_b;

    double peak = std::max(std::abs(v_l), std::abs(v_r));
    if (peak > params.max_wheel_mps && peak > 0.0) {
        double scale = params.max_wheel_mps / peak;
        v_l *= scale;
        v_r *= scale;
    }
    return {v_l, v_r};
}

inline PatrolState evaluate_patrol_state(double front_dist_m, const RoverParams& params) {
    if (front_dist_m <= params.stop_dist_m) {
        return PatrolState::EMERGENCY_STOP;
    }
    if (front_dist_m <= params.avoid_dist_m) {
        return PatrolState::AVOID_TURN;
    }
    return PatrolState::PATROL;
}

class PidController {
public:
    PidController(double kp, double ki, double kd, double out_min, double out_max)
        : kp_(kp), ki_(ki), kd_(kd), out_min_(out_min), out_max_(out_max) {}

    double step(double setpoint, double measured, double dt_s) {
        if (dt_s <= 0.0) return 0.0;
        double err = setpoint - measured;
        integral_ += err * dt_s;
        double deriv = (err - prev_err_) / dt_s;
        prev_err_ = err;
        double raw = kp_ * err + ki_ * integral_ + kd_ * deriv;
        return std::clamp(raw, out_min_, out_max_);
    }

    void reset() {
        integral_ = 0.0;
        prev_err_ = 0.0;
    }

private:
    double kp_, ki_, kd_, out_min_, out_max_;
    double integral_ = 0.0;
    double prev_err_ = 0.0;
};

} // namespace shelfguard
