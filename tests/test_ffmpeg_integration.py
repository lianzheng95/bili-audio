from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from mutagen.flac import FLAC
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4

from bili_audio.ffmpeg import convert_audio, find_ffmpeg

METADATA = {
    "title": "Tone",
    "artist": "Test Artist",
    "album": "Tone",
    "album_artist": "Test Artist",
    "date": "2026-01-02",
    "comment": "Source: https://example.invalid/video",
}


@pytest.fixture(scope="module")
def ffmpeg() -> Path:
    try:
        return find_ffmpeg()
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"ffmpeg not available: {exc}")


@pytest.fixture(scope="module")
def tone_source(ffmpeg: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    directory = tmp_path_factory.mktemp("media")
    source = directory / "tone.m4a"
    subprocess.run(
        [
            str(ffmpeg),
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:sample_rate=48000:duration=2",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            str(source),
        ],
        check=True,
    )
    return source


@pytest.fixture(scope="module")
def cover(ffmpeg: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    directory = tmp_path_factory.mktemp("cover")
    image = directory / "cover.jpg"
    subprocess.run(
        [
            str(ffmpeg),
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=red:s=64x64:d=1",
            "-frames:v",
            "1",
            str(image),
        ],
        check=True,
    )
    return image


def _has_encoder(ffmpeg: Path, encoder: str) -> bool:
    result = subprocess.run(
        [str(ffmpeg), "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=False,
    )
    return f" {encoder} " in result.stdout


def test_m4a_output_has_tags_duration_and_cover(
    ffmpeg: Path, tone_source: Path, cover: Path, tmp_path: Path
) -> None:
    output = tmp_path / "tone.m4a"
    convert_audio(
        ffmpeg=ffmpeg,
        source=tone_source,
        output=output,
        fmt="m4a",
        metadata=METADATA,
        cover=cover,
        source_acodec="mp4a.40.2",
    )

    media = MP4(output)
    assert media.info.length == pytest.approx(2.0, abs=0.2)
    assert media.info.sample_rate == 48000
    assert media.tags["\xa9nam"] == ["Tone"]
    assert media.tags["\xa9ART"] == ["Test Artist"]
    assert media.tags["\xa9alb"] == ["Tone"]
    assert media.tags["aART"] == ["Test Artist"]
    assert media.tags["\xa9day"] == ["2026-01-02"]
    assert media.tags["\xa9cmt"] == ["Source: https://example.invalid/video"]
    assert media.tags["covr"]


def test_mp3_output_has_high_bitrate_tags_and_cover(
    ffmpeg: Path, tone_source: Path, cover: Path, tmp_path: Path
) -> None:
    if not _has_encoder(ffmpeg, "libmp3lame"):
        pytest.skip("ffmpeg build does not include libmp3lame")
    output = tmp_path / "tone.mp3"
    convert_audio(
        ffmpeg=ffmpeg,
        source=tone_source,
        output=output,
        fmt="mp3",
        metadata=METADATA,
        cover=cover,
        source_acodec="mp4a.40.2",
    )

    media = MP3(output)
    assert media.info.length == pytest.approx(2.0, abs=0.2)
    assert media.info.bitrate == 320000
    assert media.tags["TIT2"] == ["Tone"]
    assert media.tags["TPE1"] == ["Test Artist"]
    assert media.tags.getall("APIC")


def test_flac_output_has_tags_and_cover(
    ffmpeg: Path, tone_source: Path, cover: Path, tmp_path: Path
) -> None:
    output = tmp_path / "tone.flac"
    convert_audio(
        ffmpeg=ffmpeg,
        source=tone_source,
        output=output,
        fmt="flac",
        metadata=METADATA,
        cover=cover,
        source_acodec="mp4a.40.2",
    )

    media = FLAC(output)
    assert media.info.length == pytest.approx(2.0, abs=0.2)
    assert media["title"] == ["Tone"]
    assert media["artist"] == ["Test Artist"]
    assert media.pictures


def test_wav_output_is_created(
    ffmpeg: Path, tone_source: Path, cover: Path, tmp_path: Path
) -> None:
    output = tmp_path / "tone.wav"
    convert_audio(
        ffmpeg=ffmpeg,
        source=tone_source,
        output=output,
        fmt="wav",
        metadata=METADATA,
        cover=cover,
        source_acodec="mp4a.40.2",
    )

    assert output.is_file()
    assert output.stat().st_size > 0
