#!/usr/bin/env bash
# Batch-generates vertical Shorts using the genre/topic/substory pool in
# channel/genres/<genre>/*.yaml, narrated over rotating gameplay background clips,
# via the dockerized MoneyPrinterTurbo CLI. Uses the already-running api
# container (exec), so start the stack first with: docker compose up -d
#
# Scripts: no LLM runs at generation time. Each video uses a pre-written
# script from channel/scripts_pending/<genre>/*.json (written by Claude via
# the weekly per-genre research routines, or by hand) via --video-script,
# instead of generating one locally through Ollama. Before starting, this
# checks how many scripts are actually available for the requested genre; if
# fewer than the requested count, it asks (interactively, terminal only)
# whether to generate the smaller available number instead of hard-failing
# partway through a batch. See channel/scripts_pending/README.md.
#
# Background footage: run channel/process_footage.sh first to populate
# storage/local_videos/vertical_sliced/ from your raw recordings in
# storage/local_videos/raw/. Each video picks a not-yet-used clip via
# channel/pick_clip.py, so consecutive uploads don't reuse the same footage.
# The clip pool resets once exhausted (tracked in channel/.state/used_clips.json).
#
# Content: each video picks a random not-yet-used (genre, topic, substory)
# combination from channel/genres/<genre>/*.yaml via channel/pick_topic.py, so no
# story ever repeats (tracked in channel/.state/used_stories.json). Once the
# pool is exhausted, pick_topic.py exits with an error instead of repeating -
# add more stories (weekly routine PR, or by hand) to keep generating.
#
# Usage: ./channel/generate.sh [count] [stop-at-stage] [genre] [--script FILE] [--clip FILE] [--bgm FILE]
#   Run with no arguments and it asks interactively (genre, then count -
#   which defaults to however many scripts are actually available - then
#   full video vs script-only preview). Or pass any/all of them directly to
#   skip the corresponding prompt, e.g. for scripting or quick testing:
#     count - how many videos. stop-at-stage - "video" (full pipeline,
#     default) or "script" to just validate script + pick a clip without
#     spending time on TTS/render. genre - restrict story picking to that
#     genre only (horror, revenge, relationship_drama) - a channel should
#     stick to one genre, so set this for a real run.
#
#   --script/--clip/--bgm force a specific pending script / background clip
#   / bgm track (by filename, not path) instead of letting pick_topic.py /
#   pick_clip.py / pick_bgm.py choose randomly - for hand-picking exactly
#   what goes into a single production. --script only makes sense for one
#   video, so it forces count to 1 (overriding any different count given).
#   --clip and --bgm can still be combined with a batch (count > 1); every
#   video in the batch reuses the same forced clip/bgm.
#   Example: ./channel/generate.sh 1 video horror --script wall_tapping.json --clip raw_003_02.mp4
set -euo pipefail

# Prevent Windows Git Bash from mangling absolute container paths (e.g.
# turning /MoneyPrinterTurbo/... into a Windows path). No-op on Linux/macOS.
export MSYS_NO_PATHCONV=1

cd "$(dirname "$0")/.."

# Pull --script/--clip/--bgm out of the argument list first (they can appear
# anywhere), leaving the remaining positional args for count/stage/genre.
SCRIPT_OVERRIDE=""
CLIP_OVERRIDE=""
BGM_OVERRIDE=""
POSITIONAL=()
while [ $# -gt 0 ]; do
  case "$1" in
    --script) SCRIPT_OVERRIDE="$2"; shift 2 ;;
    --clip) CLIP_OVERRIDE="$2"; shift 2 ;;
    --bgm) BGM_OVERRIDE="$2"; shift 2 ;;
    *) POSITIONAL+=("$1"); shift ;;
  esac
done
set -- "${POSITIONAL[@]+"${POSITIONAL[@]}"}"

COUNT="${1:-}"
STOP_AT="${2:-}"
GENRE_FILTER="${3:-}"

if [ -n "$SCRIPT_OVERRIDE" ] && [ -n "$COUNT" ] && [ "$COUNT" -ne 1 ]; then
  echo "--script forces one specific story, which only makes sense for one video - overriding count ($COUNT) to 1." >&2
fi
if [ -n "$SCRIPT_OVERRIDE" ]; then
  COUNT=1
