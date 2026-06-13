"""Hardware abstraction — swap MockRobot for PiHardwareBackend without changing the controller."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from app.models.messages import DriveCommand, TelemetryMessage


@runtime_checkable
class RobotBackend(Protocol):
    """Contract for real or simulated robot hardware."""

    def apply_command(self, cmd: DriveCommand) -> None: ...
    def get_telemetry(self) -> TelemetryMessage: ...
    def reset(self) -> None: ...
