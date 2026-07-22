#!/usr/bin/env bash
# Batch-generates vertical Shorts using the genre/topic/substory pool in
# channel/genres/*.yaml, narrated over rotating gameplay background clips,
# via the dockerized MoneyPrinterTurbo CLI. Uses the already-running api
# container (exec), so start the stack first with: docker compose up -d
#
# Background footage: run channel/process_footage.sh first to populate
# storage/local_videos/vertical_sliced/ from your raw recordings in
# storage/local_videos/raw/. Each video picks a random clip from there so
# consecutive uploads don't reuse the same footage.
#
# Content: each video picks a random not-yet-used (genre, topic, substory)
# combination from channel/genres/*.yaml via channel/pick_topic.py, so
# consecutive videos don't repeat the same story. The pool resets once
# exhausted (tracked in channel/.state/used_stories.json).
#
# Usage: ./channel/generate.sh [count] [stop-at-stage]
#   count defaults to 12. stop-at-stage defaults to "video" (full pipeline);
#   pass "script" to only generate scripts for review before spending time
#   on footage/render.
set -euo pipefail

cd "$(dirname "$0")/.."

COUNT="${1:-12}"
STOP_AT="${2:-video}"

for i in $(seq 1 "$COUNT"); do
  SUBJECT=""
  GENRE=""
  SCRIPT_PROMPT=""
  while IFS=$'\t' read -r key value; do
    case "$key" in
      SUBJECT) SUBJECT="$value" ;;
      GENRE) GENRE="$value" ;;
      SCRIPT_PROMPT) SCRIPT_PROMPT="$value" ;;
    esac
  done < <(docker compose exec -T api python channel/pick_topic.py)

  if [ -z "$SUBJECT" ]; then
    echo "pick_topic.py failed to produce a story, stopping." >&2
    exit 1
  fi

  CLIP="$(docker compose exec -T api sh -c 'ls storage/local_videos/vertical_sliced/*.mp4 2>/dev/null | shuf -n1')"
  if [ -z "$CLIP" ]; then
    echo "No clips found in storage/local_videos/vertical_sliced/ - run channel/process_footage.sh first." >&2
    exit 1
  fi

  echo "=== [$i/$COUNT] ($GENRE): $SUBJECT ==="
  echo "    background clip: $CLIP"
  docker compose exec api python cli.py \
    --video-subject "$SUBJECT" \
    --video-script-prompt "$SCRIPT_PROMPT" \
    --video-aspect 9:16 \
    --paragraph-number 6 \
    --video-clip-duration 180 \
    --subtitle-position center \
    --voice-name "en-US-AndrewNeural-Male" \
    --video-source local \
    --video-materials "/MoneyPrinterTurbo/$CLIP" \
    --stop-at "$STOP_AT"
done
