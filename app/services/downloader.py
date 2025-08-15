import os
import hashlib
from typing import Optional, Tuple
from yt_dlp import YoutubeDL
from app.settings import settings

os.makedirs(settings.TMP_DIR, exist_ok=True)
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)

YDL_BASE_OPTS = {
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
    "retries": 3,
    "concurrent_fragment_downloads": 4,
}

def hash_request(*parts: str) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(p.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()[:16]

def _pick_progressive_format(formats) -> Optional[dict]:
    # Prefer progressive (single URL with audio+video)
    prog = [f for f in formats if f.get("acodec") != "none" and f.get("vcodec") != "none" and f.get("url")]
    # Prefer mp4, then webm, highest height
    prog.sort(key=lambda f: (
        0 if (f.get("ext") == "mp4") else (1 if f.get("ext") == "webm" else 2),
        -(f.get("height") or 0)
    ))
    return prog[0] if prog else None

def get_stream_url(video_url: str) -> Optional[Tuple[str, str]]:
    """
    Returns (direct_url, ext) for a progressive media if available.
    """
    ydl_opts = {**YDL_BASE_OPTS, "skip_download": True}
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(video_url, download=False)
        fmts = info.get("formats") or []
        best_prog = _pick_progressive_format(fmts)
        if best_prog:
            return best_prog["url"], best_prog.get("ext", "mp4")
    return None

def download_best(video_url: str, out_basename: str = "input") -> str:
    """
    Downloads best video+audio and merges to mkv or mp4, returns local file path.
    """
    outtmpl = os.path.join(settings.TMP_DIR, f"{out_basename}.%(ext)s")
    ydl_opts = {
        **YDL_BASE_OPTS,
        "outtmpl": outtmpl,
        "merge_output_format": "mkv",
        "format": "bv*+ba/b",
        "postprocessors": [{"key": "FFmpegCopyStream"}],
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(video_url, download=True)
        if "requested_downloads" in info and info["requested_downloads"]:
            path = info["requested_downloads"][0]["filepath"]
        else:
            path = ydl.prepare_filename(info)
        if not os.path.exists(path):
            # It may have merged to .mkv
            alt = os.path.splitext(path) + ".mkv"
            if os.path.exists(alt):
                path = alt
        return path
