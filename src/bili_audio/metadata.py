"""Build embedded metadata and filename fields from yt-dlp entries."""

from __future__ import annotations

from typing import Any


def _first_text(*values: Any) -> str | None:
    for value in values:
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def entry_title(entry: dict[str, Any]) -> str:
    return _first_text(entry.get("title"), entry.get("fulltitle"), entry.get("id")) or "audio"


def entry_artist(entry: dict[str, Any]) -> str:
    return (
        _first_text(
            entry.get("uploader"),
            entry.get("channel"),
            entry.get("artist"),
            entry.get("uploader_id"),
        )
        or "Unknown artist"
    )


def entry_id(entry: dict[str, Any]) -> str:
    return _first_text(entry.get("id"), entry.get("display_id")) or ""


def entry_date(entry: dict[str, Any]) -> str | None:
    upload_date = entry.get("upload_date")
    if isinstance(upload_date, str) and len(upload_date) == 8 and upload_date.isdigit():
        return f"{upload_date[0:4]}-{upload_date[4:6]}-{upload_date[6:8]}"
    release_year = entry.get("release_year")
    if release_year:
        return str(release_year)
    return None


def build_name_fields(entry: dict[str, Any], index: int, total: int) -> dict[str, Any]:
    return {
        "title": entry_title(entry),
        "uploader": entry_artist(entry),
        "id": entry_id(entry),
        "date": entry_date(entry) or "",
        "index": index,
        "total": total,
    }


def build_metadata(entry: dict[str, Any], source_url: str) -> dict[str, str]:
    """Return tags understood by ffmpeg for common audio containers."""

    title = entry_title(entry)
    artist = entry_artist(entry)
    metadata = {
        "title": title,
        "artist": artist,
        "album": title,
        "album_artist": artist,
    }
    date = entry_date(entry)
    if date:
        metadata["date"] = date
    genre = _first_text(entry.get("genre"))
    if genre:
        metadata["genre"] = genre
    url = _first_text(entry.get("webpage_url"), source_url)
    if url:
        metadata["comment"] = f"Source: {url}"
    return metadata
