# 发布到 GitHub

这个仓库已经发布到 <https://github.com/lianzheng95/bili-audio>，默认分支是 `main`。`pyproject.toml`、MIT 许可证、CI 工作流、单元测试和文档都已就位。

## 首次推送

本目录已经是一个 Git 仓库。如果以后迁移远程地址，先确认状态：

```bash
git status
git log --oneline -1
```

迁移或重新初始化远程时：

1. 在 GitHub 新建一个空仓库，例如 `bili-audio`，**不要**勾选“Add a README file”或模板。
2. 在本地关联远程并推送：

```bash
git remote add origin git@github.com:lianzheng95/bili-audio.git
git push -u origin main
```

也可以使用 HTTPS：

```bash
git remote add origin https://github.com/lianzheng95/bili-audio.git
git push -u origin main
```

如果还没有提交：

```bash
git add .
git commit -m "Initial commit: bili-audio"
```

## 建议的仓库信息

- **Description**：`Download Bilibili videos as high-quality, tagged audio files (unofficial).`
- **Topics**：`bilibili`、`audio`、`audio-downloader`、`yt-dlp`、`ffmpeg`、`python-cli`
- **License**：MIT

## 保持仓库 URL 一致

如果以后迁移仓库，请同步更新 `README.md`、`CHANGELOG.md`、`pyproject.toml` 和本文档中的仓库 URL，避免安装命令和 CI 徽章指向旧地址。

## 发布前检查

```bash
pytest
ruff check .
ruff format --check .
python -m build
```

CI 会在每次 push 和 pull request 上运行 lint、测试和构建。首次推送后，在 GitHub 仓库的 Actions 页面确认工作流通过。

## 发布版本

如果以后需要打版本标签：

```bash
git tag -a v0.1.0 -m "bili-audio v0.1.0"
git push origin v0.1.0
```

本项目当前没有自动发布到 PyPI 的工作流。PyPI 上 `bili-audio` 这个名称目前可用；如果以后要发布，建议使用 PyPI Trusted Publishing，并单独添加 release workflow。

## 自带的 Agent Skill

`.agents/skills/bili-audio/SKILL.md` 会随仓库一起发布。用户可以在克隆仓库后把它复制到自己的技能目录：

```bash
mkdir -p ~/.agents/skills
cp -R .agents/skills/bili-audio ~/.agents/skills/
```

DeepSeek Harness 也会扫描 `~/.dsh/skills`。Skill 需要 `bili-audio` CLI 和 ffmpeg 已经安装；发布说明和 README 中的安装步骤应当保持一致。

## 不要提交的东西

- `cookies.txt` 或其他浏览器 Cookies
- `downloads/`、`output/` 中的音频
- 任何账号凭据、代理凭据或本地绝对路径

`.gitignore` 已经覆盖了这些常见情况。
