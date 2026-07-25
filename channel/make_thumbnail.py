#!/usr/bin/env python3
"""
Composites a "fake social post" thumbnail card (avatar, channel name +
verified badge, title, like/comment/share row) on top of a video frame,
mimicking the popular Reddit-story-channel thumbnail template.

Channel branding is read from channel/profiles/<genre>/profile.json
(lowercase genre folder, matching every other genre-scoped path in this
repo) - see that file for the schema: channel_name, handle, description,
url, joined, avatar (filename inside the same folder), verified (bool). If
no profile exists for a genre yet, falls back to a plain frame with no
card (same behavior generate.sh had before this script existed) rather
than failing the batch.

Usage:
    python make_thumbnail.py <frame.jpg> <genre> <youtube_title> <output.jpg>
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CHANNEL_DIR = Path(__file__).resolve().parent
PROFILES_DIR = CHANNEL_DIR / "profiles"
FONT_DIR = CHANNEL_DIR.parent / "resource" / "fonts"
TITLE_FONT_PATH = FONT_DIR / "Fredoka-Bold.ttf"
BODY_FONT_PATH = FONT_DIR / "BeVietnamPro-Bold.ttf"

CANVAS_SIZE = (1080, 1920)
CARD_MARGIN_X = 48
CARD_PADDING = 36
CARD_TOP = 130
CARD_RADIUS = 36
AVATAR_DIAMETER = 84
VERIFIED_BLUE = (6, 95, 212)
CARD_BG = (255, 255, 255, 255)
SHADOW_COLOR = (0, 0, 0, 90)


def _load_profile(genre: str) -> dict | None:
    # Lowercase genre name as the folder, matching the convention every
    # other genre-scoped path in this repo already uses (scripts_pending/,
    # scripts_used/, genres/).
    profile_dir = PROFILES_DIR / genre
    profile_path = profile_dir / "profile.json"
    if profile_path.exists():
        data = json.loads(profile_path.read_text(encoding="utf-8"))
        data["_folder"] = profile_dir
        return data
    return None


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list:
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.getlength(candidate) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _circle_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    return mask


def _draw_verified_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=VERIFIED_BLUE)
    draw.line(
        [(cx - r * 0.5, cy), (cx - r * 0.1, cy + r * 0.4), (cx + r * 0.55, cy - r * 0.4)],
        fill="white",
        width=max(2, int(r * 0.28)),
        joint="curve",
    )


def _draw_heart(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, color) -> None:
    r = size // 3
    draw.ellipse((cx - r * 2, cy - r, cx, cy + r), fill=color)
    draw.ellipse((cx, cy - r, cx + r * 2, cy + r), fill=color)
    draw.polygon(
        [(cx - r * 2, cy), (cx + r * 2, cy), (cx, cy + r * 3)],
        fill=color,
    )


def _draw_comment_icon(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, color) -> None:
    draw.rounded_rectangle((x, y, x + w, y + h), radius=h // 3, outline=color, width=5)
    tail = [(x + w * 0.2, y + h), (x + w * 0.2, y + h * 1.35), (x + w * 0.45, y + h)]
    draw.polygon(tail, fill=color)


def _draw_share_icon(draw: ImageDraw.ImageDraw, x: int, y: int, size: int, color) -> None:
    # Upward arrow over an open-top tray - the classic share/export glyph.
    cx = x + size / 2
    shaft_top = y
    shaft_bottom = y + size * 0.56
    draw.line([(cx, shaft_top), (cx, shaft_bottom)], fill=color, width=6)
    head_w = size * 0.26
    draw.polygon(
        [
            (cx - head_w, shaft_top + head_w),
            (cx + head_w, shaft_top + head_w),
            (cx, shaft_top),
        ],
        fill=color,
    )
    tray_top = y + size * 0.68
    draw.line(
        [(x, tray_top), (x, y + size), (x + size, y + size), (x + size, tray_top)],
        fill=color,
        width=6,
        joint="curve",
    )


def make_thumbnail(frame_path: str, genre: str, youtube_title: str, output_path: str) -> None:
    canvas = Image.open(frame_path).convert("RGB").resize(CANVAS_SIZE)
    profile = _load_profile(genre)

    if profile is None:
        # No branding set up for this genre yet - ship the plain frame
        # rather than failing the batch over missing profile assets.
        canvas.save(output_path, quality=92)
        return

    title_font = ImageFont.truetype(str(TITLE_FONT_PATH), 58)
    name_font = ImageFont.truetype(str(BODY_FONT_PATH), 40)
    small_font = ImageFont.truetype(str(BODY_FONT_PATH), 34)

    content_width = CANVAS_SIZE[0] - 2 * CARD_MARGIN_X - 2 * CARD_PADDING
    title_lines = _wrap_text(youtube_title.replace("#shorts", "").strip(), title_font, content_width)[:3]

    line_height = int(title_font.size * 1.18)
    header_height = AVATAR_DIAMETER
    title_block_height = line_height * len(title_lines)
    footer_height = 64
    card_height = (
        CARD_PADDING
        + header_height
        + 28
        + title_block_height
        + 28
        + footer_height
        + CARD_PADDING
    )
    card_width = CANVAS_SIZE[0] - 2 * CARD_MARGIN_X

    overlay = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    shadow_box = (
        CARD_MARGIN_X,
        CARD_TOP + 10,
        CARD_MARGIN_X + card_width,
        CARD_TOP + card_height + 10,
    )
    draw.rounded_rectangle(shadow_box, radius=CARD_RADIUS, fill=SHADOW_COLOR)
    card_box = (
        CARD_MARGIN_X,
        CARD_TOP,
        CARD_MARGIN_X + card_width,
        CARD_TOP + card_height,
    )
    draw.rounded_rectangle(card_box, radius=CARD_RADIUS, fill=CARD_BG)

    content_x = CARD_MARGIN_X + CARD_PADDING
    y = CARD_TOP + CARD_PADDING

    avatar_path = profile.get("_folder") / profile["avatar"] if profile.get("avatar") else None
    if avatar_path and Path(avatar_path).exists():
        avatar = Image.open(avatar_path).convert("RGB").resize((AVATAR_DIAMETER, AVATAR_DIAMETER))
        overlay.paste(avatar, (content_x, y), _circle_mask(AVATAR_DIAMETER))
    else:
        draw.ellipse(
            (content_x, y, content_x + AVATAR_DIAMETER, y + AVATAR_DIAMETER),
            fill=(200, 200, 200),
        )

    name_x = content_x + AVATAR_DIAMETER + 20
    name_y = y + AVATAR_DIAMETER // 2 - name_font.size // 2
    channel_name = profile.get("channel_name", "")
    draw.text((name_x, name_y), channel_name, font=name_font, fill=(20, 20, 20))
    if profile.get("verified"):
        name_width = name_font.getlength(channel_name)
        _draw_verified_badge(draw, int(name_x + name_width + 30), y + AVATAR_DIAMETER // 2, 18)

    y += header_height + 28
    for line in title_lines:
        draw.text((content_x, y), line, font=title_font, fill=(10, 10, 10))
        y += line_height

    y += 28
    icon_size = 44
    _draw_heart(draw, content_x + icon_size // 2, y + icon_size // 2, icon_size, (230, 30, 60))
    draw.text((content_x + icon_size + 14, y + 2), "99+", font=small_font, fill=(60, 60, 60))

    comment_x = content_x + icon_size + 14 + int(small_font.getlength("99+")) + 44
    _draw_comment_icon(draw, comment_x, y, icon_size, icon_size - 8, (90, 90, 90))
    draw.text(
        (comment_x + icon_size + 14, y + 2), "99+", font=small_font, fill=(60, 60, 60)
    )

    share_label = "share"
    share_text_width = int(small_font.getlength(share_label))
    share_x = CARD_MARGIN_X + card_width - CARD_PADDING - share_text_width - icon_size - 12
    _draw_share_icon(draw, share_x, y - 4, icon_size, (60, 60, 60))
    draw.text(
        (share_x + icon_size + 12, y + 2), share_label, font=small_font, fill=(60, 60, 60)
    )

    composited = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    composited.convert("RGB").save(output_path, quality=92)


def main() -> None:
    if len(sys.argv) != 5:
        print(
            "usage: make_thumbnail.py <frame.jpg> <genre> <youtube_title> <output.jpg>",
            file=sys.stderr,
        )
        sys.exit(1)
    frame_path, genre, youtube_title, output_path = sys.argv[1:5]
    make_thumbnail(frame_path, genre, youtube_title, output_path)


if __name__ == "__main__":
    main()
