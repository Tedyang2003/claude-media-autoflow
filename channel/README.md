# Channel pipeline — how to run this yourself

This is the automated pipeline for the story channel: it picks a genre and
story, picks a background gameplay clip, uses a pre-written script (no local
LLM involved), narrates it, transcribes subtitles, and renders the final
vertical video.

## 1. Start everything up

**Docker Desktop** — must be running (check for the whale icon in your system
tray). If it's not running:
```powershell
& "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```
Wait for it to fully start (a minute or so), then check with `docker info`.

**The container**:
```bash
cd /d/Projects/AIChannel
docker compose up -d
```
Check it's up: `docker compose ps` should show `moneyprinterturbo-api` as
`Up`. (There's no WebUI container — it was removed; this is a CLI-only
pipeline now.)

If Docker Desktop got restarted, the container may show `Exited` — just
re-run `docker compose up -d` to bring it back.

Ollama is **not** required anymore. Scripts come pre-written (see below), so
nothing in this pipeline calls a local LLM at generation time.

## 2. Add new gameplay footage

Drop recorded `.mp4` files into `storage/local_videos/raw/`, then run:
```bash
docker compose exec api bash channel/process_footage.sh
```
This slices each raw recording into ~3 minute segments (dropping the first
and last segment, since those usually have recording start/stop noise),
crops/scales each to vertical 9:16, and saves them into
`storage/local_videos/vertical_sliced/` — that's what `generate.sh` actually
draws from. It's idempotent, so re-running after adding new raw footage only
processes what's new.

## 3. Generate videos

Simplest way — just run it with no arguments and it asks what it needs,
showing real availability instead of a made-up default:
```bash
bash channel/generate.sh
```
```
Which genre? (horror / revenge / relationship_drama, blank = any genre)
> horror
13 script(s) available for horror.
How many videos? [13]
> 5
Full video or just preview the script? [video/script] [video]
>
```

Leave the genre prompt blank to pick from any genre, but **a channel should
stick to one genre** (mixing tones confuses the algorithm and the
audience), so answer it for any real channel run. The script-preview mode
just validates the script and picks a clip without spending time on
TTS/render — useful for a quick check.

You can also pass any/all of `count`, `stop-at`, `genre` directly as
positional arguments to skip the corresponding prompt — useful for
scripting or quick testing:
```bash
bash channel/generate.sh 1 script horror   # one horror script, no rendering
bash channel/generate.sh 12 video horror   # a real batch of 12, horror only
```
Passing a count with no terminal to ask and no genre given intentionally
errors instead of silently generating everything available.

Before starting, it checks how many pre-written scripts are actually
available for the requested genre (`pick_topic.py --count`). If fewer than
you asked for, it asks whether to generate the smaller number instead.

Each video then automatically:
- picks a not-yet-used story that has a pre-written script ready (see §5)
- picks a not-yet-used background clip from `vertical_sliced/`
- uses the genre's matched voice (see the `voice:` field in each genre file)
- feeds the pre-written script straight to TTS (Edge TTS), transcribes
  subtitles (Whisper), and renders the final vertical video — no script
  generation happens at this point, it's already written

