"""Shared application state."""

from __future__ import annotations

from fastapi import WebSocket

from app.services.robot_controller import RobotController

controller = RobotController()
connected_clients: set[WebSocket] = set()
