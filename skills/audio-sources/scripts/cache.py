"""A small cache on disk: replies (so a search costs once), search results by ID, last known limits."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

TTL = 7 * 24 * 3600
MAX_REPLIES = 200
MAX_RESULTS = 1000


def folder():
    if os.environ.get("AUDIO_STYLES_CACHE"):
        return Path(os.environ["AUDIO_STYLES_CACHE"])
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    else:
        base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "audio-style-skills"


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _write(path, data):
    # The cache only saves requests: a folder that cannot be written never stops a command.
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(f".{os.getpid()}.tmp")
        temporary.write_text(json.dumps(data), encoding="utf-8")
        os.replace(temporary, path)
    except OSError:
        pass


def _reply_path(url):
    return folder() / "replies" / (hashlib.sha256(url.encode()).hexdigest() + ".json")


def get_reply(url):
    entry = _read(_reply_path(url))
    if entry and time.time() - entry.get("time", 0) < TTL:
        return entry["data"]
    return None


def put_reply(url, data):
    path = _reply_path(url)
    _write(path, {"time": time.time(), "data": data})
    try:
        old = sorted(path.parent.glob("*.json"), key=lambda item: item.stat().st_mtime)[:-MAX_REPLIES]
        for item in old:
            item.unlink()
    except OSError:
        pass


def get_result(identifier):
    return (_read(folder() / "results.json") or {}).get(identifier)


def put_results(results):
    index = _read(folder() / "results.json") or {}
    for result in results:
        index.pop(result["id"], None)
        index[result["id"]] = result
    _write(folder() / "results.json", dict(list(index.items())[-MAX_RESULTS:]))


def get_note(name):
    return _read(folder() / f"{name}.json")


def put_note(name, data):
    _write(folder() / f"{name}.json", data)
