#!/usr/bin/env python3
"""
Picks one background music track for a genre from
resource/songs/<genre>/*.{mp3,m4a,aac,wav,flac,ogg,opus,wma}.

Separate from MoneyPrinterTurbo's built-in "random" bgm pool (also under
resource/songs/, but flat) - these live in per-genre subfolders you populate
yourself with royalty-free/licensed tracks matching each genre's mood, so
generate.sh can pass a genre-appropriate track via --bgm-file instead of a
random unrelated song.

No repeat-avoidance tracking (unlike pick_topic.py/pick_clip.py) - a small
curated pool repeating across videos is normal for background music, same
as background clips.

Prints the chosen track's absolute path to stdout, or nothing (exit 0) if
the genre's folder doesn't exist yet or is empty - generate.sh treats that
as "no genre music configured yet" and falls back to the pipeline's default
bgm behavior instead of failing the batch.

Usage:
    python pick_bgm.py <genre>               pick one track at random
    python pick_bgm.py <genre> --bgm <file>  force this specific track's filename

--bgm forces a specific track by filename (e.g. --bgm creepy-ambient.mp3)
instead of picking randomly - for when you want exactly one particular
track in a single production. No repeat-avoidance tracking either way (see
above), so this doesn't touch any state, just changes which file gets
printed.
"""
import argparse
import sys
from pathlib import Path
import random

CHANNEL_DIR = Path(__file__).resolve().parent
SONGS_DIR = CHANNEL_DIR.parent / "resource" / "songs"
SUPPORTED_EXTENSIONS = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus", ".wma")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("genre", help="genre subfolder under resource/songs/ to pick a track from")
    parser.add_argument(
        "--bgm",
        default=None,
        metavar="FILE",
        help="force this specific track's filename instead of picking randomly.",
    )
    args = parser.parse_args()

    genre_dir = SONGS_DIR / args.genre
    if not genre_dir.is_dir():
        return

    tracks = sorted(
        p for p in genre_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not tracks:
        return

    if args.bgm:
        matches = [t for t in tracks if t.name == args.bgm]
        if not matches:
            print(f"no track named {args.bgm!r} found in {genre_dir}", file=sys.stderr)
            sys.exit(1)
        print(matches[0])
        return

    print(random.choice(tracks))


if __name__ == "__main__":
    main()
