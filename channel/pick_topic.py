#!/usr/bin/env python3
"""
Picks one unused (genre, topic, substory) combination from channel/genres/<genre>/*.yaml
that has a pre-written, ready-to-render script waiting in
channel/scripts_pending/<genre>/*.json, and prints it as tab-separated
KEY<TAB>VALUE lines for generate.sh to parse:

    SUBJECT<TAB>...
    GENRE<TAB>...
    VOICE<TAB>...
    TITLE<TAB>...
    TAGS<TAB>tag one|tag two|tag three
    SCRIPT<TAB>...

Scripts are written by Claude (via the weekly per-genre research cloud
routines, or by hand) rather than the local Ollama model - see
channel/scripts_pending/README.md for the expected file format and folder
layout (one subfolder per genre). This script deliberately does NOT fall
back to generating a script itself: if no pre-written script is available
for any unused story, it exits with an error rather than silently degrading
quality.

Tracks used combinations in channel/.state/used_stories.json so a batch run
(or successive runs) never repeats a story. Once the whole pool is used up,
this exits with an error instead of resetting/repeating - add more stories
(via the weekly research routines' PRs or by hand) to keep going.

Consumed scripts are moved (not deleted) from channel/scripts_pending/<genre>/
to channel/scripts_used/<genre>/ as a local record of what's already been
rendered.

Usage:
    python pick_topic.py [genre]                    pick one story (and consume its script)
    python pick_topic.py --count [genre]            print how many stories are available, don't pick
    python pick_topic.py [genre] --script <file>     force this specific pending script's filename

Pass a genre name (e.g. `python pick_topic.py horror`) to restrict to that
genre only - use this to keep a channel focused on a single consistent genre
instead of mixing tones across uploads.

--script forces a specific pending script by filename (e.g. --script
wall_tapping.json) instead of picking randomly - for when you want exactly
one particular story in a single production rather than whatever comes up
next in rotation. Still goes through the same used_stories.json tracking
and pending -> scripts_used/ move as a random pick, so it won't get handed
out again later. The forced file still has to have a genre/premise/substory
that matches an existing entry in that genre's yaml pool (same requirement
as any pending script) - this doesn't bypass that.
"""
import argparse
import fcntl
import json
import random
import sys
from contextlib import contextmanager
from pathlib import Path

import yaml

CHANNEL_DIR = Path(__file__).resolve().parent
GENRES_DIR = CHANNEL_DIR / "genres"
PENDING_DIR = CHANNEL_DIR / "scripts_pending"
USED_SCRIPTS_DIR = CHANNEL_DIR / "scripts_used"
STATE_PATH = CHANNEL_DIR / ".state" / "used_stories.json"
LOCK_PATH = CHANNEL_DIR / ".state" / ".pick_topic.lock"


@contextmanager
def locked():
    """Serializes concurrent pick_topic.py runs (e.g. two generate.sh
    invocations at once) so they can't race on used_stories.json - an
    unlocked read-modify-write here previously corrupted that file to 0
    bytes and lost pending scripts during the rename step below."""
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_PATH, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def load_pool():
    pool = []
    # One subfolder per genre (channel/genres/<genre>/<genre>.yaml), mirroring
    # the same layout scripts_pending/scripts_used already use.
    for genre_file in sorted(GENRES_DIR.glob("*/*.yaml")):
        data = yaml.safe_load(genre_file.read_text(encoding="utf-8"))
        genre_name = data["name"]
        voice = data["voice"]
        for topic in data["topics"]:
            premise = topic["premise"]
            for substory in topic["substories"]:
                pool.append(
                    {
                        "genre": genre_name,
                        "voice": voice,
                        "premise": premise,
                        "substory": substory,
                    }
                )
    return pool


def load_used():
    if STATE_PATH.exists():
        return set(json.loads(STATE_PATH.read_text(encoding="utf-8")))
    return set()


def save_used(used):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = STATE_PATH.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(sorted(used)), encoding="utf-8")
    tmp_path.replace(STATE_PATH)


def story_key(genre, premise, substory):
    return f"{genre}::{premise}::{substory}"


def load_pending_scripts():
    """Returns {story_key: (script_text, youtube_title, youtube_tags, pending_file_path)}.

    Scripts live one subfolder per genre (channel/scripts_pending/<genre>/*.json),
    but any stray *.json directly in scripts_pending/ is still picked up too,
    for tolerance of hand-added files that weren't sorted into a subfolder.

    youtube_title and youtube_tags are both required, same as
    genre/premise/substory/script - a file missing either (or with an empty
    title / empty tags list) is treated as malformed and skipped, same as
    any other missing required field. Whoever writes a script (routine or
    by hand) must write real YouTube-ready metadata, not have it derived
    later from a truncated subject line or a static per-genre list alone.
    """
    pending = {}
    if not PENDING_DIR.exists():
        return pending
    for script_file in sorted(PENDING_DIR.glob("**/*.json")):
        if script_file.name == "README.md":
            continue
        try:
            data = json.loads(script_file.read_text(encoding="utf-8"))
            key = story_key(data["genre"], data["premise"], data["substory"])
            youtube_title = data["youtube_title"]
            if not str(youtube_title).strip():
                raise KeyError("youtube_title")
            youtube_tags = data["youtube_tags"]
            if not isinstance(youtube_tags, list) or not youtube_tags or not all(
                str(tag).strip() for tag in youtube_tags
            ):
                raise KeyError("youtube_tags")
            pending[key] = (data["script"], youtube_title, youtube_tags, script_file)
        except (json.JSONDecodeError, KeyError) as exc:
            print(f"skipping malformed pending script {script_file}: {exc}", file=sys.stderr)
    return pending


