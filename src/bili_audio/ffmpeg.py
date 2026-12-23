"""ffmpeg discovery and remux/transcode helpers."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Mapping
from pathlib import Path

from .errors import FFmpegError, FFmpegNotFoundError

FFMPEG_ENV_VAR = "BILI_AUDIO_FFMPEG"
_MUXER_BY_FORMAT = {
    "m4a": "ipod",
    "mp4": "mp4",
    "mp3": "mp3",
    "flac": "flac",
    "wav": "wav",
}
_INSTALL_HINT = """\
ffmpeg was not found. Install it and make sure it is on PATH:
  macOS:          brew install ffmpeg
  Debian/Ubuntu:  sudo apt install ffmpeg
  Windows:        winget install Gyan.FFmpeg
Alternatively, install the optional bundled binary:
  pip install "bili-audio[ffmpeg]"
Or pass an explicit path with --ffmpeg /path/to/ffmpeg.
"""


def _resolve_explicit(path: str) -> Path:
    candidate = Path(path).expanduser()
    if candidate.is_dir():
        for name in ("ffmpeg", "ffmpeg.exe"):
            executable = candidate / name
            if executable.is_file():
                return executable
        raise FFmpegNotFoundError(f"No ffmpeg executable found in directory: {candidate}")
    if not candidate.is_file():
        raise FFmpegNotFoundError(f"ffmpeg not found at: {candidate}\n\n{_INSTALL_HINT}")
    return candidate


def find_ffmpeg(explicit: str | None = None) -> Path:
    """Locate ffmpeg from an explicit path, the environment, PATH, or imageio."""

    if explicit:
        return _resolve_explicit(explicit)
    environment_path = os.environ.get(FFMPEG_ENV_VAR)
    if environment_path:
        return _resolve_explicit(environment_path)
    found = shutil.which("ffmpeg")
    if found:
        return Path(found)
    try:
        import imageio_ffmpeg
    except ImportError:
        pass
    else:
        try:
            bundled = Path(imageio_ffmpeg.get_ffmpeg_exe())
        except Exception:
            bundled = None
        if bundled and bundled.is_file():
            return bundled
    raise FFmpegNotFoundError(_INSTALL_HINT)


def _is_aac(acodec: str) -> bool:
    codec = acodec.strip().lower()
    return codec.startswith("mp4a") or codec.startswith("aac")


def build_ffmpeg_command(
    ffmpeg: Path,
    source: Path,
    output: Path,
    fmt: str,
    metadata: Mapping[str, str],
    cover: Path | None,
    source_acodec: str,
) -> list[str]:
    """Build an ffmpeg command for one target format."""

    if fmt not in {"m4a", "mp4", "mp3", "flac", "wav"}:
        raise ValueError(f"Unsupported ffmpeg output format: {fmt}")

    command = [
        str(ffmpeg),
        "-hide_banner",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(source),
    ]
    use_cover = cover is not None and fmt != "wav"
    if use_cover:
        command += ["-i", str(cover)]
    command += ["-map", "0:a:0"]
    if use_cover:
        command += [
            "-map",
            "1:v:0",
            "-c:v",
            "mjpeg",
            "-q:v",
            "2",
            "-disposition:v:0",
            "attached_pic",
        ]
    command += ["-map_metadata", "-1"]

    if fmt in {"m4a", "mp4"}:
        if _is_aac(source_acodec):
            command += ["-c:a", "copy"]
        else:
            command += ["-c:a", "aac", "-b:a", "256k"]
        command += ["-movflags", "+faststart"]
    elif fmt == "mp3":
        command += ["-c:a", "libmp3lame", "-b:a", "320k", "-id3v2_version", "3"]
    elif fmt == "flac":
        command += ["-c:a", "flac", "-compression_level", "8"]
    elif fmt == "wav":
        command += ["-c:a", "pcm_s16le"]

    for key, value in metadata.items():
        if value:
            command += ["-metadata", f"{key}={value}"]

    command += ["-f", _MUXER_BY_FORMAT[fmt]]
    command.append(str(output))
    return command


def run_ffmpeg(command: list[str]) -> None:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        raise FFmpegError(f"Could not run ffmpeg: {exc}") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise FFmpegError(f"ffmpeg failed (exit {result.returncode}):\n{detail}")


def convert_audio(
    *,
    ffmpeg: Path,
    source: Path,
    output: Path,
    fmt: str,
    metadata: Mapping[str, str],
    cover: Path | None,
    source_acodec: str,
) -> None:
    command = build_ffmpeg_command(
        ffmpeg=ffmpeg,
        source=source,
        output=output,
        fmt=fmt,
        metadata=metadata,
        cover=cover,
        source_acodec=source_acodec,
    )
    run_ffmpeg(command)
    if not output.is_file() or output.stat().st_size == 0:
        raise FFmpegError(f"ffmpeg did not create a usable output file: {output}")
