interface ControlPanelProps {
  enabled: boolean;
}

const BINDINGS = [
  { keys: "W / S", action: "Forward / Reverse" },
  { keys: "A / D", action: "Turn Left / Right" },
  { keys: "Q / E", action: "Shoulder Down / Up" },
  { keys: "Z / X", action: "Elbow Retract / Extend" },
  { keys: "Space", action: "Toggle Gripper" },
];

export function ControlPanel({ enabled }: ControlPanelProps) {
  return (
    <div className="rounded-lg border border-panel-border bg-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400">Controls</h3>
        <span
          className={`rounded px-2 py-0.5 text-xs font-mono ${
            enabled ? "bg-accent/20 text-accent" : "bg-gray-800 text-gray-500"
          }`}
        >
          {enabled ? "ACTIVE" : "DISABLED"}
        </span>
      </div>

      <p className="mb-4 text-xs text-gray-500">
        Click the dashboard to focus, then use keyboard inputs. Commands stream at 20 Hz.
      </p>

      <table className="w-full text-sm">
        <tbody>
          {BINDINGS.map(({ keys, action }) => (
            <tr key={keys} className="border-t border-panel-border">
              <td className="py-2 pr-4">
                <kbd className="rounded border border-panel-border bg-gray-900 px-2 py-0.5 font-mono text-xs text-accent">
                  {keys}
                </kbd>
              </td>
              <td className="py-2 text-gray-400">{action}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