def compute_available(genre_filter):
    pool = load_pool()
    if not pool:
        print("no genre topics found in channel/genres/<genre>/*.yaml", file=sys.stderr)
        sys.exit(1)

    if genre_filter:
        known_genres = sorted({s["genre"] for s in pool})
        if genre_filter not in known_genres:
            print(
                f"unknown genre {genre_filter!r}. Available genres: "
                f"{', '.join(known_genres)}",
                file=sys.stderr,
            )
            sys.exit(1)
        pool = [s for s in pool if s["genre"] == genre_filter]

    used = load_used()
    pending = load_pending_scripts()

    available = [
        s
        for s in pool
        if story_key(s["genre"], s["premise"], s["substory"]) not in used
        and story_key(s["genre"], s["premise"], s["substory"]) in pending
    ]
    return available, pending, pool


def find_forced_story(script_filename, genre_filter, pending, pool):
    """Resolves --script <filename> to the same (story, key, script,
    youtube_title, youtube_tags, pending_file) shape the random-pick path
    uses, or exits with a clear error if it can't."""
    matches = [
        (key, value) for key, value in pending.items()
        if value[3].name == script_filename
        and (genre_filter is None or key.startswith(f"{genre_filter}::"))
    ]
    if not matches:
        scope = f"genre {genre_filter!r}" if genre_filter else "any genre"
        print(
            f"no pending script file named {script_filename!r} found in {scope} "
            "under channel/scripts_pending/ - it must still be sitting there "
            "unconsumed (not already moved to scripts_used/).",
            file=sys.stderr,
        )
        sys.exit(1)
    if len(matches) > 1:
        found = ", ".join(str(value[3]) for _, value in matches)
        print(
            f"multiple pending scripts named {script_filename!r} found across "
            f"genres: {found} - pass the genre argument too to disambiguate.",
            file=sys.stderr,
        )
        sys.exit(1)

    key, (script, youtube_title, youtube_tags, pending_file) = matches[0]
    pool_by_key = {
        story_key(s["genre"], s["premise"], s["substory"]): s for s in pool
    }
    story = pool_by_key.get(key)
    if story is None:
        print(
            f"{pending_file} doesn't match any premise/substory in its genre's "
            "yaml pool - genre/premise/substory must exactly match an entry "
            "there, same as any other pending script.",
            file=sys.stderr,
        )
        sys.exit(1)
    if key in load_used():
        print(
            f"{pending_file} is already marked used in used_stories.json - "
            "that shouldn't normally happen for a file still sitting in "
            "scripts_pending/. Check channel/.state/used_stories.json.",
            file=sys.stderr,
        )
        sys.exit(1)

    return story, key, script, youtube_title, youtube_tags, pending_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "genre",
        nargs="?",
        default=None,
        help="restrict picking to this genre only (e.g. horror, "
        "revenge, relationship_drama). Omit to pick from all genres.",
    )
    parser.add_argument(
        "--count",
        action="store_true",
        help="print how many stories are available (unused + scripted) and exit, without picking one.",
    )
    parser.add_argument(
        "--script",
        default=None,
        metavar="FILE",
        help="force this specific pending script's filename (e.g. wall_tapping.json) "
        "instead of picking randomly.",
    )
    args = parser.parse_args()

    with locked():
        available, pending, pool = compute_available(args.genre)

        if args.count:
            print(len(available))
            return

        if args.script:
            story, key, script, youtube_title, youtube_tags, pending_file = find_forced_story(
                args.script, args.genre, pending, pool
            )
        else:
            if not available:
                scope = f"genre {args.genre!r}" if args.genre else "any genre"
                print(
                    f"no pre-written scripts ready for {scope}. Scripts are written by "
                    "the weekly research routines (or by hand) into "
                    "channel/scripts_pending/<genre>/*.json - wait for the next routine "
                    "run, trigger it manually, or add scripts by hand, then retry.",
                    file=sys.stderr,
                )
                sys.exit(1)

            story = random.choice(available)
            key = story_key(story["genre"], story["premise"], story["substory"])
            script, youtube_title, youtube_tags, pending_file = pending[key]

        used = load_used()
        used.add(key)
        save_used(used)

        used_genre_dir = USED_SCRIPTS_DIR / story["genre"]
        used_genre_dir.mkdir(parents=True, exist_ok=True)
        used_path = used_genre_dir / pending_file.name
        if used_path.exists():
            used_path = used_genre_dir / f"{pending_file.stem}-{used_path.stat().st_mtime_ns}{pending_file.suffix}"
        pending_file.rename(used_path)

        subject = " ".join(f"{story['premise']} Specifically: {story['substory']}".split())
        # Scripts contain real paragraph breaks, but generate.sh reads this
        # output line by line - a literal newline here would truncate the
        # script at the first line. Escape it; generate.sh unescapes it back.
        script = script.strip().replace("\\", "\\\\").replace("\n", "\\n")

        print(f"SUBJECT\t{subject}")
        print(f"GENRE\t{story['genre']}")
        print(f"VOICE\t{story['voice']}")
        print(f"TITLE\t{youtube_title.strip()}")
        # Joined with "|" (not comma - a tag phrase could plausibly contain
        # one) for generate.sh to split back into a list when building
        # script.json.
        print(f"TAGS\t{'|'.join(tag.strip() for tag in youtube_tags)}")
        print(f"SCRIPT\t{script}")


if __name__ == "__main__":
    main()
