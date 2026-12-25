"""Text from the web is data: make it safe to print and to build file names from."""
import re
import unicodedata


def clean(value, limit=200):
    """One printable line: no control, format (bidi) or unassigned characters."""
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        value = ", ".join(str(part) for part in value)
    kept = (" " if char.isspace() else char for char in str(value)
            if char.isspace() or not unicodedata.category(char).startswith("C"))
    text = " ".join("".join(kept).split())
    return text if len(text) <= limit else text[:limit - 1] + "\u2026"


def printable(value):
    """Drop control characters before printing, keeping spaces and line breaks as written."""
    return "".join(char for char in str(value)
                   if char == "\n" or not unicodedata.category(char).startswith("C"))


def slug(value, limit=48):
    """ASCII letters, digits and dashes only, so it can never be a path."""
    plain = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:limit].strip("-")


def seconds(value):
    """1:02.5 style length, or ? when it is not known."""
    if value is None:
        return "?"
    minutes, rest = divmod(round(float(value), 1), 60)
    return f"{int(minutes)}:{rest:04.1f}"
