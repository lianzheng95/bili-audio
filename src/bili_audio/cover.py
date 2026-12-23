"""Fetch cover art for embedding into audio files."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import Request, urlopen

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0 Safari/537.36"
    ),
    "Referer": "https://www.bilibili.com/",
}
_MAX_BYTES = 10 * 1024 * 1024
_CONTENT_TYPE_SUFFIX = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/bmp": ".bmp",
}
_ALLOWED_SUFFIXES = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"})


def _normalize_url(url: str) -> str:
    if url.startswith("//"):
        return f"https:{url}"
    return url


def select_cover_url(entry: dict[str, Any]) -> str | None:
    """Pick the best available thumbnail URL from a yt-dlp entry."""

    thumbnail = entry.get("thumbnail")
    if isinstance(thumbnail, str) and thumbnail:
        return _normalize_url(thumbnail)
    thumbnails = entry.get("thumbnails") or []
    best_url: str | None = None
    best_area = -1
    for thumb in thumbnails:
        if not isinstance(thumb, dict):
            continue
        url = thumb.get("url")
        if not isinstance(url, str) or not url:
            continue
        area = int(thumb.get("width") or 0) * int(thumb.get("height") or 0)
        if area > best_area:
            best_area = area
            best_url = url
    return _normalize_url(best_url) if best_url else None


def _suffix_from_content_type(content_type: str) -> str | None:
    mime = content_type.split(";", 1)[0].strip().lower()
    return _CONTENT_TYPE_SUFFIX.get(mime)


def _suffix_from_url(url: str) -> str | None:
    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix if suffix in _ALLOWED_SUFFIXES else None


def download_cover(url: str, dest_dir: Path) -> Path:
    """Download an image into *dest_dir* and return its temporary path."""

    request = Request(_normalize_url(url), headers=_HEADERS)
    with urlopen(request, timeout=30) as response:
        content_type = response.headers.get("Content-Type", "")
        mime = content_type.split(";", 1)[0].strip().lower()
        if mime.startswith("text/"):
            raise ValueError("cover URL returned text instead of an image")
        data = response.read(_MAX_BYTES + 1)
        if len(data) > _MAX_BYTES:
            raise ValueError("cover image is larger than 10 MiB")
        if not data:
            raise ValueError("cover image is empty")
        suffix = _suffix_from_content_type(content_type) or _suffix_from_url(url) or ".jpg"
    fd, filename = tempfile.mkstemp(prefix="cover-", suffix=suffix, dir=str(dest_dir))
    with os.fdopen(fd, "wb") as file_handle:
        file_handle.write(data)
    return Path(filename)
