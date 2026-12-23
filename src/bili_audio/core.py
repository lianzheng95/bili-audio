"""Download and post-process a batch of URLs."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from yt_dlp import YoutubeDL

from .cover import download_cover, select_cover_url
from .downloader import (
    build_ydl_options,
    get_source_acodec,
    get_source_path,
    iter_entries,
)
from .errors import BiliAudioError, FFmpegNotFoundError
from .ffmpeg import convert_audio, find_ffmpeg
from .metadata import build_metadata, build_name_fields
from .models import EntryResult, Settings
from .naming import build_stem, validate_template
from .progress import DownloadProgress


def _entry_label(entry: dict[str, Any]) -> str:
    return str(entry.get("title") or entry.get("id") or "unknown")


def _create_temp_output(directory: Path, suffix: str) -> Path:
    fd, temp_name = tempfile.mkstemp(
        prefix=".bili-audio-",
        suffix=suffix,
        dir=str(directory),
    )
    os.close(fd)
    temp_path = Path(temp_name)
    if os.name != "nt":
        # mkstemp creates 0600 files; give finished downloads normal permissions.
        umask = os.umask(0)
        os.umask(umask)
        os.chmod(temp_path, 0o666 & ~umask)
    return temp_path


def _resolve_ffmpeg(settings: Settings) -> Path | None:
    if settings.fmt in {"m4a", "mp4", "mp3", "flac", "wav"}:
        return find_ffmpeg(settings.ffmpeg)
    try:
        return find_ffmpeg(settings.ffmpeg)
    except FFmpegNotFoundError:
        # Raw downloads do not need post-processing, and Bilibili provides
        # audio-only streams, so ffmpeg is optional for --format original.
        return None


def process_entry(
    entry: dict[str, Any],
    *,
    settings: Settings,
    temp_dir: Path,
    ffmpeg_path: Path | None,
    index: int,
    total: int,
    source_url: str,
) -> EntryResult:
    source_path = get_source_path(entry)
    if not source_path.is_file():
        raise BiliAudioError(f"Downloaded file not found: {source_path}")
    source_acodec = get_source_acodec(entry)
    if settings.fmt == "original":
        target_ext = source_path.suffix.lstrip(".").lower() or "bin"
    else:
        target_ext = settings.fmt

    fields = build_name_fields(entry, index, total)
    stem = build_stem(settings.name_template, fields, total)
    output_path = settings.output_dir / f"{stem}.{target_ext}"

    if output_path.exists():
        if output_path.is_dir():
            raise BiliAudioError(f"Output path is a directory: {output_path}")
        if not settings.overwrite:
            return EntryResult(status="skipped", path=output_path)

    cover_path: Path | None = None
    if settings.cover and settings.fmt not in {"original", "wav"}:
        cover_url = select_cover_url(entry)
        if cover_url:
            try:
                cover_path = download_cover(cover_url, temp_dir)
            except Exception as exc:
                if not settings.quiet:
                    print(
                        f"Warning: cover art not embedded for {_entry_label(entry)}: {exc}",
                        file=sys.stderr,
                    )

    metadata: dict[str, str] = {}
    if settings.metadata and settings.fmt != "original":
        metadata = build_metadata(entry, source_url)

    settings.output_dir.mkdir(parents=True, exist_ok=True)
    temp_output = _create_temp_output(settings.output_dir, f".{target_ext}")
    try:
        if settings.fmt == "original":
            shutil.copyfile(source_path, temp_output)
        else:
            if ffmpeg_path is None:
                raise BiliAudioError("ffmpeg is required to produce this format")
            convert_audio(
                ffmpeg=ffmpeg_path,
                source=source_path,
                output=temp_output,
                fmt=settings.fmt,
                metadata=metadata,
                cover=cover_path,
                source_acodec=source_acodec,
            )
        os.replace(temp_output, output_path)
    except BaseException:
        temp_output.unlink(missing_ok=True)
        raise

    return EntryResult(status="saved", path=output_path)


def run(urls: Sequence[str], settings: Settings) -> int:
    if not urls:
        raise BiliAudioError("No URLs provided.")
    validate_template(settings.name_template)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_path = _resolve_ffmpeg(settings)
    temp_dir = Path(tempfile.mkdtemp(prefix="bili-audio-"))
    progress = DownloadProgress(enabled=not settings.quiet)
    options = build_ydl_options(settings, temp_dir, ffmpeg_path, progress)
    saved = skipped = failed = 0

    try:
        with YoutubeDL(options) as ydl:
            for url in urls:
                progress.reset()
                try:
                    info = ydl.extract_info(url, download=True)
                except Exception as exc:
                    progress.close()
                    failed += 1
                    print(f"Failed to download {url}: {exc}", file=sys.stderr)
                    continue
                progress.close()
                if not info:
                    failed += 1
                    print(f"Failed to download {url}", file=sys.stderr)
                    continue
                entries = list(iter_entries(info))
                if not entries:
                    failed += 1
                    print(f"No downloadable audio found: {url}", file=sys.stderr)
                    continue
                total = len(entries)
                for index, entry in enumerate(entries, 1):
                    try:
                        result = process_entry(
                            entry,
                            settings=settings,
                            temp_dir=temp_dir,
                            ffmpeg_path=ffmpeg_path,
                            index=index,
                            total=total,
                            source_url=url,
                        )
                    except Exception as exc:
                        failed += 1
                        print(
                            f"Failed to process {_entry_label(entry)}: {exc}",
                            file=sys.stderr,
                        )
                        continue
                    if result.status == "saved":
                        saved += 1
                        if not settings.quiet:
                            print(f"Saved: {result.path}")
                    else:
                        skipped += 1
                        if not settings.quiet:
                            print(f"Skipped (already exists): {result.path}")
    finally:
        progress.close()
        if settings.keep_temp:
            print(f"Temporary files kept at: {temp_dir}", file=sys.stderr)
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)

    print(f"Done: {saved} saved, {skipped} skipped, {failed} failed.")
    return 1 if failed else 0
