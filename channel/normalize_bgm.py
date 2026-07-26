#!/usr/bin/env python3
"""
Two-pass EBU R128 loudness normalization for resource/songs/<genre>/*
background music tracks, so pick_bgm.py's random per-genre pick always ends
up at the same perceived volume - without this, a single flat bgm_volume
multiplier downstream (see app/services/video.py's MultiplyVolume) produces
wildly different perceived loudness depending on which track got picked,
since tracks pulled from different royalty-free sources are rarely mastered
to the same loudness.

Overwrites files in place. Re-running is safe and cheap: a file already
within TARGET_I +/- SKIP_THRESHOLD_LU is left untouched rather than
re-encoded, so normalizing after adding a few new tracks doesn't burn
generational quality loss on ones already normalized.

Run this after adding new tracks to any resource/songs/<genre>/ folder.

Usage:
    python normalize_bgm.py [genre]
"""
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CHANNEL_DIR = Path(__file__).resolve().parent
SONGS_DIR = CHANNEL_DIR.parent / "resource" / "songs"
SUPPORTED_EXTENSIONS = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus", ".wma")

TARGET_I = -16.0
TARGET_TP = -1.5
TARGET_LRA = 11.0
SKIP_THRESHOLD_LU = 0.5


def _measure(path: str) -> dict | None:
    result = subprocess.run(
        [
            "ffmpeg", "-i", path,
            "-af", f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    match = re.search(r"\{[^{}]*\}\s*$", result.stderr.strip())
    if not match:
        print(f"MEASURE FAILED: {path}\n{result.stderr[-500:]}", file=sys.stderr)
        return None
    return json.loads(match.group(0))


def normalize_file(path: str) -> str:
    """Returns 'normalized', 'skipped' (already close enough to target), or 'failed'."""
    stats = _measure(path)
    if stats is None:
        return "failed"

    measured_i = float(stats["input_i"])
    if abs(measured_i - TARGET_I) < SKIP_THRESHOLD_LU:
        print(f"SKIP  {path}  already {measured_i:+.1f} LUFS")
        return "skipped"

    src = Path(path)
    tmp_path = str(src.with_name(src.stem + ".normalizing" + src.suffix))
    apply = subprocess.run(
        [
            "ffmpeg", "-y", "-i", path,
            "-af", (
                f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:"
                f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
                f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
                f"offset={stats['target_offset']}:linear=true:print_format=summary"
            ),
            "-ar", "44100",
            tmp_path,
        ],
        capture_output=True, text=True,
    )
    if apply.returncode != 0:
        print(f"APPLY FAILED: {path}\n{apply.stderr[-500:]}", file=sys.stderr)
        Path(tmp_path).unlink(missing_ok=True)
        return "failed"

    os.replace(tmp_path, path)
    print(f"OK    {path}  {measured_i:+.1f} LUFS -> {TARGET_I:+.1f} LUFS")
    return "normalized"


def main():
    genre = sys.argv[1] if len(sys.argv) > 1 else None
    pattern = str(SONGS_DIR / genre / "*") if genre else str(SONGS_DIR / "*" / "*")
    files = sorted(
        p for p in glob.glob(pattern)
        if Path(p).suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        print(f"No tracks found for pattern {pattern}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(files)} track(s)")
    counts = {"normalized": 0, "skipped": 0, "failed": 0}
    for path in files:
        counts[normalize_file(path)] += 1

    print(
        f"\n{counts['normalized']} normalized, {counts['skipped']} already fine, "
        f"{counts['failed']} failed (of {len(files)})"
    )
    if counts["failed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
