"""Driver factory — selects mock or GPIO implementations."""

from __future__ import annotations

import logging

from app.config import Settings, get_settings
from app.drivers.base import MotorDriver, SensorSuite, ServoDriver
from app.drivers.mock import MockMotorDriver, MockSensorSuite, MockServoDriver

logger = logging.getLogger(__name__)


class DriverBundle:
    def __init__(self, motor: MotorDriver, servo: ServoDriver, sensors: SensorSuite) -> None:
        self.motor = motor
        self.servo = servo
        self.sensors = sensors


def create_drivers(settings: Settings | None = None) -> DriverBundle:
    settings = settings or get_settings()
    mode = settings.driver_mode.lower()

    if mode == "gpio":
        try:
            from app.drivers.gpio import GpioMotorDriver, GpioServoDriver

            logger.info("Using GPIO motor/servo drivers")
            return DriverBundle(
                motor=GpioMotorDriver(settings),
                servo=GpioServoDriver(settings),
                sensors=MockSensorSuite(),
            )
        except RuntimeError as exc:
            logger.error("GPIO driver init failed (%s) — falling back to mock", exc)

    logger.info("Using mock motor/servo/sensor drivers")
    return DriverBundle(
        motor=MockMotorDriver(),
        servo=MockServoDriver(),
        sensors=MockSensorSuite(),
    )
