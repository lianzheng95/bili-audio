from __future__ import annotations

from pathlib import Path

import pytest

from bili_audio.downloader import (
    build_ydl_options,
    get_source_acodec,
    get_source_path,
    iter_entries,
    parse_cookies_from_browser,
)
from bili_audio.errors import CookieError, DownloadError
from bili_audio.models import Settings


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("chrome", ("chrome", None, None, None)),
        ("firefox:default", ("firefox", "default", None, None)),
        ("chrome+gnomekeyring", ("chrome", None, "GNOMEKEYRING", None)),
        ("chrome::Default", ("chrome", None, None, "Default")),
    ],
)
def test_parse_cookies_from_browser(value: str, expected: tuple) -> None:
    assert parse_cookies_from_browser(value) == expected


def test_parse_cookies_from_browser_rejects_invalid_value() -> None:
    with pytest.raises(CookieError):
        parse_cookies_from_browser("chrome:")


def test_build_ydl_options_passes_through_settings() -> None:
    settings = Settings(
        output_dir=Path("/tmp/out"),
        no_playlist=True,
        cookies_file="/tmp/cookies.txt",
        cookies_from_browser="chrome:Default",
        proxy="http://127.0.0.1:8080",
    )
    hook = lambda _data: None  # noqa: E731

    options = build_ydl_options(
        settings=settings,
        temp_dir=Path("/tmp/temp"),
        ffmpeg_path=Path("/usr/bin/ffmpeg"),
        progress_hook=hook,
    )

    assert options["format"] == "bestaudio/best"
    assert options["paths"] == {"home": "/tmp/temp"}
    assert options["noplaylist"] is True
    assert options["ffmpeg_location"] == "/usr/bin/ffmpeg"
    assert options["cookiefile"] == "/tmp/cookies.txt"
    assert options["cookiesfrombrowser"] == ("chrome", "Default", None, None)
    assert options["proxy"] == "http://127.0.0.1:8080"
    assert options["progress_hooks"] == [hook]


def test_build_ydl_options_omits_optional_values() -> None:
    options = build_ydl_options(
        settings=Settings(output_dir=Path("/tmp/out")),
        temp_dir=Path("/tmp/temp"),
        ffmpeg_path=None,
    )

    assert "ffmpeg_location" not in options
    assert "cookiefile" not in options
    assert "cookiesfrombrowser" not in options
    assert "proxy" not in options
    assert "progress_hooks" not in options


def test_iter_entries_flattens_nested_playlists_and_ignores_missing_entries() -> None:
    single = {"id": "one"}
    entries = list(
        iter_entries(
            {
                "entries": [
                    single,
                    None,
                    {"entries": [{"id": "two"}, {"entries": [{"id": "three"}]}]},
                ]
            }
        )
    )

    assert [entry["id"] for entry in entries] == ["one", "two", "three"]


def test_iter_entries_handles_none() -> None:
    assert list(iter_entries(None)) == []


def test_get_source_path_prefers_requested_downloads() -> None:
    entry = {
        "filepath": "/tmp/fallback.m4a",
        "requested_downloads": [{"filepath": "/tmp/actual.m4a"}],
    }

    assert get_source_path(entry) == Path("/tmp/actual.m4a")


def test_get_source_path_uses_fallback() -> None:
    assert get_source_path({"filepath": "/tmp/fallback.m4a"}) == Path("/tmp/fallback.m4a")


def test_get_source_path_raises_when_missing() -> None:
    with pytest.raises(DownloadError):
        get_source_path({"title": "Song"})


def test_get_source_acodec_normalizes_value() -> None:
    assert get_source_acodec({"acodec": "MP4A.40.2"}) == "mp4a.40.2"
    assert get_source_acodec({"acodec": None}) == ""
