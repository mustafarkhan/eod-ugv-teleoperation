interface EstopPanelProps {
  estopActive: boolean;
  onEstop: () => void;
  onReset: () => void;
}

export function EstopPanel({ estopActive, onEstop, onReset }: EstopPanelProps) {
  return (
    <div className="rounded-lg border border-panel-border bg-panel p-4">
      <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-gray-400">
        Emergency Stop
      </h3>
      <div className="flex flex-col gap-3">
        <button
          type="button"
          onClick={onEstop}
          className="rounded-lg bg-danger py-4 text-lg font-bold uppercase tracking-widest text-white shadow-lg shadow-danger/30 transition hover:brightness-110 active:scale-[0.98]"
        >
          E-STOP
        </button>
        {estopActive && (
          <button
            type="button"
            onClick={onReset}
            className="rounded-lg border border-warning bg-warning/10 py-2 text-sm font-semibold uppercase tracking-wider text-warning transition hover:bg-warning/20"
          >
            Reset E-STOP
          </button>
        )}
        {estopActive && (
          <p className="text-center text-xs text-danger animate-pulse">
            E-STOP ACTIVE — all motion halted
          </p>
        )}
      </div>
    </div>
  );
}
