"""
services/ai/main.py

AI Service entry point.
Handles: spam detection, message summarization, smart replies.
Consumes from Kafka; also exposes HTTP endpoints for synchronous calls.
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
    from services.ai.core.kafka_consumer import start_consumer, stop_consumer

    logger.info("ai_service.startup")
    await start_consumer()
    yield
    logger.info("ai_service.shutdown")
    await stop_consumer()


app = create_app(
    title="ConvoSphere — AI Service",
    description="Spam detection, summarization, smart replies.",
    lifespan=lifespan,
)

from services.ai.routers import ai as ai_router  # noqa: E402

app.include_router(ai_router.router, prefix="/api/v1/ai", tags=["ai"])


if __name__ == "__main__":
    uvicorn.run(
        "services.ai.main:app",
        host="0.0.0.0",
        port=settings.ai_service_port,
        reload=settings.app_debug,
    )
