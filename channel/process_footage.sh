#!/usr/bin/env bash
# Processes raw recorded gameplay footage into ready-to-use vertical clips.
#
# Drop your recorded .mp4 files into storage/local_videos/raw/, then run this
# script (inside the api container). For each raw file it produces:
#   raw_sliced/<name>_partNN.mp4       - raw file cut into fixed-length segments (fast, stream-copy)
#   vertical_sliced/<name>_partNN.mp4  - each segment cropped/scaled to 9:16 (what generate.sh uses)
#
# Idempotent: skips any output file that already exists, so it's safe to
# re-run after dropping in new raw files.
#
# Usage (from inside the api container, or via: docker compose exec api bash channel/process_footage.sh):
#   bash channel/process_footage.sh [segment_seconds]
#   segment_seconds defaults to 180 (3 min per segment).
set -euo pipefail

cd "$(dirname "$0")/.."

SEGMENT_SECONDS="${1:-180}"
BASE="storage/local_videos"
RAW_DIR="$BASE/raw"
RAW_SLICED_DIR="$BASE/raw_sliced"
VERTICAL_SLICED_DIR="$BASE/vertical_sliced"

mkdir -p "$RAW_SLICED_DIR" "$VERTICAL_SLICED_DIR"

verticalize() {
  # $1 = input file, $2 = output file
  local width height crop_w crop_x
  IFS=',' read -r width height <<< "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$1")"

  if [ "$height" -gt "$width" ]; then
    # already vertical (or square-ish), just scale/pad to 1080x1920 without cropping content away
    ffmpeg -y -i "$1" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" \
      -c:v libx264 -preset medium -crf 20 -threads 0 -an "$2"
  else
    crop_w=$(( height * 9 / 16 ))
    crop_x=$(( (width - crop_w) / 2 ))
    ffmpeg -y -i "$1" -vf "crop=${crop_w}:${height}:${crop_x}:0,scale=1080:1920" \
      -c:v libx264 -preset medium -crf 20 -threads 0 -an "$2"
  fi
}

shopt -s nullglob
for raw_file in "$RAW_DIR"/*.mp4 "$RAW_DIR"/*.mov "$RAW_DIR"/*.mkv "$RAW_DIR"/*.webm; do
  [ -e "$raw_file" ] || continue
  base="$(basename "${raw_file%.*}")"

  echo "=== Processing: $base ==="

  # 1. Slice raw into fixed-length segments (fast stream copy, no re-encode)
  existing_segments=("$RAW_SLICED_DIR/${base}_part"*.mp4)
  if [ ! -e "${existing_segments[0]:-}" ]; then
    echo "  -> slicing raw into ${SEGMENT_SECONDS}s segments"
    ffmpeg -y -i "$raw_file" -c copy -map 0 -f segment -segment_time "$SEGMENT_SECONDS" \
      -reset_timestamps 1 "$RAW_SLICED_DIR/${base}_part%03d.mp4"

    # Drop the first and last segment - these usually contain recording
    # start/stop noise (intro fumbling, outro/stop-recording clicks etc).
    segments=("$RAW_SLICED_DIR/${base}_part"*.mp4)
    if [ "${#segments[@]}" -gt 2 ]; then
      echo "  -> discarding first and last segment: ${segments[0]}, ${segments[-1]}"
      rm -f "${segments[0]}" "${segments[-1]}"
    else
      echo "  -> only ${#segments[@]} segment(s) produced, keeping all (too short to trim ends)"
    fi
  fi

  # 2. Verticalize each remaining raw segment
  for segment in "$RAW_SLICED_DIR/${base}_part"*.mp4; do
    [ -e "$segment" ] || continue
    seg_base="$(basename "${segment%.*}")"
    seg_out="$VERTICAL_SLICED_DIR/$seg_base.mp4"
    if [ ! -f "$seg_out" ]; then
      echo "  -> verticalizing $seg_base"
      verticalize "$segment" "$seg_out"
    fi
  done
done

echo "Done. Ready-to-use clips are in $VERTICAL_SLICED_DIR/"
