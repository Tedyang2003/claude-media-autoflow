#!/usr/bin/env python3
"""
Picks one unused background clip from storage/local_videos/vertical_sliced/,
tracking usage in channel/.state/used_clips.json so a batch run (or
successive runs) won't repeat a clip until every clip in the folder has been
used, at which point it resets and starts cycling again. Mirrors the same
pattern as pick_topic.py's story-pool tracking.

Prints the chosen clip's path (relative to the MoneyPrinterTurbo working
directory) to stdout.
"""
import json
import random
import sys
from pathlib import Path

CHANNEL_DIR = Path(__file__).resolve().parent
CLIPS_DIR = CHANNEL_DIR.parent / "storage" / "local_videos" / "vertical_sliced"
STATE_PATH = CHANNEL_DIR / ".state" / "used_clips.json"


def load_used():
    if STATE_PATH.exists():
        return set(json.loads(STATE_PATH.read_text(encoding="utf-8")))
    return set()


def save_used(used):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(sorted(used)), encoding="utf-8")


def main():
    clips = sorted(str(p) for p in CLIPS_DIR.glob("*.mp4"))
    if not clips:
        print(f"no clips found in {CLIPS_DIR}", file=sys.stderr)
        sys.exit(1)

    used = load_used()
    available = [c for c in clips if c not in used]

    if not available:
        print("clip pool exhausted, resetting rotation", file=sys.stderr)
        used = set()
        available = clips

    clip = random.choice(available)
    used.add(clip)
    save_used(used)

    print(clip)


if __name__ == "__main__":
    main()
