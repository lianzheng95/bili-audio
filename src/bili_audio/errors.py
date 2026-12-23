"""Project-specific exceptions."""

from __future__ import annotations


class BiliAudioError(Exception):
    """Base class for errors that should be shown to the user."""


class FFmpegNotFoundError(BiliAudioError):
    """Raised when ffmpeg cannot be located."""


class FFmpegError(BiliAudioError):
    """Raised when ffmpeg exits with an error."""


class TemplateError(BiliAudioError):
    """Raised for an invalid output filename template."""


class CookieError(BiliAudioError):
    """Raised for invalid --cookies-from-browser syntax."""


class DownloadError(BiliAudioError):
    """Raised when a downloaded file cannot be located."""
