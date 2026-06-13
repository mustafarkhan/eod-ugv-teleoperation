export const PROTOCOL_VERSION = "1.0.0";

export interface ArmCommand {
  shoulder: number;
  elbow: number;
  gripper: number;
}

export interface DriveCommand {
  type: "drive";
  linear: number;
  angular: number;
  arm: ArmCommand;
  seq: number;
  client_ts?: number;
  estop?: boolean;
  estop_reset?: boolean;
}

export interface SpeedState {
  linear: number;
  angular: number;
}

export interface OrientationState {
  pitch: number;
  roll: number;
}

export interface MotorState {
  left: number;
  right: number;
}

export interface ServoState {
  shoulder: number;
  elbow: number;
  gripper: number;
}

export interface MotorTemps {
  left: number;
  right: number;
}

export interface TelemetryMessage {
  type: "telemetry";
  protocol_version: string;
  timestamp: number;
  speed: SpeedState;
  orientation: OrientationState;
  battery: number;
  motors: MotorState;
  servos: ServoState;
  motor_temps: MotorTemps;
  estop_active: boolean;
  command_age_ms: number;
  last_seq: number;
}

export interface ErrorMessage {
  type: "error";
  message: string;
}

export type ServerMessage = TelemetryMessage | ErrorMessage;

export type ConnectionStatus = "connecting" | "connected" | "disconnected" | "error";

export interface LinkStats {
  telemetryHz: number;
  latencyMs: number;
  lastSeq: number;
}

export const DEFAULT_DRIVE: DriveCommand = {
  type: "drive",
  linear: 0,
  angular: 0,
  arm: { shoulder: 0, elbow: 0, gripper: 0 },
  seq: 0,
  estop: false,
};

export function isTelemetryMessage(msg: unknown): msg is TelemetryMessage {
  return (
    typeof msg === "object" &&
    msg !== null &&
    (msg as TelemetryMessage).type === "telemetry" &&
    typeof (msg as TelemetryMessage).timestamp === "number"
  );
}

export function isErrorMessage(msg: unknown): msg is ErrorMessage {
  return (
    typeof msg === "object" &&
    msg !== null &&
    (msg as ErrorMessage).type === "error" &&
    typeof (msg as ErrorMessage).message === "string"
  );
}
