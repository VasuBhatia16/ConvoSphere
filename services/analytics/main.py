"""
services/analytics/main.py

Analytics Service entry point.
Kafka consumer — aggregates events for metrics, dashboards, reporting.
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
    from services.analytics.core.kafka_consumer import start_consumer, stop_consumer

    logger.info("analytics_service.startup")
    await start_consumer()
    yield
    logger.info("analytics_service.shutdown")
    await stop_consumer()


app = create_app(
    title="ConvoSphere — Analytics Service",
    description="Kafka consumer for event aggregation and analytics.",
    lifespan=lifespan,
)

from services.analytics.routers import analytics as analytics_router  # noqa: E402

app.include_router(analytics_router.router, prefix="/api/v1/analytics", tags=["analytics"])


if __name__ == "__main__":
    uvicorn.run(
        "services.analytics.main:app",
        host="0.0.0.0",
        port=settings.analytics_service_port,
        reload=False,
    )
