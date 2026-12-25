"""The listening page: one HTML file, sounds embedded, nothing loaded from anywhere."""
import base64
import html
import os
import re
from pathlib import Path

import ffmpeg
import licenses
import records
from errors import AudioError
from filetype import MIME, sniff
from soundfiles import collect
from textsafe import clean, seconds

TEMPLATE = Path(__file__).with_name("page.html")
MARKER = '<meta name="generator" content="audio.py page">'
BIG_MB = 40


def _escape(value):
    return html.escape(str(value), quote=True)


def _duration(path, ffprobe):
    if not ffprobe:
        return None
    try:
        return float((ffmpeg.probe(ffprobe, path) or {})["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        return None


def _sounds(arguments, ffprobe):
    files = [path.resolve() for path in collect(arguments)]
    if len(arguments) == 1 and os.path.isdir(arguments[0]):
        base = Path(arguments[0]).resolve()
    else:
        try:
            base = Path(os.path.commonpath([str(path.parent) for path in files]))
        except ValueError:
            base = None  # Files on two Windows drives.
    loaded = {}
    for path in files:
        if path.parent not in loaded:
            loaded[path.parent] = records.load(path.parent)
        entry = records.find(loaded[path.parent], path.name) or {}
        relative = path.relative_to(base) if base else Path(path.parent.name) / path.name
        group = entry.get("group") or ("" if relative.parent == Path(".") else relative.parent.as_posix())
        extension = sniff(path, ffprobe)
        if extension is None:
            raise AudioError(f"{path} is not audio. Leave it out.")
        yield {"path": path, "file": relative.as_posix(), "group": clean(group), "entry": entry,
               "mime": MIME[extension], "duration": _duration(path, ffprobe)}


def _facts(record):
    """Author, licence and source of one recording."""
    licence = clean(licenses.label(record.get("license"), record.get("license_url")))
    facts = [f'<span>{_escape(clean(record.get("author")) or "unknown author")}</span>',
             f'<span class="licence">{_escape(licence)}</span>']
    link = clean(record.get("source_page"), 500)
    if link.startswith(("http://", "https://")):
        facts.append(f'<a href="{_escape(link)}" target="_blank" rel="noopener noreferrer">source</a>')
    return facts


def _card(number, sound):
    entry = sound["entry"]
    title = clean(entry.get("title")) or clean(sound["path"].stem)
    layers, origins = entry.get("made_from"), []
    if layers:
        facts = [f"<span>made from {len(layers)} sounds</span>"]
        for layer in layers:
            name = f'<span>{_escape(clean(layer.get("title")) or "untitled")}</span>'
            origins.append(f'<p class="facts">{name}{"".join(_facts(layer))}</p>')
    elif entry:
        facts = _facts(entry)
    else:
        facts = ['<span class="licence missing">no record: author and licence unknown</span>']
    length = "" if sound["duration"] is None else seconds(sound["duration"])
    facts.append(f'<span class="length">{_escape(length)}</span>')
    data = base64.b64encode(sound["path"].read_bytes()).decode("ascii")
    name, file, group = _escape(title), _escape(clean(sound["file"], 400)), _escape(sound["group"])
    return f"""<article class="sound" tabindex="0" aria-labelledby="t{number}"
 data-file="{file}" data-title="{name}" data-group="{group}">
<h3 id="t{number}">{name}</h3>
<p class="facts">{"".join(facts)}</p>{"".join(origins)}
<p class="file">{file}</p>
<audio preload="metadata" src="data:{sound['mime']};base64,{data}"></audio>
<div class="transport">
<button type="button" class="play" aria-label="Play {name}">Play</button>
<input type="range" class="seek" min="0" max="1000" value="0" aria-label="Position in {name}">
<button type="button" class="loop" aria-pressed="false" aria-label="Loop {name}">Loop</button>
</div>
<label class="volume">Volume <input type="range" min="0" max="100" value="100" aria-label="Volume of {name}"></label>
<div class="verdict" role="group" aria-label="Verdict for {name}">
<button type="button" data-verdict="keep" aria-pressed="false">Keep</button>
<button type="button" data-verdict="change" aria-pressed="false">Change</button>
<button type="button" data-verdict="drop" aria-pressed="false">Drop</button>
</div>
<textarea class="note" rows="2" aria-label="Note on {name}"
 placeholder="Note: what to change, when it should play"></textarea>
<p class="problem" hidden>This browser cannot play this format.</p>
</article>"""


def build(arguments, out, title=None, force=False, ffmpeg_path=None):
    out = Path(out)
    if out.exists() and not force:
        if out.is_dir() or MARKER not in out.read_bytes()[:2000].decode("utf-8", "replace"):
            raise AudioError(f"{out} exists and is not a page made by this tool: pick another --out, or pass --force.")
    sounds = list(_sounds(arguments, ffmpeg.find(ffmpeg_path)[1]))
    title = clean(title) or "Audition"
    groups: dict[str, list[dict]] = {}
    for sound in sounds:
        groups.setdefault(sound["group"], []).append(sound)
    body, number = [], 0
    for group in sorted(groups, key=str.lower):
        heading = group or ("Sounds" if len(groups) == 1 else "Ungrouped")
        cards = []
        for sound in groups[group]:
            number += 1
            cards.append(_card(number, sound))
        body.append(f'<section><h2>{_escape(heading)} <small>{len(cards)}</small></h2>\n'
                    f'<div class="grid">\n{"".join(cards)}\n</div></section>')
    values = {"TITLE": _escape(title), "COUNT": f"{number} sound{'s' if number != 1 else ''}",
              "BODY": "\n".join(body)}
    # One pass: a title that happens to spell a placeholder stays text.
    page = re.sub(r"\{\{(TITLE|COUNT|BODY)\}\}", lambda match: values[match.group(1)],
                  TEMPLATE.read_text(encoding="utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8", newline="\n")
    warnings = []
    size = out.stat().st_size / 1_000_000
    if size > BIG_MB:
        warnings.append(f"the page is {size:.0f} MB and may be slow: make one page per group.")
    if any(sound["mime"] == "audio/aiff" for sound in sounds):
        warnings.append("most browsers do not play AIFF: convert those to WAV first.")
    return out, number, len(groups), size, warnings
