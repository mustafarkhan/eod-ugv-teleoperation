"""Manages robot state, command watchdog, and telemetry broadcast loop."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable

from app.hardware.base import RobotBackend
from app.hardware.factory import create_robot_backend
from app.models.messages import DriveCommand, TelemetryMessage

STOP = DriveCommand()


class RobotController:
    TELEMETRY_HZ = 20
    WATCHDOG_MS = 300

    def __init__(self, robot: RobotBackend | None = None) -> None:
        self._robot = robot or create_robot_backend()
        self._command = STOP
        self._last_command_mono = 0.0
        self._estop_latched = False
        self._lock = asyncio.Lock()
        self._running = False

    async def set_command(self, cmd: DriveCommand) -> None:
        async with self._lock:
            if cmd.estop:
                self._estop_latched = True
            elif cmd.estop_reset:
                self._estop_latched = False

            if self._estop_latched:
                self._command = DriveCommand(estop=True, seq=cmd.seq)
            else:
                self._command = cmd
            self._last_command_mono = time.monotonic()

    async def clear_command(self) -> None:
        async with self._lock:
            self._command = STOP
            self._last_command_mono = 0.0
            self._estop_latched = False
            self._robot.reset()

    def _effective_command(self) -> DriveCommand:
        if self._estop_latched:
            return DriveCommand(estop=True, seq=self._command.seq)

        age_ms = (time.monotonic() - self._last_command_mono) * 1000 if self._last_command_mono else float("inf")
        if self._last_command_mono == 0 or age_ms > self.WATCHDOG_MS:
            return STOP

        return self._command

    async def run_telemetry_loop(
        self, broadcast: Callable[[TelemetryMessage], Awaitable[None]]
    ) -> None:
        self._running = True
        interval = 1.0 / self.TELEMETRY_HZ
        while self._running:
            async with self._lock:
                cmd = self._effective_command()
                age_ms = (
                    (time.monotonic() - self._last_command_mono) * 1000
                    if self._last_command_mono
                    else 9999.0
                )
                self._robot.apply_command(cmd)
                if hasattr(self._robot, "set_command_age_ms"):
                    self._robot.set_command_age_ms(age_ms)  # type: ignore[attr-defined]
                telemetry = self._robot.get_telemetry()
            await broadcast(telemetry)
            await asyncio.sleep(interval)

    def stop(self) -> None:
        self._running = False
