# ─────────────────────────────────────────────────────────────
#  ConvoSphere — Service Dockerfile
#  Build arg SERVICE selects which service to run.
#  Example: docker build --build-arg SERVICE=auth -t cs-auth .
# ─────────────────────────────────────────────────────────────

FROM python:3.11-slim AS base

ARG SERVICE
ENV SERVICE=${SERVICE}
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

WORKDIR /app

# ── Dependencies ──────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Application code ─────────────────────────────────────────
COPY shared/ ./shared/
COPY infra/  ./infra/
COPY services/${SERVICE}/ ./services/${SERVICE}/

# ── Non-root user ─────────────────────────────────────────────
RUN adduser --disabled-password --gecos "" appuser
USER appuser

EXPOSE 8000

CMD uvicorn services.${SERVICE}.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 1 \
    --log-level info
