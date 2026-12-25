"""CREDITS.md from the records. It is only written when every sound is recorded and unchanged."""
import os
import re
from pathlib import Path

import licenses
import records
from errors import AudioError
from soundfiles import tree, walk
from textsafe import clean

NAME = "CREDITS.md"
MARKER = "<!-- Made by audio.py credits from the audio-sources.json records: edit those, not this file. -->"


def _markdown(value):
    return re.sub(r"([\\`*_\[\]<>#|~])", r"\\\1", clean(value, 500))


def _link(url):
    url = clean(url, 500)
    if url.startswith(("http://", "https://")):
        return "<" + url.replace(" ", "%20").replace("<", "%3C").replace(">", "%3E") + ">"
    return _markdown(url)


def _check(base):
    """The recorded sounds under a folder, and everything that keeps the credits from being true."""
    sounds = list(walk(base))
    folders = {sound.parent for sound in sounds}
    # A folder whose sounds are all gone still has its record.
    folders.update(folder for folder, names in tree(base) if records.NAME in names)
    credited, problems = [], []
    for folder in sorted(folders):
        entries = records.load(folder)
        present = [sound for sound in sounds if sound.parent == folder]
        for sound in present:
            shown = sound.relative_to(base).as_posix()
            entry = records.find(entries, sound.name)
            if not entry:
                problems.append(f"no record: {shown}")
            elif records.sha256(sound) != entry.get("sha256"):
                problems.append(f"changed since it was recorded: {shown}")
            else:
                credited.append((shown, entry))
        for entry in entries:
            if not any(os.path.normcase(sound.name) == os.path.normcase(entry["file"]) for sound in present):
                problems.append(f"recorded but missing: {(folder / entry['file']).relative_to(base).as_posix()}")
    return credited, problems


def write(folder=".", force=False):
    base = Path(folder).resolve()
    if not base.is_dir():
        raise AudioError(f"{folder} is not a folder.")
    credited, problems = _check(base)
    if problems:
        raise AudioError(f"{NAME} not written:\n  " + "\n  ".join(clean(problem, 400) for problem in problems)
                         + "\nRecord a file with 'add' (--changes \"what you did\" for an edited one), "
                           "or remove the entry of a file that is gone.")
    if not credited:
        raise AudioError(f"no sounds under {folder}.")
    target = base / NAME
    if target.exists() and not force and MARKER not in target.read_text(encoding="utf-8", errors="replace"):
        raise AudioError(f"{target} exists and was not made by this tool: move it, or pass --force to replace it.")
    lines = [MARKER, "", "# Sound credits", ""]
    warnings = []
    for shown, entry in credited:
        code, url = entry.get("license", ""), entry.get("license_url", "")
        licence = _markdown(licenses.label(code, url))
        if str(url).startswith(("http://", "https://")):
            licence += f" {_link(url)}"
        lines.append(f"- {_markdown(shown)}: \"{_markdown(entry.get('title'))}\" by {_markdown(entry.get('author'))}. "
                     f"Licence: {licence}. Source: {_link(entry.get('source_page'))}. "
                     f"Changes: {_markdown(entry.get('changes') or 'none')}.")
        warning = licenses.warning(code)
        if warning and warning not in warnings:
            warnings.append(warning)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return target, len(credited), warnings
