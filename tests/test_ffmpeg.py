from __future__ import annotations

from pathlib import Path

import pytest

from bili_audio.errors import FFmpegNotFoundError
from bili_audio.ffmpeg import FFMPEG_ENV_VAR, build_ffmpeg_command, find_ffmpeg


def _command(fmt: str, *, cover: bool = True, acodec: str = "mp4a.40.2") -> list[str]:
    return build_ffmpeg_command(
        ffmpeg=Path("/usr/bin/ffmpeg"),
        source=Path("/tmp/source.m4a"),
        output=Path(f"/tmp/output.{fmt}"),
        fmt=fmt,
        metadata={"title": "Song", "artist": "Artist"},
        cover=Path("/tmp/cover.jpg") if cover else None,
        source_acodec=acodec,
    )


def test_m4a_remux_copies_aac_and_embeds_cover() -> None:
    command = _command("m4a")

    assert command[0] == "/usr/bin/ffmpeg"
    assert "-map" in command
    assert "1:v:0" in command
    assert "attached_pic" in command
    assert "-c:a" in command
    assert command[command.index("-c:a") + 1] == "copy"
    assert "title=Song" in command
    assert command[-3:] == ["-f", "ipod", "/tmp/output.m4a"]


def test_m4a_transcodes_non_aac_source() -> None:
    command = _command("m4a", acodec="ec-3")

    assert command[command.index("-c:a") + 1] == "aac"
    assert command[command.index("-b:a") + 1] == "256k"


def test_mp3_uses_high_bitrate_lame_encoder() -> None:
    command = _command("mp3")

    assert command[command.index("-c:a") + 1] == "libmp3lame"
    assert command[command.index("-b:a") + 1] == "320k"
    assert command[command.index("-f") + 1] == "mp3"
    assert "-id3v2_version" in command


def test_flac_and_wav_commands() -> None:
    flac = _command("flac")
    assert flac[flac.index("-c:a") + 1] == "flac"
    wav = _command("wav")
    assert wav[wav.index("-c:a") + 1] == "pcm_s16le"
    assert "1:v:0" not in wav
    assert "-c:v" not in wav
    assert wav[wav.index("-f") + 1] == "wav"


def test_command_without_cover_or_metadata() -> None:
    command = build_ffmpeg_command(
        ffmpeg=Path("/usr/bin/ffmpeg"),
        source=Path("/tmp/source.m4a"),
        output=Path("/tmp/output.mp4"),
        fmt="mp4",
        metadata={},
        cover=None,
        source_acodec="mp4a.40.2",
    )

    assert "1:v:0" not in command
    assert "-metadata" not in command
    assert command[command.index("-f") + 1] == "mp4"
    assert "+faststart" in command


def test_unsupported_format_raises() -> None:
    with pytest.raises(ValueError, match="Unsupported ffmpeg output format"):
        _command("ogg")


def test_find_ffmpeg_with_explicit_file(tmp_path: Path) -> None:
    executable = tmp_path / "ffmpeg"
    executable.write_text("#!/bin/sh\n", encoding="utf-8")

    assert find_ffmpeg(str(executable)) == executable


def test_find_ffmpeg_with_explicit_directory(tmp_path: Path) -> None:
    executable = tmp_path / "ffmpeg"
    executable.write_text("#!/bin/sh\n", encoding="utf-8")

    assert find_ffmpeg(str(tmp_path)) == executable


def test_find_ffmpeg_rejects_missing_explicit_path(tmp_path: Path) -> None:
    with pytest.raises(FFmpegNotFoundError):
        find_ffmpeg(str(tmp_path / "missing"))


def test_find_ffmpeg_reads_environment_variable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executable = tmp_path / "custom-ffmpeg"
    executable.write_text("#!/bin/sh\n", encoding="utf-8")
    monkeypatch.setenv(FFMPEG_ENV_VAR, str(executable))

    assert find_ffmpeg() == executable