Both pools are tracked in `channel/.state/` (gitignored, don't commit it),
but they behave differently once exhausted:
- **Clips**: reset and start cycling again — a repeated background clip is
  barely noticeable, so it's fine to reuse them.
- **Stories**: do *not* reset. Once every scripted story has been used,
  `generate.sh` stops with an error instead of repeating a premise —
  repeated content on the actual channel is a real problem in a way
  repeated footage isn't. Add more scripts (see §5) to keep generating.

## 4. Where output lands

Each finished video gets its own folder in
`channel/upload_collection/produced/<genre>_<slug-of-subject>_<timestamp>/`:
```ull
video.mp4
thumbnail.jpg
script.json   {"genre": ..., "subject": ..., "youtube_title": ..., "youtube_tags": [...], "script": ...}
```
Everything about one video (the render, its thumbnail, and the exact script
that generated it) stays bundled in that one folder as it moves through the
pipeline — nothing needs a separate lookup elsewhere. This folder is
gitignored (it's large binary media, not source) — it only ever exists
locally.

`channel/upload_collection/` is the whole publishing pipeline, staged as
four folders, each holding one subfolder per video:
- **`produced/`** — `generate.sh` drops every finished video's folder here.
  Nothing else writes here automatically.
- **`evaluated/`** — you've watched it and it's good enough to post. Move
  the whole folder here by hand.
- **`posting/`** — actively being uploaded (see §6, `upload_youtube.py`
  moves a folder here while an upload is in progress).
- **`posted/`** — live. Final resting place; `upload_youtube.py` moves a
  folder here automatically once the upload succeeds.

Moving a video from `produced/` to `evaluated/` is a manual step (drag the
folder over) — that's the one review gate that isn't automated.

The thumbnail is a branded "social post" card (`channel/make_thumbnail.py`)
composited on top of a frame grabbed ~1s into the video (subtitles always
start at 0.00s, so that's while the hook caption is on screen) — channel
avatar, name, verified badge, the video's title, and a like/comment/share
row, styled like the popular Reddit-story-channel thumbnail template.
Branding comes from `channel/profiles/<genre>/profile.json` (see that
folder) — if a genre has no profile set up yet, `make_thumbnail.py` falls
back to the plain frame instead of failing the batch. If a batch is
missing a thumbnail for a video, check the batch log for a "thumbnail
extraction failed" or "thumbnail card generation failed" warning — either
way it doesn't stop the rest of the batch.

(The raw per-task files also live in `storage/tasks/<uuid>/final-1.mp4`, but
you shouldn't need to dig through those — `channel/upload_collection/` is
the one to check.)

## 5. Adding new stories and scripts to the pool

No LLM runs locally. Scripts are written by Claude ahead of time and stored
one subfolder per genre:
```
channel/scripts_pending/
  horror/<slug>.json
  revenge/<slug>.json
  relationship_drama/<slug>.json
```
`generate.sh` only picks stories that already have a script waiting in the
matching subfolder — see `channel/scripts_pending/README.md` for the exact
file format. When a script gets used, it's moved (not deleted) to
`channel/scripts_used/<genre>/` as a local record of what's been rendered.

Keeping `scripts_pending/` stocked is the job of **three separate weekly
cloud routines**, one per genre, all firing Friday 9am Singapore time. Each
one, scoped to its own genre only:
1. Proposes 1-2 new story premises (researched from current trends)
2. Writes finished, ready-to-render scripts into its genre's subfolder for
   premises that don't have one yet
3. Opens its own PR against `main`

They're split per-genre (not one big routine) so each run stays focused
instead of diluting effort across multiple tones in one session, and so the
routines never collide writing to the same files. `horror` covers both
impossible-element horror and grounded true-crime-style cases now (the
separate true_crime genre was retired and merged into it - see
`channel/genres/horror/horror.yaml`'s `tone` field).

When a PR shows up:
1. Review it at https://github.com/Tedyang2003/claude-media-autoflow/pulls
2. Merge it on GitHub if it looks good
3. Pull it locally so `generate.sh` can actually use the new content:
   ```bash
   git pull origin main
   ```
Merging on GitHub alone does **not** update your local files — you have to
pull.

You can also add premises or scripts by hand — edit
`channel/genres/<genre>/<genre>.yaml` for premises (each topic has a
`premise` and a list of `substories`), or drop a matching JSON file into
`channel/scripts_pending/<genre>/` for a script.

Check how many scripts are ready without running a batch:
```bash
docker compose exec api python channel/pick_topic.py --count horror
```

## 6. Genre-matched music (optional)

By default every video's background music is a random track from
MoneyPrinterTurbo's generic built-in pool — no connection to the story's
genre, so a horror video can end up with upbeat pop music. To fix that, drop
your own royalty-free/licensed instrumental tracks into a per-genre folder:
```
resource/songs/horror/
resource/songs/revenge/
resource/songs/relationship_drama/
```
See the `README.md` in each folder for the mood that genre's music should
match. `generate.sh` picks a random track from the matching genre's folder
via `channel/pick_bgm.py` — a small pool (5-10 tracks) is plenty, repeats
across videos are fine, same as background footage. If a genre's folder is
empty, that genre just falls back to the generic random pool instead of
failing the batch — so you can fill these in gradually, one genre at a time.

Tracks pulled from different royalty-free sources are rarely mastered to
the same loudness (one measured batch spanned nearly 10 dB LUFS within a
single genre folder), and `bgm_volume` (§7) is just a flat multiplier —
so an unnormalized pool means perceived music volume varies video to video
depending on which track got randomly picked, even with `bgm_volume`
unchanged. After adding new tracks to any `resource/songs/<genre>/`
folder, normalize them:
```bash
docker compose exec -T api python3 channel/normalize_bgm.py          # all genres
docker compose exec -T api python3 channel/normalize_bgm.py horror   # just one
```
Two-pass loudness normalization to -16 LUFS, in place. Safe to re-run any
time — tracks already close to target are skipped rather than re-encoded,
so running it after adding a few new files won't degrade ones already
normalized.

## 7. Config notes

`config.toml` holds API keys (Pexels, Pixabay) and is gitignored — never
committed.

Key settings already tuned for this channel:
- `log_level = "INFO"` — keep this; `"DEBUG"` floods logs with per-clip noise
- `[ui] font_name = "Fredoka-Bold.ttf"` — the bubble caption font
- `[ui] subtitle_position = "center"`

Note: `llm_provider`/`ollama_model_name` settings still exist in
`config.toml` but are dead weight now that scripts come pre-written — Ollama
never gets called. Harmless to leave as-is.

## 8. Troubleshooting

- **"service api is not running"** → Docker Desktop isn't running, see step 1.
- **A file path with spaces gets mangled into a Windows path** → this is Git
  Bash auto-converting Unix-style paths. `generate.sh` already sets
  `MSYS_NO_PATHCONV=1` for itself; if you're running `docker compose exec`
  commands by hand, prefix them with `MSYS_NO_PATHCONV=1` too.
- **Edge TTS times out on the first try** → normal, it's flaky and retries
  automatically (configured via `edge_tts_timeout` in `config.toml`).
- **"no pre-written scripts ready"** → expected if `scripts_pending/<genre>/`
  is empty for that genre. Wait for/trigger the routine, merge + pull its
  PR, or write one by hand.
