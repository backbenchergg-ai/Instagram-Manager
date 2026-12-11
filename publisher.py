"""Publish a Reel to Instagram via the official Graph API (no password login)."""
import json
import os
import time
import urllib.parse
import urllib.request

import config


def _api(path: str, params: dict = None, body: dict = None) -> dict:
    url = f"https://graph.facebook.com/{config.GRAPH_VERSION}/{path}"
    params = dict(params or {})
    params["access_token"] = config.ACCESS_TOKEN
    if body:
        body = dict(body)
        body["access_token"] = config.ACCESS_TOKEN
        data = urllib.parse.urlencode(body).encode()
        req = urllib.request.Request(url, data=data, method="POST")
    else:
        url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def build_caption(hook: str, tags: list[str]) -> str:
    caption = f"{hook}\n\n" + " ".join(tags)
    if config.FB_PAGE_LINK:
        caption += f"\n\nMore: {config.FB_PAGE_LINK}"
    return caption[:2200]


def publish_reel(video_path: str, caption: str) -> str:
    """Upload local processed video and publish as Reel. Returns media id."""
    if not config.IG_USER_ID or not config.ACCESS_TOKEN:
        raise RuntimeError("IG_USER_ID / ACCESS_TOKEN not set in environment")
    # 1. Upload processed file to FB resumable video upload (rupload protocol)
    file_size = os.path.getsize(video_path)
    upload_id = str(int(time.time() * 1000))
    headers = {
        "Authorization": f"OAuth {config.ACCESS_TOKEN}",
        "offset": "0",
        "file_size": str(file_size),
        "X-Entity-Type": "video/mp4",
        "X-Entity-Name": upload_id,
    }
    url = (f"https://rupload.facebook.com/video-upload/{config.GRAPH_VERSION}/"
           f"{urllib.parse.quote(upload_id)}")
    req = urllib.request.Request(url, data=open(video_path, "rb").read(), headers=headers)
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode())
    video_id = resp.get("video_id")
    if not video_id:
        raise RuntimeError(f"rupload failed: {resp}")

    # 2. Create media container from the uploaded video
    container = _api(f"{config.IG_USER_ID}/media", body={
        "media_type": "REELS",
        "video_id": video_id,
        "caption": caption,
        "share_to_feed": "true",
    })
    creation_id = container.get("id")
    if not creation_id:
        raise RuntimeError(f"container creation failed: {container}")

    # 3. Wait until processing finishes (status_code -> FINISHED)
    for _ in range(60):
        status = _api(creation_id, params={"fields": "status_code"})
        code = status.get("status_code", "")
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise RuntimeError(f"container error: {status}")
        time.sleep(5)
    else:
        raise RuntimeError("container processing timeout")

    # 4. Publish
    published = _api(f"{config.IG_USER_ID}/media_publish", body={
        "creation_id": creation_id,
    })
    media_id = published.get("id")
    if not media_id:
        raise RuntimeError(f"publish failed: {published}")
    return media_id
