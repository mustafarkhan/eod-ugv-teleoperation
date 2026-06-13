"""Instantiate the configured hardware backend."""

from __future__ import annotations

from app.config import get_settings
from app.hardware.base import RobotBackend
from app.hardware.mock_robot import MockRobot
from app.hardware.pi_backend import PiHardwareBackend


def create_robot_backend() -> RobotBackend:
    settings = get_settings()
    if settings.robot_backend.lower() == "pi":
        return PiHardwareBackend(settings=settings)
    return MockRobot()
