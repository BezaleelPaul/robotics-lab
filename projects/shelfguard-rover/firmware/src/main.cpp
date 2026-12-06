#ifdef ARDUINO
#include <Arduino.h>
#endif
#include "kinematics.h"

namespace {
constexpr int PIN_TRIG = 5;
constexpr int PIN_ECHO = 18;
constexpr int PIN_PWM_L = 25;
constexpr int PIN_PWM_R = 26;

shelfguard::RoverParams g_params;
shelfguard::PidController g_pid_l(1.2, 0.4, 0.05, -255.0, 255.0);
shelfguard::PidController g_pid_r(1.2, 0.4, 0.05, -255.0, 255.0);
} // namespace

#ifdef ARDUINO
float read_ultrasonic_m() {
    digitalWrite(PIN_TRIG, LOW);
    delayMicroseconds(2);
    digitalWrite(PIN_TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(PIN_TRIG, LOW);
    long duration_us = pulseIn(PIN_ECHO, HIGH, 25000);
    if (duration_us <= 0) return 2.0f;
    return (duration_us * 0.000343f) * 0.5f;
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_TRIG, OUTPUT);
    pinMode(PIN_ECHO, INPUT);
    pinMode(PIN_PWM_L, OUTPUT);
    pinMode(PIN_PWM_R, OUTPUT);
}

void loop() {
    double dist_m = read_ultrasonic_m();
    auto state = shelfguard::evaluate_patrol_state(dist_m, g_params);

    double v_cmd = 0.28;
    double w_cmd = 0.0;
    if (state == shelfguard::PatrolState::EMERGENCY_STOP) {
        v_cmd = 0.0;
        w_cmd = 0.0;
    } else if (state == shelfguard::PatrolState::AVOID_TURN) {
        v_cmd = 0.08;
        w_cmd = 1.4;
    }

    auto wheels = shelfguard::twist_to_wheels(v_cmd, w_cmd, g_params);
    int pwm_l = static_cast<int>(g_pid_l.step(wheels.left_mps, wheels.left_mps * 0.9, 0.05) * 255.0);
    int pwm_r = static_cast<int>(g_pid_r.step(wheels.right_mps, wheels.right_mps * 0.9, 0.05) * 255.0);

    analogWrite(PIN_PWM_L, constrain(abs(pwm_l), 0, 255));
    analogWrite(PIN_PWM_R, constrain(abs(pwm_r), 0, 255));

    Serial.printf("{\"dist_m\":%.3f,\"state\":%d,\"v_l\":%.3f,\"v_r\":%.3f}\n",
                  dist_m, static_cast<int>(state), wheels.left_mps, wheels.right_mps);
    delay(50);
}
#endif
