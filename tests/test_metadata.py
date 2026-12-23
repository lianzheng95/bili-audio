from __future__ import annotations

from bili_audio.metadata import (
    build_metadata,
    build_name_fields,
    entry_date,
    entry_title,
)


def test_build_metadata_uses_video_fields() -> None:
    entry = {
        "id": "BV123",
        "title": "Song",
        "uploader": "Artist",
        "upload_date": "20260102",
        "webpage_url": "https://www.bilibili.com/video/BV123/",
    }

    metadata = build_metadata(entry, "https://example.invalid/fallback")

    assert metadata == {
        "title": "Song",
        "artist": "Artist",
        "album": "Song",
        "album_artist": "Artist",
        "date": "2026-01-02",
        "comment": "Source: https://www.bilibili.com/video/BV123/",
    }


def test_build_metadata_falls_back_to_source_url_and_release_year() -> None:
    entry = {"id": "BV123", "title": "Song", "release_year": 2024}

    metadata = build_metadata(entry, "https://example.invalid/fallback")

    assert metadata["date"] == "2024"
    assert metadata["comment"] == "Source: https://example.invalid/fallback"


def test_entry_title_falls_back_to_id() -> None:
    assert entry_title({"id": "BV123"}) == "BV123"
    assert entry_title({}) == "audio"


def test_entry_date_handles_missing_values() -> None:
    assert entry_date({}) is None


def test_build_name_fields_contains_template_values() -> None:
    entry = {"id": "BV123", "title": "Song", "uploader": "Artist", "upload_date": "20260102"}

    assert build_name_fields(entry, 2, 5) == {
        "title": "Song",
        "uploader": "Artist",
        "id": "BV123",
        "date": "2026-01-02",
        "index": 2,
        "total": 5,
    }
