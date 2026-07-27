# Uploading to YouTube - one-time setup

`channel/upload_youtube.py` uploads videos from
`channel/upload_collection/evaluated/` to your YouTube channel via the
YouTube Data API v3. This needs a one-time Google Cloud setup and a
one-time browser authorization before it can run unattended.

## 1. Install the upload dependencies

These are optional (not everyone using this repo needs the Google API
client libraries), so they're not installed by default:
```bash
uv sync --extra youtube
```

## 2. Create a Google Cloud project + enable the API

1. Go to [console.cloud.google.com](https://console.cloud.google.com) and
   create a new project (or reuse one you already have).
2. Go to **APIs & Services > Library**, search for **YouTube Data API v3**,
   and enable it for that project.

## 3. Configure the OAuth consent screen

1. Go to **APIs & Services > OAuth consent screen**.
2. User type: **External** is fine even for personal use (you'll just add
   yourself as a test user - it doesn't need to be published/reviewed for
   your own channel).
3. Fill in the required fields (app name, your email) - none of this is
   shown to anyone but you.
4. Under **Test users**, add the Google account that owns your YouTube
   channel.

## 4. Create an OAuth 2.0 Client ID

1. Go to **APIs & Services > Credentials > Create Credentials > OAuth
   client ID**.
2. Application type: **Desktop app**.
3. Download the resulting JSON.
4. Save it as `channel/.state/youtube_client_secret.json` (this path is
   gitignored - never commit it, it's a credential).

## 5. Authorize your channel (first run only)

```bash
uv run --extra youtube python channel/upload_youtube.py
```
If `channel/upload_collection/evaluated/` has anything in it, this opens a
browser window asking you to log into the Google account that owns your
channel and grant upload access. Approve it. A refresh token gets cached at
`channel/.state/youtube_token.json` (also gitignored) so future runs don't
need the browser again - only re-run interactively if that file gets
deleted or the token is revoked.

## Usage after setup

```bash
uv run --extra youtube python channel/upload_youtube.py              # upload everything in evaluated/
uv run --extra youtube python channel/upload_youtube.py <folder-name>  # upload just one
uv run --extra youtube python channel/upload_youtube.py --public     # override the default (private)
uv run --extra youtube python channel/upload_youtube.py --unlisted   # override the default (private)
```

Uploads default to **private** on purpose. Nothing goes live on your
channel without you explicitly making it public (either with `--public` up
front, or by flipping it in YouTube Studio after double-checking it). A
successful upload moves that video's folder from `evaluated/` to `posted/`
and records the resulting video ID/URL in its `script.json`. A failed
upload moves the folder back to `evaluated/` so the next run retries it -
nothing is left half-uploaded or silently dropped.

Title and tags come straight from `script.json`'s `youtube_title`/
`youtube_tags` fields (required, written by whoever wrote the script - see
`channel/scripts_pending/README.md`), not derived or truncated here.
Description is the full script text plus the merged tags as hashtags.

## Optional: Telegram notification on successful upload

If you want a phone notification with the thumbnail every time a video
successfully posts, create `channel/.state/telegram_config.json`
(gitignored, never commit it - it holds a bot token):
```json
{
  "bot_token": "<your bot token>",
  "chat_id": "<your chat id>"
}
```
To get these:
1. Message [@BotFather](https://t.me/BotFather) on Telegram, send `/newbot`,
   follow the prompts - it gives you a bot token.
2. Send your new bot any message (e.g. "hi"), then visit
   `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser and
   read your chat ID out of the JSON response (`"chat":{"id": ...}`).

With that file in place, every successful upload sends you the thumbnail
plus title, genre, story premise, tags, and the real YouTube link. If the
file isn't there, this is silently skipped - it's optional, not everyone
using this repo wants a Telegram bot. A notification failure never fails
the actual upload (the video's already posted by the time this runs).
