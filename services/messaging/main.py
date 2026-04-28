"""
services/messaging/main.py

Messaging Service entry point.
Handles: WebSocket connections, 1:1 chat, message persistence, Kafka events.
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
    from services.messaging.core.mongo import init_mongo, close_mongo
    from services.messaging.core.redis_client import init_redis, close_redis
    from services.messaging.core.kafka_producer import init_producer, close_producer

    logger.info("messaging_service.startup")
    await init_mongo()
    await init_redis()
    await init_producer()
    yield
    logger.info("messaging_service.shutdown")
    await close_producer()
    await close_redis()
    await close_mongo()


app = create_app(
    title="ConvoSphere — Messaging Service",
    description="Real-time WebSocket messaging, persistence, event publishing.",
    lifespan=lifespan,
)

from services.messaging.routers import messages as messages_router  # noqa: E402
from services.messaging.routers import websocket as ws_router  # noqa: E402

app.include_router(messages_router.router, prefix="/api/v1/messages", tags=["messages"])
app.include_router(ws_router.router, tags=["websocket"])


if __name__ == "__main__":
    uvicorn.run(
        "services.messaging.main:app",
        host="0.0.0.0",
        port=settings.messaging_service_port,
        reload=settings.app_debug,
        log_level="debug" if settings.app_debug else "info",
    )
