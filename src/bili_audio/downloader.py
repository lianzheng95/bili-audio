"""yt-dlp integration."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

from .errors import CookieError, DownloadError
from .models import Settings

_COOKIES_FROM_BROWSER_RE = re.compile(
    r"""(?x)
    (?P<name>[^+:]+)
    (?:\s*\+\s*(?P<keyring>[^:]+))?
    (?:\s*:\s*(?!:)(?P<profile>.+?))?
    (?:\s*::\s*(?P<container>.+))?
    """,
)


def parse_cookies_from_browser(value: str) -> tuple[str, str | None, str | None, str | None]:
    """Parse BROWSER[+KEYRING][:PROFILE][::CONTAINER] like yt-dlp does."""

    match = _COOKIES_FROM_BROWSER_RE.fullmatch(value.strip())
    if match is None:
        raise CookieError(f"Invalid --cookies-from-browser value: {value!r}")
    browser_name = match.group("name").lower()
    profile = match.group("profile")
    keyring = match.group("keyring")
    if keyring is not None:
        keyring = keyring.upper()
    container = match.group("container")
    return browser_name, profile, keyring, container


def build_ydl_options(
    settings: Settings,
    temp_dir: Path,
    ffmpeg_path: Path | None,
    progress_hook: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    options: dict[str, Any] = {
        "format": "bestaudio/best",
        "outtmpl": "%(id)s-%(playlist_index)s.%(ext)s",
        "paths": {"home": str(temp_dir)},
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": True,
        "noprogress": True,
        "noplaylist": settings.no_playlist,
        "overwrites": True,
        "restrictfilenames": True,
        "writethumbnail": False,
        "writeinfojson": False,
        "writesubtitles": False,
        "writedescription": False,
        "postprocessors": [],
        "cachedir": False,
        "socket_timeout": 30,
        "color": "never",
    }
    if ffmpeg_path is not None:
        options["ffmpeg_location"] = str(ffmpeg_path)
    if settings.cookies_file:
        options["cookiefile"] = settings.cookies_file
    if settings.cookies_from_browser:
        options["cookiesfrombrowser"] = parse_cookies_from_browser(settings.cookies_from_browser)
    if settings.proxy:
        options["proxy"] = settings.proxy
    if progress_hook is not None:
        options["progress_hooks"] = [progress_hook]
    return options


def iter_entries(info: dict[str, Any] | None) -> Iterator[dict[str, Any]]:
    """Flatten playlists and multi-part videos into individual entries."""

    if not info:
        return
    entries = info.get("entries")
    if entries is None:
        yield info
        return
    for entry in entries:
        yield from iter_entries(entry)


def get_source_path(entry: dict[str, Any]) -> Path:
    downloads = entry.get("requested_downloads") or []
    for download in downloads:
        filepath = download.get("filepath")
        if filepath:
            return Path(filepath)
    filepath = entry.get("filepath")
    if filepath:
        return Path(filepath)
    raise DownloadError(
        f"Could not determine the downloaded file for {entry.get('title') or entry.get('id')}"
    )


def get_source_acodec(entry: dict[str, Any]) -> str:
    codec = entry.get("acodec")
    return codec.lower() if isinstance(codec, str) else ""
