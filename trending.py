"""Fetch trending topics/hooks to use as video captions."""
import random
import re
import urllib.request
import xml.etree.ElementTree as ET

import config


def _http_get(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (reels-agent)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_google_trends(geo: str = "IN", limit: int = 10) -> list[str]:
    """Trending searches from Google Trends RSS. Returns list of topic strings."""
    try:
        raw = _http_get(f"https://trends.google.com/trending/rss?geo={geo}")
        root = ET.fromstring(raw)
        titles = []
        for item in root.iter("item"):
            title = (item.findtext("title") or "").strip()
            if title:
                title = re.sub(r"\s+", " ", title)[:60]
                titles.append(title)
            if len(titles) >= limit:
                break
        return titles
    except Exception as e:
        print(f"[trending] google trends failed: {e}")
        return []


def fetch_fallback_hooks(limit: int = 10) -> list[str]:
    """Static hook list from hooks.txt."""
    try:
        with open(config.HOOKS_FILE, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
        return lines[:limit]
    except Exception as e:
        print(f"[trending] hooks.txt failed: {e}")
        return []


def get_next_hook(state: dict) -> tuple[str, list[str]]:
    """Pick a trending hook not used yet. Returns (hook, list_of_hashtags)."""
    used = set(state.get("used_hooks", []))
    trends = fetch_google_trends()
    pool = [t for t in trends if t.lower() not in used]
    if not pool:
        pool = [h for h in fetch_fallback_hooks() if h.lower() not in used]
    if not pool:
        # everything used -> reset memory and reuse fallback hooks
        state["used_hooks"] = []
        pool = fetch_fallback_hooks() or ["Trending Now"]
    hook = random.choice(pool)
    # simple hashtag generation: 2-3 tags from the hook words
    words = [w for w in re.findall(r"[A-Za-z]{3,}", hook)][:3]
    tags = ["#" + w.lower() for w in words] if words else ["#trending", "#reels"]
    tags += ["#trending", "#reels", "#viral"]
    return hook, tags
