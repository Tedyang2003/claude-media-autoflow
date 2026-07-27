#!/usr/bin/env python3
"""
Uploads videos from channel/upload_collection/evaluated/<folder>/ to
YouTube via the YouTube Data API v3. Title and tags come straight from
each folder's script.json (written by whoever wrote the script - it has
full story context, so it writes real metadata instead of a title
derived from a truncated subject line, or tags picked purely from a
static per-genre list); story-specific tags are merged ahead of the
generic per-genre ones. Description is generated from the script text
plus those merged tags as hashtags.

Each video folder (see channel/README.md section 4) has:
    video.mp4
    thumbnail.jpg
    script.json   {"genre": ..., "subject": ..., "youtube_title": ..., "youtube_tags": [...], "script": ...}

On a successful upload, the folder is moved to
channel/upload_collection/posted/ and script.json gets youtube_video_id/
youtube_url/privacy_status fields appended. On failure, the folder is
moved back to evaluated/ so the next run retries it - nothing is lost or
half-uploaded silently.

Runs on the HOST, not inside the docker container (the one-time OAuth
authorization needs to open a real browser). Install the extra deps and
run via uv:
    uv sync --extra youtube
    uv run --extra youtube python channel/upload_youtube.py

One-time setup (see channel/YOUTUBE_UPLOAD.md for the full walkthrough):
1. Create a Google Cloud project, enable the YouTube Data API v3.
2. Create an OAuth 2.0 Client ID (Desktop app), download it as
   channel/.state/youtube_client_secret.json (gitignored, never commit it).
3. Run this script once - it opens a browser for you to authorize your
   own channel, then caches a refresh token in
   channel/.state/youtube_token.json (gitignored) so future runs don't
   need the browser again.

Usage:
    python upload_youtube.py                 upload everything in evaluated/
    python upload_youtube.py <folder-name>    upload just one folder
    python upload_youtube.py --public         override the default (private)
    python upload_youtube.py --unlisted       override the default (private)

Uploads default to private on purpose - nothing goes public without you
explicitly flipping it (via --public here, or manually in YouTube Studio)
after double-checking it on your own channel first.
"""
import argparse
import json
import sys
from pathlib import Path

import requests

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
except ImportError:
    print(
        "missing YouTube upload dependencies. Install them with:\n"
        "  uv sync --extra youtube\n"
        "then re-run via:\n"
        "  uv run --extra youtube python channel/upload_youtube.py",
        file=sys.stderr,
    )
    sys.exit(1)

CHANNEL_DIR = Path(__file__).resolve().parent
COLLECTION_DIR = CHANNEL_DIR / "upload_collection"
EVALUATED_DIR = COLLECTION_DIR / "evaluated"
POSTING_DIR = COLLECTION_DIR / "posting"
POSTED_DIR = COLLECTION_DIR / "posted"

CLIENT_SECRET_PATH = CHANNEL_DIR / ".state" / "youtube_client_secret.json"
TOKEN_PATH = CHANNEL_DIR / ".state" / "youtube_token.json"
TELEGRAM_CONFIG_PATH = CHANNEL_DIR / ".state" / "telegram_config.json"

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CATEGORY_ID = "24"  # Entertainment

GENRE_TAGS = {
    # Covers both impossible-element horror and grounded true-crime-style
    # cases - true_crime used to be a separate genre with its own tag list,
    # retired and merged into horror on 2026-07-26 (see
    # channel/genres/horror/horror.yaml's tone field).
    "horror": [
        "horror story", "scary story", "creepypasta", "horror shorts", "true horror",
        "true crime", "cold case", "unsolved mystery",
    ],
    "revenge": ["revenge story", "malicious compliance", "petty revenge", "satisfying revenge", "revenge shorts"],
    "relationship_drama": ["relationship drama", "story time", "betrayal story", "relationship advice", "drama shorts"],
}


def get_authenticated_service():
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET_PATH.exists():
                print(
                    f"missing {CLIENT_SECRET_PATH} - see channel/YOUTUBE_UPLOAD.md "
                    "for one-time setup.",
                    file=sys.stderr,
                )
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CLIENT_SECRET_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def build_title(youtube_title: str) -> str:
    # youtube_title is written by whoever wrote the script (routine or by
    # hand) - it's a required field in script.json, not derived here, since
    # a title written with full story context beats one algorithmically
    # truncated from the internal subject/premise text. Still defensively
    # enforce YouTube's hard 100-char limit and the #shorts tag, in case a
    # provided title runs long or omits it.
    title = youtube_title.strip()
    suffix = "" if "#shorts" in title.lower() else " #shorts"
    max_len = 100 - len(suffix)
    if len(title) > max_len:
        title = title[: max_len - 1].rsplit(" ", 1)[0] + "…"
    return f"{title}{suffix}"


MAX_TOTAL_TAGS = 15


def build_tags(youtube_tags: list, genre: str) -> list:
    # Story-specific tags (required in script.json, written by whoever
    # wrote the script) go first - they're what actually helps this
    # specific video get found. Generic per-genre tags fill in behind
    # them, deduplicated, capped so the combined list doesn't balloon.
    seen = set()
    merged = []
    for tag in [*youtube_tags, *GENRE_TAGS.get(genre, [])]:
        normalized = str(tag).strip()
        key = normalized.lower()
        if not normalized or key in seen:
            continue
        seen.add(key)
        merged.append(normalized)
    return merged[:MAX_TOTAL_TAGS]


