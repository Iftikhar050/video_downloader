"""
Core configuration module for the Universal Video Downloader backend.
Loads settings from environment variables with sensible defaults.
"""

from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Frontend URL for CORS
    FRONTEND_URL: str = "http://localhost:5173"

    # Download settings
    DOWNLOAD_FOLDER: str = "./downloads"
    MAX_CONCURRENT_DOWNLOADS: int = 3
    DOWNLOAD_TIMEOUT: int = 300  # seconds

    # FFmpeg
    FFMPEG_PATH: str = ""

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def download_path(self) -> Path:
        """Return the download folder as a Path object."""
        path = Path(self.DOWNLOAD_FOLDER)
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache()
def get_settings() -> Settings:
    """Return a cached settings instance."""
    return Settings()
