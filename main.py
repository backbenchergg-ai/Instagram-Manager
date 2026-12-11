"""Main loop: trending hook -> crop video -> publish reel. Runs forever on Render."""
import json
import sys
import tempfile
import time
import traceback

import config
import publisher
import trending
import video


def load_state() -> dict:
    try:
        with open(config.STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"used_videos": [], "used_hooks": [], "posted": []}


def save_state(state: dict) -> None:
    state["posted"] = state.get("posted", [])[-200:]
    state["used_videos"] = state.get("used_videos", [])[-500:]
    state["used_hooks"] = state.get("used_hooks", [])[-500:]
    with open(config.STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def run_cycle(state: dict) -> bool:
    """One posting cycle. Returns True if a reel was published."""
    hook, tags = trending.get_next_hook(state)
    state["_current_hook"] = hook
    print(f"[cycle] hook: {hook}")

    result = video.process_video(state, tempfile.mkdtemp())
    if not result:
        print("[cycle] skipped: no source videos in videos/ folder")
        return False
    filename, processed_path = result

    caption = publisher.build_caption(hook, tags)
    media_id = publisher.publish_reel(processed_path, caption)
    print(f"[cycle] published media id: {media_id}")

    state.setdefault("posted", []).append({
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "video": filename,
        "hook": hook,
        "media_id": media_id,
    })
    state.setdefault("used_videos", []).append(filename)
    state.setdefault("used_hooks", []).append(hook.lower())
    return True


def main():
    missing = config.missing_config()
    if missing:
        print(f"[fatal] missing environment variables: {', '.join(missing)}")
        print("Set them in Render -> Environment. Exiting.")
        sys.exit(1)

    state = load_state()
    if "--once" in sys.argv:
        try:
            run_cycle(state)
        except Exception:
            traceback.print_exc()
        save_state(state)
        return

    print(f"[main] agent started, posting every {config.POST_INTERVAL_HOURS}h")
    while True:
        try:
            run_cycle(state)
        except Exception:
            traceback.print_exc()
            print("[main] cycle failed, will retry next interval")
        save_state(state)
        time.sleep(config.POST_INTERVAL_HOURS * 3600)


if __name__ == "__main__":
    main()
