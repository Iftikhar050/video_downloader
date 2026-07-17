"""
Video metadata extraction service using yt-dlp.

Extracts title, thumbnail, duration, uploader, and available quality options
from supported video platforms.
"""

import logging
from typing import Any

import yt_dlp

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# yt-dlp options for metadata-only extraction
# ---------------------------------------------------------------------------

def _ydl_opts(url: str, platform: str) -> dict[str, Any]:
    """Return yt-dlp options tailored for metadata extraction."""
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "no_color": True,
        "extract_flat": False,
        "skip_download": True,
        # Use a generic user-agent to avoid basic blocks
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        },
        "socket_timeout": 30,
        "retries": 3,
        "extractor_retries": 3,
    }

    # Platform-specific tweaks
    if platform == "instagram":
        # Instagram often requires cookies for private content
        opts["http_headers"]["Referer"] = "https://www.instagram.com/"

    return opts


# ---------------------------------------------------------------------------
# Format parsing helpers
# ---------------------------------------------------------------------------

def _format_size(size_bytes: float | None) -> float | None:
    """Convert bytes to megabytes, rounded to 2 decimal places."""
    if size_bytes is None:
        return None
    return round(size_bytes / (1024 * 1024), 2)


def _resolution_label(height: int | None, width: int | None) -> str | None:
    """Build a human-readable resolution string like '1920x1080'."""
    if height and width:
        return f"{width}x{height}"
    if height:
        return f"{height}p"
    return None


def _build_quality_options(formats: list[dict]) -> list[dict]:
    """
    Parse yt-dlp format list into a clean list of quality options.

    Returns deduplicated options sorted by resolution descending.
    """
    seen_resolutions: set[str] = set()
    qualities: list[dict] = []

    for fmt in formats:
        # Skip audio-only formats unless we're building the audio option
        vcodec = fmt.get("vcodec", "none")
        acodec = fmt.get("acodec", "none")
        height = fmt.get("height")
        width = fmt.get("width")
        filesize = fmt.get("filesize") or fmt.get("filesize_approx")
        ext = fmt.get("ext", "mp4")

        # Video formats
        if vcodec and vcodec != "none" and height:
            res_label = f"{height}p"
            if res_label in seen_resolutions:
                continue
            seen_resolutions.add(res_label)

            has_audio = acodec not in (None, "none", "")
            filesize_mb = _format_size(filesize)
            resolution = _resolution_label(height, width)
            label = f"{res_label}"
            if filesize_mb:
                label += f" ({filesize_mb:.1f} MB)"
            if not has_audio:
                label += " [video only]"

            qualities.append({
                "label": label,
                "value": res_label,
                "resolution": resolution,
                "filesize_mb": filesize_mb,
                "has_audio": has_audio,
                "ext": ext,
            })

    # Sort by resolution descending
    def _sort_key(q: dict) -> int:
        res = q.get("resolution", "")
        try:
            return int(res.split("x")[-1]) if "x" in (res or "") else int(res.replace("p", ""))
        except (ValueError, AttributeError):
            return 0

    qualities.sort(key=_sort_key, reverse=True)

    # Add audio-only option (for YouTube)
    has_audio_format = any(
        fmt.get("acodec") not in (None, "none", "") and fmt.get("vcodec") in (None, "none", "")
        for fmt in formats
    )
    if has_audio_format or any(q.get("has_audio") for q in qualities):
        qualities.append({
            "label": "Audio Only (MP3)",
            "value": "audio",
            "resolution": None,
            "filesize_mb": None,
            "has_audio": True,
            "ext": "mp3",
        })

    # If no qualities found, add a "best" fallback
    if not qualities:
        qualities.append({
            "label": "Best Available",
            "value": "best",
            "resolution": None,
            "filesize_mb": None,
            "has_audio": True,
            "ext": "mp4",
        })

    return qualities


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_video_metadata(url: str, platform: str) -> dict:
    """
    Extract full video metadata from the given URL using yt-dlp.

    Raises ValueError with a user-friendly message on known errors.
    Returns a dict matching the VideoInfoResponse schema.
    """
    opts = _ydl_opts(url, platform)

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as exc:
        error_msg = str(exc).lower()
        if "private" in error_msg:
            raise ValueError("This video is private and cannot be accessed.")
        if "geo" in error_msg or "region" in error_msg:
            raise ValueError("This video is not available in your region.")
        if "removed" in error_msg or "deleted" in error_msg or "not available" in error_msg:
            raise ValueError("This video has been removed or is no longer available.")
        if "age" in error_msg:
            raise ValueError("This video is age-restricted and cannot be downloaded.")
        raise ValueError(f"Could not extract video information: {exc}")
    except Exception as exc:
        raise ValueError(f"An unexpected error occurred: {exc}")

    if info is None:
        raise ValueError("No video information could be extracted.")

    # Build the response
    formats = info.get("formats") or []
    qualities = _build_quality_options(formats)

    # Safely convert duration to an integer to prevent Pydantic validation errors
    duration = None
    duration_val = info.get("duration")
    if duration_val is not None:
        try:
            duration = int(round(float(duration_val)))
        except (ValueError, TypeError):
            duration = None

    return {
        "title": info.get("title", "Unknown Title"),
        "thumbnail": info.get("thumbnail"),
        "duration": duration,
        "uploader": info.get("uploader") or info.get("channel") or info.get("creator"),
        "platform": platform,
        "qualities": qualities,
    }
