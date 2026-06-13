import { useCallback, useRef, useState } from "react";
import type { DriveCommand } from "../types/telemetry";
import { DEFAULT_DRIVE } from "../types/telemetry";

interface VirtualJoystickProps {
  onCommand: (cmd: DriveCommand) => void;
  enabled: boolean;
}

export function VirtualJoystick({ onCommand, enabled }: VirtualJoystickProps) {
  const padRef = useRef<HTMLDivElement>(null);
  const [knob, setKnob] = useState({ x: 0, y: 0 });
  const activeRef = useRef(false);

  const emit = useCallback(
    (x: number, y: number) => {
      if (!enabled) return;
      onCommand({
        ...DEFAULT_DRIVE,
        linear: -y,
        angular: x,
      });
    },
    [enabled, onCommand],
  );

  const updateFromPointer = useCallback(
    (clientX: number, clientY: number) => {
      const pad = padRef.current;
      if (!pad) return;
      const rect = pad.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const radius = rect.width / 2 - 20;

      let dx = clientX - cx;
      let dy = clientY - cy;
      const dist = Math.hypot(dx, dy);
      if (dist > radius) {
        dx = (dx / dist) * radius;
        dy = (dy / dist) * radius;
      }

      const x = dx / radius;
      const y = dy / radius;
      setKnob({ x: dx, y: dy });
      emit(x, y);
    },
    [emit],
  );

  const reset = useCallback(() => {
    setKnob({ x: 0, y: 0 });
    if (enabled) onCommand(DEFAULT_DRIVE);
  }, [enabled, onCommand]);

  return (
    <div className="rounded-lg border border-panel-border bg-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400">Drive Stick</h3>
        <span className={`text-xs font-mono ${enabled ? "text-accent" : "text-gray-600"}`}>
          {enabled ? "ACTIVE" : "DISABLED"}
        </span>
      </div>
      <div
        ref={padRef}
        className={`relative mx-auto h-36 w-36 rounded-full border-2 ${
          enabled ? "border-accent/40 bg-gray-900/80" : "border-gray-800 bg-gray-900/40"
        } touch-none select-none`}
        onPointerDown={(e) => {
          if (!enabled) return;
          activeRef.current = true;
          (e.target as HTMLElement).setPointerCapture(e.pointerId);
          updateFromPointer(e.clientX, e.clientY);
        }}
        onPointerMove={(e) => {
          if (!activeRef.current || !enabled) return;
          updateFromPointer(e.clientX, e.clientY);
        }}
        onPointerUp={() => {
          activeRef.current = false;
          reset();
        }}
        onPointerCancel={() => {
          activeRef.current = false;
          reset();
        }}
      >
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="h-px w-full bg-gray-700/60" />
        </div>
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="h-full w-px bg-gray-700/60" />
        </div>
        <div
          className="absolute left-1/2 top-1/2 h-10 w-10 -translate-x-1/2 -translate-y-1/2 rounded-full bg-accent shadow-lg shadow-accent/20 pointer-events-none"
          style={{ transform: `translate(calc(-50% + ${knob.x}px), calc(-50% + ${knob.y}px))` }}
        />
      </div>
      <p className="mt-3 text-center text-xs text-gray-500">Drag to drive · release to stop</p>
    </div>
  );
}
