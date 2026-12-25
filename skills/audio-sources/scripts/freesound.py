"""Freesound API, only with the person's own key in FREESOUND_API_KEY. The key goes in a header and nowhere else."""
import os
import re
from urllib.parse import urlencode

import cache
import licenses
import net
from errors import AudioError
from textsafe import clean

API = "https://freesound.org/apiv2/"
FIELDS = "id,name,username,license,duration,url,previews"
_FILTER_NAMES = {"cc0": "Creative Commons 0", "by": "Attribution", "by-nc": "Attribution NonCommercial",
                 "sampling+": "Sampling+"}
TERMS = ("Freesound API: free for non-commercial use; commercial use of the API needs an agreement with UPF "
         "(https://freesound.org/help/tos_api/). This is apart from each sound's licence.")


def _authorization():
    key = os.environ.get("FREESOUND_API_KEY", "").strip()
    if not key:
        raise AudioError("--source freesound needs FREESOUND_API_KEY in the environment (free key: "
                         "https://freesound.org/apiv2/apply). Without one, use the default --source openverse.")
    # A broken value would be quoted back by the HTTP library's error message.
    if not re.fullmatch(r"[A-Za-z0-9._-]+", key):
        raise AudioError("FREESOUND_API_KEY does not look like a key (letters and digits only). Set it again.")
    return f"Token {key}"


def _result(item):
    previews = item.get("previews") or {}
    return {
        "id": f"freesound:{clean(item.get('id'))}",
        "title": clean(item.get("name")) or "untitled",
        "author": clean(item.get("username")) or "unknown",
        "license": licenses.identify(url=item.get("license")) if str(item.get("license", "")).startswith("http")
        else licenses.identify(item.get("license")),
        "license_url": clean(item.get("license"), 300) if str(item.get("license", "")).startswith("http") else "",
        "duration": item.get("duration"),
        "source": "freesound",
        "from": "freesound",
        "source_page": clean(item.get("url"), 500),
        "url": clean(previews.get("preview-hq-mp3"), 1000),
        "preview": True,
    }


def search(query, kind, wanted, minimum, maximum):
    authorization = _authorization()
    names = [f'"{_FILTER_NAMES[code]}"' for code in wanted if code in _FILTER_NAMES]
    if not names:
        return [], [f"Freesound has no sounds under: {', '.join(wanted)}."]
    filters = [f"license:({' OR '.join(names)})"]
    if minimum is not None or maximum is not None:
        low = "*" if minimum is None else f"{minimum:g}"
        high = "*" if maximum is None else f"{maximum:g}"
        filters.append(f"duration:[{low} TO {high}]")
    if kind == "music":
        filters.append('category:"Music"')
    url = API + "search/?" + urlencode({"query": query, "filter": " ".join(filters), "fields": FIELDS,
                                        "page_size": 30})
    notes = []
    data = cache.get_reply(url)
    if data is None:
        data, _ = net.get_json(url, authorization)
        cache.put_reply(url, data)
    else:
        notes.append("from the cache, no request spent")
    if not cache.get_note("freesound-terms"):
        notes.append(TERMS)
        cache.put_note("freesound-terms", True)
    return [_result(item) for item in data.get("results", [])], notes


def lookup(identifier):
    if not identifier.isdigit():
        raise AudioError("not a Freesound ID. Use the ID exactly as 'search' printed it.")
    data, _ = net.get_json(f"{API}sounds/{identifier}/?{urlencode({'fields': FIELDS})}", _authorization())
    return _result(data)