fi

# Applied to the whole finished video (title card + story together, audio
# and video and captions all at once) as the very last step, after
# make_title_intro.py - see the speed-up step at the end of the per-video
# loop below. 1.0 = no change.
FINAL_SPEED_FACTOR=1.25

if [ -z "$GENRE_FILTER" ] && [ -t 0 ]; then
  echo "Which genre? (horror / revenge / relationship_drama, blank = any genre)"
  read -r -p "> " GENRE_FILTER
fi

# Check availability up front so the count prompt can show a real, useful
# default instead of a made-up number.
AVAILABLE="$(docker compose exec -T api python channel/pick_topic.py --count $GENRE_FILTER)"
SCOPE="${GENRE_FILTER:-any genre}"
if [ "$AVAILABLE" -eq 0 ]; then
  echo "No pre-written scripts available for $SCOPE. See channel/scripts_pending/README.md." >&2
  exit 1
fi

if [ -z "$COUNT" ]; then
  if [ -t 0 ]; then
    echo "$AVAILABLE script(s) available for $SCOPE."
    read -r -p "How many videos? [$AVAILABLE] " COUNT
    COUNT="${COUNT:-$AVAILABLE}"
  else
    echo "No count given and not running in a terminal to ask - pass one explicitly (e.g. generate.sh 1 script $GENRE_FILTER) rather than silently generating all $AVAILABLE available." >&2
    exit 1
  fi
fi

if [ -z "$STOP_AT" ]; then
  if [ -t 0 ]; then
    read -r -p "Full video or just preview the script? [video/script] [video] " STOP_AT
  fi
  STOP_AT="${STOP_AT:-video}"
fi

# Safety net in case more were requested (via arg or prompt) than available.
if [ "$COUNT" -gt "$AVAILABLE" ]; then
  if [ -t 0 ]; then
    echo "Only $AVAILABLE script(s) available for $SCOPE, but $COUNT were requested."
    read -r -p "Generate $AVAILABLE instead? [y/N] " ANSWER
    case "$ANSWER" in
      [Yy]*) COUNT="$AVAILABLE" ;;
      *) echo "Aborted."; exit 1 ;;
    esac
  else
    echo "Only $AVAILABLE script(s) available for $SCOPE, but $COUNT were requested. Not running in a terminal, so aborting instead of prompting." >&2
    exit 1
  fi
fi

