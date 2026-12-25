"""Internet Archive: items whose licenseurl is accepted, listed file by file. No key."""
import re
from pathlib import PurePosixPath
from urllib.parse import quote, unquote, urlencode

import cache
import licenses
import net
from errors import AudioError
from filetype import EXTENSIONS
from textsafe import clean

SEARCH = "https://archive.org/advancedsearch.php"
ITEMS = 8
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_CLAUSES = {"cc0": r"*publicdomain\/zero*", "pdm": r"*publicdomain\/mark*"}
_PREFERRED = (".flac", ".wav", ".aiff", ".aif", ".mp3", ".ogg", ".m4a")


def _clause(code):
    return _CLAUSES.get(code) or r"*licenses\/" + code.replace("+", r"\+") + r"\/*"


def _get(url):
    data = cache.get_reply(url)
    if data is None:
        data, _ = net.get_json(url)
        cache.put_reply(url, data)
    return data


def _length(value):
    """Seconds from "11.18", "00:11" or "1:02:03"."""
    total = 0.0
    try:
        for part in str(value).split(":"):
            total = total * 60 + float(part)
    except ValueError:
        return None
    return total


def _words(query):
    # Only letters and digits reach the query: nothing the search language reads as an operator.
    return [word.lower() for word in re.findall(r"\w+", query)]


def _files(identifier, data):
    """One entry per sound of an item: the original where it is audio, not every copy made from it."""
    meta = data.get("metadata") or {}
    groups: dict[str, list[dict]] = {}
    for file in data.get("files") or []:
        name = str(file.get("name", ""))
        if not name or str(file.get("private")) == "true" or PurePosixPath(name).suffix.lower() not in EXTENSIONS:
            continue
        groups.setdefault(str(file.get("original") or name), []).append(file)
    for copies in groups.values():
        def rank(file):
            suffix = PurePosixPath(file["name"]).suffix.lower()
            return (file.get("source") != "original",
                    _PREFERRED.index(suffix) if suffix in _PREFERRED else len(_PREFERRED))

        chosen = min(copies, key=rank)
        name = chosen["name"]
        length = next((value for value in (_length(copy.get("length")) for copy in [chosen, *copies])
                       if value is not None), None)
        yield {
            # Percent-encoded, so the ID has no spaces and can be pasted back as one word.
            "id": f"archive:{identifier}/{quote(name)}",
            "title": clean(chosen.get("title") or PurePosixPath(name).stem),
            "author": clean(chosen.get("creator") or chosen.get("artist") or meta.get("creator")) or "unknown",
            "license": licenses.identify(url=meta.get("licenseurl")),
            "license_url": clean(meta.get("licenseurl"), 300),
            "duration": length,
            "source": "archive",
            "from": clean(meta.get("title")),
            "source_page": f"https://archive.org/details/{identifier}",
            "url": f"https://archive.org/download/{identifier}/{quote(name)}",
            "preview": False,
        }


def search(query, kind, wanted, minimum, maximum):
    words = _words(query)
    if not words:
        raise AudioError("the search needs at least one word.")
    terms = " ".join(words)
    clauses = " OR ".join(_clause(code) for code in wanted)
    url = SEARCH + "?" + urlencode([
        ("q", f"({terms}) AND mediatype:audio AND licenseurl:({clauses})"),
        ("fl[]", "identifier"), ("fl[]", "licenseurl"), ("rows", ITEMS), ("output", "json")])
    docs = (_get(url).get("response") or {}).get("docs", [])
    found: list[tuple[int, int, int, dict]] = []
    for position, doc in enumerate(docs):
        identifier = str(doc.get("identifier", ""))
        # The licence filter runs again here: an item that fails it is not even opened.
        if not _IDENTIFIER.fullmatch(identifier) or licenses.identify(url=doc.get("licenseurl")) not in wanted:
            continue
        for result in _files(identifier, _get(f"https://archive.org/metadata/{identifier}")):
            name = unquote(result["id"].split("/", 1)[1]).lower()
            score = sum(word in name for word in words)
            found.append((-score, position, len(found), result))
    notes = ["Internet Archive licences are set by the uploader and can be wrong: look at the source page."]
    return [entry[-1] for entry in sorted(found, key=lambda entry: entry[:3])], notes


def lookup(identifier):
    item, _, name = identifier.partition("/")
    if not _IDENTIFIER.fullmatch(item) or not name:
        raise AudioError("not an Archive ID (archive:ITEM/FILE). Use the ID exactly as 'search' printed it.")
    for result in _files(item, _get(f"https://archive.org/metadata/{item}")):
        if result["id"] == f"archive:{identifier}":
            return result
    raise AudioError("that item has no such audio file. Search again.")
