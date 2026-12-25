"""Openverse: no account, few anonymous searches a day, so every reply is cached."""
import re
from urllib.parse import urlencode

import cache
import licenses
import net
from errors import AudioError
from textsafe import clean

API = "https://api.openverse.org/v1/audio/"
# category=sound_effect returns nothing; the source is what separates effects from music.
SOURCES = {"sfx": "freesound", "music": "jamendo,wikimedia_audio"}


def _result(item):
    duration = item.get("duration")
    origin = clean(item.get("source"))
    return {
        "id": f"openverse:{clean(item.get('id'))}",
        "title": clean(item.get("title")) or "untitled",
        "author": clean(item.get("creator")) or "unknown",
        "license": licenses.identify(item.get("license"), item.get("license_url")),
        "license_url": clean(item.get("license_url"), 300),
        "duration": duration / 1000 if isinstance(duration, (int, float)) else None,
        "source": "openverse",
        "from": origin,
        "source_page": clean(item.get("foreign_landing_url"), 500),
        "url": clean(item.get("url"), 1000),
        # Freesound hands Openverse its MP3 previews, not the uploaded originals.
        "preview": origin == "freesound",
    }


def _searches_left(headers):
    """The smallest daily allowance left, from the x-ratelimit headers."""
    left = []
    for name, value in headers.items():
        if name.startswith("x-ratelimit-available-") and value.isdigit():
            limit = headers.get(name.replace("available", "limit"), "")
            if limit.endswith("/day"):
                left.append((int(value), limit))
    if not left:
        return None
    number, limit = min(left)
    return f"{number} of {limit}"


def search(query, kind, wanted, minimum, maximum):
    url = API + "?" + urlencode({"q": query, "license": ",".join(wanted), "source": SOURCES[kind],
                                 "page_size": 20})
    notes = []
    data = cache.get_reply(url)
    if data is None:
        data, headers = net.get_json(url)
        cache.put_reply(url, data)
        left = _searches_left(headers)
        if left:
            cache.put_note("openverse-limit", left)
        notes.append(f"Openverse searches left today: {left or 'not reported'}")
    else:
        left = cache.get_note("openverse-limit")
        notes.append("from the cache, no search spent" + (f" (left at the last real search: {left})" if left else ""))
    return [_result(item) for item in data.get("results", [])], notes


def lookup(identifier):
    if not re.fullmatch(r"[0-9a-fA-F-]{8,64}", identifier):
        raise AudioError("not an Openverse ID. Use the ID exactly as 'search' printed it.")
    data, _ = net.get_json(f"{API}{identifier}/")
    return _result(data)
