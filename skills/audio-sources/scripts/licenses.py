"""Which licence a sound has. Anything not recognised with certainty is "unknown" and never passes a filter."""
import re
from urllib.parse import urlsplit

from errors import AudioError

DEFAULT = ("cc0", "by")
KNOWN = ("cc0", "by", "by-sa", "by-nc", "by-nc-sa", "by-nd", "by-nc-nd", "pdm", "sampling+", "nc-sampling+")
UNKNOWN = "unknown"

_NAMES = {
    "creative commons 0": "cc0",
    "attribution": "by",
    "attribution noncommercial": "by-nc",
    "public domain mark": "pdm",
}
_PATHS = (
    (re.compile(r"/publicdomain/zero/1\.0(/[^/]*)?/?"), "cc0"),
    (re.compile(r"/publicdomain/mark/1\.0(/[^/]*)?/?"), "pdm"),
)
_LICENSE_PATH = re.compile(r"/licenses/([a-z+-]+)/\d\.\d(/[^/]*){0,2}/?")


def from_url(url):
    """The code a creativecommons.org licence address stands for, else "unknown"."""
    try:
        parts = urlsplit(str(url).strip().lower())
    except ValueError:
        return UNKNOWN
    if parts.scheme not in ("http", "https") or parts.netloc not in ("creativecommons.org", "www.creativecommons.org"):
        return UNKNOWN
    for pattern, code in _PATHS:
        if pattern.fullmatch(parts.path):
            return code
    match = _LICENSE_PATH.fullmatch(parts.path)
    return match.group(1) if match and match.group(1) in KNOWN else UNKNOWN


def from_name(name):
    """The code for a written name: "cc0", "CC BY 4.0", "Attribution NonCommercial"."""
    text = " ".join(str(name).lower().split())
    if text in _NAMES:
        return _NAMES[text]
    text = re.sub(r"[ -]?\d\.\d$", "", text)
    text = re.sub(r"^cc[ -](?=by|0)", "", text).replace(" ", "-")
    text = {"0": "cc0", "cc-0": "cc0"}.get(text, text)
    return text if text in KNOWN else UNKNOWN


def identify(name=None, url=None):
    """Licence from a name, an address or both. When both are given they must agree."""
    if isinstance(url, (list, tuple)):
        codes = {identify(name, one) for one in url}
        return codes.pop() if len(codes) == 1 else UNKNOWN
    if not url:
        return from_name(name) if name else UNKNOWN
    if str(url).strip().lower().startswith(("http://", "https://")):
        by_url = from_url(url)
        if name and from_name(name) != by_url:
            return UNKNOWN
        return by_url
    return UNKNOWN


def parse_wanted(text):
    """The --license option: comma separated codes, each asked for by name."""
    if not text:
        return DEFAULT
    wanted = []
    for part in text.split(","):
        code = from_name(part)
        if code == UNKNOWN:
            raise AudioError(f"unknown licence '{part.strip()}'. Choose from: {', '.join(KNOWN)}")
        if code not in wanted:
            wanted.append(code)
    return tuple(wanted)


def label(code, url=""):
    """How a licence is written for a person: CC0 1.0, CC BY 4.0, or the text as recorded."""
    if code not in KNOWN:
        return code or "not recorded"
    version = re.search(r"/(\d\.\d)(/|$)", str(url))
    base = {"cc0": "CC0", "pdm": "Public Domain Mark"}.get(code, "CC " + code.upper())
    return f"{base} {version.group(1)}" if version else base


def warning(code):
    """A plain sentence for a licence that limits use, or None."""
    if code in (*DEFAULT, UNKNOWN) or code not in KNOWN:
        return None
    if code == "pdm":
        return "pdm: a public domain label set by whoever posted it, not a licence. Check it yourself."
    if "sampling" in code:
        return f"{code}: a retired licence with its own limits. Read it before any use."
    parts = []
    if "nc" in code.split("-"):
        parts.append("NC: not for anything commercial (a sold game or app, an advert, a paid or monetised video)")
    if "nd" in code.split("-"):
        parts.append("ND: you may not share a changed version, and setting music to picture counts as a change")
    if "sa" in code.split("-"):
        parts.append("SA: what you adapt from it must be shared under the same licence")
    return f"{code}: {'; '.join(parts)}."
