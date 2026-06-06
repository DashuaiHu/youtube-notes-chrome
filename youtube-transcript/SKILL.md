---
name: youtube-transcript
description: "Fetch and display transcripts from YouTube videos. Use when the user provides a YouTube link and asks for the transcript, captions, subtitles, or text content of the video. Also use when the user gives a YouTube URL and asks you to extract, download, or show the video transcript. Supports both full URLs (https://www.youtube.com/watch?v=...) and short video IDs."
---

# Youtube Transcript

## Workflow

1. Extract the video ID from the user's YouTube URL
2. Run the script to fetch the transcript
3. Present the transcript to the user, optionally saving it to a file

## Quick Start

### Fetch a transcript

Run the script with a YouTube URL or video ID:

```bash
python -X utf8 scripts/get_transcript.py "<youtube-url-or-video-id>"
```

### Save to a file

```bash
python -X utf8 scripts/get_transcript.py "<youtube-url-or-video-id>" > transcript.txt
```

### Handle encoding on Windows

On Windows (GBK code page), pipe output to a file with:

```bash
python -X utf8 scripts/get_transcript.py "<youtube-url-or-video-id>" | Out-File -FilePath transcript.txt -Encoding utf8
```

Or set the environment variable:

```bash
$env:PYTHONIOENCODING="utf-8"; python scripts/get_transcript.py "<youtube-url-or-video-id>"
```

## Supported URL formats

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
- `https://www.youtube.com/shorts/VIDEO_ID`
- Just the raw video ID (11 characters)

## Resources

### scripts/

- `get_transcript.py` - Python script to fetch YouTube video transcripts with timestamps. Requires `youtube-transcript-api`.

### If youtube-transcript-api is not installed

Install it from the default index:

```bash
pip install youtube-transcript-api
```

Or from Tsinghua mirror (accessible from China):

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple youtube-transcript-api
```
