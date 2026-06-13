import type { LinkStats, TelemetryMessage } from "../types/telemetry";

interface TelemetryDashboardProps {
  telemetry: TelemetryMessage | null;
  stats: LinkStats;
}

function GaugeBar({ value, max, color }: { value: number; max: number; color: string }) {
  const pct = Math.min(100, Math.max(0, (value / max) * 100));
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-gray-800">
      <div className={`h-full rounded-full transition-all duration-150 ${color}`} style={{ width: `${pct}%` }} />
    </div>
  );
}

function MetricCard({ label, value, unit }: { label: string; value: string; unit?: string }) {
  return (
    <div className="rounded-lg border border-panel-border bg-panel p-3">
      <p className="text-xs uppercase tracking-wider text-gray-500">{label}</p>
      <p className="mt-1 font-mono text-xl text-white">
        {value}
        {unit && <span className="ml-1 text-sm text-gray-400">{unit}</span>}
      </p>
    </div>
  );
}

function batteryColor(level: number): string {
  if (level > 50) return "bg-accent";
  if (level > 20) return "bg-warning";
  return "bg-danger";
}

function tempColor(temp: number): string {
  if (temp < 50) return "bg-accent";
  if (temp < 70) return "bg-warning";
  return "bg-danger";
}

export function TelemetryDashboard({ telemetry, stats }: TelemetryDashboardProps) {
  if (!telemetry) {
    return (
      <div className="flex h-full items-center justify-center rounded-lg border border-panel-border bg-panel p-8 text-gray-500">
        Awaiting telemetry…
      </div>
    );
  }

  const { speed, orientation, battery, motors, servos, motor_temps, estop_active, command_age_ms } =
    telemetry;

  return (
    <div className="space-y-4">
      {estop_active && (
        <div className="rounded-lg border border-danger/50 bg-danger/10 px-4 py-2 text-center text-sm font-semibold uppercase tracking-wider text-danger">
          E-STOP Active
        </div>
      )}

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-6">
        <MetricCard label="Linear" value={speed.linear.toFixed(2)} unit="m/s" />
        <MetricCard label="Angular" value={speed.angular.toFixed(2)} unit="rad/s" />
        <MetricCard label="Pitch" value={orientation.pitch.toFixed(1)} unit="°" />
        <MetricCard label="Roll" value={orientation.roll.toFixed(1)} unit="°" />
        <MetricCard label="Telemetry" value={String(stats.telemetryHz)} unit="Hz" />
        <MetricCard label="Latency" value={String(stats.latencyMs)} unit="ms" />
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-lg border border-panel-border bg-panel p-4">
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs uppercase tracking-wider text-gray-500">Battery</span>
            <span className="font-mono text-sm text-white">{battery.toFixed(1)}%</span>
          </div>
          <GaugeBar value={battery} max={100} color={batteryColor(battery)} />
        </div>
        <MetricCard label="Command Age" value={command_age_ms.toFixed(0)} unit="ms" />
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-lg border border-panel-border bg-panel p-4">
          <p className="mb-3 text-xs uppercase tracking-wider text-gray-500">Drive Motors</p>
          <div className="space-y-3">
            {(["left", "right"] as const).map((side) => (
              <div key={side}>
                <div className="mb-1 flex justify-between text-xs">
                  <span className="capitalize text-gray-400">{side}</span>
                  <span className="font-mono text-white">
                    {motors[side].toFixed(0)}% · {motor_temps[side].toFixed(1)}°C
                  </span>
                </div>
                <GaugeBar value={motors[side]} max={100} color="bg-blue-500" />
                <GaugeBar value={motor_temps[side]} max={100} color={tempColor(motor_temps[side])} />
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-lg border border-panel-border bg-panel p-4">
          <p className="mb-3 text-xs uppercase tracking-wider text-gray-500">Arm Servos</p>
          <div className="space-y-3">
            {(["shoulder", "elbow", "gripper"] as const).map((joint) => (
              <div key={joint}>
                <div className="mb-1 flex justify-between text-xs">
                  <span className="capitalize text-gray-400">{joint}</span>
                  <span className="font-mono text-white">{servos[joint].toFixed(1)}°</span>
                </div>
                <GaugeBar value={servos[joint]} max={180} color="bg-purple-500" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
