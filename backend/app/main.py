"""EOD UGV on-robot server — FastAPI + WebSocket teleoperation endpoint."""

from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from app.api.routes import router as api_router
from app.config import get_settings
from app.models.messages import DriveCommand, TelemetryMessage
from app.services.robot_controller import RobotController
from app.state import connected_clients, controller

settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)


async def _broadcast_telemetry(telemetry: TelemetryMessage) -> None:
    payload = telemetry.model_dump_json()
    dead: list[WebSocket] = []
    for ws in list(connected_clients):
        try:
            await ws.send_text(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connected_clients.discard(ws)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    hz = settings.telemetry_hz
    RobotController.TELEMETRY_HZ = hz
    RobotController.WATCHDOG_MS = settings.watchdog_ms

    task = asyncio.create_task(controller.run_telemetry_loop(_broadcast_telemetry))
    logger.info(
        "Robot brain started — backend=%s driver=%s telemetry=%dHz watchdog=%dms",
        settings.robot_backend,
        settings.driver_mode,
        hz,
        settings.watchdog_ms,
    )
    yield
    controller.stop()
    robot = controller._robot  # noqa: SLF001
    if hasattr(robot, "shutdown"):
        robot.shutdown()  # type: ignore[attr-defined]
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="EOD UGV Robot Brain", version="0.3.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
async def health() -> dict[str, str | int]:
    return {
        "status": "ok",
        "backend": settings.robot_backend,
        "driver_mode": settings.driver_mode,
        "clients": len(connected_clients),
        "watchdog_ms": settings.watchdog_ms,
        "telemetry_hz": settings.telemetry_hz,
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    connected_clients.add(websocket)
    logger.info("Client connected (%d total)", len(connected_clients))

    try:
        while True:
            raw = await websocket.receive_text()

            if raw == "ping":
                await websocket.send_text("pong")
                continue

            try:
                data: dict[str, Any] = json.loads(raw)
                if data.get("type") != "drive":
                    await websocket.send_json({"type": "error", "message": "Expected drive command"})
                    continue
                cmd = DriveCommand.model_validate(data)
                await controller.set_command(cmd)
            except (json.JSONDecodeError, ValidationError) as exc:
                await websocket.send_json({"type": "error", "message": str(exc)})
    except WebSocketDisconnect:
        pass
    finally:
        connected_clients.discard(websocket)
        logger.info("Client disconnected (%d remaining)", len(connected_clients))
        if not connected_clients:
            await controller.clear_command()
