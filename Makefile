.PHONY: install backend frontend dev test test-backend test-frontend build hil docker-up docker-down

install:
	cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
	cd frontend && npm install

backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

dev:
	@echo "Run 'make backend' and 'make frontend' in separate terminals"

test: test-backend test-frontend

test-backend:
	cd backend && .venv/bin/pytest -v

test-frontend:
	cd frontend && npm test

build:
	cd frontend && npm run build

hil:
	cd backend && .venv/bin/python scripts/hil_test.py

docker-up:
	docker compose up --build

docker-down:
	docker compose down
