"""Shared data structures."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

FORMATS = ("m4a", "mp4", "mp3", "flac", "wav", "original")


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for a download run."""

    output_dir: Path
    fmt: str = "m4a"
    name_template: str = "{title} - {uploader}"
    cover: bool = True
    metadata: bool = True
    overwrite: bool = False
    keep_temp: bool = False
    no_playlist: bool = False
    quiet: bool = False
    cookies_file: str | None = None
    cookies_from_browser: str | None = None
    proxy: str | None = None
    ffmpeg: str | None = None


@dataclass(frozen=True)
class EntryResult:
    """Result of processing one downloaded entry."""

    status: str
    path: Path
