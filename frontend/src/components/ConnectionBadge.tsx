import type { ConnectionStatus } from "../types/telemetry";

const STATUS_STYLES: Record<ConnectionStatus, { dot: string; label: string }> = {
  connecting: { dot: "bg-warning animate-pulse", label: "Connecting…" },
  connected: { dot: "bg-accent", label: "Connected" },
  disconnected: { dot: "bg-danger", label: "Disconnected" },
  error: { dot: "bg-danger animate-pulse", label: "Error" },
};

interface ConnectionBadgeProps {
  status: ConnectionStatus;
}

export function ConnectionBadge({ status }: ConnectionBadgeProps) {
  const { dot, label } = STATUS_STYLES[status];
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className={`inline-block h-2.5 w-2.5 rounded-full ${dot}`} />
      <span className="text-gray-400">{label}</span>
    </div>
  );
}
