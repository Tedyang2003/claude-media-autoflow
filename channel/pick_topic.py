#!/usr/bin/env python3
"""
Picks one unused (genre, topic, substory) combination from channel/genres/*.yaml,
assembles the full script prompt (style_base.txt + genre tone + hook style),
and prints it as tab-separated KEY<TAB>VALUE lines for generate.sh to parse:

    SUBJECT<TAB>...
    GENRE<TAB>...
    SCRIPT_PROMPT<TAB>...

Tracks used combinations in channel/.state/used_stories.json so a batch run
(or successive runs) won't repeat a story until the whole pool is exhausted,
at which point it resets and starts cycling again.
"""
import json
import random
import sys
from pathlib import Path

import yaml

CHANNEL_DIR = Path(__file__).resolve().parent
GENRES_DIR = CHANNEL_DIR / "genres"
STYLE_BASE_PATH = CHANNEL_DIR / "style_base.txt"
STATE_PATH = CHANNEL_DIR / ".state" / "used_stories.json"


def load_pool():
    pool = []
    for genre_file in sorted(GENRES_DIR.glob("*.yaml")):
        data = yaml.safe_load(genre_file.read_text(encoding="utf-8"))
        genre_name = data["name"]
        tone = " ".join(data["tone"].split())
        hook_style = " ".join(data["hook_style"].split())
        for topic in data["topics"]:
            premise = topic["premise"]
            for substory in topic["substories"]:
                pool.append(
                    {
                        "genre": genre_name,
                        "tone": tone,
                        "hook_style": hook_style,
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
    STATE_PATH.write_text(json.dumps(sorted(used)), encoding="utf-8")


def story_key(story):
    return f"{story['genre']}::{story['premise']}::{story['substory']}"


def main():
    pool = load_pool()
    if not pool:
        print("no genre topics found in channel/genres/*.yaml", file=sys.stderr)
        sys.exit(1)

    used = load_used()
    available = [s for s in pool if story_key(s) not in used]

    if not available:
        print("story pool exhausted, resetting rotation", file=sys.stderr)
        used = set()
        available = pool

    story = random.choice(available)
    used.add(story_key(story))
    save_used(used)

    subject = f"{story['premise']} Specifically: {story['substory']}"

    style_base = STYLE_BASE_PATH.read_text(encoding="utf-8").strip()
    script_prompt = (
        f"{style_base} Genre: {story['genre']}. Tone: {story['tone']} "
        f"Hook style: {story['hook_style']}"
    )
    script_prompt = " ".join(script_prompt.split())
    subject = " ".join(subject.split())

    print(f"SUBJECT\t{subject}")
    print(f"GENRE\t{story['genre']}")
    print(f"SCRIPT_PROMPT\t{script_prompt}")


if __name__ == "__main__":
    main()
