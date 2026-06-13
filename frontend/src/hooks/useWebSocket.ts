import { useCallback, useEffect, useRef, useState } from "react";
import type {
  ConnectionStatus,
  DriveCommand,
  LinkStats,
  TelemetryMessage,
} from "../types/telemetry";
import {
  DEFAULT_DRIVE,
  isErrorMessage,
  isTelemetryMessage,
} from "../types/telemetry";

const WS_URL = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/ws";
const RECONNECT_MS = 2000;
const COMMAND_HZ = 20;
const PING_INTERVAL_MS = 5000;

interface UseWebSocketReturn {
  telemetry: TelemetryMessage | null;
  status: ConnectionStatus;
  error: string | null;
  stats: LinkStats;
  estopActive: boolean;
  sendCommand: (cmd: DriveCommand) => void;
  triggerEstop: () => void;
  resetEstop: () => void;
}

export function useWebSocket(): UseWebSocketReturn {
  const [telemetry, setTelemetry] = useState<TelemetryMessage | null>(null);
  const [status, setStatus] = useState<ConnectionStatus>("connecting");
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<LinkStats>({ telemetryHz: 0, latencyMs: 0, lastSeq: 0 });
  const [estopActive, setEstopActive] = useState(false);

  const wsRef = useRef<WebSocket | null>(null);
  const commandRef = useRef<DriveCommand>({ ...DEFAULT_DRIVE });
  const seqRef = useRef(0);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const pingTimer = useRef<ReturnType<typeof setInterval> | undefined>(undefined);
  const telemetryTimes = useRef<number[]>([]);

  const nextSeq = useCallback(() => {
    seqRef.current += 1;
    return seqRef.current;
  }, []);

  const connect = useCallback(() => {
    setStatus("connecting");
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setStatus("connected");
      setError(null);
      commandRef.current = { ...DEFAULT_DRIVE, seq: nextSeq() };
    };

    ws.onmessage = (event) => {
      if (event.data === "pong") return;

      try {
        const data: unknown = JSON.parse(event.data as string);

        if (isErrorMessage(data)) {
          setError(data.message);
          return;
        }

        if (!isTelemetryMessage(data)) return;

        setTelemetry(data);
        setEstopActive(data.estop_active);
        setError(null);

        const now = performance.now();
        telemetryTimes.current.push(now);
        telemetryTimes.current = telemetryTimes.current.filter((t) => now - t < 1000);
        const hz = telemetryTimes.current.length;

        const latency =
          commandRef.current.client_ts != null
            ? Math.max(0, Date.now() - commandRef.current.client_ts * 1000)
            : 0;

        setStats({ telemetryHz: hz, latencyMs: Math.round(latency), lastSeq: data.last_seq });
      } catch {
        /* ignore malformed frames */
      }
    };

    ws.onerror = () => setStatus("error");

    ws.onclose = () => {
      setStatus("disconnected");
      clearInterval(pingTimer.current);
      reconnectTimer.current = setTimeout(connect, RECONNECT_MS);
    };
  }, [nextSeq]);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectTimer.current);
      clearInterval(pingTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  useEffect(() => {
    const interval = setInterval(() => {
      const ws = wsRef.current;
      if (ws?.readyState !== WebSocket.OPEN) return;

      const cmd: DriveCommand = {
        ...commandRef.current,
        seq: commandRef.current.seq || nextSeq(),
        client_ts: Date.now() / 1000,
      };
      commandRef.current = cmd;
      ws.send(JSON.stringify(cmd));
    }, 1000 / COMMAND_HZ);
    return () => clearInterval(interval);
  }, [nextSeq]);

  useEffect(() => {
    pingTimer.current = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send("ping");
      }
    }, PING_INTERVAL_MS);
    return () => clearInterval(pingTimer.current);
  }, []);

  const sendCommand = useCallback(
    (cmd: DriveCommand) => {
      if (estopActive && !cmd.estop_reset) return;
      commandRef.current = { ...cmd, seq: nextSeq(), client_ts: Date.now() / 1000 };
    },
    [estopActive, nextSeq],
  );

  const triggerEstop = useCallback(() => {
    setEstopActive(true);
    commandRef.current = {
      ...DEFAULT_DRIVE,
      seq: nextSeq(),
      estop: true,
      client_ts: Date.now() / 1000,
    };
  }, [nextSeq]);

  const resetEstop = useCallback(() => {
    setEstopActive(false);
    commandRef.current = {
      ...DEFAULT_DRIVE,
      seq: nextSeq(),
      estop_reset: true,
      client_ts: Date.now() / 1000,
    };
  }, [nextSeq]);

  return {
    telemetry,
    status,
    error,
    stats,
    estopActive,
    sendCommand,
    triggerEstop,
    resetEstop,
  };
}
