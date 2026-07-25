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

build_card_overlay() (just the transparent card graphic, no background)
is also used by channel/make_title_intro.py to overlay the same card on
top of moving footage for the title-card intro, instead of a static
frame - the JPG this script produces is only for the actual YouTube
thumbnail slot, which does need to be a still image.

Usage:
    python make_thumbnail.py <frame.jpg> <genre> <youtube_title> <output.jpg> [overlay_output.png]
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CHANNEL_DIR = Path(__file__).resolve().parent
PROFILES_DIR = CHANNEL_DIR / "profiles"
FONT_DIR = CHANNEL_DIR.parent / "resource" / "fonts"
TITLE_FONT_PATH = FONT_DIR / "Fredoka-SemiBold.ttf"
BODY_FONT_PATH = FONT_DIR / "BeVietnamPro-Bold.ttf"
# Material Icons (Apache License 2.0) - downloaded from Google Fonts, vendored
# here the same way Fredoka-Bold.ttf is. Rendered as font glyphs instead of
# hand-drawn PIL primitives, which look jagged/crude at this size - actual
# icon glyphs get the same anti-aliasing as any other text.
ICON_FONT_PATH = FONT_DIR / "MaterialIcons-Regular.ttf"
ICON_FAVORITE = ""  # heart
ICON_COMMENT = ""  # mode_comment
ICON_SHARE = ""
ICON_VERIFIED = ""  # badge + checkmark in one glyph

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


def _draw_icon(draw: ImageDraw.ImageDraw, glyph: str, cx: float, cy: float, size: int, color) -> None:
    icon_font = ImageFont.truetype(str(ICON_FONT_PATH), size)
    draw.text((cx, cy), glyph, font=icon_font, fill=color, anchor="mm")


def build_card_overlay(genre: str, youtube_title: str) -> Image.Image | None:
    """Returns the card as a standalone transparent RGBA image (full
    CANVAS_SIZE, card positioned the same as when composited onto a frame),
    or None if no profile exists yet for this genre. Contains no background
    of its own - callers composite or overlay it onto whatever they have."""
    profile = _load_profile(genre)
    if profile is None:
        return None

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
        _draw_icon(
            draw, ICON_VERIFIED,
            name_x + name_width + 30, y + AVATAR_DIAMETER // 2,
            40, VERIFIED_BLUE,
        )

    y += header_height + 28
    for line in title_lines:
        draw.text((content_x, y), line, font=title_font, fill=(10, 10, 10))
        y += line_height

    y += 28
    icon_size = 44
    icon_cy = y + icon_size // 2
    _draw_icon(draw, ICON_FAVORITE, content_x + icon_size // 2, icon_cy, icon_size, (230, 30, 60))
    draw.text((content_x + icon_size + 14, y + 2), "99+", font=small_font, fill=(60, 60, 60))

    comment_x = content_x + icon_size + 14 + int(small_font.getlength("99+")) + 44
    _draw_icon(draw, ICON_COMMENT, comment_x + icon_size // 2, icon_cy, icon_size, (90, 90, 90))
    draw.text(
        (comment_x + icon_size + 14, y + 2), "99+", font=small_font, fill=(60, 60, 60)
    )

    share_label = "share"
    share_text_width = int(small_font.getlength(share_label))
    share_x = CARD_MARGIN_X + card_width - CARD_PADDING - share_text_width - icon_size - 12
    _draw_icon(draw, ICON_SHARE, share_x + icon_size // 2, icon_cy, icon_size, (60, 60, 60))
    draw.text(
        (share_x + icon_size + 12, y + 2), share_label, font=small_font, fill=(60, 60, 60)
    )

    return overlay


def make_thumbnail(
    frame_path: str,
    genre: str,
    youtube_title: str,
    output_path: str,
    overlay_output_path: str | None = None,
) -> None:
    canvas = Image.open(frame_path).convert("RGB").resize(CANVAS_SIZE)
    overlay = build_card_overlay(genre, youtube_title)

    if overlay is None:
        # No branding set up for this genre yet - ship the plain frame
        # rather than failing the batch over missing profile assets.
        canvas.save(output_path, quality=92)
        return

    if overlay_output_path:
        overlay.save(overlay_output_path)

    composited = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    composited.convert("RGB").save(output_path, quality=92)


def main() -> None:
    if len(sys.argv) not in (5, 6):
        print(
            "usage: make_thumbnail.py <frame.jpg> <genre> <youtube_title> <output.jpg> [overlay_output.png]",
            file=sys.stderr,
        )
        sys.exit(1)
    frame_path, genre, youtube_title, output_path = sys.argv[1:5]
    overlay_output_path = sys.argv[5] if len(sys.argv) == 6 else None
    make_thumbnail(frame_path, genre, youtube_title, output_path, overlay_output_path)


if __name__ == "__main__":
    main()
