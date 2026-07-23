# Pre-written scripts

Each file here is one ready-to-render script for a specific (genre, premise,
substory) combination from `channel/genres/*.yaml`. `pick_topic.py` only
picks stories that have a matching file here — no LLM runs at generation
time, so script quality/instruction-following depends entirely on whatever
wrote these files (currently: Claude, via the weekly research routine or by
hand — not the local Ollama model).

## File format

One JSON file per script, filename doesn't matter (a slug is fine):

```json
{
  "genre": "horror",
  "premise": "exact premise text, must match a topic.premise in channel/genres/horror.yaml",
  "substory": "exact substory text, must match one of that topic's substories",
  "script": "the full finished narration script as a single string"
}
```

`genre` + `premise` + `substory` together must exactly match an existing
entry in `channel/genres/*.yaml` — that's how `pick_topic.py` links a
pre-written script back to its story metadata (voice, tracking key, etc.).
If they don't match anything, the file is silently ignored.

## Writing a script

Follow `channel/style_base.txt` (the 4-beat Hook/Context/Payoff/Loop
structure, no em dashes/hyphens as punctuation, plain conversational
language) plus the specific genre's `tone` and `hook_style` from its YAML
file. Look at already-consumed examples in git history
(`channel/scripts_pending/` before a file gets deleted on use) for the bar
to match.

## Lifecycle

When `generate.sh` picks a story with a pending script, it consumes and
**deletes** the corresponding file locally (`channel/.state/used_stories.json`
tracks it as used from then on). This means the local `scripts_pending/`
directory shrinks as you generate videos — that's expected. The remote copy
on GitHub doesn't automatically shrink; that only happens via a future PR
that removes consumed entries, so don't be surprised if `git status` shows
local deletions here after a batch run. Those deletions are safe to commit
if you want to keep the remote in sync, or safe to leave uncommitted since
`used_stories.json` (gitignored) is the real source of truth locally for
what's already been used.