for i in $(seq 1 "$COUNT"); do
  SUBJECT=""
  GENRE=""
  VOICE=""
  TITLE=""
  TAGS=""
  SCRIPT=""
  PICK_TOPIC_ARGS=()
  if [ -n "$GENRE_FILTER" ]; then
    PICK_TOPIC_ARGS+=("$GENRE_FILTER")
  fi
  if [ -n "$SCRIPT_OVERRIDE" ]; then
    PICK_TOPIC_ARGS+=(--script "$SCRIPT_OVERRIDE")
  fi
  while IFS=$'\t' read -r key value; do
    case "$key" in
      SUBJECT) SUBJECT="$value" ;;
      GENRE) GENRE="$value" ;;
      VOICE) VOICE="$value" ;;
      TITLE) TITLE="$value" ;;
      TAGS) TAGS="$value" ;;
      SCRIPT) SCRIPT="$value" ;;
    esac
  done < <(docker compose exec -T api python channel/pick_topic.py "${PICK_TOPIC_ARGS[@]+"${PICK_TOPIC_ARGS[@]}"}")

  # pick_topic.py escapes backslashes and newlines in SCRIPT (real paragraph
  # breaks would otherwise truncate the read loop above at the first line).
  # Undo it here, protecting escaped backslashes first so a literal "\n"
  # substring in the text can't be misread as an escaped newline.
  SCRIPT="${SCRIPT//\\\\/$'\x01'}"
  SCRIPT="${SCRIPT//\\n/$'\n'}"
  SCRIPT="${SCRIPT//$'\x01'/\\}"

  if [ -z "$SUBJECT" ] || [ -z "$SCRIPT" ] || [ -z "$TITLE" ] || [ -z "$TAGS" ]; then
    echo "pick_topic.py failed to produce a story with a pre-written script, YouTube title, and tags, stopping." >&2
    exit 1
  fi

  # How many distinct clips to request scales with the actual story length
  # instead of a fixed number: estimate narration seconds from word count
  # (~150 wpm / 2.5 words per second at normal speed), then divide by 8 -
  # not the clips' own ~20s file length, but --video-clip-duration below,
  # since that's how big a chunk of footage actually shows on screen at a
  # time. That many distinct source clips means every displayed chunk can
  # be different footage instead of one clip's material reappearing. +2
  # buffer for estimate error (real TTS timing varies from this naive
  # estimate), floor of 15 so even a short story gets real variety.
  WORD_COUNT="$(echo "$SCRIPT" | wc -w)"
  CLIP_COUNT_NEEDED="$(awk -v words="$WORD_COUNT" 'BEGIN {
    seconds = words / 2.5
    chunks = seconds / 8
    needed = int(chunks + 0.999) + 2
    floor = 15
    print (needed > floor) ? needed : floor
  }')"

  # pick_clip.py prints several distinct clips (one per line, see its own
  # docstring for why - short segmented footage needs several clips to
  # cover a typical narration without the same one repeating over and
  # over). Joined with "," for --video-materials, which cli.py already
  # splits back into a list (see its own --video-materials help text).
  PICK_CLIP_ARGS=(--count "$CLIP_COUNT_NEEDED")
  if [ -n "$CLIP_OVERRIDE" ]; then
    PICK_CLIP_ARGS=(--clip "$CLIP_OVERRIDE")
  fi
  CLIPS_RAW="$(docker compose exec -T api python channel/pick_clip.py "${PICK_CLIP_ARGS[@]+"${PICK_CLIP_ARGS[@]}"}")"
  if [ -z "$CLIPS_RAW" ]; then
    echo "No clips found in storage/local_videos/vertical_sliced/ - run channel/process_footage.sh first." >&2
    exit 1
  fi
  CLIP="$(echo "$CLIPS_RAW" | paste -sd, -)"

  # Background music disabled by default - --bgm-volume 0 is the
  # authoritative disable switch (app/services/bgm.py's should_use_bgm()
  # gates purely on volume > 0, regardless of type), so this skips bgm
  # entirely rather than falling back to cli.py's own default (a random
  # track from the generic pool) if left unset. channel/pick_bgm.py and
  # resource/songs/<genre>/ are untouched - only used if --bgm explicitly
  # forces a track for this run, which still works as an opt-in escape
  # hatch even though the default is now off.
  BGM=""
  BGM_ARGS=(--bgm-volume 0)
  if [ -n "$BGM_OVERRIDE" ]; then
    BGM="$(docker compose exec -T api python channel/pick_bgm.py "$GENRE" --bgm "$BGM_OVERRIDE")"
    if [ -n "$BGM" ]; then
      BGM_ARGS=(--bgm-type custom --bgm-file "$BGM")
    fi
  fi

  echo "=== [$i/$COUNT] ($GENRE): $SUBJECT ==="
  CLIP_COUNT="$(echo "$CLIPS_RAW" | wc -l)"
  echo "    background clips ($CLIP_COUNT): $CLIP"
  echo "    voice: $VOICE"
  if [ -n "$BGM" ]; then
    echo "    bgm: $BGM"
  else
    echo "    bgm: disabled"
  fi
  # Stream progress live instead of buffering silently, but still capture
  # the full log (needed below to parse the final JSON result line).
  # Voice and clip speed both left at normal (1.0, the default) - the
  # whole finished video gets sped up uniformly as a post-process step
  # instead (see FINAL_SPEED_FACTOR below), so narration stays fully
  # clear and audio/video/captions can't drift out of sync relative to
  # each other, since they're all scaled by the same factor together.
  # --video-clip-duration 8: short jump-cut segments instead of one
  # static 3-minute shot - matches typical fast-cut short-form pacing.
  # video_concat_mode defaults to "random", so this cuts between multiple
  # random segments taken from the one picked clip.
  RUN_LOG="$(mktemp)"
  docker compose exec api python cli.py \
    --video-subject "$SUBJECT" \
    --video-script "$SCRIPT" \
    --video-aspect 9:16 \
    --video-clip-duration 8 \
    --subtitle-position center \
    --font-name "Fredoka-Bold.ttf" \
    --font-size 70 \
    --stroke-width 8 \
    --voice-name "$VOICE" \
    --video-source local \
    --video-materials "$CLIP" \
    "${BGM_ARGS[@]}" \
    --stop-at "$STOP_AT" 2>&1 | tee "$RUN_LOG"
  OUTPUT="$(cat "$RUN_LOG")"
  rm -f "$RUN_LOG"

  if [ "$STOP_AT" = "video" ]; then
    RESULT_LINE="$(echo "$OUTPUT" | tail -1)"
    VIDEO_PATH="$(echo "$RESULT_LINE" | docker compose exec -T api python3 -c \
      "import json,sys
