"""Concise download-progress output."""

from __future__ import annotations

import sys
from typing import Any, TextIO


def _format_bytes(value: Any) -> str:
    if value is None:
        return "?"
    try:
        size = float(value)
    except (TypeError, ValueError):
        return "?"
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TiB"


def _format_seconds(value: Any) -> str:
    if value is None:
        return "--:--"
    try:
        seconds = int(float(value))
    except (TypeError, ValueError):
        return "--:--"
    hours, remainder = divmod(max(seconds, 0), 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


class DownloadProgress:
    """Callable progress hook for yt-dlp."""

    def __init__(self, enabled: bool = True, stream: TextIO | None = None) -> None:
        self.enabled = enabled
        self._stream = stream or sys.stderr
        self._interactive = enabled and self._is_tty()
        self._title: str | None = None
        self._line_open = False

    def _is_tty(self) -> bool:
        try:
            return bool(self._stream.isatty())
        except Exception:
            return False

    def reset(self) -> None:
        self.close()
        self._title = None

    def close(self) -> None:
        if self._line_open:
            self._stream.write("\n")
            self._stream.flush()
            self._line_open = False

    def __call__(self, data: dict[str, Any]) -> None:
        if not self.enabled:
            return
        status = data.get("status")
        if status == "downloading":
            info = data.get("info_dict") or {}
            title = str(info.get("title") or info.get("id") or "audio")
            if title != self._title:
                self.close()
                self._title = title
                self._stream.write(f"Downloading: {title}\n")
                self._stream.flush()
            if not self._interactive:
                return
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes") or 0
            parts: list[str] = []
            if total:
                percent = min(downloaded / total * 100, 100)
                parts.append(f"{percent:5.1f}%")
                parts.append(f"{_format_bytes(downloaded)} / {_format_bytes(total)}")
            else:
                parts.append(_format_bytes(downloaded))
            speed = data.get("speed")
            if speed:
                parts.append(f"{_format_bytes(speed)}/s")
            eta = data.get("eta")
            if eta is not None:
                parts.append(f"ETA {_format_seconds(eta)}")
            self._stream.write("\r  " + "  ".join(parts) + "   ")
            self._stream.flush()
            self._line_open = True
        elif status == "finished":
            self.close()
