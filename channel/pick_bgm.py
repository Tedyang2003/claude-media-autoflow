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
    python pick_bgm.py <genre>
"""
import random
import sys
from pathlib import Path

CHANNEL_DIR = Path(__file__).resolve().parent
SONGS_DIR = CHANNEL_DIR.parent / "resource" / "songs"
SUPPORTED_EXTENSIONS = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus", ".wma")


def main():
    if len(sys.argv) != 2 or not sys.argv[1]:
        print("usage: pick_bgm.py <genre>", file=sys.stderr)
        sys.exit(1)
    genre = sys.argv[1]

    genre_dir = SONGS_DIR / genre
    if not genre_dir.is_dir():
        return

    tracks = sorted(
        p for p in genre_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not tracks:
        return

    print(random.choice(tracks))


if __name__ == "__main__":
    main()
