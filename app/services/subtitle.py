import json
import os.path
import re
from collections import namedtuple
from timeit import default_timer as timer

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None
from loguru import logger

from app.config import config
from app.utils import utils

model_size = config.whisper.get("model_size", "large-v3")
device = config.whisper.get("device", "cpu")
compute_type = config.whisper.get("compute_type", "int8")
model = None


def create(audio_file, subtitle_file: str = ""):
    global model
    if WhisperModel is None:
        logger.warning("faster_whisper not available, skipping whisper subtitle generation")
        return ""
    if not model:
        model_path = f"{utils.root_dir()}/models/whisper-{model_size}"
        model_bin_file = f"{model_path}/model.bin"
        if not os.path.isdir(model_path) or not os.path.isfile(model_bin_file):
            model_path = model_size

        logger.info(
            f"loading model: {model_path}, device: {device}, compute_type: {compute_type}"
        )
        try:
            model = WhisperModel(
                model_size_or_path=model_path, device=device, compute_type=compute_type
            )
        except Exception as e:
            logger.error(
                f"failed to load model: {e} \n\n"
                f"********************************************\n"
                f"this may be caused by network issue. \n"
                f"please download the model manually and put it in the 'models' folder. \n"
                f"see [README.md FAQ](https://github.com/harry0703/MoneyPrinterTurbo) for more details.\n"
                f"********************************************\n\n"
            )
            return None

    logger.info(f"start, output file: {subtitle_file}")
    if not subtitle_file:
        subtitle_file = f"{audio_file}.srt"

    segments, info = model.transcribe(
        audio_file,
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500),
    )

    logger.info(
        f"detected language: '{info.language}', probability: {info.language_probability:.2f}"
    )

    start = timer()
    subtitles = []

    def recognized(seg_text, seg_start, seg_end):
        seg_text = seg_text.strip()
        if not seg_text:
            return

        msg = "[%.2fs -> %.2fs] %s" % (seg_start, seg_end, seg_text)
        logger.debug(msg)

        subtitles.append(
            {"msg": seg_text, "start_time": seg_start, "end_time": seg_end}
        )

    for segment in segments:
        words_idx = 0
        words_len = len(segment.words)

        seg_start = 0
        seg_end = 0
        seg_text = ""

        if segment.words:
            is_segmented = False
            for word in segment.words:
                if not is_segmented:
                    seg_start = word.start
                    is_segmented = True

                seg_end = word.end
                # If it contains punctuation, then break the sentence.
                seg_text += word.word

                if utils.str_contains_punctuation(word.word):
                    # remove last char
                    seg_text = seg_text[:-1]
                    if not seg_text:
                        continue

                    recognized(seg_text, seg_start, seg_end)

                    is_segmented = False
                    seg_text = ""

                if words_idx == 0 and segment.start < word.start:
                    seg_start = word.start
                if words_idx == (words_len - 1) and segment.end > word.end:
                    seg_end = word.end
                words_idx += 1

        if not seg_text:
            continue

        recognized(seg_text, seg_start, seg_end)

    end = timer()

    diff = end - start
    logger.info(f"complete, elapsed: {diff:.2f} s")

    idx = 1
    lines = []
    for subtitle in subtitles:
        text = subtitle.get("msg")
        if text:
            lines.append(
                utils.text_to_srt(
                    idx, text, subtitle.get("start_time"), subtitle.get("end_time")
                )
            )
            idx += 1

    sub = "\n".join(lines) + "\n"
    with open(subtitle_file, "w", encoding="utf-8") as f:
        f.write(sub)
    logger.info(f"subtitle file created: {subtitle_file}")


def file_to_subtitles(filename):
    if not filename or not os.path.isfile(filename):
        return []

    times_texts = []
    current_times = None
    current_text = ""
    index = 0
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            times = re.findall("([0-9]*:[0-9]*:[0-9]*,[0-9]*)", line)
            if times:
                current_times = line
            elif line.strip() == "" and current_times:
                index += 1
                times_texts.append((index, current_times.strip(), current_text.strip()))
                current_times, current_text = None, ""
            elif current_times:
                current_text += line

    # Flush the final block. SRT files whose last subtitle is not followed by a
    # trailing blank line never hit the blank-line branch above, so without this
    # the last subtitle would be silently dropped.
    if current_times:
        index += 1
        times_texts.append((index, current_times.strip(), current_text.strip()))
    return times_texts


def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def similarity(a, b):
    distance = levenshtein_distance(a.lower(), b.lower())
    max_length = max(len(a), len(b))
    return 1 - (distance / max_length)


MAX_SUBTITLE_SKIP = 2
MAX_SUBTITLE_COMBINE = 6
MAX_SCRIPT_COMBINE = 4
MATCH_THRESHOLD = 0.8
# similarity() length-normalizes by max(len(a), len(b)), so a longer
# combination can edge out a shorter, simpler one by a hair purely because
# the denominator inflated - not because it's a genuinely better match (this
# is what let Whisper mis-hearing "eleven" as "11" absorb several unrelated
# segments before the old greedy loop gave up). Requiring a real margin
# before preferring more segments/lines keeps the minimal explanation unless
# a bigger one is meaningfully better.
MATCH_EPSILON = 0.03

