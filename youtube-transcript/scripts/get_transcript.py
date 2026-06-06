"""
Fetch a YouTube video transcript and print it with timestamps.

Usage:
    python get_transcript.py <youtube-url-or-video-id>

Examples:
    python get_transcript.py https://www.youtube.com/watch?v=KK6W1_45ZPU
    python get_transcript.py KK6W1_45ZPU

Requires: youtube-transcript-api (pip install youtube-transcript-api)
"""
import sys
import re

def extract_video_id(url_or_id):
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",
    ]
    for p in patterns:
        m = re.search(p, url_or_id)
        if m:
            return m.group(1)
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python get_transcript.py <youtube-url-or-video-id>")
        sys.exit(1)

    video_id = extract_video_id(sys.argv[1])
    if not video_id:
        print(f"Error: Could not extract video ID from '{sys.argv[1]}'")
        sys.exit(1)

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        for entry in transcript:
            secs = entry.start
            m = int(secs // 60)
            s = int(secs % 60)
            print(f"[{m}:{s:02d}] {entry.text}")
    except ImportError:
        print("Error: youtube-transcript-api is not installed.")
        print("Install it with: pip install youtube-transcript-api")
        print("Or from Tsinghua mirror (China): pip install -i https://pypi.tuna.tsinghua.edu.cn/simple youtube-transcript-api")
        sys.exit(1)
    except Exception as e:
        print(f"Error fetching transcript: {e}")
        sys.exit(1)
