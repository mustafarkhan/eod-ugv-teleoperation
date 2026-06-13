"""Hardware abstraction layer — simulates motor and servo dynamics without physical hardware."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from app.models.messages import DriveCommand, PROTOCOL_VERSION, TelemetryMessage


@dataclass
class MockRobot:
    """Simulates differential-drive chassis and 3-DOF manipulator arm."""

    linear_velocity: float = 0.0
    angular_velocity: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    battery: float = 100.0

    left_motor: float = 0.0
    right_motor: float = 0.0
    left_temp: float = 35.0
    right_temp: float = 35.0

    shoulder: float = 90.0
    elbow: float = 45.0
    gripper: float = 30.0

    estop_active: bool = False
    last_seq: int = 0
    command_age_ms: float = 0.0

    _last_update: float = field(default_factory=time.monotonic)

    max_linear: float = 1.2
    max_angular: float = 1.5
    accel: float = 2.5
    battery_drain_per_sec: float = 0.02

    def apply_command(self, cmd: DriveCommand) -> None:
        self.last_seq = cmd.seq
        self.estop_active = cmd.estop

        if cmd.estop:
            self._stop_motion()
            return

        target_linear = cmd.linear * self.max_linear
        target_angular = cmd.angular * self.max_angular

        dt = self._elapsed()
        self.linear_velocity = self._ramp(self.linear_velocity, target_linear, dt)
        self.angular_velocity = self._ramp(self.angular_velocity, target_angular, dt)

        base = (self.linear_velocity / self.max_linear) * 50
        turn = (self.angular_velocity / self.max_angular) * 50
        self.left_motor = _clamp(base - turn, 0, 100)
        self.right_motor = _clamp(base + turn, 0, 100)

        self.shoulder = _clamp(self.shoulder + cmd.arm.shoulder * 60 * dt, 0, 180)
        self.elbow = _clamp(self.elbow + cmd.arm.elbow * 60 * dt, 0, 135)
        self.gripper = _clamp(self.gripper + cmd.arm.gripper * 40 * dt, 0, 90)

        self.pitch = _clamp(self.pitch + self.linear_velocity * 3 * dt, -15, 15)
        self.roll = _clamp(self.roll + self.angular_velocity * 4 * dt, -12, 12)

        load = (abs(self.left_motor) + abs(self.right_motor)) / 200
        ambient = 25.0
        self.left_temp += (ambient + load * 30 - self.left_temp) * 0.05
        self.right_temp += (ambient + load * 30 - self.right_temp) * 0.05

        throttle = (abs(self.left_motor) + abs(self.right_motor)) / 200
        self.battery = max(0.0, self.battery - self.battery_drain_per_sec * throttle * dt)

        if cmd.linear == 0 and cmd.angular == 0:
            self.pitch *= 0.95
            self.roll *= 0.95

    def set_command_age_ms(self, age_ms: float) -> None:
        self.command_age_ms = age_ms

    def get_telemetry(self) -> TelemetryMessage:
        return TelemetryMessage(
            timestamp=time.time(),
            speed={"linear": round(self.linear_velocity, 3), "angular": round(self.angular_velocity, 3)},
            orientation={"pitch": round(self.pitch, 2), "roll": round(self.roll, 2)},
            battery=round(self.battery, 1),
            motors={"left": round(self.left_motor, 1), "right": round(self.right_motor, 1)},
            servos={
                "shoulder": round(self.shoulder, 1),
                "elbow": round(self.elbow, 1),
                "gripper": round(self.gripper, 1),
            },
            motor_temps={"left": round(self.left_temp, 1), "right": round(self.right_temp, 1)},
            estop_active=self.estop_active,
            command_age_ms=round(self.command_age_ms, 1),
            last_seq=self.last_seq,
            protocol_version=PROTOCOL_VERSION,
        )

    def reset(self) -> None:
        self._stop_motion()
        self.estop_active = False
        self.last_seq = 0
        self.command_age_ms = 0.0

    def _stop_motion(self) -> None:
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0
        self.left_motor = 0.0
        self.right_motor = 0.0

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


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))