_Alignment = namedtuple(
    "_Alignment", ["score", "skip", "subs_consumed", "scripts_consumed", "subtitle_text"]
)

# Whisper occasionally hallucinates a burst of repeated phantom segments -
# seen in production: the same phrase repeated 4 times in a row, none of it
# ever spoken, each one stamped at the exact same single instant (zero
# duration). No real spoken word is ever this short, so these are always
# safe to drop outright. This matters even with the skip/combine search
# below: that search only tolerates a bounded number of leading bogus
# segments (MAX_SUBTITLE_SKIP), so an unbounded hallucination burst like
# this one would still exhaust it and leak a zero-duration timestamp onto
# several consecutive real script lines - filtering these out before
# alignment even starts has no such ceiling.
MIN_SEGMENT_DURATION_SECONDS = 0.05


def _srt_timestamp_to_seconds(timestamp: str) -> float:
    hms, ms = timestamp.strip().split(",")
    hours, minutes, seconds = (int(part) for part in hms.split(":"))
    return hours * 3600 + minutes * 60 + seconds + int(ms) / 1000


def _is_degenerate_segment(subtitle_item) -> bool:
    start_str, end_str = subtitle_item[1].split(" --> ")
    duration = _srt_timestamp_to_seconds(end_str) - _srt_timestamp_to_seconds(start_str)
    return duration < MIN_SEGMENT_DURATION_SECONDS


def _split_time_range(start_time: str, end_time: str, weights: list) -> list:
    """Splits one subtitle segment's time range proportionally (by character
    weight) across several script lines it actually covers, so each line
    gets its own plausible timing instead of all of them sharing - or each
    claiming in full - the same segment's duration."""
    start_seconds = _srt_timestamp_to_seconds(start_time)
    end_seconds = _srt_timestamp_to_seconds(end_time)
    duration = end_seconds - start_seconds
    total_weight = sum(weights) or 1

    ranges = []
    cursor = start_seconds
    for i, weight in enumerate(weights):
        slice_end = end_seconds if i == len(weights) - 1 else cursor + duration * (weight / total_weight)
        ranges.append(
            (
                utils.time_convert_seconds_to_hmsm(cursor),
                utils.time_convert_seconds_to_hmsm(slice_end),
            )
        )
        cursor = slice_end
    return ranges


def _best_alignment(script_lines, script_index, subtitle_items, subtitle_index):
    """Searches a bounded window for the best way to align the upcoming
    script line(s) against the upcoming subtitle segment(s).

    Whisper's segmentation doesn't reliably line up 1:1 with script
    sentences: it sometimes hallucinates an extra segment with no script
    counterpart (misheard silence/noise), and sometimes merges several short
    script sentences into one segment when there's no pause between them. A
    plain greedy forward-combine only handles "one script line needs several
    subtitle segments" - it can't recover from either of those other two
    cases, so a single bad segment permanently offsets every line after it
    for the rest of the video. This tries skipping leading segments (as
    hallucinated extras) and combining in both directions, returning
    whichever combination scores highest without being an unnecessarily
    large explanation for only a marginal score gain.
    """
    candidates = []
    script_line = script_lines[script_index].strip()

    for skip in range(0, MAX_SUBTITLE_SKIP + 1):
        start = subtitle_index + skip
        if start >= len(subtitle_items):
            break

        combined_subs = subtitle_items[start][2].strip()
        for subs_consumed in range(1, MAX_SUBTITLE_COMBINE + 1):
            idx = start + subs_consumed - 1
            if idx >= len(subtitle_items):
                break
            if subs_consumed > 1:
                combined_subs = f"{combined_subs} {subtitle_items[idx][2].strip()}"
            score = similarity(script_line, combined_subs)
            candidates.append((score, skip, subs_consumed, 1, combined_subs))

        subtitle_text = subtitle_items[start][2].strip()
        combined_script = script_line
        for scripts_consumed in range(2, MAX_SCRIPT_COMBINE + 1):
            s_idx = script_index + scripts_consumed - 1
            if s_idx >= len(script_lines):
                break
            combined_script = f"{combined_script} {script_lines[s_idx].strip()}"
            score = similarity(combined_script, subtitle_text)
            candidates.append((score, skip, 1, scripts_consumed, subtitle_text))

    if not candidates:
        return None

    max_score = max(c[0] for c in candidates)
    close_enough = [c for c in candidates if c[0] >= max_score - MATCH_EPSILON]
    close_enough.sort(key=lambda c: c[1] + (c[2] - 1) + (c[3] - 1))
    return _Alignment(*close_enough[0])


