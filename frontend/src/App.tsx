import { useCallback, useState } from "react";
import { ConnectionBadge } from "./components/ConnectionBadge";
import { ControlPanel } from "./components/ControlPanel";
import { ErrorBanner } from "./components/ErrorBanner";
import { EstopPanel } from "./components/EstopPanel";
import { FocusPrompt } from "./components/FocusPrompt";
import { TelemetryDashboard } from "./components/TelemetryDashboard";
import { VideoFeed } from "./components/VideoFeed";
import { VirtualJoystick } from "./components/VirtualJoystick";
import { useKeyboardControls } from "./hooks/useKeyboardControls";
import { useWebSocket } from "./hooks/useWebSocket";
import type { DriveCommand } from "./types/telemetry";
import { PROTOCOL_VERSION } from "./types/telemetry";

export default function App() {
  const {
    telemetry,
    status,
    error,
    stats,
    estopActive,
    sendCommand,
    triggerEstop,
    resetEstop,
  } = useWebSocket();
  const [focused, setFocused] = useState(false);
  const controlsEnabled = focused && status === "connected" && !estopActive;

  const handleCommand = useCallback(
    (cmd: DriveCommand) => {
      if (estopActive && !cmd.estop_reset) return;
      sendCommand(cmd);
    },
    [estopActive, sendCommand],
  );

  useKeyboardControls({ onCommand: handleCommand, enabled: controlsEnabled });

  return (
    <div className="min-h-screen bg-[#080b0f]">
      <header className="border-b border-panel-border px-6 py-4">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white">EOD UGV</h1>
            <p className="text-xs text-gray-500">
              Operator Console — Protocol v{PROTOCOL_VERSION}
            </p>
          </div>
          <ConnectionBadge status={status} />
        </div>
      </header>

      <main
        className="mx-auto max-w-7xl space-y-4 p-6 outline-none"
        tabIndex={0}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
      >
        <FocusPrompt focused={focused} status={status} />
        <ErrorBanner message={error} />

        <div className="grid gap-6 lg:grid-cols-3">
          <div className="space-y-6 lg:col-span-2">
            <VideoFeed telemetry={telemetry} />
            <TelemetryDashboard telemetry={telemetry} stats={stats} />
          </div>

          <div className="space-y-6">
            <EstopPanel estopActive={estopActive} onEstop={triggerEstop} onReset={resetEstop} />
            <VirtualJoystick onCommand={handleCommand} enabled={controlsEnabled} />
            <ControlPanel enabled={controlsEnabled} />

            <div className="rounded-lg border border-panel-border bg-panel p-4">
              <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-gray-400">
                System Status
              </h3>
              <dl className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <dt className="text-gray-500">Link</dt>
                  <dd className="font-mono text-white capitalize">{status}</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-500">Measured Telemetry</dt>
                  <dd className="font-mono text-white">{stats.telemetryHz} Hz</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-500">Round-trip Latency</dt>
                  <dd className="font-mono text-white">{stats.latencyMs} ms</dd>
                </div>
                <div className="flex justify-between">
                  <dt className="text-gray-500">Last Seq</dt>
                  <dd className="font-mono text-white">{stats.lastSeq}</dd>
                </div>
                {telemetry && (
                  <div className="flex justify-between">
                    <dt className="text-gray-500">Last Update</dt>
                    <dd className="font-mono text-white">
                      {new Date(telemetry.timestamp * 1000).toLocaleTimeString()}
                    </dd>
                  </div>
                )}
              </dl>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
