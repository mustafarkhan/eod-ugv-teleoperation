import type { ConnectionStatus } from "../types/telemetry";

interface FocusPromptProps {
  focused: boolean;
  status: ConnectionStatus;
}

export function FocusPrompt({ focused, status }: FocusPromptProps) {
  if (focused || status !== "connected") return null;
  return (
    <div className="rounded-lg border border-accent/30 bg-accent/5 px-4 py-3 text-center text-sm text-accent">
      Click anywhere on the dashboard to enable keyboard and joystick controls
    </div>
  );
}
