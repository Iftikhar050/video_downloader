"""
API route definitions for the Universal Video Downloader.

Endpoints:
    POST /api/video/info          - Extract video metadata from a URL
    POST /api/video/download      - Download video and stream progress via SSE
    GET  /api/video/file/{id}     - Serve a completed download file (and clean up)
    GET  /api/supported-platforms - List supported video platforms
"""

import asyncio
import json
import logging
import shutil
from pathlib import Path
import uuid

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse

from app.core.config import get_settings
from app.schemas.video import (
    VideoInfoRequest,
    VideoInfoResponse,
    VideoDownloadRequest,
    SupportedPlatformsResponse,
)
from app.utils.validators import validate_url, extract_platform
from app.services.metadata import extract_video_metadata
from app.services.downloader import download_video

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory store for completed downloads (session_id -> file path)
_download_sessions: dict[str, Path] = {}


def cleanup_file(path: Path) -> None:
    """Clean up the temporary file and its parent folder (the session folder)."""
    try:
        if path.exists():
            path.unlink()
            logger.info("Cleaned up temporary file: %s", path)
        parent = path.parent
        settings = get_settings()
        # Verify the parent is a subdirectory inside the configured downloads folder
        # before recursively deleting it, as a safety measure.
        if (
            parent.exists()
            and parent.is_dir()
            and parent != settings.download_path
            and settings.download_path in parent.parents
        ):
            shutil.rmtree(parent, ignore_errors=True)
            logger.info("Cleaned up temporary download directory: %s", parent)
    except Exception as exc:
        logger.warning("Error cleaning up temporary files for path %s: %s", path, exc)


# ---------------------------------------------------------------------------
# Supported platforms
# ---------------------------------------------------------------------------

@router.get("/supported-platforms", response_model=SupportedPlatformsResponse)
async def get_supported_platforms():
    """Return the list of supported video platforms."""
    return SupportedPlatformsResponse(
        platforms=[
            {"name": "YouTube", "key": "youtube", "patterns": ["youtube.com", "youtu.be"]},
            {"name": "Instagram", "key": "instagram", "patterns": ["instagram.com"]},
            {"name": "Facebook", "key": "facebook", "patterns": ["facebook.com", "fb.watch"]},
            {"name": "TikTok", "key": "tiktok", "patterns": ["tiktok.com"]},
        ]
    )


# ---------------------------------------------------------------------------
# Video metadata
# ---------------------------------------------------------------------------

@router.post("/video/info", response_model=VideoInfoResponse)
async def get_video_info(request: VideoInfoRequest):
    """
    Validate the provided URL and extract video metadata using yt-dlp.

    Returns title, thumbnail, duration, uploader, and available qualities.
    """
    url = request.url.strip()

    if not validate_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid URL. Please enter a valid YouTube, Instagram, Facebook, or TikTok URL.",
        )

    platform = extract_platform(url)
    logger.info("Fetching metadata for %s URL: %s", platform, url)

    try:
        metadata = await asyncio.to_thread(extract_video_metadata, url, platform)
    except ValueError as exc:
        logger.warning("Metadata extraction failed for %s: %s", url, exc)
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        logger.exception("Unexpected error fetching metadata for %s", url)
        raise HTTPException(
            status_code=500,
            detail="Failed to extract video information. Please try again.",
        )

    return VideoInfoResponse(**metadata)


# ---------------------------------------------------------------------------
# Video download (SSE progress stream, then file endpoint)
# ---------------------------------------------------------------------------

@router.post("/video/download")
async def download_video_endpoint(request: VideoDownloadRequest):
    """
    Start downloading the video at the selected quality.

    Streams progress updates via Server-Sent Events. When the download
    completes, the final event contains a `session_id` the frontend uses
    to fetch the file from GET /api/video/file/{session_id}.
    """
    url = request.url.strip()
    quality = request.quality

    if not validate_url(url):
        raise HTTPException(status_code=400, detail="Invalid URL.")

    platform = extract_platform(url)
    logger.info("Starting download: platform=%s quality=%s url=%s", platform, quality, url)

    async def event_stream():
        """Generator that yields SSE events during the download."""
        try:
            async for event in download_video(url, platform, quality):
                if event["type"] == "complete":
                    # Register file for serving via /api/video/file/{session_id}
                    session_id = str(uuid.uuid4())
                    file_path = Path(event["data"].pop("file_path"))
                    _download_sessions[session_id] = file_path
                    event["data"]["session_id"] = session_id
                    # Use relative URL so the browser downloads via its native save dialog
                    event["data"]["download_url"] = (
                        f"/api/video/file/{session_id}"
                    )
                yield f"event: {event['type']}\ndata: {json.dumps(event['data'])}\n\n"
        except ValueError as exc:
            yield f"event: error\ndata: {json.dumps({'message': str(exc)})}\n\n"
        except Exception as exc:
            logger.exception("Download failed for %s", url)
            yield (
                f"event: error\n"
                f"data: {json.dumps({'message': 'Download failed unexpectedly. Please try again.'})}\n\n"
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ---------------------------------------------------------------------------
# File serving endpoint
# ---------------------------------------------------------------------------

@router.get("/video/file/{session_id}")
async def get_downloaded_file(session_id: str, background_tasks: BackgroundTasks):
    """
    Serve a completed download file for the given session.

    The file is automatically cleaned up after serving.
    """
    file_path = _download_sessions.pop(session_id, None)
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found or expired.")

    background_tasks.add_task(cleanup_file, file_path)
    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type="application/octet-stream",
    )
