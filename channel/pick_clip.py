#!/usr/bin/env python3
"""
Picks several unused background clips from
storage/local_videos/vertical_sliced/, tracking usage in
channel/.state/used_clips.json so a batch run (or successive runs) won't
repeat a clip until every clip in the folder has been used, at which point
it resets and starts cycling again. Mirrors the same pattern as
pick_topic.py's story-pool tracking.

Picks more than one clip by default (see --count) because
channel/process_footage.sh now segments footage into short (e.g. 20s)
clips - a single clip is nowhere near a typical 60-120s narration, so
app/services/video.py loops/repeats whatever's fed in to fill the needed
duration. Feeding in several distinct clips instead means a video draws on
different footage throughout instead of the same one clip repeating
over and over.

Prints each chosen clip's path (relative to the MoneyPrinterTurbo working
directory) to stdout, one per line.

Usage:
    python pick_clip.py                  pick 5 unused clips at random (default count)
    python pick_clip.py --count 8        pick a different number of clips
    python pick_clip.py --clip <file>    force exactly this one clip's filename

--clip forces a specific clip by filename (e.g. --clip raw_003_02.mp4)
instead of picking randomly - for when you want exactly one particular
piece of footage in a single production. Ignores --count (prints just the
one forced clip). Still goes through the same used_clips.json tracking as
a random pick, so the rotation stays accurate for future random runs.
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
DEFAULT_COUNT = 5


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


def pick_many(clips, used, count):
    """Picks up to `count` distinct clips, preferring unused ones and
    resetting the rotation (same as the single-pick path) once it runs out
    - but never repeats a clip within this one batch, and never returns
    more than the whole pool actually has."""
    count = min(count, len(clips))
    picked = []
    remaining_pool = list(clips)
    random.shuffle(remaining_pool)

    available = [c for c in remaining_pool if c not in used]
    exhausted_pool = [c for c in remaining_pool if c in used]

    for clip in available:
        if len(picked) >= count:
            break
        picked.append(clip)

    if len(picked) < count:
        print("clip pool exhausted mid-batch, resetting rotation", file=sys.stderr)
        used = set()
        for clip in exhausted_pool:
            if len(picked) >= count:
                break
            picked.append(clip)

    return picked, used


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--clip",
        default=None,
        metavar="FILE",
        help="force exactly this one clip's filename instead of picking randomly (ignores --count).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"how many distinct clips to pick (default: {DEFAULT_COUNT}).",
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
            picked = [matches[0]]
        else:
            picked, used = pick_many(clips, used, args.count)

        used.update(picked)
        save_used(used)

    for clip in picked:
        print(clip)


if __name__ == "__main__":
    main()
