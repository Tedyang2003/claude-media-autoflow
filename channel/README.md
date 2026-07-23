# Channel pipeline — how to run this yourself

This is the automated pipeline for the story channel: it picks a genre/story,
picks a background gameplay clip, writes a script with a local LLM, narrates
it, transcribes subtitles, and renders the final vertical video.

## 1. Start everything up

You need three things running before generating anything:

**Docker Desktop** — must be running (check for the whale icon in your system
tray). If it's not running:
```powershell
& "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```
Wait for it to fully start (a minute or so), then check with `docker info`.

**Ollama** — usually auto-starts, but if `ollama list` errors out, just run
any `ollama` command and it starts itself in the background.

**The containers**:
```bash
cd /d/Projects/AIChannel
docker compose up -d
```
Check both are up: `docker compose ps` should show `moneyprinterturbo-api`
and `moneyprinterturbo-webui` as `Up`.

If Docker Desktop got restarted, the containers may show `Exited` — just
re-run `docker compose up -d` to bring them back.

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

```bash
bash channel/generate.sh [count] [stop-at] [genre]
```
- `count` — how many videos to generate (default 12)
- `stop-at` — `video` for the full pipeline (default), or `script` to only
  generate and print scripts for review without spending time on TTS/footage/render
- `genre` — restrict story picking to one genre: `horror`, `true_crime`,
  `revenge`, or `relationship_drama`. Omit to pick from all genres.
  **A channel should stick to one genre** (mixing tones confuses the
  algorithm and the audience), so pass this for any real channel run.

Examples:
```bash
bash channel/generate.sh 1                  # one full video, any genre, good for a quick test
bash channel/generate.sh 12 video horror    # a real batch of 12, horror only
bash channel/generate.sh 5 script revenge   # just preview 5 revenge scripts, no rendering
```

Each run automatically:
- picks a not-yet-used (genre, topic, sub-storyline) from `channel/genres/*.yaml`
- picks a not-yet-used background clip from `vertical_sliced/`
- uses the genre's matched voice (see the `voice:` field in each genre file)
- writes the script via the local Qwen3 model (Ollama), narrates it (Edge
  TTS), transcribes subtitles (Whisper), and renders the final vertical video

Both pools are tracked in `channel/.state/` (gitignored, don't commit it),
but they behave differently once exhausted:
- **Clips**: reset and start cycling again — a repeated background clip is
  barely noticeable, so it's fine to reuse them.
- **Stories**: do *not* reset. Once every story in `channel/genres/*.yaml`
  has been used, `generate.sh` stops with an error instead of repeating a
  premise — repeated content on the actual channel is a real problem in a
  way repeated footage isn't. Add more stories (merge a routine PR + `git
  pull`, or edit the YAML by hand) to keep generating.

**Watching progress live**, since output only appears once a run finishes if
you just call it directly — redirect to a log file and tail it:
```bash
bash channel/generate.sh 1 video > channel/logs/run.log 2>&1 &
```
PowerShell: `Get-Content -Path "channel\logs\run.log" -Wait -Tail 20`
Git Bash: `tail -f channel/logs/run.log`

## 4. Where output lands

Finished videos are copied to `storage/output/` with a readable name:
```
<genre>_<slug-of-subject>_<timestamp>.mp4
```
(The raw per-task files also live in `storage/tasks/<uuid>/final-1.mp4`, but
you shouldn't need to dig through those — `storage/output/` is the one to
check.)

## 5. Adding new stories and scripts to the pool

No LLM runs locally anymore. Scripts are written by Claude ahead of time and
stored in `channel/scripts_pending/*.json` — `generate.sh` only picks stories
that already have one waiting there (see
`channel/scripts_pending/README.md` for the file format). Keeping that
directory stocked is the job of four separate weekly cloud routines, one per
genre (horror, true_crime, revenge, relationship_drama), all firing Friday
9am Singapore time. Each one, scoped to its own genre only:
1. Proposes 1-2 new story premises (researched from current trends)
2. Writes finished, ready-to-render scripts for premises that don't have one yet
3. Opens its own PR against `main`

They're split per-genre (not one big routine) so each run stays focused
instead of diluting effort across four different tones in one session.

When a PR shows up:
1. Review it at https://github.com/Tedyang2003/claude-media-autoflow/pulls
2. Merge it on GitHub if it looks good
3. Pull it locally so `generate.sh` can actually use the new content:
   ```bash
   git pull origin main
   ```
Merging on GitHub alone does **not** update your local files — you have to
pull.

You can also add premises or scripts by hand — edit `channel/genres/<genre>.yaml`
for premises (each topic has a `premise` and a list of `substories`), or drop
a matching JSON file into `channel/scripts_pending/` for a script.

## 6. Config notes

`config.toml` holds API keys (Pexels, Pixabay) and is gitignored — never
committed.

Key settings already tuned for this channel:
- `log_level = "INFO"` — keep this; `"DEBUG"` floods logs with per-clip noise
- `[ui] font_name = "Fredoka-Bold.ttf"` — the bubble caption font
- `[ui] subtitle_position = "center"`

Note: `llm_provider`/`ollama_model_name` settings still exist in
`config.toml` but are unused by the channel pipeline now that scripts come
pre-written — they're only relevant if you ever go back to generating
scripts locally.

## 7. Troubleshooting

- **"service api is not running"** → Docker Desktop isn't running, see step 1.
- **Ollama connection refused from inside the container** → Ollama isn't
  running on the host; run any `ollama` command to wake it up.
- **A file path with spaces gets mangled into a Windows path** → this is Git
  Bash auto-converting Unix-style paths. `generate.sh` already sets
  `MSYS_NO_PATHCONV=1` for itself; if you're running `docker compose exec`
  commands by hand, prefix them with `MSYS_NO_PATHCONV=1` too.
- **Edge TTS times out on the first try** → normal, it's flaky and retries
  automatically (configured via `edge_tts_timeout` in `config.toml`).
