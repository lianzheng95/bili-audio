from __future__ import annotations

import io

from bili_audio.progress import DownloadProgress


class FakeTTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_progress_prints_title_for_non_interactive_stream() -> None:
    stream = io.StringIO()
    hook = DownloadProgress(stream=stream)

    hook(
        {
            "status": "downloading",
            "info_dict": {"title": "Song"},
            "downloaded_bytes": 50,
            "total_bytes": 100,
        }
    )
    hook({"status": "finished"})

    assert "Downloading: Song\n" in stream.getvalue()


def test_progress_draws_percentage_for_tty() -> None:
    stream = FakeTTY()
    hook = DownloadProgress(stream=stream)

    hook(
        {
            "status": "downloading",
            "info_dict": {"title": "Song"},
            "downloaded_bytes": 50,
            "total_bytes": 100,
            "speed": 1024,
            "eta": 5,
        }
    )
    hook({"status": "finished"})

    output = stream.getvalue()
    assert "50.0%" in output
    assert "50 B / 100 B" in output
    assert "ETA 00:05" in output
    assert output.endswith("\n")


def test_progress_can_be_disabled() -> None:
    stream = FakeTTY()
    hook = DownloadProgress(enabled=False, stream=stream)

    hook({"status": "downloading", "info_dict": {"title": "Song"}})

    assert stream.getvalue() == ""


def test_progress_reset_starts_a_new_title() -> None:
    stream = io.StringIO()
    hook = DownloadProgress(stream=stream)

    hook({"status": "downloading", "info_dict": {"title": "First"}})
    hook.reset()
    hook({"status": "downloading", "info_dict": {"title": "Second"}})

    output = stream.getvalue()
    assert output.count("Downloading: First") == 1
    assert output.count("Downloading: Second") == 1
