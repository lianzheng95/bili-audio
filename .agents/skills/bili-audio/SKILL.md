---
name: bili-audio
description: "Extract high-quality audio from Bilibili (B站/哔哩哔哩) videos with the bili-audio CLI: choose m4a/mp4/mp3/flac/wav, embed tags and cover, and handle multi-part or batch downloads. Use when the user provides a Bilibili URL and wants an audio file or help with player compatibility."
whenToUse: "Use when the user asks to download or extract audio from a Bilibili video, convert a Bilibili link to music, or make it playable on a phone or local player."
---

# Bilibili audio extraction

Use the `bili-audio` CLI to turn a Bilibili URL into a local audio file. The CLI wraps yt-dlp and ffmpeg and already handles format selection, safe filenames, cover art, metadata, multi-part videos, and batch files.

Respond in the user's language. Keep the final answer focused on the delivered file and any compatibility caveat.

## Scope and safety

- Only download content the user owns, has permission to save, or may otherwise use offline. Do not bypass DRM, paywalls, or access controls.
- Do not echo, log, or commit cookies or other credentials.
- Files stay local unless the user asks to share them.
- A "video to mp4" request can mean two different things. This tool creates **audio-only** files. If the user wants the video track, explain that this skill does not do that.

## 1. Resolve the CLI

Prefer `bili-audio` on `PATH`. The local setup also installs it at a stable fallback path:

```bash
BILI="$(command -v bili-audio || true)"
if [ -z "$BILI" ] || [ ! -x "$BILI" ]; then
  BILI="$HOME/.local/share/bili-audio/venv/bin/bili-audio"
fi
if [ ! -x "$BILI" ]; then
  echo "bili-audio CLI not found" >&2
  exit 127
fi
```

If the CLI is missing:

- If a checkout of the project is available (for example in the workspace), install from it with `pipx install .` or a Python virtual environment plus `pip install .`.
- If the user has a repository URL, install from that URL. Do not invent a GitHub URL.
- If neither is known, ask the user where to obtain the tool rather than guessing.

ffmpeg is required for the default formats. If it is missing, install it or install the optional bundled build in the same environment:

```bash
pip install imageio-ffmpeg
# or, when the CLI was installed with pipx:
# pipx inject bili-audio imageio-ffmpeg
```

`--format original` may work without ffmpeg, but it has no tags or cover and should not be the default.

On Python 3.9, yt-dlp prints a deprecation notice. That message is not a download failure; mention it only if it affects the user.

## 2. Choose the format

Default to `m4a`. Change it only when the user's goal calls for it.

| Goal | Use | What to know |
| --- | --- | --- |
| Phone, QQ Music, Apple Music, general listening | `m4a` | Copies the source AAC stream without re-encoding; best default |
| Player only accepts `.mp4` | `mp4` | Still audio-only; same AAC stream as m4a |
| Maximum compatibility or old device | `mp3` | 320 kbps CBR; re-encodes |
| Editing or archival | `flac` or `wav` | Re-encodes; source is usually lossy AAC, so fidelity does not improve |
| Raw source stream | `original` | No tags or cover; may be a fragmented MP4 that some players cannot seek in |

Do not imply that `mp4` is higher quality than `m4a`, or that `flac`/`wav` restores lost detail. Bilibili video resolution limits are irrelevant to audio; a "1080P requires premium" warning does not block audio.

## 3. Run the download

Use an absolute output directory and report the absolute file path:

```bash
"$BILI" -o "$OUT_DIR" -f m4a "$URL"
```

Useful options:

- `--name-template "{title} - {uploader}"` (default) or a custom template. Fields: `{title}`, `{uploader}`, `{id}`, `{date}`, `{index}`, `{total}`.
- `--no-playlist` when the user wants only the current video from a multi-part or collection URL.
- `-a urls.txt` for a batch of URLs (one per line, `#` comments allowed).
- `--cookies-from-browser chrome` or `--cookies cookies.txt` only for content that actually requires a login.
- `--no-cover` and `--no-metadata` when the user wants clean files.
- `--overwrite` to replace an existing file; the default is to skip it.

If the user does not specify an output location, use `downloads/` under the current workspace. If they say "here", use the workspace root.

When the URL is a multi-part video or collection, the default downloads all entries. If that could be expensive or the user's intent is ambiguous, say what will happen or ask whether they want all parts.

Examples:

```bash
"$BILI" -o "$PWD/downloads" "https://www.bilibili.com/video/BVxxxxxxxxxx/"
"$BILI" -f mp3 -o "$PWD/downloads" "URL"
"$BILI" --no-playlist -o "$PWD/downloads" "URL?p=2"
```

## 4. Verify and deliver

- Check the exit code. A nonzero exit means at least one entry failed; inspect the error before claiming success.
- Confirm the output file exists and is non-empty. When possible, check its duration and codec with `afinfo` (macOS), `ffprobe`, or `ffmpeg -i`.
- Report the absolute path, chosen format, title/uploader when known, and file size. State if cover art or metadata was intentionally disabled.
- If the host has a file-presentation tool such as `present`, use it for the final audio file when that helps the user access it; otherwise link the absolute path.
- If the user reports that a phone player cannot import the file, suggest the `.m4a` version first, then a 320 kbps MP3. Do not assume the file is corrupt.
- QQ Music's desktop local library does **not** sync to the phone. Use its cloud drive (paid quota may apply) or transfer the file and import it locally. Do not promise automatic multi-device sync.

## Failure handling

- If yt-dlp fails to parse Bilibili, update yt-dlp in the same environment and retry once:

```bash
# virtual environment / plain environment
python -m pip install -U yt-dlp

# pipx installation
pipx runpip bili-audio install -U yt-dlp
```

- A "Format(s) 1080P ... are missing; you have to become a premium member" warning concerns video only. Ignore it for audio.
- If ffmpeg is missing, use the error's installation hints or install `imageio-ffmpeg` into the CLI environment.
- A cover-download warning is non-fatal: the audio file still succeeds without artwork. Mention it only when artwork was requested.
- Do not retry indefinitely or attempt to bypass access controls when a video is unavailable.
