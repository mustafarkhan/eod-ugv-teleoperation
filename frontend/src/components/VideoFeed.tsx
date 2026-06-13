import type { TelemetryMessage } from "../types/telemetry";

interface VideoFeedProps {
  telemetry: TelemetryMessage | null;
}

function HudCorner({ className }: { className: string }) {
  return (
    <div className={`pointer-events-none absolute h-6 w-6 border-accent/70 ${className}`} />
  );
}

export function VideoFeed({ telemetry }: VideoFeedProps) {
  const pitch = telemetry?.orientation.pitch ?? 0;
  const roll = telemetry?.orientation.roll ?? 0;
  const speed = telemetry?.speed.linear ?? 0;
  const estop = telemetry?.estop_active ?? false;

  return (
    <div className="relative overflow-hidden rounded-lg border border-panel-border bg-panel">
      <div
        className="relative h-[360px] w-full transition-transform duration-100"
        style={{
          transform: `perspective(600px) rotateX(${pitch * 0.4}deg) rotateY(${roll * 0.3}deg)`,
        }}
      >
        <div
          className="absolute inset-0"
          style={{
            background: `linear-gradient(180deg, #0a1520 0%, #0f1f14 ${45 + pitch}%, #1a2f1a 100%)`,
          }}
        />
        <div
          className="absolute left-0 right-0 h-px bg-accent/30"
          style={{ top: `${45 + pitch * 0.5}%` }}
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <div
            className="h-24 w-24 rounded-lg border-2 border-accent/50 bg-accent/5 transition-transform duration-100"
            style={{ transform: `translateY(${-speed * 20}px)` }}
          />
        </div>
        <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
          <div className="h-px w-10 bg-accent/60" />
        </div>
        <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
          <div className="h-10 w-px bg-accent/60" />
        </div>
        <HudCorner className="left-3 top-3 border-l-2 border-t-2" />
        <HudCorner className="right-3 top-3 border-r-2 border-t-2" />
        <HudCorner className="bottom-3 left-3 border-b-2 border-l-2" />
        <HudCorner className="bottom-3 right-3 border-b-2 border-r-2" />
      </div>

      <div className="absolute left-3 top-3 rounded bg-black/60 px-2 py-1 text-xs font-mono text-accent">
        CAM-01 — {estop ? "E-STOP" : "LIVE"}
      </div>
      <div className="absolute right-3 top-3 rounded bg-black/60 px-2 py-1 text-xs font-mono text-gray-400">
        {speed.toFixed(2)} m/s · P{pitch.toFixed(1)}° R{roll.toFixed(1)}°
      </div>
      <div className="absolute bottom-3 left-3 rounded bg-black/60 px-2 py-1 text-xs font-mono text-gray-500">
        MOCK FEED (telemetry-synced)
      </div>
    </div>
  );
}
