"""Simulated motor, servo, and sensor drivers for dev / HIL."""

from __future__ import annotations


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


class MockMotorDriver:
    def __init__(self) -> None:
        self._left = 0.0
        self._right = 0.0
        self._left_temp = 35.0
        self._right_temp = 35.0

    def set_pwm(self, left: float, right: float) -> None:
        self._left = _clamp(left, 0, 100)
        self._right = _clamp(right, 0, 100)

    def stop(self) -> None:
        self._left = 0.0
        self._right = 0.0

    def read_pwm(self) -> tuple[float, float]:
        return self._left, self._right

    def read_temps(self) -> tuple[float, float]:
        return self._left_temp, self._right_temp

    def tick(self, dt: float) -> None:
        load = (abs(self._left) + abs(self._right)) / 200
        ambient = 25.0
        target = ambient + load * 30
        self._left_temp += (target - self._left_temp) * 0.05
        self._right_temp += (target - self._right_temp) * 0.05


class MockServoDriver:
    def __init__(self) -> None:
        self._shoulder = 90.0
        self._elbow = 45.0
        self._gripper = 30.0

    def step(self, shoulder_rate: float, elbow_rate: float, gripper_rate: float, dt: float) -> None:
        self._shoulder = _clamp(self._shoulder + shoulder_rate * 60 * dt, 0, 180)
        self._elbow = _clamp(self._elbow + elbow_rate * 60 * dt, 0, 135)
        self._gripper = _clamp(self._gripper + gripper_rate * 40 * dt, 0, 90)

    def read_angles(self) -> tuple[float, float, float]:
        return self._shoulder, self._elbow, self._gripper

    def reset(self) -> None:
        self._shoulder = 90.0
        self._elbow = 45.0
        self._gripper = 30.0


class MockSensorSuite:
    def __init__(self) -> None:
        self._battery = 100.0
        self._pitch = 0.0
        self._roll = 0.0
        self._battery_drain_per_sec = 0.02

    def read_battery_percent(self) -> float:
        return self._battery

    def read_orientation(self) -> tuple[float, float]:
        return self._pitch, self._roll

    def tick(self, motor_load: float, dt: float) -> None:
        self._battery = max(0.0, self._battery - self._battery_drain_per_sec * motor_load * dt)
        self._pitch *= 0.95
        self._roll *= 0.95

    def apply_motion(self, linear: float, angular: float, dt: float) -> None:
        self._pitch = _clamp(self._pitch + linear * 3 * dt, -15, 15)
        self._roll = _clamp(self._roll + angular * 4 * dt, -12, 12)
