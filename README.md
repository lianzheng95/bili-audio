# bili-audio

从 B 站视频提取**高质量、带标签和封面**的音频。基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 和 [ffmpeg](https://ffmpeg.org/)，一条命令即可得到适合导入本地播放器的音频文件。

[![CI](https://github.com/lianzheng95/bili-audio/actions/workflows/ci.yml/badge.svg)](https://github.com/lianzheng95/bili-audio/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

仓库地址：<https://github.com/lianzheng95/bili-audio> · 问题反馈：<https://github.com/lianzheng95/bili-audio/issues>

> [!IMPORTANT]
> 这是非官方工具，与哔哩哔哩（Bilibili）没有任何关联。请只下载你拥有版权、已获得授权或平台允许离线保存的内容；不要用于批量抓取、二次分发，或绕过付费/DRM 限制。B 站接口可能随时变化，遇到解析失败时请先更新 yt-dlp。

## 特性

- 自动选择当前视频可用的最高音质音频流
- 默认输出 `m4a`：直接复制 AAC 音频流，**不重新编码**，音质无额外损失
- 支持 `mp4`（纯音频容器）、`mp3` 320 kbps、`flac`、`wav` 和原始流 `original`
- 自动嵌入标题、艺人、专辑、日期、来源 URL 和封面图（均可关闭）
- 支持单个视频、分 P 视频、合集和批量 URL 文件
- 多 P 下载时自动追加 `[pN]`，避免同名文件互相覆盖
- 跨平台文件名清理：处理非法字符、Windows 保留名和 UTF-8 字节长度
- 可选浏览器 Cookies、`cookies.txt`、代理和自定义 ffmpeg 路径
- 可选安装 `imageio-ffmpeg`，不需要单独安装 ffmpeg 也能运行
- 附带一个 Agent Skill，让支持 Agent Skills 的 AI 工具读取流程后自行处理

## 需要什么

- Python 3.10 及以上（推荐）。Python 3.9 仍可安装；yt-dlp 会打印弃用提示，且未来可能无法使用最新版 yt-dlp。
- 默认格式需要 ffmpeg。只有 `--format original` 可能在系统没有 ffmpeg 时工作。
- 网络访问 B 站。工具完全在本地运行，不会上传你的文件。

## 安装

本项目从 GitHub 安装：

### 方式一：pipx（推荐）

```bash
git clone https://github.com/lianzheng95/bili-audio.git
cd bili-audio

# 如果还没有 pipx：
# python3 -m pip install --user pipx && python3 -m pipx ensurepath

pipx install .
```

也可以不克隆、直接从 Git 安装：

```bash
pipx install "git+https://github.com/lianzheng95/bili-audio.git"
```

### 方式二：pip 用户安装

```bash
git clone https://github.com/lianzheng95/bili-audio.git
cd bili-audio
python3 -m pip install --user .
```

如果 `bili-audio` 命令不在 PATH 中，请把 `~/.local/bin`（Windows 通常是 `%APPDATA%\Python\PythonXX\Scripts`）加入 PATH，或改用：

```bash
python3 -m bili_audio --help
```

### 安装 ffmpeg

```bash
# macOS
brew install ffmpeg

# Debian / Ubuntu
sudo apt install ffmpeg

# Windows
winget install Gyan.FFmpeg
```

不想单独安装 ffmpeg 时，可以给 pipx 环境补一个自带静态 ffmpeg：

```bash
pipx inject bili-audio imageio-ffmpeg
```

或者用 pip 安装时带上 `ffmpeg` extra：

```bash
pip install ".[ffmpeg]"
```

工具会按以下顺序查找 ffmpeg：

1. `--ffmpeg PATH`
2. 环境变量 `BILI_AUDIO_FFMPEG`
3. `PATH` 中的 `ffmpeg`
4. 可选的 `imageio-ffmpeg` 包

## 快速开始

```bash
bili-audio "https://www.bilibili.com/video/BVxxxxxxxxxx/"
```

默认在 `./downloads` 生成一个 `.m4a` 文件：

```text
Downloading: Rider (Fingerstyle Guitar) / Yuki Matsui 松井祐贵
Saved: downloads/Rider (Fingerstyle Guitar) _ Yuki Matsui 松井祐贵 - 松井祐貴Official.m4a
Done: 1 saved, 0 skipped, 0 failed.
```

指定目录和格式：

```bash
bili-audio -o ~/Music/BiliAudio -f m4a "URL"
bili-audio -f mp3 "URL"
bili-audio -f mp4 "URL"
```

批量下载：

```bash
bili-audio -a urls.txt
```

`urls.txt` 每行一个 URL，空行和以 `#` 开头的行会被忽略：

```text
# 收藏夹里的几个视频
https://www.bilibili.com/video/BVxxxxxxxxxx/
https://www.bilibili.com/video/BVxxxxxxxxxx/?p=2
```

自定义文件名：

```bash
bili-audio --name-template "{date} - {title}" "URL"
```

只需要当前分 P，不下载其他分 P：

```bash
bili-audio --no-playlist "https://www.bilibili.com/video/BVxxxxxxxxxx/?p=2"
```

需要登录才能访问的视频，可以读取浏览器 Cookies：

```bash
bili-audio --cookies-from-browser chrome "URL"
bili-audio --cookies-from-browser "firefox:default" "URL"
bili-audio --cookies cookies.txt "URL"
```

完整参数见 `bili-audio --help`。

## 导出格式怎么选

| 格式 | 容器 / 编码 | 是否重新编码 | 适用场景 |
| --- | --- | --- | --- |
| `m4a` | MP4 音频 / 源 AAC 直接复制 | 否 | **默认推荐**，手机、QQ 音乐、Apple 音乐等 |
| `mp4` | MP4 / 源 AAC 直接复制 | 否 | 只按 `.mp4` 扩展名识别的设备；内容是纯音频，不是视频 |
| `mp3` | MP3 / libmp3lame 320 kbps | 是 | 最大兼容性、老设备或只支持 MP3 的播放器 |
| `flac` | FLAC | 是 | 归档或后期处理；不能提升源音质，文件明显更大 |
| `wav` | WAV / PCM 16-bit | 是 | 音频编辑；不嵌入封面，文件最大 |
| `original` | B 站原始音频流 | 否 | 调试或自行后处理；不写标签和封面，部分播放器可能无法显示时长 |

补充说明：

- B 站普通视频常见的最高音频档约为 319 kbps AAC。你得到的上限由源视频决定；工具不会伪造更高的音质。
- `m4a` / `mp4` 默认直接复制 AAC。若源音频不是 AAC（例如某些特殊音轨），会自动转成 AAC 256 kbps。
- `flac` / `wav` 只是换了无损容器，源音频本身仍然是有损 AAC，不会恢复已经丢失的细节。
- “1080P 需要大会员”是视频流的限制，不影响音频流下载；工具只请求音频。

## 文件名与元数据

默认文件名模板是：

```text
{title} - {uploader}
```

可用字段：

| 字段 | 含义 |
| --- | --- |
| `{title}` | 视频标题 |
| `{uploader}` | UP 主 / 作者 |
| `{id}` | 视频 ID |
| `{date}` | 上传日期，形如 `2026-01-02`；缺失时为空 |
| `{index}` | 当前条目序号（从 1 开始） |
| `{total}` | 条目总数 |

文件名会自动清理非法字符、空白、首尾点号和 Windows 保留名，并限制长度。一次下载包含多个条目时，如果模板里没有 `{index}`，会在末尾追加 `[p{index}]`。

默认写入的标签：

- `title`：视频标题
- `artist` / `album_artist`：UP 主或频道名
- `album`：视频标题
- `date`：上传日期
- `comment`：来源页面 URL
- `genre`：源数据提供时写入
- 封面：从视频缩略图获取，嵌入为附件图片

关闭标签或封面：

```bash
bili-audio --no-metadata --no-cover "URL"
```

## 导入手机和播放器

简短版：

- 默认优先用 `m4a`。手机上的本地音乐扫描通常比 `.mp4` 更容易识别前者。
- **电脑版 QQ 音乐添加的本地歌曲不会自动同步到手机**。要么使用 QQ 音乐“音乐云盘”（通常需要绿钻/空间额度），要么把文件直接传到手机再导入。
- iPhone 可以把 `m4a` 存到“文件”后导入 QQ 音乐，或用 VLC / Documents 打开；Android 可以把文件放到 `Music` 或 `Download` 后扫描本地歌曲。

详细步骤和 QQ 音乐云盘说明见 [docs/PLAYBACK.md](docs/PLAYBACK.md)。

## 作为 Agent Skill 使用

仓库自带一个 Agent Skill：

```text
.agents/skills/bili-audio/SKILL.md
```

支持 Agent Skills 的工具（例如 DeepSeek Harness）可以从项目的 `.agents/skills` 目录发现它。要在所有会话中全局使用，复制到用户根目录：

```bash
mkdir -p ~/.agents/skills
cp -R .agents/skills/bili-audio ~/.agents/skills/
```

DeepSeek Harness 也会扫描 `~/.dsh/skills`；两个位置任选其一即可。安装后可以直接对 AI 说：

```text
用 bili-audio 这个 skill，把 https://www.bilibili.com/video/BVxxxxxxxxxx/ 转成 m4a，放到 downloads 里。
```

Skill 只负责给 AI 提供操作说明和格式选择规则，实际下载仍然由本仓库的 `bili-audio` CLI 完成，所以请先确保 CLI 和 ffmpeg 已安装。Skill 会优先查找 PATH 上的 `bili-audio`，并尝试本地常见安装路径 `~/.local/share/bili-audio/venv/bin/bili-audio`。

如果你的工具还没有 Agent Skills 支持，也可以直接把 `SKILL.md` 当作一份给 AI 的操作手册使用。

## 常见问题

**下载时提示“1080P 高码率需要大会员”，有影响吗？**

没有。工具只下载音频；视频清晰度与音频流无关。提示来自 yt-dlp 对视频格式的检查。

**为什么说“无损封装”，但源音频本身不是无损？**

“无损封装”指不重新编码音频数据，只换容器并写入标签。B 站提供的通常是 AAC 有损音频，所以最终音质仍然以源为准。

**下载失败或解析不到视频怎么办？**

先升级 yt-dlp。B 站接口经常调整，旧版 yt-dlp 可能失效：

```bash
# pipx 安装
pipx runpip bili-audio install -U yt-dlp

# pip / venv 安装
python3 -m pip install -U yt-dlp
```

也可以升级整个工具：`pipx upgrade bili-audio`。

**需要 Cookies 吗？**

普通视频的音频通常不需要。会员内容、登录可见内容或某些受限视频可能需要。优先使用 `--cookies-from-browser`，或导出 `cookies.txt` 后传给 `--cookies`。Cookies 含账号凭据，不要提交到仓库或发给别人。

**会下载整个合集或所有分 P 吗？**

默认会，yt-dlp 会处理多 P 和合集。只想要当前视频时加 `--no-playlist`。

**支持番剧、直播或付费内容吗？**

工具不绕过登录、付费、DRM 或地区限制。能否下载取决于 yt-dlp 能否正常解析你本来就有权访问的内容。

**文件名被截断或下划线很多？**

这是跨平台安全检查的结果：`/`、`\`、`:`、`*`、`?`、`"`、`<`、`>`、`|` 等字符会被替换，过长的标题会按 UTF-8 字节截断。可以通过 `--name-template` 使用更短、更可控的名称。

**已经有的文件会被覆盖吗？**

默认跳过已存在的同名文件。要覆盖请加 `--overwrite`。

**输出文件在哪里？**

默认 `./downloads`。可以用 `-o/--output` 指定。`--keep-temp` 会在结束时保留临时下载目录，便于排查问题。

## 开发

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,ffmpeg]"

pytest
ruff check .
ruff format --check .
```

测试不访问 B 站网络：ffmpeg 集成测试会现场生成一小段测试音频和封面，再验证封装、标签、封面和时长。

项目结构：

```text
src/bili_audio/
  cli.py          命令行参数与入口
  core.py         下载流程与文件后处理
  downloader.py   yt-dlp 配置、条目展开
  ffmpeg.py       ffmpeg 命令构建、转码/封装
  metadata.py     标签与文件名字段
  cover.py        封面下载
  naming.py       文件名清理与模板
  progress.py     下载进度
tests/            离线单元测试和 ffmpeg 集成测试
docs/             手机播放与发布说明
.agents/          Agent Skill 定义
```

## 仓库与发布

- 源码：<https://github.com/lianzheng95/bili-audio>
- 问题反馈：<https://github.com/lianzheng95/bili-audio/issues>
- 维护与发布说明：[docs/PUBLISHING.md](docs/PUBLISHING.md)

## License

[MIT](LICENSE)

本项目不包含或修改 yt-dlp 与 ffmpeg 的源码；它们遵循各自的开源许可证。可选的 `imageio-ffmpeg` 会额外安装由该项目分发的 ffmpeg 二进制，使用前请留意其许可证。

## English

`bili-audio` is an unofficial CLI for turning Bilibili videos into high-quality audio files for local players.

Key points:

- Default `m4a` output copies the source AAC stream without re-encoding.
- Supports `m4a`, `mp4` (audio-only), `mp3` 320 kbps, `flac`, `wav`, and raw `original`.
- Embeds title, artist, date, source URL, and cover art by default.
- Supports Bilibili multi-part videos, collections, and batch URL files.
- Requires Python 3.10+ (recommended) and ffmpeg, or 3.9 with a yt-dlp deprecation notice. ffmpeg can be supplied via `imageio-ffmpeg` as an optional extra.
- Includes an Agent Skill at `.agents/skills/bili-audio/SKILL.md` for AI tools that support Agent Skills.

Install from a clone:

```bash
pipx install .
bili-audio "https://www.bilibili.com/video/BVxxxxxxxxxx/"
```

See [docs/PLAYBACK.md](docs/PLAYBACK.md) for mobile playback notes. Use this tool only for content you are allowed to download.
