# ─────────────────────────────────────────────────────────────
#  ConvoSphere — Developer Makefile
# ─────────────────────────────────────────────────────────────

.PHONY: help infra-up infra-down auth messaging media call-signaling ai notification analytics lint fmt test

PYTHON = python
UVICORN = uvicorn
PYTHONPATH = PYTHONPATH=.

help:
	@echo "ConvoSphere — Available commands:"
	@echo "  make infra-up        Start all infrastructure (Postgres, Mongo, Redis, Kafka, MinIO)"
	@echo "  make infra-down      Stop all infrastructure"
	@echo "  make auth            Run Auth Service (port 8001)"
	@echo "  make messaging       Run Messaging Service (port 8002)"
	@echo "  make media           Run Media Service (port 8003)"
	@echo "  make call-signaling  Run Call Signaling Service (port 8004)"
	@echo "  make ai              Run AI Service (port 8005)"
	@echo "  make notification    Run Notification Service (port 8006)"
	@echo "  make analytics       Run Analytics Service (port 8007)"
	@echo "  make lint            Run ruff linter"
	@echo "  make fmt             Format with black"
	@echo "  make test            Run pytest"

# ── Infrastructure ────────────────────────────────────────────
infra-up:
	docker compose -f docker/docker-compose.yml up -d

infra-dev-up:
	docker compose -f docker/docker-compose.yml --profile dev up -d

infra-down:
	docker compose -f docker/docker-compose.yml down

# ── Services ──────────────────────────────────────────────────
auth:
	$(PYTHONPATH) $(UVICORN) services.auth.main:app --host 0.0.0.0 --port 8001 --reload

messaging:
	$(PYTHONPATH) $(UVICORN) services.messaging.main:app --host 0.0.0.0 --port 8002 --reload

media:
	$(PYTHONPATH) $(UVICORN) services.media.main:app --host 0.0.0.0 --port 8003 --reload

call-signaling:
	$(PYTHONPATH) $(UVICORN) services.call_signaling.main:app --host 0.0.0.0 --port 8004 --reload

ai:
	$(PYTHONPATH) $(UVICORN) services.ai.main:app --host 0.0.0.0 --port 8005 --reload

notification:
	$(PYTHONPATH) $(UVICORN) services.notification.main:app --host 0.0.0.0 --port 8006

analytics:
	$(PYTHONPATH) $(UVICORN) services.analytics.main:app --host 0.0.0.0 --port 8007

# ── Code quality ──────────────────────────────────────────────
lint:
	ruff check .

fmt:
	black .

test:
	$(PYTHONPATH) pytest tests/ -v --asyncio-mode=auto

# ── Alembic (DB migrations) ───────────────────────────────────
migrate:
	$(PYTHONPATH) alembic -c services/auth/alembic.ini upgrade head

migration:
	$(PYTHONPATH) alembic -c services/auth/alembic.ini revision --autogenerate -m "$(msg)"
