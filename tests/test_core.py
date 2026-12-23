from __future__ import annotations

from pathlib import Path

import pytest

from bili_audio.core import process_entry, run
from bili_audio.errors import BiliAudioError
from bili_audio.models import Settings


def _entry(source: Path) -> dict:
    return {
        "id": "BV123",
        "title": "Song",
        "uploader": "Artist",
        "upload_date": "20260102",
        "requested_downloads": [{"filepath": str(source)}],
        "acodec": "mp4a.40.2",
    }


def test_process_entry_original_copies_file_and_skips_existing(tmp_path: Path) -> None:
    source = tmp_path / "download.m4a"
    source.write_bytes(b"audio-data")
    output_dir = tmp_path / "out"
    settings = Settings(
        output_dir=output_dir,
        fmt="original",
        cover=False,
        metadata=False,
        quiet=True,
    )

    first = process_entry(
        _entry(source),
        settings=settings,
        temp_dir=tmp_path,
        ffmpeg_path=None,
        index=1,
        total=1,
        source_url="https://www.bilibili.com/video/BV123/",
    )
    second = process_entry(
        _entry(source),
        settings=settings,
        temp_dir=tmp_path,
        ffmpeg_path=None,
        index=1,
        total=1,
        source_url="https://www.bilibili.com/video/BV123/",
    )

    assert first.status == "saved"
    assert first.path == output_dir / "Song - Artist.m4a"
    assert first.path.read_bytes() == b"audio-data"
    assert second.status == "skipped"
    assert second.path == first.path


def test_process_entry_overwrites_when_requested(tmp_path: Path) -> None:
    source = tmp_path / "download.m4a"
    source.write_bytes(b"new")
    output_dir = tmp_path / "out"
    output_dir.mkdir()
    existing = output_dir / "Song - Artist.m4a"
    existing.write_bytes(b"old")
    settings = Settings(
        output_dir=output_dir,
        fmt="original",
        cover=False,
        metadata=False,
        overwrite=True,
        quiet=True,
    )

    result = process_entry(
        _entry(source),
        settings=settings,
        temp_dir=tmp_path,
        ffmpeg_path=None,
        index=1,
        total=1,
        source_url="https://www.bilibili.com/video/BV123/",
    )

    assert result.status == "saved"
    assert existing.read_bytes() == b"new"


def test_run_rejects_empty_url_list(tmp_path: Path) -> None:
    with pytest.raises(BiliAudioError):
        run([], Settings(output_dir=tmp_path, fmt="original", quiet=True))
