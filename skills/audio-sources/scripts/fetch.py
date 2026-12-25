"""`fetch` downloads one search result; `add` records a file got by hand. Both write the record."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

import cache
import ffmpeg
import licenses
import net
import records
from errors import AudioError
from filetype import EXTENSIONS, sniff
from search import PROVIDERS
from textsafe import clean, slug

DEFAULT_MAX_MB = 50


def resolve(reference):
    """A result from an ID that search printed, or from one result object of --json."""
    reference = reference.strip()
    if reference.startswith("{"):
        try:
            result = json.loads(reference)
            result["url"], result["id"]
        except (ValueError, KeyError, TypeError):
            raise AudioError("that is not one result object. Pass its \"id\" instead.") from None
        return result
    result = cache.get_result(reference)
    if result:
        return result
    source, _, identifier = reference.partition(":")
    if source not in PROVIDERS or not identifier:
        raise AudioError("unknown ID. Run 'search' and give the ID it prints, such as openverse:... or archive:...")
    result = PROVIDERS[source].lookup(identifier)
    if result["license"] not in licenses.DEFAULT:
        raise AudioError(f"its licence is {result['license']}, not cc0 or by. To accept it, search with "
                         f"--license {result['license']} and fetch from those results.")
    return result


def _short(identifier):
    """A few stable characters of the ID, to keep two sounds with one title apart."""
    source, _, rest = identifier.partition(":")
    if source == "freesound" and rest.isdigit():
        return rest[:12]
    if source == "openverse":
        return slug(rest, 8)
    return hashlib.sha256(identifier.encode()).hexdigest()[:8]


def fetch(reference, into, max_mb=DEFAULT_MAX_MB, force=False, ffmpeg_path=None):
    result = resolve(reference)
    code = licenses.identify(result.get("license"), result.get("license_url"))
    if code == licenses.UNKNOWN:
        raise AudioError("no licence that can be recognised: not fetched. Pick another result.")
    folder = Path(into)
    folder.mkdir(parents=True, exist_ok=True)
    records.load(folder)  # A broken record stops here, before a file arrives that could not be recorded.
    handle, temporary = tempfile.mkstemp(dir=folder, suffix=".part")
    try:
        with os.fdopen(handle, "wb") as sink:
            net.download(result["url"], sink, int(max_mb * 1_000_000))
        extension = sniff(temporary, ffmpeg.find(ffmpeg_path)[1])
        if extension is None:
            raise AudioError("what the server sent is not audio (a web page or a broken file): nothing was kept. "
                             "Open the source page, or pick another result.")
        stem = slug(result.get("title")) or "sound"
        target = folder / f"{stem}-{_short(str(result['id']))}{extension}"
        if target.exists() and not force:
            raise AudioError(f"{target} exists already. Use it, or pass --force to replace it.")
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)
    entry = records.put(folder, {
        "file": target.name,
        "title": clean(result.get("title")) or "untitled",
        "author": clean(result.get("author")) or "unknown",
        "source_page": clean(result.get("source_page"), 500),
        "license": code,
        "license_url": clean(result.get("license_url"), 300),
        "sha256": records.sha256(target),
        "changes": "none (the site's MP3 preview, not the uploaded original)" if result.get("preview") else "none",
    })
    return target, entry, licenses.warning(code)


def add(file, title=None, author=None, url=None, license_name=None, license_url=None, changes=None,
        ffmpeg_path=None):
    """A new record needs all five facts; for a recorded file, what is left out stays and the hash is renewed."""
    path = Path(file)
    if not path.is_file():
        raise AudioError(f"{file} is not a file.")
    if path.suffix.lower() not in EXTENSIONS or sniff(path, ffmpeg.find(ffmpeg_path)[1]) is None:
        raise AudioError(f"{file} is not an audio file this tool knows ({' '.join(EXTENSIONS)}).")
    folder = path.resolve().parent
    name = path.resolve().name
    old = records.find(records.load(folder), name) or {}
    given = {"title": title, "author": author, "source_page": url, "license": license_name,
             "license_url": license_url, "changes": changes}
    entry = {**old, **{key: clean(value, 500) for key, value in given.items() if value is not None}}
    options = {"title": "--title", "author": "--author", "source_page": "--url", "license": "--license",
               "license_url": "--license-url"}
    missing = [option for key, option in options.items() if not entry.get(key)]
    if missing:
        raise AudioError(f"{name} has no record yet: also give {' '.join(missing)}.")
    code = licenses.from_name(entry["license"])
    by_url = licenses.from_url(entry["license_url"])
    if by_url != licenses.UNKNOWN and by_url != code:
        raise AudioError(f"--license {entry['license']} and --license-url ({by_url}) disagree. "
                         "Read the source page and give the right one.")
    if code != licenses.UNKNOWN:
        entry["license"] = code
    entry.setdefault("changes", "none")
    entry.update(file=name, sha256=records.sha256(path))
    return records.put(folder, entry), licenses.warning(code)
