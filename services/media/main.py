"""
services/media/main.py

Media Service entry point.
Handles: file upload, S3/MinIO storage, presigned URL generation.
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
    from services.media.core.storage import init_storage

    logger.info("media_service.startup")
    await init_storage()
    yield
    logger.info("media_service.shutdown")


app = create_app(
    title="ConvoSphere — Media Service",
    description="File upload, storage, presigned URL generation.",
    lifespan=lifespan,
)

from services.media.routers import media as media_router  # noqa: E402

app.include_router(media_router.router, prefix="/api/v1/media", tags=["media"])


if __name__ == "__main__":
    uvicorn.run(
        "services.media.main:app",
        host="0.0.0.0",
        port=settings.media_service_port,
        reload=settings.app_debug,
    )
