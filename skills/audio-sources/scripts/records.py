"""The record beside the sounds: audio-sources.json, one entry per file of that folder."""
import datetime
import hashlib
import json
import os
from pathlib import Path

from errors import AudioError

NAME = "audio-sources.json"
FIELDS = ("file", "title", "author", "source_page", "license", "license_url", "date", "sha256", "changes")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while chunk := file.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def load(folder):
    path = Path(folder) / NAME
    if not path.exists():
        return []
    try:
        entries = json.loads(path.read_text(encoding="utf-8-sig"))["files"]
        if not all(isinstance(entry, dict) and isinstance(entry.get("file"), str) for entry in entries):
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError):
        raise AudioError(f"{path} cannot be read as a record. Repair its JSON (or move it away) and run again; "
                         "it was not changed.") from None
    return entries


def _same(a, b):
    return os.path.normcase(a) == os.path.normcase(b)


def find(entries, name):
    return next((entry for entry in entries if _same(entry["file"], name)), None)


def put(folder, entry):
    """Add or replace the entry of one file."""
    entries = [old for old in load(folder) if not _same(old["file"], entry["file"])]
    entry = {**entry, "date": datetime.date.today().isoformat()}
    ordered = {key: entry.get(key, "") for key in FIELDS}
    ordered.update({key: value for key, value in entry.items() if key not in FIELDS})
    entries.append(ordered)
    entries.sort(key=lambda item: item["file"].lower())
    path = Path(folder) / NAME
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps({"files": entries}, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8", newline="\n")
    os.replace(temporary, path)
    return ordered
