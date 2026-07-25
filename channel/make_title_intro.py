#!/usr/bin/env python3
"""
Prepends a title-card intro to a rendered video: the same branded
thumbnail card (channel/make_thumbnail.py's output, already sitting at
thumbnail.jpg in the video's folder) held on screen while the same TTS
voice used for the story narrates the video's title out loud, before
cutting to the actual story. The title text is already visible on the
card image itself, so no separate captions are needed for this segment.

Reads video.mp4, thumbnail.jpg, and script.json (for youtube_title and
voice - see channel/README.md section 4 for the folder format) from a
video's folder, and overwrites video.mp4 in place with the combined
result. Leaves video.mp4 untouched if anything fails (TTS synthesis,
ffmpeg), so a failure here never leaves a corrupted or partial video
behind.

Usage:
    python make_title_intro.py <video_folder>
"""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts

from app.services.voice import convert_rate_to_percent, parse_voice_name

TITLE_AUDIO_PADDING_SECONDS = 0.4
# Matches --voice-rate 1.1 passed to cli.py in generate.sh, so the title
# card and the story narration read at the same pace.
VOICE_RATE = 1.1


def _ffprobe(path: Path, entries: str, select_stream: str | None = None) -> str:
    cmd = ["ffprobe", "-v", "error"]
    if select_stream:
        cmd += ["-select_streams", select_stream]
    cmd += ["-show_entries", entries, "-of", "default=noprint_wrappers=1:nokey=1", str(path)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result.stdout.strip().splitlines()[0]


async def _synthesize(text: str, voice: str, output_path: Path) -> None:
    communicate = edge_tts.Communicate(text, voice, rate=convert_rate_to_percent(VOICE_RATE))
    await communicate.save(str(output_path))


def make_title_intro(video_dir: Path) -> None:
    video_path = video_dir / "video.mp4"
    thumbnail_path = video_dir / "thumbnail.jpg"
    script_path = video_dir / "script.json"

    for required in (video_path, thumbnail_path, script_path):
        if not required.exists():
            print(f"missing {required}, skipping title intro", file=sys.stderr)
            return

    data = json.loads(script_path.read_text(encoding="utf-8"))
    title = data["youtube_title"].replace("#shorts", "").strip()
    # script.json stores voice with MoneyPrinterTurbo's "-Male"/"-Female"
    # display suffix (e.g. "en-US-ChristopherNeural-Male"); edge_tts wants
    # the bare voice ID. Reuse the same stripping logic voice.py itself
    # uses rather than duplicating it.
    voice = parse_voice_name(data["voice"])

    title_audio_path = video_dir / "_title_audio.mp3"
    title_segment_path = video_dir / "_title_segment.mp4"
    combined_path = video_dir / "_combined.mp4"

    try:
        asyncio.run(_synthesize(title, voice, title_audio_path))

        audio_duration = float(_ffprobe(title_audio_path, "format=duration"))
        segment_duration = audio_duration + TITLE_AUDIO_PADDING_SECONDS
        fps = _ffprobe(video_path, "stream=r_frame_rate", select_stream="v:0")

        subprocess.run(
            [
                "ffmpeg", "-y",
                "-loop", "1", "-i", str(thumbnail_path),
                "-i", str(title_audio_path),
                "-t", str(segment_duration),
                "-vf", "scale=1080:1920,format=yuv420p",
                "-r", fps,
                "-c:v", "libx264", "-preset", "medium",
                "-c:a", "aac", "-ar", "44100",
                "-shortest",
                str(title_segment_path),
            ],
            check=True,
            capture_output=True,
        )

        # concat filter (not the concat demuxer) re-encodes both inputs
        # rather than requiring their streams to already match exactly -
        # more robust against minor codec/parameter differences between
        # the freshly-built title segment and the main render.
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(title_segment_path),
                "-i", str(video_path),
                "-filter_complex",
                "[0:v:0][0:a:0][1:v:0][1:a:0]concat=n=2:v=1:a=1[outv][outa]",
                "-map", "[outv]", "-map", "[outa]",
                "-c:v", "libx264", "-preset", "medium",
                "-c:a", "aac", "-ar", "44100",
                str(combined_path),
            ],
            check=True,
            capture_output=True,
        )

        combined_path.replace(video_path)
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode("utf-8", errors="replace") if exc.stderr else ""
        print(f"title intro generation failed: {exc}\n{stderr}", file=sys.stderr)
        raise
    finally:
        for temp_path in (title_audio_path, title_segment_path, combined_path):
            temp_path.unlink(missing_ok=True)


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: make_title_intro.py <video_folder>", file=sys.stderr)
        sys.exit(1)
    make_title_intro(Path(sys.argv[1]))


if __name__ == "__main__":
    main()
