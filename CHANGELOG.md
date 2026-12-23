# Changelog

All notable changes to this project are documented in this file.

## 0.1.0 - 2026-12-23

### Added

- Initial command-line tool based on yt-dlp and ffmpeg.
- Audio-only output formats: `m4a`, `mp4`, `mp3`, `flac`, `wav`, and `original`.
- Default lossless remux for AAC sources, with metadata and cover art embedding.
- Support for Bilibili multi-part videos, collections, and batch URL files.
- Cross-platform filename template support with sanitization.
- Cookie, browser-cookie, proxy, and custom ffmpeg options.
- Agent Skill definition at `.agents/skills/bili-audio/SKILL.md`.
- Offline test suite with ffmpeg integration tests and CI workflow.
