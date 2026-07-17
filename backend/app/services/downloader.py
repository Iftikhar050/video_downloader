"""
Video download service using yt-dlp with FFmpeg merging and SSE progress.

Handles:
- Quality selection and format picking
- Audio/video merging via FFmpeg
- Audio-only (MP3) extraction
- Real-time progress reporting via async generator (SSE events)
- Automatic temp file cleanup
"""

import asyncio
import json
import logging
import os
import re
import shutil
import time
import uuid
from pathlib import Path
from typing import Any, AsyncGenerator

import yt_dlp

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _is_ffmpeg_available() -> bool:
    """Check whether ffmpeg is available on the system PATH or configured path."""
    settings = get_settings()
    if settings.FFMPEG_PATH:
        return Path(settings.FFMPEG_PATH).exists()
    return shutil.which("ffmpeg") is not None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sanitize_filename(name: str) -> str:
    """Remove or replace characters that are unsafe for file names."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", "_", name)
    return name[:200]  # cap length


def _quality_to_format_selector(quality: str, platform: str) -> str:
    """
    Map a quality label (e.g. '1080p', 'audio', 'best') to a yt-dlp
    format selector string.

    When FFmpeg is NOT available, we avoid format merging (bestvideo+bestaudio)
    and instead prefer single-file formats that already contain audio+video.
    """
    has_ffmpeg = _is_ffmpeg_available()

    if quality == "best" or quality == "highest":
        if has_ffmpeg:
            return "bestvideo+bestaudio/best"
        # Without FFmpeg, pick the best single file with both streams
        return "best"

    if quality == "audio":
        if has_ffmpeg:
            return "bestaudio/best"
        # Without FFmpeg we can't convert to MP3, get best audio file as-is
        return "bestaudio/best"

    # Try to match a specific resolution like '1080p'
    match = re.match(r"^(\d+)p$", quality)
    if match:
        height = match.group(1)
        if has_ffmpeg:
            # Merge best video at this height with best audio
            return (
                f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best"
            )
        # Without FFmpeg, prefer a single file at this resolution with audio
        return (
            f"best[height<={height}]/best"
        )

    # Fallback
    if has_ffmpeg:
        return "bestvideo+bestaudio/best"
    return "best"


def _build_download_opts(
    url: str,
    platform: str,
    quality: str,
    output_dir: Path,
    output_template: str,
    progress_queue: asyncio.Queue,
) -> dict[str, Any]:
    """Build yt-dlp options for the actual download."""
    settings = get_settings()
    format_selector = _quality_to_format_selector(quality, platform)

    opts: dict[str, Any] = {
        "format": format_selector,
        "outtmpl": str(output_dir / output_template),
        "merge_output_format": "mp4" if quality != "audio" else "mp3",
        "quiet": True,
        "no_warnings": True,
        "no_color": True,
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        },
        "socket_timeout": 60,
        "retries": 3,
        "fragment_retries": 5,
        # Progress hook is attached below
    }

    if settings.FFMPEG_PATH:
        opts["ffmpeg_location"] = settings.FFMPEG_PATH

    if quality == "audio":
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]

    if platform == "instagram":
        opts["http_headers"]["Referer"] = "https://www.instagram.com/"

    return opts


# ---------------------------------------------------------------------------
# Progress hook (runs inside yt-dlp's thread, pushes to async queue)
# ---------------------------------------------------------------------------

def _make_progress_hook(progress_queue: asyncio.Queue, loop: asyncio.AbstractEventLoop):
    """
    Return a yt-dlp progress hook that pushes progress dicts onto the
    given asyncio.Queue so the SSE generator can consume them.
    """

    def hook(d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("speed") or 0
            eta = d.get("eta") or 0
            percent = (downloaded / total * 100) if total > 0 else 0

            event = {
                "type": "progress",
                "data": {
                    "status": "downloading",
                    "percent": round(percent, 1),
                    "speed": f"{speed / (1024 * 1024):.2f} MB/s" if speed else "calculating...",
                    "eta": f"{int(eta // 60):02d}:{int(eta % 60):02d}" if eta else "calculating...",
                    "downloaded_bytes": downloaded,
                    "total_bytes": total,
                },
            }
            loop.call_soon_threadsafe(progress_queue.put_nowait, event)

        elif status == "finished":
            event = {
                "type": "progress",
                "data": {
                    "status": "merging",
                    "percent": 100.0,
                    "speed": "",
                    "eta": "",
                },
            }
            loop.call_soon_threadsafe(progress_queue.put_nowait, event)

    return hook


# ---------------------------------------------------------------------------
# Main download coroutine (async generator yielding SSE events)
# ---------------------------------------------------------------------------

async def download_video(
    url: str,
    platform: str,
    quality: str,
) -> AsyncGenerator[dict, None]:
    """
    Download the video at the specified quality and yield SSE events:

    - progress events during download (status, percent, speed, eta)
    - a final 'complete' event with the filename and file size
    - or an 'error' event on failure

    The final file is served from the downloads/ directory; the caller
    is responsible for cleanup after the client has received the file.
    """
    settings = get_settings()
    download_dir = settings.download_path / str(uuid.uuid4())
    download_dir.mkdir(parents=True, exist_ok=True)

    output_template = "%(title)s.%(ext)s"

    # Queue for progress events from yt-dlp's sync callback
    progress_queue: asyncio.Queue = asyncio.Queue()
    loop = asyncio.get_running_loop()

    yield {
        "type": "progress",
        "data": {"status": "connecting", "percent": 0, "speed": "", "eta": ""},
    }

    opts = _build_download_opts(url, platform, quality, download_dir, output_template, progress_queue)
    opts["progress_hooks"] = [_make_progress_hook(progress_queue, loop)]

    # Run yt-dlp in a background thread so we can stream progress
    download_error: Exception | None = None
    downloaded_file: Path | None = None

    async def _run_download():
        nonlocal download_error, downloaded_file
        try:
            def _sync_download():
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    # Find the actual downloaded file
                    if info:
                        filename = ydl.prepare_filename(info)
                        # Handle format conversion (mp3, merged mp4, etc.)
                        base = Path(filename)
                        for candidate in [
                            base.with_suffix(".mp4"),
                            base.with_suffix(".mp3"),
                            base.with_suffix(".webm"),
                            base.with_suffix(".mkv"),
                            base,
                        ]:
                            if candidate.exists():
                                return candidate
                        return base
                return None

            result = await asyncio.to_thread(_sync_download)
            if result and result.exists():
                downloaded_file = result
        except Exception as exc:
            download_error = exc

    # Start download task
    download_task = asyncio.create_task(_run_download())

    # Yield progress events as they arrive
    while not download_task.done():
        try:
            event = await asyncio.wait_for(progress_queue.get(), timeout=0.5)
            yield event
        except asyncio.TimeoutError:
            continue

    # Drain remaining events
    while not progress_queue.empty():
        yield progress_queue.get_nowait()

    await download_task

    if download_error:
        # Cleanup
        _cleanup_dir(download_dir)
        yield {
            "type": "error",
            "data": {"message": str(download_error)},
        }
        return

    if not downloaded_file or not downloaded_file.exists():
        _cleanup_dir(download_dir)
        yield {
            "type": "error",
            "data": {"message": "Download completed but file not found."},
        }
        return

    # Final success event - include file_path so the route can register a session
    file_size = downloaded_file.stat().st_size
    safe_name = _sanitize_filename(downloaded_file.name)

    yield {
        "type": "complete",
        "data": {
            "status": "complete",
            "filename": safe_name,
            "filesize_bytes": file_size,
            "filesize_mb": round(file_size / (1024 * 1024), 2),
            "file_path": str(downloaded_file.resolve()),
        },
    }


def _cleanup_dir(path: Path) -> None:
    """Remove a temporary download directory and all its contents."""
    try:
        import shutil
        if path.exists():
            shutil.rmtree(path, ignore_errors=True)
    except Exception as exc:
        logger.warning("Failed to cleanup download dir %s: %s", path, exc)
