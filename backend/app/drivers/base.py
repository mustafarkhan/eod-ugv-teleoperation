"""Low-level actuator and sensor driver protocols."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class MotorDriver(Protocol):
    """Differential-drive motor controller (L298N / TB6612 style)."""

    def set_pwm(self, left: float, right: float) -> None:
        """Set left/right duty cycle 0–100 %."""
        ...

    def stop(self) -> None: ...

    def read_pwm(self) -> tuple[float, float]: ...

    def read_temps(self) -> tuple[float, float]: ...


@runtime_checkable
class ServoDriver(Protocol):
    """3-DOF manipulator arm."""

    def step(self, shoulder_rate: float, elbow_rate: float, gripper_rate: float, dt: float) -> None:
        """Integrate joint rates (-1..1) over dt seconds."""
        ...

    def read_angles(self) -> tuple[float, float, float]: ...

    def reset(self) -> None: ...


@runtime_checkable
class SensorSuite(Protocol):
    """Battery, IMU, and environmental sensors."""

    def read_battery_percent(self) -> float: ...

    def read_orientation(self) -> tuple[float, float]:
        """Returns (pitch, roll) in degrees."""
        ...

    def tick(self, motor_load: float, dt: float) -> None:
        """Advance simulation / poll sensors."""
        ...
