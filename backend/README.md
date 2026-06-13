# EOD UGV Robot Brain — Backend

Python FastAPI server that runs on the Raspberry Pi (or locally in mock mode).

## Architecture

```
WebSocket /ws ──► RobotController ──► RobotBackend
                         │                  │
                    watchdog            mock │ pi
                    E-stop latch              │
                                         KinematicsEngine
                                              │
                                    MotorDriver + ServoDriver + Sensors
                                              │
                                    mock drivers │ GPIO (gpiozero)
```

## Run locally (mock)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Run on Raspberry Pi (GPIO)

```bash
pip install -r requirements-pi.txt
export ROBOT_BACKEND=pi
export DRIVER_MODE=gpio
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ROBOT_BACKEND` | `mock` | `mock` or `pi` |
| `DRIVER_MODE` | `mock` | `mock` or `gpio` |
| `TELEMETRY_HZ` | `20` | Telemetry broadcast rate |
| `WATCHDOG_MS` | `300` | Stop if no command within N ms |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed frontend origins |
| `LOG_LEVEL` | `INFO` | Python log level |

## GPIO pin map (BCM)

| Pin | Function |
|-----|----------|
| 17 | Left motor forward |
| 18 | Left motor backward |
| 22 | Right motor forward |
| 23 | Right motor backward |
| 27 | Motor driver enable |
| 12 | Shoulder servo |
| 13 | Elbow servo |
| 19 | Gripper servo |

Override via env vars: `MOTOR_LEFT_FORWARD=17`, etc.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness + backend info |
| GET | `/api/v1/status` | Live robot telemetry snapshot |
| GET | `/api/v1/config` | Pin map and tuning parameters |
| WS | `/ws` | Teleoperation command/telemetry stream |

## Tests

```bash
pytest -v
python scripts/hil_test.py   # requires running server
```

## systemd deployment

Copy `deploy/eod-ugv.service` to `/etc/systemd/system/` on the Pi:

```bash
sudo systemctl enable --now eod-ugv
```
