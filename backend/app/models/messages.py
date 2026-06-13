from typing import Literal

from pydantic import BaseModel, Field

PROTOCOL_VERSION = "1.0.0"


class ArmCommand(BaseModel):
    shoulder: float = Field(0.0, ge=-1.0, le=1.0)
    elbow: float = Field(0.0, ge=-1.0, le=1.0)
    gripper: float = Field(0.0, ge=-1.0, le=1.0)


class DriveCommand(BaseModel):
    type: Literal["drive"] = "drive"
    linear: float = Field(0.0, ge=-1.0, le=1.0)
    angular: float = Field(0.0, ge=-1.0, le=1.0)
    arm: ArmCommand = Field(default_factory=ArmCommand)
    seq: int = Field(0, ge=0)
    client_ts: float | None = None
    estop: bool = False
    estop_reset: bool = False


class SpeedState(BaseModel):
    linear: float
    angular: float


class OrientationState(BaseModel):
    pitch: float
    roll: float


class MotorState(BaseModel):
    left: float
    right: float


class ServoState(BaseModel):
    shoulder: float
    elbow: float
    gripper: float


class MotorTemps(BaseModel):
    left: float
    right: float


class TelemetryMessage(BaseModel):
    type: Literal["telemetry"] = "telemetry"
    protocol_version: str = PROTOCOL_VERSION
    timestamp: float
    speed: SpeedState
    orientation: OrientationState
    battery: float
    motors: MotorState
    servos: ServoState
    motor_temps: MotorTemps
    estop_active: bool = False
    command_age_ms: float = 0.0
    last_seq: int = 0


class ErrorMessage(BaseModel):
    type: Literal["error"] = "error"
    message: str
