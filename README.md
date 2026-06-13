# EOD UGV Teleoperation Stack

Portfolio-grade teleoperation software for an Explosive Ordnance Disposal (EOD) unmanned ground vehicle (UGV).

## Architecture

```mermaid
flowchart LR
  subgraph console [Operator Console]
    UI[React 19 Dashboard]
    KB[Keyboard / Joystick]
  end

  subgraph comms [Communications]
    WS[WebSocket /ws]
  end

  subgraph brain [Robot Brain]
    RC[RobotController]
    WD[Command Watchdog]
    HAL[Hardware Abstraction]
    Mock[MockRobot]
    Pi[PiHardwareBackend]
  end

  UI --> WS
  KB --> UI
  WS --> RC
  RC --> WD
  WD --> HAL
  HAL --> Mock
  HAL --> Pi
  RC --> WS
  WS --> UI
```

| Layer | Tech | Purpose |
|-------|------|---------|
| **Operator Console** | React 19, TypeScript, Vite, TailwindCSS | Telemetry dashboard, E-stop, virtual joystick, WASD controls |
| **Communications** | WebSockets (FastAPI) | Bidirectional commands + 20 Hz telemetry |
| **Robot Brain** | Python, Pydantic, asyncio | Watchdog, E-stop latch, hardware abstraction |
| **Validation** | pytest, vitest, HIL script | Protocol tests, watchdog verification |

Shared protocol contract: [`shared/protocol.schema.json`](shared/protocol.schema.json)

## Quick Start

### Option A — Make

```bash
make install
make backend    # terminal 1
make frontend   # terminal 2
```

Open [http://localhost:5173](http://localhost:5173)

### Option B — Docker

```bash
docker compose up --build
```

### Option C — Manual

**Backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install && npm run dev
```

## Controls

| Input | Action |
|-------|--------|
| W / S | Forward / reverse |
| A / D | Turn left / right |
| Q / E | Shoulder down / up |
| Z / X | Elbow retract / extend |
| Space | Toggle gripper |
| Virtual stick | Drag to drive (touch-friendly) |
| E-STOP button | Halt all motion (latched until reset) |

Click the dashboard to focus before keyboard/joystick input.

## Safety Features

- **Command watchdog** — robot stops if no command received within 300 ms
- **E-stop latch** — requires explicit reset after emergency stop
- **Idle command stream** — frontend sends stop commands at 20 Hz continuously
- **Disconnect cleanup** — last client disconnect clears robot state
- **Runtime validation** — Pydantic (backend) + type guards (frontend)

## Hardware Backends

| Env var | Value | Description |
|---------|-------|-------------|
| `ROBOT_BACKEND` | `mock` (default) | Simulated motors/servos |
| `ROBOT_BACKEND` | `pi` | Raspberry Pi stub (logs PWM, ready for GPIO wiring) |

## Testing

```bash
make test              # backend + frontend
make hil               # HIL smoke test (backend must be running)
```

## Project Structure

```
├── shared/protocol.schema.json   # Shared JSON Schema contract
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI + WebSocket
│   │   ├── models/               # Pydantic messages
│   │   ├── hardware/             # RobotBackend, MockRobot, PiHardwareBackend
│   │   └── services/             # RobotController + watchdog
│   ├── tests/                    # pytest suite
│   └── scripts/hil_test.py       # HIL validation script
├── frontend/
│   └── src/
│       ├── components/           # Dashboard, E-stop, joystick, video
│       ├── hooks/                # WebSocket, keyboard controls
│       └── types/                # TypeScript interfaces + guards
├── docker-compose.yml
├── Makefile
└── .github/workflows/ci.yml
```

## WebSocket Protocol (v1.0.0)

**Client → Server:**
```json
{
  "type": "drive",
  "linear": 0.8,
  "angular": -0.3,
  "arm": { "shoulder": 0, "elbow": 0, "gripper": 0 },
  "seq": 42,
  "client_ts": 1718123456.789,
  "estop": false,
  "estop_reset": false
}
```

**Server → Client (20 Hz):**
```json
{
  "type": "telemetry",
  "protocol_version": "1.0.0",
  "timestamp": 1718123456.789,
  "speed": { "linear": 0.8, "angular": -0.3 },
  "orientation": { "pitch": 2.1, "roll": -0.5 },
  "battery": 87.5,
  "motors": { "left": 72, "right": 45 },
  "servos": { "shoulder": 92, "elbow": 48, "gripper": 30 },
  "motor_temps": { "left": 42.1, "right": 41.8 },
  "estop_active": false,
  "command_age_ms": 45.2,
  "last_seq": 42
}
```

Send `ping` as plain text; server responds with `pong`.
