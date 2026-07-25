# Pre-written scripts

Each file here is one ready-to-render script for a specific (genre, premise,
substory) combination from `channel/genres/<genre>/<genre>.yaml`.
`pick_topic.py` only picks stories that have a matching file here — no LLM
runs at generation time, so script quality/instruction-following depends
entirely on whatever wrote these files (currently: Claude, via the weekly
per-genre research routines or by hand — not the local Ollama model).

## Folder layout

One subfolder per genre, matching `channel/genres/<genre>/<genre>.yaml`:

```
channel/scripts_pending/
  horror/
    <slug>.json
  true_crime/
    <slug>.json
  revenge/
    <slug>.json
  relationship_drama/
    <slug>.json
```

This keeps each genre's weekly routine writing into its own space (no risk
of filename collisions between routines), and makes it easy to see at a
glance how many scripts are ready per genre. `pick_topic.py` recursively
scans every subfolder, so the exact subfolder name doesn't have to match
the `genre` field inside the file (that field is still what's actually used
for matching) — but keep them aligned for sanity.

## File format

One JSON file per script, filename doesn't matter (a slug is fine):

```json
{
  "genre": "horror",
  "premise": "exact premise text, must match a topic.premise in channel/genres/horror/horror.yaml",
  "substory": "exact substory text, must match one of that topic's substories",
  "youtube_title": "a real, ready-to-publish YouTube title for this specific story",
  "youtube_tags": ["a few story-specific keywords", "not just the genre"],
  "script": "the full finished narration script as a single string"
}
```

`genre` + `premise` + `substory` together must exactly match an existing
entry in `channel/genres/<genre>/<genre>.yaml` — that's how `pick_topic.py` links a
pre-written script back to its story metadata (voice, tracking key, etc.).
If they don't match anything, the file is silently ignored.

`youtube_title` and `youtube_tags` are both **required** — a file missing
either (or with an empty title / empty tags list) is treated as malformed
and skipped, same as a missing `script`. Write them with full knowledge of
the actual story you just wrote, not as an afterthought:

- `youtube_title`: under 100 characters (YouTube's hard limit), a real hook
  rather than a flat restatement of the premise, and distinct from
  `premise`/`substory` (those are internal pool-matching keys, not meant to
  be publish-ready copy).
- `youtube_tags`: a handful (3-6) of keywords/phrases specific to *this*
  story (e.g. `"doppelganger"`, `"mirror horror"` for a reflection-delay
  story) — not just the genre name restated. `upload_youtube.py` merges
  these ahead of a generic per-genre tag list, so a video's discoverability
  depends on these actually being story-specific, not generic filler.

`channel/upload_youtube.py` uses both fields directly when uploading — it
does not generate or truncate a title, and does not rely on genre tags
alone.

## Writing a script

Follow `channel/style_base.txt` (the 4-beat Hook/Context/Payoff/Loop
structure, no em dashes/hyphens as punctuation, plain conversational
language) plus the specific genre's `tone` and `hook_style` from its YAML
file. Look at already-consumed examples in `channel/scripts_used/<genre>/`
for the bar to match.

## Lifecycle

When `generate.sh` picks a story with a pending script, it **moves** the
file from `channel/scripts_pending/<genre>/` to `channel/scripts_used/<genre>/`
locally (gitignored) as a record of what's been rendered, and marks it used
in `channel/.state/used_stories.json`. The remote copy on GitHub doesn't
automatically shrink — that only happens via a future PR that removes
consumed entries, so don't be surprised if `git status` shows local
deletions here after a batch run. Those deletions are safe to commit if you
want to keep the remote in sync, or safe to leave uncommitted since the
local move/tracking is what actually prevents reuse.

## Checking availability before running a batch

`generate.sh` does this automatically before starting (and will prompt you
if you ask for more than are available), but you can check manually too:

```bash
docker compose exec api python channel/pick_topic.py --count horror
```
