import os

IG_USER_ID = os.getenv("IG_USER_ID", "")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN", "")
VIDEO_BASE_URL = os.getenv("VIDEO_BASE_URL", "").rstrip("/")
POST_INTERVAL_HOURS = float(os.getenv("POST_INTERVAL_HOURS", "6"))
FB_PAGE_LINK = os.getenv("FB_PAGE_LINK", "").strip()
GRAPH_VERSION = os.getenv("GRAPH_VERSION", "v21.0")

VIDEOS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos")
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
HOOKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hooks.txt")

# Output Reels specs
TARGET_W, TARGET_H = 1080, 1920


def missing_config():
    missing = []
    if not IG_USER_ID:
        missing.append("IG_USER_ID")
    if not ACCESS_TOKEN:
        missing.append("ACCESS_TOKEN")
    if not VIDEO_BASE_URL:
        missing.append("VIDEO_BASE_URL")
    return missing
