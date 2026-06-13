"""Production robot backend — kinematics + GPIO/mock drivers."""

from __future__ import annotations

import logging
import time

from app.config import Settings, get_settings
from app.drivers.factory import DriverBundle, create_drivers
from app.hardware.kinematics import KinematicsEngine
from app.models.messages import DriveCommand, PROTOCOL_VERSION, TelemetryMessage

logger = logging.getLogger(__name__)


class PiHardwareBackend:
    """
    On-robot backend for Raspberry Pi.

    Translates WebSocket drive commands into motor PWM and servo signals
    via the driver layer. Uses mock drivers on dev machines; swap to
    DRIVER_MODE=gpio on the Pi.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        drivers: DriverBundle | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._drivers = drivers or create_drivers(self._settings)
        self._kinematics = KinematicsEngine.from_settings(self._settings)

        self._estop_active = False
        self._last_seq = 0
        self._command_age_ms = 0.0

        logger.info(
            "PiHardwareBackend ready (backend=%s driver_mode=%s)",
            self._settings.robot_backend,
            self._settings.driver_mode,
        )

    def apply_command(self, cmd: DriveCommand) -> None:
        self._last_seq = cmd.seq
        self._estop_active = cmd.estop

        if cmd.estop:
            self._kinematics.reset()
            self._drivers.motor.stop()
            return

        left, right, lin, ang, s_rate, e_rate, g_rate = self._kinematics.step(cmd)
        dt = self._kinematics.last_dt

        self._drivers.motor.set_pwm(left, right)
        self._drivers.servo.step(s_rate, e_rate, g_rate, dt)

        load = (abs(left) + abs(right)) / 200
        if hasattr(self._drivers.motor, "tick"):
            self._drivers.motor.tick(dt)  # type: ignore[attr-defined]
        if hasattr(self._drivers.sensors, "apply_motion"):
            self._drivers.sensors.apply_motion(lin, ang, dt)  # type: ignore[attr-defined]
        self._drivers.sensors.tick(load, dt)

    def set_command_age_ms(self, age_ms: float) -> None:
        self._command_age_ms = age_ms

    def get_telemetry(self) -> TelemetryMessage:
        left_pwm, right_pwm = self._drivers.motor.read_pwm()
        left_temp, right_temp = self._drivers.motor.read_temps()
        shoulder, elbow, gripper = self._drivers.servo.read_angles()
        pitch, roll = self._drivers.sensors.read_orientation()

        return TelemetryMessage(
            timestamp=time.time(),
            speed={
                "linear": round(self._kinematics.linear_velocity, 3),
                "angular": round(self._kinematics.angular_velocity, 3),
            },
            orientation={"pitch": round(pitch, 2), "roll": round(roll, 2)},
            battery=round(self._drivers.sensors.read_battery_percent(), 1),
            motors={"left": round(left_pwm, 1), "right": round(right_pwm, 1)},
            servos={
                "shoulder": round(shoulder, 1),
                "elbow": round(elbow, 1),
                "gripper": round(gripper, 1),
            },
            motor_temps={"left": round(left_temp, 1), "right": round(right_temp, 1)},
            estop_active=self._estop_active,
            command_age_ms=round(self._command_age_ms, 1),
            last_seq=self._last_seq,
            protocol_version=PROTOCOL_VERSION,
        )

    def reset(self) -> None:
        self._kinematics.reset()
        self._drivers.motor.stop()
        self._drivers.servo.reset()
        self._estop_active = False
        self._last_seq = 0
        self._command_age_ms = 0.0

    def shutdown(self) -> None:
        self.reset()
        motor = self._drivers.motor
        servo = self._drivers.servo
        if hasattr(motor, "close"):
            motor.close()  # type: ignore[attr-defined]
        if hasattr(servo, "close"):
            servo.close()  # type: ignore[attr-defined]
