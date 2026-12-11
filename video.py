"""Crop source video to Reels format (1080x1920) with hook text overlay."""
import os
import subprocess

import config


def list_source_videos() -> list[str]:
    """All video files in the local videos/ folder (they mirror the repo)."""
    exts = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
    if not os.path.isdir(config.VIDEOS_DIR):
        return []
    files = [f for f in os.listdir(config.VIDEOS_DIR)
             if os.path.splitext(f)[1].lower() in exts and not f.startswith(".")]
    return sorted(files)


def pick_next_video(state: dict) -> str | None:
    """Return next unused video filename (round-robin), or None."""
    used = set(state.get("used_videos", []))
    videos = list_source_videos()
    remaining = [v for v in videos if v not in used]
    if not remaining:
        if not videos:
            return None
        state["used_videos"] = []
        remaining = videos
    return remaining[0]


def _drawtext_escape(text: str) -> str:
    return (text.replace("\\", "\\\\")
                .replace(":", "\\:")
                .replace("'", "\u2019")
                .replace("%", "\\%")
                .replace(",", "\\,"))


def crop_to_reels(src_path: str, hook_text: str, out_path: str) -> str:
    """Crop any video to 1080x1920 vertical with blurred background + hook text overlay."""
    w, h = config.TARGET_W, config.TARGET_H
    text = _drawtext_escape(hook_text[:60])
    vf = (
        f"split=2[bg][fg];"
        f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
        f"gblur=sigma=25[bgb];"
        f"[fg]scale={w}:{h}:force_original_aspect_ratio=decrease[fgs];"
        f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,"
        f"drawtext=text='{text}':fontcolor=white:fontsize=64:line_spacing=14:"
        f"box=1:boxcolor=black@0.45:boxborderw=18:"
        f"x=(w-text_w)/2:y=h*0.10"
    )
    cmd = [
        "ffmpeg", "-y", "-i", src_path,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-t", "60",  # cap at 60s like Reels
        out_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr[-800:]}")
    if not os.path.exists(out_path) or os.path.getsize(out_path) < 10_000:
        raise RuntimeError("ffmpeg produced empty output")
    return out_path


def process_video(state: dict, workdir: str) -> tuple[str, str] | None:
    """Pick + crop next video. Returns (filename, processed_path) or None if no videos."""
    filename = pick_next_video(state)
    if not filename:
        print("[video] no videos found in videos/ folder")
        return None
    src = os.path.join(config.VIDEOS_DIR, filename)
    out = os.path.join(workdir, "reel_" + os.path.splitext(filename)[0] + ".mp4")
    print(f"[video] processing {filename}")
    crop_to_reels(src, state["_current_hook"], out)
    print(f"[video] done -> {out} ({os.path.getsize(out)} bytes)")
    return filename, out
