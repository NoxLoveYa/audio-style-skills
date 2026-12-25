"""Finding and calling FFmpeg and ffprobe."""
import json
import os
import shutil
import subprocess
from pathlib import Path

from errors import AudioError

# Keeps a playlist disguised as audio from reaching the network.
INPUT_GUARD = ["-protocol_whitelist", "file,pipe"]
TIMEOUT = 600
MISSING = ("FFmpeg is missing: {what} not found. Install it (winget install Gyan.FFmpeg, brew install ffmpeg, "
           "apt install ffmpeg) or pass --ffmpeg PATH.")


def find(explicit=None):
    """(ffmpeg, ffprobe); either is None when it is not there. --ffmpeg names the program or its folder."""
    if not explicit:
        return shutil.which("ffmpeg"), shutil.which("ffprobe")
    path = Path(explicit)
    folder = path if path.is_dir() else path.parent
    suffix = ".exe" if os.name == "nt" else ""
    ffmpeg = folder / f"ffmpeg{suffix}" if path.is_dir() else path
    ffprobe = folder / f"ffprobe{suffix}"
    if not ffmpeg.is_file():
        raise AudioError(f"--ffmpeg {explicit}: no ffmpeg there.")
    return str(ffmpeg.resolve()), str(ffprobe.resolve()) if ffprobe.is_file() else None


def require(explicit=None):
    ffmpeg, ffprobe = find(explicit)
    missing = [name for name, path in (("ffmpeg", ffmpeg), ("ffprobe", ffprobe)) if not path]
    if missing:
        raise AudioError(MISSING.format(what=" and ".join(missing)))
    return ffmpeg, ffprobe


def probe(ffprobe, path):
    """ffprobe's view of a file as a dict, or None when it cannot read it."""
    command = [ffprobe, "-v", "error", *INPUT_GUARD, "-show_entries",
               "stream=codec_type,codec_name,channels,sample_rate:stream_disposition=attached_pic:format=duration",
               "-of", "json", os.path.abspath(path)]
    try:
        done = subprocess.run(command, capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        data = json.loads(done.stdout.decode("utf-8", "replace") or "{}")
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return None
    return data if done.returncode == 0 else None
