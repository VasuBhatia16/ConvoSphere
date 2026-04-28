"""
shared/core/app_factory.py

Creates a pre-configured FastAPI application instance.
Every microservice calls create_app() to get a consistent base.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from shared.core.config import get_settings
from shared.core.exceptions import ConvoSphereError
from shared.core.logging import configure_logging, get_logger

logger = get_logger(__name__)
settings = get_settings()


def create_app(
    *,
    title: str,
    version: str = "0.1.0",
    description: str = "",
    lifespan: Callable | None = None,
) -> FastAPI:
    """
    Factory that returns a FastAPI app with:
    - Structured logging
    - CORS middleware
    - Domain exception handlers
    - /health endpoint
    """
    configure_logging()

    app = FastAPI(
        title=title,
        version=version,
        description=description,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ── CORS ─────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Domain exception handler ──────────────────────────────
    @app.exception_handler(ConvoSphereError)
    async def domain_exception_handler(
        request: Request, exc: ConvoSphereError
    ) -> JSONResponse:
        logger.warning("domain_error", path=request.url.path, detail=exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )

    # ── Health endpoint ───────────────────────────────────────
    @app.get("/health", tags=["ops"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": title}

    return app
