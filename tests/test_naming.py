from __future__ import annotations

import pytest

from bili_audio.errors import TemplateError
from bili_audio.naming import build_stem, sanitize_filename, validate_template


def test_sanitize_replaces_illegal_characters() -> None:
    cleaned = sanitize_filename('a/b\\c:d*e?"f"<g>|h')

    assert "/" not in cleaned
    assert "\\" not in cleaned
    assert ":" not in cleaned
    assert "*" not in cleaned
    assert "?" not in cleaned
    assert '"' not in cleaned
    assert "<" not in cleaned
    assert ">" not in cleaned
    assert "|" not in cleaned
    assert cleaned.startswith("a_b_c_d_e_f_g_h")


def test_sanitize_collapses_whitespace_and_strips_dots() -> None:
    assert sanitize_filename("  lots \n\t of   space ... ") == "lots of space"


def test_sanitize_handles_empty_names() -> None:
    assert sanitize_filename("") == "audio"
    assert sanitize_filename("   ...   ") == "audio"


def test_sanitize_prefixes_windows_reserved_names() -> None:
    assert sanitize_filename("CON") == "_CON"
    assert sanitize_filename("con.txt") == "_con.txt"


def test_sanitize_limits_utf8_bytes_without_breaking_characters() -> None:
    cleaned = sanitize_filename("音" * 100)

    assert cleaned
    assert len(cleaned.encode("utf-8")) <= 200


def test_validate_template_rejects_unknown_fields() -> None:
    with pytest.raises(TemplateError, match="Unknown filename template field"):
        validate_template("{title} - {no_such_field}")


def test_validate_template_rejects_broken_braces() -> None:
    with pytest.raises(TemplateError, match="Invalid filename template"):
        validate_template("{title")


def test_build_stem_renders_fields_and_sanitizes() -> None:
    fields = {
        "title": "A/B",
        "uploader": "Artist",
        "id": "BV123",
        "date": "2026-01-02",
        "index": 2,
        "total": 3,
    }

    assert build_stem("{title} - {uploader}", fields, 1) == "A_B - Artist"
    assert build_stem("{date} - {id}", fields, 1) == "2026-01-02 - BV123"


def test_build_stem_adds_multipart_index_when_missing() -> None:
    fields = {
        "title": "Song",
        "uploader": "Artist",
        "id": "BV123",
        "date": "",
        "index": 2,
        "total": 3,
    }

    assert build_stem("{title}", fields, 3) == "Song [p2]"
    assert build_stem("{title} [{index:02d} of {total}]", fields, 3) == "Song [02 of 3]"


def test_build_stem_requires_fields_used_by_template() -> None:
    with pytest.raises(TemplateError, match="Could not render filename template"):
        build_stem("{title} - {uploader}", {"title": "Song"}, 1)
