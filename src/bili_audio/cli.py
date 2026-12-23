"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .core import run
from .errors import BiliAudioError
from .models import FORMATS, Settings


def _read_batch_file(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise BiliAudioError(f"Cannot read batch file {path}: {exc}") from exc
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def _dedupe(values: Sequence[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bili-audio",
        description=(
            "Download Bilibili videos as high-quality audio files. "
            "Unofficial tool: only download content you are allowed to save."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  bili-audio https://www.bilibili.com/video/BVxxxxxxxxxx/\n"
            "  bili-audio -o ~/Music/BiliAudio URL\n"
            "  bili-audio -f mp3 URL\n"
            "  bili-audio -a urls.txt\n\n"
            "Filename template fields: {title}, {uploader}, {id}, {date}, "
            "{index}, {total}.\n"
            "For multi-part videos the tool appends [pN] unless the template "
            "contains {index}."
        ),
    )
    parser.add_argument("urls", nargs="*", metavar="URL", help="Bilibili video or playlist URL")
    parser.add_argument(
        "-o",
        "--output",
        default="downloads",
        metavar="DIR",
        help="output directory (default: ./downloads)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=FORMATS,
        default="m4a",
        help="output format (default: m4a; original saves the raw stream)",
    )
    parser.add_argument(
        "--name-template",
        default="{title} - {uploader}",
        metavar="TEMPLATE",
        help="filename template without extension (default: {title} - {uploader})",
    )
    parser.add_argument(
        "--no-cover",
        action="store_true",
        help="do not embed cover art",
    )
    parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="do not embed title/artist/date/source tags",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing output files instead of skipping them",
    )
    parser.add_argument(
        "-a",
        "--batch-file",
        action="append",
        type=Path,
        metavar="FILE",
        help="read URLs from FILE, one per line (# comments allowed); repeatable",
    )
    parser.add_argument(
        "--no-playlist",
        action="store_true",
        help="download only the current video from a playlist or multi-part URL",
    )
    parser.add_argument(
        "--cookies",
        type=Path,
        metavar="FILE",
        help="cookies.txt file for videos that require a login",
    )
    parser.add_argument(
        "--cookies-from-browser",
        metavar="BROWSER[:PROFILE]",
        help="load cookies from a local browser, e.g. chrome or firefox:default",
    )
    parser.add_argument("--proxy", metavar="URL", help="proxy URL passed to yt-dlp")
    parser.add_argument(
        "--ffmpeg",
        metavar="PATH",
        help="path to ffmpeg (or a directory containing it)",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="keep the temporary download directory for debugging",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="suppress progress and per-file status messages",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    urls = list(args.urls)
    for batch_file in args.batch_file or []:
        try:
            urls.extend(_read_batch_file(batch_file.expanduser()))
        except BiliAudioError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    urls = _dedupe(urls)
    if not urls:
        parser.error("provide at least one URL or --batch-file")

    settings = Settings(
        output_dir=Path(args.output).expanduser(),
        fmt=args.format,
        name_template=args.name_template,
        cover=not args.no_cover,
        metadata=not args.no_metadata,
        overwrite=args.overwrite,
        keep_temp=args.keep_temp,
        no_playlist=args.no_playlist,
        quiet=args.quiet,
        cookies_file=str(args.cookies.expanduser()) if args.cookies else None,
        cookies_from_browser=args.cookies_from_browser,
        proxy=args.proxy,
        ffmpeg=str(Path(args.ffmpeg).expanduser()) if args.ffmpeg else None,
    )
    try:
        return run(urls, settings)
    except BiliAudioError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
