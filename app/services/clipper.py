import os
import subprocess
from typing import Optional
from app.settings import settings

def _run_ffmpeg(args: list, timeout: Optional[int] = None):
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="ignore"))
    return proc

def _timeout_for(dur: float, precise: bool) -> int:
    mult = settings.PRECISE_MULTIPLIER if precise else settings.FAST_MULTIPLIER
    return int(max(settings.MIN_TIMEOUT, dur * mult))

def clip_stream_to_file(stream_url: str, start: float, end: float, out_path: str, precise: bool, vext: str = "mp4"):
    dur = max(0.1, end - start)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", stream_url]
    if precise:
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "160k"]
    else:
        args += ["-c", "copy"]
    if vext == "mp4":
        args += ["-movflags", "+faststart"]
    args += [out_path]
    _run_ffmpeg(args, timeout=_timeout_for(dur, precise))

def clip_file_to_file(in_path: str, start: float, end: float, out_path: str, precise: bool, vext: str = "mp4"):
    dur = max(0.1, end - start)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", in_path]
    if precise:
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "160k"]
    else:
        args += ["-c", "copy"]
    if vext == "mp4":
        args += ["-movflags", "+faststart"]
    args += [out_path]
    _run_ffmpeg(args, timeout=_timeout_for(dur, precise))
