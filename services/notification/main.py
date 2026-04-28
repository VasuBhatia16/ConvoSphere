"""
services/notification/main.py

Notification Service entry point.
Pure Kafka consumer — no HTTP API needed.
Triggers push notifications, email, or in-app alerts.
"""

from contextlib import asynccontextmanager

import uvicorn

from shared.core.app_factory import create_app
from shared.core.config import get_settings
from shared.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app):  # type: ignore[type-arg]
    from services.notification.core.kafka_consumer import start_consumer, stop_consumer

    logger.info("notification_service.startup")
    await start_consumer()
    yield
    logger.info("notification_service.shutdown")
    await stop_consumer()


# Minimal FastAPI app — only /health endpoint is served
app = create_app(
    title="ConvoSphere — Notification Service",
    description="Kafka consumer for notification dispatch.",
    lifespan=lifespan,
)


if __name__ == "__main__":
    uvicorn.run(
        "services.notification.main:app",
        host="0.0.0.0",
        port=settings.notification_service_port,
        reload=False,  # consumers shouldn't hot-reload
    )
