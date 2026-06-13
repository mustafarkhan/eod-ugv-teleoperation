import asyncio

import pytest
from httpx import ASGITransport, AsyncClient

from app.hardware.mock_robot import MockRobot
from app.main import app
from app.state import controller as app_controller
from app.models.messages import DriveCommand
from app.services.robot_controller import RobotController


@pytest.fixture(autouse=True)
async def reset_global_controller():
    await app_controller.clear_command()
    yield
    await app_controller.clear_command()


@pytest.fixture
def robot() -> MockRobot:
    return MockRobot()


@pytest.fixture
def controller(robot: MockRobot) -> RobotController:
    return RobotController(robot=robot)


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "watchdog_ms" in body


@pytest.mark.asyncio
async def test_watchdog_stops_robot(controller: RobotController):
    await controller.set_command(DriveCommand(linear=1.0, angular=0.5, seq=1))
    cmd = controller._effective_command()
    assert cmd.linear == 1.0

    controller._last_command_mono -= (RobotController.WATCHDOG_MS + 50) / 1000
    stale = controller._effective_command()
    assert stale.linear == 0.0
    assert stale.angular == 0.0


@pytest.mark.asyncio
async def test_estop_latches_until_reset(controller: RobotController):
    await controller.set_command(DriveCommand(linear=0.8, estop=True, seq=2))
    assert controller._estop_latched

    await controller.set_command(DriveCommand(linear=0.8, seq=3))
    effective = controller._effective_command()
    assert effective.estop is True
    assert effective.linear == 0.0

    await controller.set_command(DriveCommand(estop_reset=True, seq=4))
    assert not controller._estop_latched


@pytest.mark.asyncio
async def test_mock_robot_applies_drive(robot: MockRobot):
    for _ in range(50):
        robot.apply_command(DriveCommand(linear=1.0, angular=0.0, seq=1))
        await asyncio.sleep(0.02)
    telem = robot.get_telemetry()
    assert telem.speed.linear > 0.1
    assert telem.motors.left > 0


def test_websocket_drive_and_telemetry():
    from starlette.testclient import TestClient

    with TestClient(app) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_json(
                {
                    "type": "drive",
                    "linear": 0.5,
                    "angular": 0.0,
                    "arm": {"shoulder": 0, "elbow": 0, "gripper": 0},
                    "seq": 1,
                }
            )
            data = ws.receive_json()
            assert data["type"] == "telemetry"
            assert data["protocol_version"] == "1.0.0"
            assert "speed" in data


def test_websocket_ping_pong():
    from starlette.testclient import TestClient

    with TestClient(app) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text("ping")
            assert ws.receive_text() == "pong"
