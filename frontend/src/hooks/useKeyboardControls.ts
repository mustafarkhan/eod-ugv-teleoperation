import { useEffect, useRef } from "react";
import type { DriveCommand } from "../types/telemetry";
import { DEFAULT_DRIVE } from "../types/telemetry";

const DRIVE_KEYS = new Set(["w", "s", "a", "d"]);
const ARM_KEYS = new Set(["q", "e", "z", "x"]);

interface UseKeyboardControlsOptions {
  onCommand: (cmd: DriveCommand) => void;
  enabled: boolean;
}

export function useKeyboardControls({ onCommand, enabled }: UseKeyboardControlsOptions) {
  const keysRef = useRef(new Set<string>());
  const gripperToggleRef = useRef(false);

  useEffect(() => {
    if (!enabled) {
      gripperToggleRef.current = false;
      onCommand(DEFAULT_DRIVE);
      return;
    }

    const buildCommand = (): DriveCommand => {
      const keys = keysRef.current;
      let linear = 0;
      let angular = 0;
      let shoulder = 0;
      let elbow = 0;

      if (keys.has("w")) linear += 1;
      if (keys.has("s")) linear -= 1;
      if (keys.has("a")) angular += 1;
      if (keys.has("d")) angular -= 1;
      if (keys.has("q")) shoulder -= 1;
      if (keys.has("e")) shoulder += 1;
      if (keys.has("z")) elbow -= 1;
      if (keys.has("x")) elbow += 1;

      return {
        ...DEFAULT_DRIVE,
        linear,
        angular,
        arm: {
          shoulder,
          elbow,
          gripper: gripperToggleRef.current ? 1 : 0,
        },
      };
    };

    const onKeyDown = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase();
      if (key === " ") {
        e.preventDefault();
        gripperToggleRef.current = !gripperToggleRef.current;
        onCommand(buildCommand());
        return;
      }
      if (!DRIVE_KEYS.has(key) && !ARM_KEYS.has(key)) return;
      e.preventDefault();
      keysRef.current.add(key);
      onCommand(buildCommand());
    };

    const onKeyUp = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase();
      if (!DRIVE_KEYS.has(key) && !ARM_KEYS.has(key)) return;
      keysRef.current.delete(key);
      onCommand(buildCommand());
    };

    const onBlur = () => {
      keysRef.current.clear();
      onCommand(DEFAULT_DRIVE);
    };

    window.addEventListener("keydown", onKeyDown);
    window.addEventListener("keyup", onKeyUp);
    window.addEventListener("blur", onBlur);

    return () => {
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
      window.removeEventListener("blur", onBlur);
      onCommand(DEFAULT_DRIVE);
    };
  }, [enabled, onCommand]);
}
