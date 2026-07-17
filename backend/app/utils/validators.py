"""
URL validation utilities for supported video platforms.

Each platform has a set of regex patterns that match valid video URLs.
"""

import re
from typing import Optional

# ---------------------------------------------------------------------------
# Platform URL patterns
# ---------------------------------------------------------------------------

PLATFORM_PATTERNS: dict[str, list[re.Pattern]] = {
    "youtube": [
        re.compile(r"https?://([a-z0-9.-]+\.)?youtube\.com/.*", re.IGNORECASE),
        re.compile(r"https?://([a-z0-9.-]+\.)?youtu\.be/.*", re.IGNORECASE),
    ],
    "instagram": [
        re.compile(r"https?://([a-z0-9.-]+\.)?instagram\.com/.*", re.IGNORECASE),
    ],
    "facebook": [
        re.compile(r"https?://([a-z0-9.-]+\.)?facebook\.com/.*", re.IGNORECASE),
        re.compile(r"https?://fb\.watch/.*", re.IGNORECASE),
    ],
    "tiktok": [
        re.compile(r"https?://([a-z0-9.-]+\.)?tiktok\.com/.*", re.IGNORECASE),
    ],
}


def validate_url(url: str) -> bool:
    """
    Check whether *url* matches any supported platform pattern.

    Returns True if the URL is valid and from a supported platform.
    """
    for patterns in PLATFORM_PATTERNS.values():
        for pattern in patterns:
            if pattern.match(url):
                return True
    return False


def extract_platform(url: str) -> str:
    """
    Identify which platform a URL belongs to.

    Returns the platform key (e.g. 'youtube', 'instagram') or 'unknown'.
    """
    for platform, patterns in PLATFORM_PATTERNS.items():
        for pattern in patterns:
            if pattern.match(url):
                return platform
    return "unknown"
