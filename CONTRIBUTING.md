# Contributing

Thanks for considering a contribution.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,ffmpeg]"
```

Run the checks before opening a pull request:

```bash
pytest
ruff check .
ruff format --check .
```

## Guidelines

- Keep the default test suite offline. Tests should not depend on live Bilibili requests.
- For converter changes, cover the relevant format in `tests/test_ffmpeg.py` or `tests/test_ffmpeg_integration.py`.
- Keep `--format m4a` lossless for AAC sources; do not introduce a re-encode by accident.
- Update `CHANGELOG.md` for user-visible changes.
- Keep error messages and CLI output clear and user-facing.
- Do not add features that bypass DRM, paywalls, or access controls. This project is for content the user is allowed to download.

Please report Bilibili extraction failures with the `bili-audio` version, yt-dlp version, and the command you ran. Do not include Cookies or private URLs in issues.
