"""Chassis kinematics — converts drive commands to wheel PWM and velocity state."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from app.config import Settings, get_settings
from app.models.messages import DriveCommand


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


@dataclass
class KinematicsEngine:
    linear_velocity: float = 0.0
    angular_velocity: float = 0.0
    last_dt: float = 0.05
    _last_update: float = field(default_factory=time.monotonic)

    max_linear: float = 1.2
    max_angular: float = 1.5
    accel: float = 2.5

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> KinematicsEngine:
        s = settings or get_settings()
        return cls(max_linear=s.max_linear_mps, max_angular=s.max_angular_rads, accel=s.chassis_accel)

    def reset(self) -> None:
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0

    def step(self, cmd: DriveCommand) -> tuple[float, float, float, float, float, float, float]:
        """Advance one tick. Returns left_pwm, right_pwm, lin_vel, ang_vel, s_rate, e_rate, g_rate."""
        dt = self._elapsed()
        self.last_dt = dt

        if cmd.estop:
            self.reset()
            return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0

        target_linear = cmd.linear * self.max_linear
        target_angular = cmd.angular * self.max_angular

        self.linear_velocity = self._ramp(self.linear_velocity, target_linear, dt)
        self.angular_velocity = self._ramp(self.angular_velocity, target_angular, dt)

        base = (self.linear_velocity / self.max_linear) * 50
        turn = (self.angular_velocity / self.max_angular) * 50
        left_pwm = _clamp(base - turn, -100, 100)
        right_pwm = _clamp(base + turn, -100, 100)

        return (
            left_pwm,
            right_pwm,
            self.linear_velocity,
            self.angular_velocity,
            cmd.arm.shoulder,
            cmd.arm.elbow,
            cmd.arm.gripper,
        )

    def _elapsed(self) -> float:
        now = time.monotonic()
        dt = min(now - self._last_update, 0.1)
        self._last_update = now
        return dt

    def _ramp(self, current: float, target: float, dt: float) -> float:
        delta = self.accel * dt
        if current < target:
            return min(current + delta, target)
        return max(current - delta, target)
