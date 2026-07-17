"""
Universal Video Downloader - FastAPI Backend Entry Point.

This is the main application file that sets up the FastAPI server,
CORS middleware, logging, and registers all API routes.
"""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.api.routes import router


# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------

def setup_logging() -> None:
    """Configure application-wide logging."""
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("logs/app.log", encoding="utf-8"),
        ],
    )
    import yt_dlp.version
    logging.info("Python executable: %s", sys.executable)
    logging.info("yt-dlp version: %s", yt_dlp.version.__version__)
    # Suppress noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("yt_dlp").setLevel(logging.WARNING)


# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run setup tasks on startup and cleanup on shutdown."""
    setup_logging()
    settings = get_settings()
    # Ensure required directories exist
    settings.download_path.mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    logging.info("Universal Video Downloader backend started on %s:%s", settings.HOST, settings.PORT)
    yield
    logging.info("Universal Video Downloader backend shutting down.")


# ---------------------------------------------------------------------------
# FastAPI application factory
# ---------------------------------------------------------------------------

def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Universal Video Downloader API",
        version="1.0.0",
        description=(
            "A production-ready backend for downloading videos from "
            "YouTube, Instagram, Facebook, and TikTok using yt-dlp."
        ),
        lifespan=lifespan,
    )

    # -- CORS ------------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # -- Routes ----------------------------------------------------------------
    app.include_router(router, prefix="/api")

    # -- Health check ----------------------------------------------------------
    @app.get("/health")
    async def health_check():
        return {"status": "ok", "service": "universal-video-downloader"}

    return app


app = create_app()

