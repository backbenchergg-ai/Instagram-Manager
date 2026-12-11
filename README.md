# Instagram Auto-Posting Agent

Fully automated Instagram Reels posting agent.

**Flow:** trending hook fetch -> pick next unused video -> auto crop to Reels format (1080x1920, 9:16) with hook text overlay -> publish as Reel via Instagram Graph API -> log to state.json.

You only set your Facebook-linked Instagram credentials once as Render Environment Variables. Everything else runs automatically.

## How it works

1. **Trending hooks** - fetches current trending topics from Google Trends RSS (India + fallback list in `hooks.txt`).
2. **Video source** - picks the next unused video from the `videos/` folder in this repo (upload your videos there).
3. **Auto crop** - FFmpeg converts every video to 1080x1920 vertical, blurred background, trending hook as caption text at top.
4. **Auto post** - publishes as Instagram Reel through the official Instagram Graph API (safe, no password login needed).
5. **Scheduler** - posts one Reel every `POST_INTERVAL_HOURS` hours, forever.

## Requirements (one time setup)

Because this uses the official Instagram Graph API, your Instagram account must be:

- an **Instagram Business/Creator account**
- **linked to a Facebook Page** (Settings -> Linked accounts)

You do NOT need your Instagram password here at all.

## Deploy on Render

1. This repo already has all the code. Put your source videos inside the `videos/` folder.
2. Keep the repo **public** (the Graph API needs a public video URL). No secrets live in the repo, so this is safe.
3. On Render: New -> **Background Worker** -> connect this repo.
4. Runtime: **Docker** (it uses the included Dockerfile which has ffmpeg).
5. Add these **Environment Variables**:

| Key | Value |
|---|---|
| `IG_USER_ID` | Your Instagram Business Account ID (from Meta Graph API Explorer) |
| `ACCESS_TOKEN` | Long-lived Facebook Page Access Token with `instagram_basic`, `instagram_content_publish`, `pages_read_engagement` |
| `VIDEO_BASE_URL` | `https://raw.githubusercontent.com/backbenchergg-ai/Instagram-Manager/main/videos` |
| `POST_INTERVAL_HOURS` | `6` (optional, default 6) |
| `FB_PAGE_LINK` | Your Facebook channel/page link (optional, used in caption footer) |

6. Deploy. The worker starts the posting loop automatically. Check Logs to see each step.

## Getting the token (one time, ~5 min)

1. Go to https://developers.facebook.com/ -> My Apps -> Create App (type: Business).
2. In Graph API Explorer: generate token with permissions `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`, `pages_show_list`.
3. Get your IG user id: `GET /me/accounts` -> page id -> `GET /<page-id>?fields=instagram_business_account`.
4. Exchange for a long-lived token (see Meta docs "Extend Access Token").
5. Paste values into Render environment variables.

## Local test (optional)

```bash
pip install -r requirements.txt
python main.py --once   # run one posting cycle and exit
```

## Files

- `main.py` - scheduler / entry point
- `trending.py` - trending hook fetcher
- `video.py` - ffmpeg crop + text overlay
- `publisher.py` - Instagram Graph API publish
- `config.py` - env var config
- `hooks.txt` - fallback hook list
- `videos/` - put your source videos here
- `render.yaml` - Render deploy config
- `Dockerfile` - docker image with ffmpeg