def build_description(script: str, tags: list) -> str:
    # Story-specific tags lead the hashtags too, same reasoning as above.
    hashtags = " ".join(f"#{tag.replace(' ', '')}" for tag in tags[:4])
    return f"{script}\n\n{hashtags} #shorts".strip()


def notify_telegram(thumbnail_path: Path, data: dict) -> None:
    # Optional - silently does nothing if telegram_config.json isn't set up,
    # since not everyone using this repo wants a Telegram bot. See
    # channel/README.md for how to set the token/chat_id up.
    if not TELEGRAM_CONFIG_PATH.exists():
        return
    try:
        config = json.loads(TELEGRAM_CONFIG_PATH.read_text(encoding="utf-8"))
        bot_token = config["bot_token"]
        chat_id = config["chat_id"]

        tags_line = ", ".join(data.get("youtube_tags", [])[:5])
        caption = (
            f"Posted ({data['privacy_status']})\n"
            f"{data['youtube_title']}\n\n"
            f"Genre: {data['genre']}\n"
            f"Story: {data['subject']}\n"
            f"Tags: {tags_line}\n\n"
            f"{data['youtube_url']}"
        )
        # Telegram caption limit is 1024 chars - truncate the story/subject
        # line first since it's the least essential part if this runs long,
        # rather than losing the title/link at the end.
        if len(caption) > 1024:
            overflow = len(caption) - 1024
            data_subject = data["subject"]
            trimmed_subject = data_subject[: max(0, len(data_subject) - overflow - 1)].rstrip() + "…"
            caption = caption.replace(data_subject, trimmed_subject)

        with open(thumbnail_path, "rb") as thumbnail_file:
            response = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendPhoto",
                data={"chat_id": chat_id, "caption": caption},
                files={"photo": thumbnail_file},
                timeout=30,
            )
        response.raise_for_status()
    except Exception as exc:
        # Never let a notification failure fail the actual upload - the
        # video already posted successfully by the time this runs.
        print(f"  WARNING: Telegram notification failed: {exc}", file=sys.stderr)


def upload_one(youtube, folder: Path, privacy_status: str) -> None:
    script_path = folder / "script.json"
    data = json.loads(script_path.read_text(encoding="utf-8"))
    genre = data["genre"]
    title = build_title(data["youtube_title"])
    tags = build_tags(data["youtube_tags"], genre)
    description = build_description(data["script"], tags)

    print(f"  title: {title}")
    print(f"  tags: {', '.join(tags)}")
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": CATEGORY_ID,
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(str(folder / "video.mp4"), mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"    {int(status.progress() * 100)}% uploaded")

    video_id = response["id"]
    video_url = f"https://youtu.be/{video_id}"
    print(f"  uploaded ({privacy_status}): {video_url}")

    thumbnail_path = folder / "thumbnail.jpg"
    if thumbnail_path.exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id, media_body=MediaFileUpload(str(thumbnail_path))
            ).execute()
        except Exception as exc:
            print(f"  WARNING: thumbnail upload failed: {exc}", file=sys.stderr)

    data["youtube_video_id"] = video_id
    data["youtube_url"] = video_url
    data["privacy_status"] = privacy_status
    script_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    if thumbnail_path.exists():
        notify_telegram(thumbnail_path, data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "folder",
        nargs="?",
        default=None,
        help="upload just this one folder name from evaluated/, instead of all of them",
    )
    privacy_group = parser.add_mutually_exclusive_group()
    privacy_group.add_argument(
        "--public", action="store_true", help="upload as public instead of the default private"
    )
    privacy_group.add_argument(
        "--unlisted", action="store_true", help="upload as unlisted instead of the default private"
    )
    args = parser.parse_args()

    privacy_status = "private"
    if args.public:
        privacy_status = "public"
    elif args.unlisted:
        privacy_status = "unlisted"

    if not EVALUATED_DIR.exists():
        print(f"no {EVALUATED_DIR} yet - nothing to upload.", file=sys.stderr)
        sys.exit(1)

    if args.folder:
        folders = [EVALUATED_DIR / args.folder]
        if not folders[0].is_dir():
            print(f"{folders[0]} not found in evaluated/", file=sys.stderr)
            sys.exit(1)
    else:
        folders = sorted(p for p in EVALUATED_DIR.iterdir() if p.is_dir())

    if not folders:
        print("nothing in evaluated/ to upload.")
        return

    youtube = get_authenticated_service()
    POSTING_DIR.mkdir(parents=True, exist_ok=True)
    POSTED_DIR.mkdir(parents=True, exist_ok=True)

    uploaded, failed = 0, 0
    for folder in folders:
        print(f"=== {folder.name} ===")
        posting_path = POSTING_DIR / folder.name
        folder.rename(posting_path)
        try:
            upload_one(youtube, posting_path, privacy_status)
        except Exception as exc:
            print(f"  FAILED: {exc}", file=sys.stderr)
            posting_path.rename(EVALUATED_DIR / folder.name)
            failed += 1
            continue
        posting_path.rename(POSTED_DIR / folder.name)
        uploaded += 1

    print(f"done: {uploaded} uploaded, {failed} failed (left in evaluated/ to retry).")


if __name__ == "__main__":
    main()
