"""
services/call_signaling/main.py

Call Signaling Service entry point.
Handles: WebRTC signaling (SDP/ICE), room management via WebSockets.
Does NOT handle media streaming — that's the SFU's job.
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
    from services.call_signaling.core.redis_client import init_redis, close_redis

    logger.info("call_signaling_service.startup")
    await init_redis()
    yield
    logger.info("call_signaling_service.shutdown")
    await close_redis()


app = create_app(
    title="ConvoSphere — Call Signaling Service",
    description="WebRTC SDP/ICE signaling, call room management.",
    lifespan=lifespan,
)

from services.call_signaling.routers import signaling as signaling_router  # noqa: E402

app.include_router(signaling_router.router, tags=["signaling"])


if __name__ == "__main__":
    uvicorn.run(
        "services.call_signaling.main:app",
        host="0.0.0.0",
        port=settings.call_signaling_service_port,
        reload=settings.app_debug,
    )