try:
    print(json.load(sys.stdin)['result']['videos'][0])
except Exception:
    pass" 2>/dev/null)"
    # combined_videos is the pre-caption render - used as the thumbnail/
    # title-card background frame source instead of the final video, so
    # that frame doesn't have the story's own first caption line already
    # burned into it (subtitles always start at 0.00s, so any frame from
    # the final video would show one).
    COMBINED_VIDEO_PATH="$(echo "$RESULT_LINE" | docker compose exec -T api python3 -c \
      "import json,sys
try:
    print(json.load(sys.stdin)['result']['combined_videos'][0])
except Exception:
    pass" 2>/dev/null)"

    if [ -n "$VIDEO_PATH" ]; then
      # Sluggifying $TITLE (youtube_title) instead of $SUBJECT: SUBJECT is
      # "<premise>. Specifically: <substory>", and premises alone already
      # run past the 50-char cutoff below, so the substory - the only part
      # that actually differs between two stories sharing a premise - never
      # survived the truncation, producing folders that all looked like
      # duplicates. youtube_title is unique per story and written to be a
      # human-readable hook, so it also makes for a more useful folder name.
      SLUG="$(echo "$TITLE" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | cut -c1-50 | sed 's/-*$//')"
      # channel/upload_collection/ is the whole publishing pipeline, staged
      # as produced -> evaluated -> posting -> posted. Each video gets its
      # own folder (video + thumbnail + script.json bundled together) that
      # moves through those stages as one unit - generate.sh only ever
      # writes into produced/; moving a folder to the next stage (or a
      # future upload tool consuming it) happens after.
      VIDEO_DIR_NAME="${GENRE}_${SLUG}_$(date +%Y%m%d_%H%M%S)"
      VIDEO_DIR="channel/upload_collection/produced/$VIDEO_DIR_NAME"
      docker compose exec api mkdir -p "$VIDEO_DIR" channel/upload_collection/evaluated channel/upload_collection/posting channel/upload_collection/posted
      docker compose exec api cp "$VIDEO_PATH" "$VIDEO_DIR/video.mp4"
      echo "    saved as: $VIDEO_DIR/video.mp4"

      # script.json carries what generated this video (genre, subject,
      # youtube_title, youtube_tags, full script text) alongside the
      # render, so a later step (upload metadata, etc.) can read it from
      # the same folder instead of looking it up separately. Both YouTube
      # fields come straight from the pre-written script file - the
      # routine/writer already has full story context, so it writes real
      # metadata instead of it being derived later from a truncated
      # subject line or a static per-genre tag list alone. Built via env
      # vars + python so the multi-line script text doesn't need shell
      # escaping.
      GENRE="$GENRE" SUBJECT="$SUBJECT" VOICE="$VOICE" TITLE="$TITLE" TAGS="$TAGS" SCRIPT="$SCRIPT" \
        docker compose exec -T \
        -e GENRE -e SUBJECT -e VOICE -e TITLE -e TAGS -e SCRIPT \
        api python3 -c "
