#!/usr/bin/env python3
"""
Hardware-in-the-Loop (HIL) smoke test.

Simulates operator input under artificial latency and verifies the watchdog
stops the robot when commands cease — run without physical hardware:

    cd backend && source .venv/bin/activate && python scripts/hil_test.py
"""

from __future__ import annotations

import asyncio
import json
import statistics
import time

import websockets

WS_URL = "ws://127.0.0.1:8000/ws"
COMMAND_HZ = 20
DRIVE_DURATION_S = 2.0
SILENCE_DURATION_S = 0.5
LATENCY_INJECT_MS = 50


async def run_hil() -> None:
    print("EOD UGV HIL Test")
    print("=" * 40)

    latencies: list[float] = []

    async with websockets.connect(WS_URL) as ws:
        seq = 0

        # Phase 1: drive forward with injected latency
        print(f"Phase 1: driving for {DRIVE_DURATION_S}s @ {COMMAND_HZ} Hz …")
        deadline = time.monotonic() + DRIVE_DURATION_S
        while time.monotonic() < deadline:
            seq += 1
            t0 = time.perf_counter()
            await ws.send(
                json.dumps(
                    {
                        "type": "drive",
                        "linear": 0.7,
                        "angular": 0.0,
                        "arm": {"shoulder": 0, "elbow": 0, "gripper": 0},
                        "seq": seq,
                        "client_ts": time.time(),
                    }
                )
            )
            await asyncio.sleep(LATENCY_INJECT_MS / 1000)
            raw = await asyncio.wait_for(ws.recv(), timeout=1)
            latencies.append((time.perf_counter() - t0) * 1000)
            telem = json.loads(raw)
            assert telem["type"] == "telemetry"
            await asyncio.sleep(1 / COMMAND_HZ)

        last_speed = telem["speed"]["linear"]
        print(f"  last linear speed: {last_speed:.3f} m/s")

        # Phase 2: silence — watchdog should stop robot
        print(f"Phase 2: silence for {SILENCE_DURATION_S}s (watchdog should trip) …")
        await asyncio.sleep(SILENCE_DURATION_S + 0.2)
        raw = await asyncio.wait_for(ws.recv(), timeout=1)
        telem = json.loads(raw)
        stopped_speed = telem["speed"]["linear"]
        command_age = telem["command_age_ms"]
        print(f"  speed after silence: {stopped_speed:.3f} m/s")
        print(f"  command_age_ms: {command_age:.1f}")

        assert stopped_speed < last_speed * 0.5, "Watchdog failed — robot still moving"
        assert command_age > 300, f"Expected stale command age, got {command_age}"

    if latencies:
        print(f"\nLatency p50={statistics.median(latencies):.1f}ms  max={max(latencies):.1f}ms")

    print("\nHIL test PASSED")


if __name__ == "__main__":
    try:
        asyncio.run(run_hil())
    except Exception as exc:
        print(f"\nHIL test FAILED: {exc}")
        raise SystemExit(1) from exc
