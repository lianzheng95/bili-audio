from __future__ import annotations

from pathlib import Path

import pytest

from bili_audio import cli
from bili_audio.errors import FFmpegNotFoundError


def test_read_batch_file_skips_blank_lines_and_comments(tmp_path: Path) -> None:
    batch = tmp_path / "urls.txt"
    batch.write_text(
        "\ufeff# comment\n\nhttps://example.invalid/1\n  https://example.invalid/2  \n",
        encoding="utf-8",
    )

    assert cli._read_batch_file(batch) == [
        "https://example.invalid/1",
        "https://example.invalid/2",
    ]


def test_dedupe_preserves_order() -> None:
    assert cli._dedupe(["a", "b", "a", "c", "b"]) == ["a", "b", "c"]


def test_main_without_urls_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli.main([])

    assert exc_info.value.code == 2


def test_main_wires_batch_file_and_settings(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    batch = tmp_path / "urls.txt"
    batch.write_text("https://example.invalid/2\nhttps://example.invalid/3\n", encoding="utf-8")
    captured: dict[str, object] = {}

    def fake_run(urls: list[str], settings: object) -> int:
        captured["urls"] = urls
        captured["settings"] = settings
        return 0

    monkeypatch.setattr(cli, "run", fake_run)

    exit_code = cli.main(
        [
            "-o",
            str(tmp_path / "out"),
            "-f",
            "mp3",
            "--no-cover",
            "--no-metadata",
            "--name-template",
            "{title}",
            "https://example.invalid/1",
            "https://example.invalid/2",
            "-a",
            str(batch),
        ]
    )

    assert exit_code == 0
    assert captured["urls"] == [
        "https://example.invalid/1",
        "https://example.invalid/2",
        "https://example.invalid/3",
    ]
    settings = captured["settings"]
    assert settings.output_dir == tmp_path / "out"
    assert settings.fmt == "mp3"
    assert settings.cover is False
    assert settings.metadata is False
    assert settings.name_template == "{title}"


def test_main_returns_2_when_ffmpeg_is_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(_urls: list[str], _settings: object) -> int:
        raise FFmpegNotFoundError("ffmpeg missing")

    monkeypatch.setattr(cli, "run", fake_run)

    assert cli.main(["https://example.invalid/1"]) == 2


def test_main_returns_130_on_keyboard_interrupt(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(_urls: list[str], _settings: object) -> int:
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "run", fake_run)

    assert cli.main(["https://example.invalid/1"]) == 130
