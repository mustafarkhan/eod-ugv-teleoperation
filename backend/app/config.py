"""Application configuration — loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    log_level: str = "INFO"

    # Robot
    robot_backend: str = Field(default="mock", description="mock | pi")
    driver_mode: str = Field(default="mock", description="mock | gpio (Pi only)")

    # Control loop
    telemetry_hz: int = 20
    watchdog_ms: int = 300

    # Chassis kinematics
    max_linear_mps: float = 1.2
    max_angular_rads: float = 1.5
    chassis_accel: float = 2.5

    # GPIO pin map (BCM numbering) — EOD UGV reference wiring
    motor_left_forward: int = 17
    motor_left_backward: int = 18
    motor_right_forward: int = 22
    motor_right_backward: int = 23
    motor_enable: int = 27

    servo_shoulder: int = 12
    servo_elbow: int = 13
    servo_gripper: int = 19

    pwm_frequency: int = 1000

    # Sensor channels (mock values used when driver_mode=mock)
    battery_adc_channel: int = 0
    imu_i2c_address: int = 0x68

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