def correct(subtitle_file, video_script):
    subtitle_items = file_to_subtitles(subtitle_file)

    degenerate = [item for item in subtitle_items if _is_degenerate_segment(item)]
    if degenerate:
        logger.warning(
            f"Dropped {len(degenerate)} zero-duration hallucinated segment(s): "
            f"{[item[2].strip() for item in degenerate]}"
        )
        subtitle_items = [item for item in subtitle_items if not _is_degenerate_segment(item)]

    normalized_script = utils.normalize_script_for_subtitle_matching(video_script)
    script_lines = utils.split_string_by_punctuations(normalized_script)

    corrected = False
    new_subtitle_items = []
    script_index = 0
    subtitle_index = 0

    while script_index < len(script_lines) and subtitle_index < len(subtitle_items):
        script_line = script_lines[script_index].strip()
        subtitle_line = subtitle_items[subtitle_index][2].strip()

        if script_line == subtitle_line:
            new_subtitle_items.append(subtitle_items[subtitle_index])
            script_index += 1
            subtitle_index += 1
            continue

        alignment = _best_alignment(script_lines, script_index, subtitle_items, subtitle_index)

        if alignment is not None and alignment.score > MATCH_THRESHOLD:
            start = subtitle_index + alignment.skip
            if alignment.skip:
                dropped = [s[2].strip() for s in subtitle_items[subtitle_index:start]]
                logger.warning(
                    f"Discarded {alignment.skip} unmatched subtitle segment(s) "
                    f"(likely Whisper mishearing silence/noise): {dropped}"
                )

            seg_start_time = subtitle_items[start][1].split(" --> ")[0]
            seg_end_time = subtitle_items[start + alignment.subs_consumed - 1][1].split(" --> ")[1]

            if alignment.scripts_consumed > 1:
                lines = script_lines[script_index : script_index + alignment.scripts_consumed]
                weights = [len(line.strip()) or 1 for line in lines]
                time_ranges = _split_time_range(seg_start_time, seg_end_time, weights)
                logger.warning(
                    f"Split - one subtitle segment covers {alignment.scripts_consumed} "
                    f"script lines (Whisper merged them with no pause between): {lines}"
                )
                for line, (line_start, line_end) in zip(lines, time_ranges):
                    new_subtitle_items.append(
                        (len(new_subtitle_items) + 1, f"{line_start} --> {line_end}", line.strip())
                    )
            else:
                logger.warning(
                    f"Merged/Corrected - Script: {script_line}, Subtitle: {alignment.subtitle_text}"
                )
                new_subtitle_items.append(
                    (
                        len(new_subtitle_items) + 1,
                        f"{seg_start_time} --> {seg_end_time}",
                        script_line,
                    )
                )

            corrected = True
            script_index += alignment.scripts_consumed
            subtitle_index = start + alignment.subs_consumed
        else:
            # No combination in the search window is a good enough match -
            # fall back to a plain 1:1 correction against just this one
            # original segment, so a single mismatched word can't stretch
            # its caption across several unrelated seconds or throw off
            # every subtitle timing after it.
            start_time, end_time = subtitle_items[subtitle_index][1].split(" --> ")
            logger.warning(f"Mismatch - Script: {script_line}, Subtitle: {subtitle_line}")
            new_subtitle_items.append(
                (
                    len(new_subtitle_items) + 1,
                    f"{start_time} --> {end_time}",
                    script_line,
                )
            )
            corrected = True
            script_index += 1
            subtitle_index += 1

    # Process the remaining lines of the script.
    while script_index < len(script_lines):
        logger.warning(f"Extra script line: {script_lines[script_index]}")
        if subtitle_index < len(subtitle_items):
            new_subtitle_items.append(
                (
                    len(new_subtitle_items) + 1,
                    subtitle_items[subtitle_index][1],
                    script_lines[script_index],
                )
            )
            subtitle_index += 1
        else:
            new_subtitle_items.append(
                (
                    len(new_subtitle_items) + 1,
                    "00:00:00,000 --> 00:00:00,000",
                    script_lines[script_index],
                )
            )
        script_index += 1
        corrected = True

    if corrected:
        with open(subtitle_file, "w", encoding="utf-8") as fd:
            for i, item in enumerate(new_subtitle_items):
                fd.write(f"{i + 1}\n{item[1]}\n{item[2]}\n\n")
        logger.info("Subtitle corrected")
    else:
        logger.success("Subtitle is correct")


if __name__ == "__main__":
    task_id = "c12fd1e6-4b0a-4d65-a075-c87abe35a072"
    task_dir = utils.task_dir(task_id)
    subtitle_file = f"{task_dir}/subtitle.srt"
    audio_file = f"{task_dir}/audio.mp3"

    subtitles = file_to_subtitles(subtitle_file)
    print(subtitles)

    script_file = f"{task_dir}/script.json"
    with open(script_file, "r") as f:
        script_content = f.read()
    s = json.loads(script_content)
    script = s.get("script")

    correct(subtitle_file, script)

    subtitle_file = f"{task_dir}/subtitle-test.srt"
    create(audio_file, subtitle_file)
