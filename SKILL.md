---
name: youtube-notes-chrome
description: "Convert YouTube videos to structured Chinese Markdown notes with local screenshots. Use when a user provides a YouTube URL and asks for: notes, 笔记, 总结, 要点, formatted notes with screenshots, or detailed video summaries. Two-phase workflow: (1) fetch transcript via bundled youtube-transcript and convert to Chinese Markdown notes with screenshot placeholders, (2) download video locally and extract frames via ffmpeg, then replace placeholders with local image references."
---

# YouTube 笔记 (截图版)

## 工作流程概览

三步走，顺序执行：

| 步骤 | 动作 | 产出 |
|------|------|------|
| 第一步 | 获取字幕 → 生成中文 Markdown 笔记（含截图占位符） | `work/notes.md`, `work/transcript.txt` |
| 第二步 | 下载视频 → ffmpeg 提帧 → 替换占位符 | `work/video.mp4`, `work/screenshots/` |
| 第三步 | 输出最终图文笔记 | `work/notes.md`（含本地截图引用） |

**最终产出物**：

| 文件 | 说明 |
|------|------|
| `work/transcript.txt` | 原始字幕文本（带时间戳） |
| `work/video.mp4` | 本地视频副本 |
| `work/notes.md` | 中文 Markdown 图文笔记（引用 `screenshots/` 下的本地截图） |
| `work/screenshots/` | 截图目录，按 `screenshot_{序号}_{mm-ss}.png` 命名 |

---

## 第一步：获取字幕并生成笔记

使用内嵌的 `youtube-transcript` 获取字幕：

```bash
python -X utf8 youtube-transcript/scripts/get_transcript.py "<youtube-url>"
```

输出格式示例（每行带时间戳）：
```
[0:00] text line here
[0:05] next text line here
[1:23] another text line
```

将字幕转化为中文 Markdown 笔记，严格遵守以下转换规则：

**语言与格式**
- 使用中文，保留必要的专有名词英文（如 API, URL, JavaScript, Python, JSON 等）
- 输出只返回 Markdown 正文，不要用代码块包裹
- 只需要一个层级的段落，使用 `##` 作为段落标题
- 第一个段落是引言，不需要段落标题
- 根据文本内容补充标点并划分段落
- 所有图片统一设置为"四周型环绕"，批量调整宽度（如页面宽度的 80%）并居中对齐

**内容完整性**（极为重要）
- **不要进行文本删减，保留所有文字**
- 保留原始字幕的所有内容，只做标点补充和分段

**截图占位符规则**
在以下任一情况，在该句末尾插入 `Screenshot-[mm:ss]`：
- 该句涉及代码讲解或演示
- 该句涉及 UI 交互或界面操作
- 该句里提到"这么"、"这里"、"这儿"
- 该句提到具体网址/地址
- 该句在对比关键技术概念
- 任何借助视觉材料能帮助理解的内容

时间点使用该句对应字幕段的结束时间（`start + duration`），格式化为 `mm:ss`。
注意：`mm:ss` 时间点尽可能精确匹配视频内容。

生成笔记保存为 `work/notes.md`，同时原始字幕保存为 `work/transcript.txt`。

---

## 第二步：下载视频并截图替换

### 2a. 下载视频到本地

使用 yt-dlp 将视频下载到本地：

**优先级**：优先下载 4K / 1080p 视频；若受限（如会员墙、地域限制），再降级为 720p 或更低规格。

```bash
yt-dlp -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" -o "work/video.mp4" "<youtube-url>"
```

> 提示：如果视频源是高画质（1080p+）且音视频分离，yt-dlp 需要调用 ffmpeg 合并。若 ffmpeg 不在 PATH 中，可通过 `--ffmpeg-location` 指定路径：
> ```bash
> yt-dlp --ffmpeg-location "C:\path\to\ffmpeg.exe" -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" -o "work/video.mp4" "<youtube-url>"
> ```

本地视频的优势：
- **更快**：避免网络缓冲和 YouTube 动态加载
- **更可靠**：不受广告、网络波动影响
- **离线可用**：截图完成后视频仍可复用

### 2b. 用 ffmpeg 从本地视频提帧

从 `work/notes.md` 中提取所有 `Screenshot-[mm:ss]` 占位符的时间戳列表。

对每个时间点，使用 ffmpeg 从本地视频精确提取一帧：

```bash
ffmpeg -ss <seconds> -i "work/video.mp4" -vframes 1 -q:v 2 "work/screenshots/screenshot_001_01-23.png"
```

**ffmpeg 内部机制**：
1. **PATH 查找**：脚本先尝试从系统 PATH 中查找 `ffmpeg` 命令
2. **imageio-ffmpeg fallback**：如果 PATH 中找不到，自动下载 `imageio-ffmpeg` 作为备选（Python 生态内的 ffmpeg 静态二进制包）
3. **精确提帧**：`-vframes 1` 确保只提取一帧，`-ss` 放在 `-i` 之前实现快速 seek（无需解码前段视频）

**ffmpeg 安装方式（二选一）**：
- **方式一（推荐）**：从 [ffmpeg.org](https://ffmpeg.org/download.html) 下载 Windows 版本，解压后将 `bin/` 目录加入系统 PATH
- **方式二**：让脚本自动使用 imageio-ffmpeg 备选（`pip install imageio-ffmpeg`），无需手动安装

**截图命名与存储**：
- 保存到 `work/screenshots/` 目录
- 文件名格式：`screenshot_{序号三位数}_{mm-ss}.png`，如 `screenshot_001_01-23.png`
- 如果某个时间点截图失败（如时间超出视频长度），跳过并记录，继续下一个

### 2c. 替换笔记中的占位符

将 `work/notes.md` 中的 `Screenshot-[mm:ss]` 替换为 Markdown 图片引用。

**相对路径逻辑**：`notes.md` 位于 `work/` 目录下，截图位于 `work/screenshots/` 子目录，因此引用路径为 `screenshots/...`：

```markdown
Screenshot-[01:23]
→ 替换为 ![01:23 视频截图](screenshots/screenshot_001_01-23.png)
```

**截图失败的兜底标注**：对每个截图失败的占位符，替换为文字标注：
```markdown
Screenshot-[05:30]
→ 替换为 *(截图失败：05:30)*
```

同时为每张成功截图配上简短的说明性 alt 文本。

---

## 第三步：输出

三步产出物汇总：

| 文件 | 内容 | 说明 |
|------|------|------|
| `work/transcript.txt` | 原始字幕（带时间戳） | 第一步行产物，供查阅 |
| `work/video.mp4` | 本地视频副本 | 第二步行产物，ffmpeg 提帧来源 |
| `work/notes.md` | 中文图文笔记 | 最终笔记，引用 `screenshots/` 中的本地截图 |
| `work/screenshots/` | PNG 截图集 | 按时间戳命名，供 notes.md 引用 |

**呈现策略**：
- 笔记较短（10 张截图以内）：直接在对话窗口展示完整 Markdown 内容及截图
- 笔记较长（10 张以上截图）：展示摘要 + 关键截图（前 3-5 张），同时告知用户完整文件路径

## 资源

本技能内嵌以下工具：
- `youtube-transcript/` — 获取 YouTube 视频字幕（已内嵌，无需外部依赖）
- `yt-dlp` — 下载 YouTube 视频到本地（需单独安装）
- `ffmpeg` 或 `imageio-ffmpeg` — 从本地视频提取关键帧（需单独安装）