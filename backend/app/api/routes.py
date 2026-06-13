"""REST API routes."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import get_settings
from app.state import connected_clients, controller

router = APIRouter(prefix="/api/v1")


@router.get("/status")
async def robot_status() -> dict:
    settings = get_settings()
    telem = controller._robot.get_telemetry()  # noqa: SLF001
    return {
        "backend": settings.robot_backend,
        "driver_mode": settings.driver_mode,
        "connected_clients": len(connected_clients),
        "watchdog_ms": settings.watchdog_ms,
        "telemetry_hz": settings.telemetry_hz,
        "estop_active": telem.estop_active,
        "battery": telem.battery,
        "speed": telem.speed.model_dump(),
        "motors": telem.motors.model_dump(),
    }


@router.get("/config")
async def robot_config() -> dict:
    settings = get_settings()
    return {
        "robot_backend": settings.robot_backend,
        "driver_mode": settings.driver_mode,
        "telemetry_hz": settings.telemetry_hz,
        "watchdog_ms": settings.watchdog_ms,
        "max_linear_mps": settings.max_linear_mps,
        "max_angular_rads": settings.max_angular_rads,
        "pin_map": {
            "motor_left_forward": settings.motor_left_forward,
            "motor_left_backward": settings.motor_left_backward,
            "motor_right_forward": settings.motor_right_forward,
            "motor_right_backward": settings.motor_right_backward,
            "motor_enable": settings.motor_enable,
            "servo_shoulder": settings.servo_shoulder,
            "servo_elbow": settings.servo_elbow,
            "servo_gripper": settings.servo_gripper,
        },
    }
