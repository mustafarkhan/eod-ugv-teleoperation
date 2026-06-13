import { describe, expect, it } from "vitest";
import { DEFAULT_DRIVE, isErrorMessage, isTelemetryMessage } from "../types/telemetry";

describe("protocol type guards", () => {
  it("recognizes telemetry messages", () => {
    expect(
      isTelemetryMessage({
        type: "telemetry",
        protocol_version: "1.0.0",
        timestamp: 1,
        speed: { linear: 0, angular: 0 },
        orientation: { pitch: 0, roll: 0 },
        battery: 100,
        motors: { left: 0, right: 0 },
        servos: { shoulder: 90, elbow: 45, gripper: 30 },
        motor_temps: { left: 35, right: 35 },
        estop_active: false,
        command_age_ms: 0,
        last_seq: 0,
      }),
    ).toBe(true);
  });

  it("rejects invalid telemetry", () => {
    expect(isTelemetryMessage({ type: "drive" })).toBe(false);
    expect(isTelemetryMessage(null)).toBe(false);
  });

  it("recognizes error messages", () => {
    expect(isErrorMessage({ type: "error", message: "bad cmd" })).toBe(true);
  });

  it("DEFAULT_DRIVE is a safe stop command", () => {
    expect(DEFAULT_DRIVE.linear).toBe(0);
    expect(DEFAULT_DRIVE.angular).toBe(0);
    expect(DEFAULT_DRIVE.estop).toBe(false);
  });
});