import json, os
data = {
    'genre': os.environ['GENRE'],
    'subject': os.environ['SUBJECT'],
    'voice': os.environ['VOICE'],
    'youtube_title': os.environ['TITLE'],
    'youtube_tags': [t for t in os.environ['TAGS'].split('|') if t],
    'script': os.environ['SCRIPT'],
}
with open('$VIDEO_DIR/script.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
"

      # Thumbnail: grab a frame ~1s in from the pre-caption render (so the
      # frame doesn't have the story's own first caption line already
      # burned into it - subtitles always start at 0.00s, so any frame
      # from the final captioned video would show one), then composite the
      # branded "social post" card (channel/make_thumbnail.py) on top of
      # it using this video's title. Falls back to the final video if
      # combined_videos wasn't available for some reason, then to frame 0
      # for the rare video shorter than 1s. Best-effort throughout - a
      # failed extraction or card generation shouldn't fail the whole
      # batch, and make_thumbnail.py itself falls back to the plain frame
      # if no profile exists yet for this genre (see
      # channel/profiles/<genre>/profile.json).
      FRAME_SOURCE="${COMBINED_VIDEO_PATH:-$VIDEO_DIR/video.mp4}"
      FRAME_TMP="$VIDEO_DIR/_frame.jpg"
      if ! docker compose exec api ffmpeg -y -ss 1 -i "$FRAME_SOURCE" \
          -frames:v 1 -q:v 2 "$FRAME_TMP" >/dev/null 2>&1; then
        docker compose exec api ffmpeg -y -ss 0 -i "$FRAME_SOURCE" \
          -frames:v 1 -q:v 2 "$FRAME_TMP" >/dev/null 2>&1 || true
      fi
      if docker compose exec -T api test -f "$FRAME_TMP"; then
        if docker compose exec -T api python channel/make_thumbnail.py \
            "$FRAME_TMP" "$GENRE" "$TITLE" "$VIDEO_DIR/thumbnail.jpg"; then
          echo "    thumbnail: $VIDEO_DIR/thumbnail.jpg"
        else
          echo "    WARNING: thumbnail card generation failed" >&2
        fi
        docker compose exec -T api rm -f "$FRAME_TMP"
      else
        echo "    WARNING: thumbnail frame extraction failed" >&2
      fi

      # Title intro: prepend the same branded card overlaid on *moving*
      # background footage (not a frozen frame) while the same TTS voice
      # narrates the title out loud, before cutting to the story
      # (channel/make_title_intro.py). Reuses the same pre-caption
      # combined-video source as the thumbnail step above, trimmed to the
      # title audio's length, so the card sits over real gameplay motion
      # instead of a still image - and still never shows the story's own
      # captions bleeding in underneath. Needs $COMBINED_VIDEO_PATH, which
      # only exists when cli.py's result JSON included it. Best-effort - a
      # failure here leaves video.mp4 as the plain render (make_title_intro.py
      # never touches it until the combined result is fully built) rather
      # than failing the batch.
      if [ -n "$COMBINED_VIDEO_PATH" ]; then
        if docker compose exec -T api python channel/make_title_intro.py "$VIDEO_DIR" "$COMBINED_VIDEO_PATH"; then
          echo "    title intro: added"
        else
          echo "    WARNING: title intro generation failed, video has no intro" >&2
        fi
      else
        echo "    WARNING: no combined_videos path from cli.py, skipping title intro" >&2
      fi

      # Final speed-up: applied once to the whole finished video (title
      # card + story, audio and video and captions together) instead of
      # separately speeding up narration/clip generation - setpts and
      # atempo scale by the same factor, so nothing can drift out of sync
      # relative to anything else in the video. Best-effort like the
      # steps above - a failure here just leaves video.mp4 at normal
      # speed rather than failing the batch.
      if awk -v f="$FINAL_SPEED_FACTOR" 'BEGIN{exit !(f==1)}'; then
        echo "    speed: normal (FINAL_SPEED_FACTOR=1)"
      else
        SPED_UP_PATH="$VIDEO_DIR/_sped_up.mp4"
        if docker compose exec -T api ffmpeg -y -i "$VIDEO_DIR/video.mp4" \
          -filter_complex "[0:v]setpts=PTS/${FINAL_SPEED_FACTOR}[v];[0:a]atempo=${FINAL_SPEED_FACTOR}[a]" \
          -map "[v]" -map "[a]" \
          -c:v libx264 -preset medium -c:a aac \
          "$SPED_UP_PATH" > /dev/null 2>&1; then
          docker compose exec -T api mv "$SPED_UP_PATH" "$VIDEO_DIR/video.mp4"
          echo "    speed: ${FINAL_SPEED_FACTOR}x"
        else
          echo "    WARNING: final speed-up failed, video left at normal speed" >&2
          docker compose exec -T api rm -f "$SPED_UP_PATH"
        fi
      fi
    else
      echo "    WARNING: could not determine output video path to rename" >&2
    fi
  fi
done
