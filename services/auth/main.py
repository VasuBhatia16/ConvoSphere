"""
services/auth/main.py

Auth Service entry point.
Handles: signup, login, JWT issuance, token refresh.
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

import uvicorn

from shared.core.app_factory import create_app
from shared.core.config import get_settings
from shared.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app):  # type: ignore[type-arg]
    """Startup / shutdown lifecycle for the Auth Service."""
    from services.auth.core.database import init_db, close_db

    logger.info("auth_service.startup")
    await init_db()
    yield
    logger.info("auth_service.shutdown")
    await close_db()


app = create_app(
    title="ConvoSphere — Auth Service",
    description="User registration, login, JWT authentication.",
    lifespan=lifespan,
)

# ── Routers ──────────────────────────────────────────────────
from services.auth.routers import auth as auth_router  # noqa: E402

app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["auth"])


if __name__ == "__main__":
    uvicorn.run(
        "services.auth.main:app",
        host="0.0.0.0",
        port=settings.auth_service_port,
        reload=settings.app_debug,
        log_level="debug" if settings.app_debug else "info",
    )
