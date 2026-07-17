"""
Pydantic request/response schemas for the video API endpoints.
"""

from typing import Optional
from pydantic import BaseModel, HttpUrl, Field


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class VideoInfoRequest(BaseModel):
    """Request body for POST /api/video/info."""
    url: str = Field(..., description="The video URL to extract metadata from.")


class VideoDownloadRequest(BaseModel):
    """Request body for POST /api/video/download."""
    url: str = Field(..., description="The video URL to download.")
    quality: str = Field(
        default="best",
        description=(
            "Desired quality. Examples: 'best', '1080p', '720p', '480p', "
            "'360p', '240p', 'audio'. Falls back to nearest available."
        ),
    )


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class QualityOption(BaseModel):
    """A single available download quality."""
    label: str = Field(..., description="Human-readable label, e.g. '1080p (42 MB)'.")
    value: str = Field(..., description="Quality key sent back in download request.")
    resolution: Optional[str] = Field(None, description="e.g. '1920x1080'.")
    filesize_mb: Optional[float] = Field(None, description="Approximate file size in MB.")
    has_audio: bool = Field(True, description="Whether this format includes an audio track.")
    ext: str = Field("mp4", description="File extension.")


class VideoInfoResponse(BaseModel):
    """Response body for POST /api/video/info."""
    title: str
    thumbnail: Optional[str] = None
    duration: Optional[int] = Field(None, description="Duration in seconds.")
    uploader: Optional[str] = None
    platform: str
    qualities: list[QualityOption] = []


class PlatformInfo(BaseModel):
    """Describes a supported video platform."""
    name: str
    key: str
    patterns: list[str]


class SupportedPlatformsResponse(BaseModel):
    """Response body for GET /api/supported-platforms."""
    platforms: list[PlatformInfo]
