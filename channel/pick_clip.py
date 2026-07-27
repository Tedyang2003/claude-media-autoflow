#!/usr/bin/env python3
"""
Picks one unused background clip from storage/local_videos/vertical_sliced/,
tracking usage in channel/.state/used_clips.json so a batch run (or
successive runs) won't repeat a clip until every clip in the folder has been
used, at which point it resets and starts cycling again. Mirrors the same
pattern as pick_topic.py's story-pool tracking.

Prints the chosen clip's path (relative to the MoneyPrinterTurbo working
directory) to stdout.

Usage:
    python pick_clip.py                 pick one unused clip at random
    python pick_clip.py --clip <file>   force this specific clip's filename

--clip forces a specific clip by filename (e.g. --clip raw_003_02.mp4)
instead of picking randomly - for when you want exactly one particular
piece of footage in a single production. Still goes through the same
used_clips.json tracking as a random pick, so the rotation stays accurate
for future random runs.
"""
import argparse
import fcntl
import json
import random
import sys
from contextlib import contextmanager
from pathlib import Path

CHANNEL_DIR = Path(__file__).resolve().parent
CLIPS_DIR = CHANNEL_DIR.parent / "storage" / "local_videos" / "vertical_sliced"
STATE_PATH = CHANNEL_DIR / ".state" / "used_clips.json"
LOCK_PATH = CHANNEL_DIR / ".state" / ".pick_clip.lock"


@contextmanager
def locked():
    """Serializes concurrent pick_clip.py runs so they can't race on
    used_clips.json - see the matching lock in pick_topic.py."""
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_PATH, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def load_used():
    if STATE_PATH.exists():
        return set(json.loads(STATE_PATH.read_text(encoding="utf-8")))
    return set()


def save_used(used):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = STATE_PATH.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(sorted(used)), encoding="utf-8")
    tmp_path.replace(STATE_PATH)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--clip",
        default=None,
        metavar="FILE",
        help="force this specific clip's filename instead of picking randomly.",
    )
    args = parser.parse_args()

    clips = sorted(str(p) for p in CLIPS_DIR.glob("*.mp4"))
    if not clips:
        print(f"no clips found in {CLIPS_DIR}", file=sys.stderr)
        sys.exit(1)

    with locked():
        used = load_used()

        if args.clip:
            matches = [c for c in clips if Path(c).name == args.clip]
            if not matches:
                print(
                    f"no clip named {args.clip!r} found in {CLIPS_DIR}",
                    file=sys.stderr,
                )
                sys.exit(1)
            clip = matches[0]
        else:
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
