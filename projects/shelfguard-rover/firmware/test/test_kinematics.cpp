#include "../include/kinematics.h"
#include <cassert>
#include <cmath>
#include <iostream>

int main() {
    shelfguard::RoverParams params;

    // 1. Straight motion gives equal wheel speeds
    auto straight = shelfguard::twist_to_wheels(0.30, 0.0, params);
    assert(std::abs(straight.left_mps - 0.30) < 1e-6);
    assert(std::abs(straight.right_mps - 0.30) < 1e-6);

    // 2. Pure rotation gives opposite wheel speeds
    auto spin = shelfguard::twist_to_wheels(0.0, 2.0, params);
    assert(std::abs(spin.left_mps + spin.right_mps) < 1e-6);
    assert(spin.right_mps > 0.0);

    // 3. Saturation clamps peak wheel speed to max_wheel_mps
    auto fast = shelfguard::twist_to_wheels(1.5, 0.0, params);
    assert(std::abs(fast.left_mps - params.max_wheel_mps) < 1e-6);
    assert(std::abs(fast.right_mps - params.max_wheel_mps) < 1e-6);

    // 4. Patrol state thresholds
    assert(shelfguard::evaluate_patrol_state(0.10, params) == shelfguard::PatrolState::EMERGENCY_STOP);
    assert(shelfguard::evaluate_patrol_state(0.25, params) == shelfguard::PatrolState::AVOID_TURN);
    assert(shelfguard::evaluate_patrol_state(0.80, params) == shelfguard::PatrolState::PATROL);

    // 5. PID convergence on a first-order motor plant
    shelfguard::PidController pid(2.0, 4.0, 0.01, -10.0, 10.0);
    double v = 0.0;
    for (int i = 0; i < 120; ++i) {
        double u = pid.step(0.4, v, 0.05);
        v = v * 0.85 + u * 0.05;
    }
    assert(std::abs(v - 0.4) < 0.02);

    std::cout << "All C++ kinematics & PID tests passed!\n";
    return 0;
}
