"""The only door to the network: http(s) only, size limits, no credentials carried over a redirect."""
import http.client
import io
import json
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit, urlunsplit

from errors import AudioError

USER_AGENT = "audio-style-skills/1.0 (audio.py)"
TIMEOUT = 30
_SAFE = "/%:@!$&'()*+,;=?-._~"


def check_url(url):
    """Refuse everything but a plain http(s) address, and return it ASCII-encoded."""
    text = str(url)
    netloc = ""
    try:
        parts = urlsplit(text)
        port = parts.port  # Raises on a port that is not a number.
        if (parts.scheme.lower() in ("http", "https") and parts.hostname and parts.username is None
                and not any(ord(char) < 32 or ord(char) == 127 for char in text)):
            netloc = parts.netloc
            if not netloc.isascii():
                netloc = parts.hostname.encode("idna").decode("ascii") + (f":{port}" if port else "")
    except ValueError:
        netloc = ""
    if not netloc:
        raise AudioError(f"refused address {text[:120]!r}: only plain http(s) links are followed")
    return urlunsplit((parts.scheme, netloc, quote(parts.path, safe=_SAFE), quote(parts.query, safe=_SAFE), ""))


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, check_url(newurl))


def _opener():
    # Built by hand: the default opener also serves file:, ftp: and data: addresses.
    opener = urllib.request.OpenerDirector()
    for handler in (urllib.request.ProxyHandler(), urllib.request.UnknownHandler(), urllib.request.HTTPHandler(),
                    urllib.request.HTTPSHandler(), urllib.request.HTTPDefaultErrorHandler(), _Redirect(),
                    urllib.request.HTTPErrorProcessor()):
        opener.add_handler(handler)
    return opener


def _open(url, authorization=None):
    request = urllib.request.Request(check_url(url), headers={"User-Agent": USER_AGENT})
    if authorization:
        # Unredirected headers are never sent to the address a redirect points at.
        request.add_unredirected_header("Authorization", authorization)
    host = urlsplit(request.full_url).hostname
    try:
        return _opener().open(request, timeout=TIMEOUT)
    except urllib.error.HTTPError as error:
        error.close()
        wait = error.headers.get("Retry-After") if error.headers else None
        # Python itself stops some redirects (to file:, or in a loop) before the check above sees them.
        if 300 <= error.code < 400:
            raise AudioError(f"refused address: {host} redirects to something that is not a plain http(s) link, "
                             "or in a loop.") from None
        if error.code == 429:
            raise AudioError(f"{host} says too many requests (429). "
                             + (f"Wait {wait} s, " if wait else "Wait, ")
                             + "or use another --source; cached searches still work.") from None
        if error.code in (401, 403):
            raise AudioError(f"{host} refused the request ({error.code}). Check the key, or get the file "
                             "by hand and record it with 'add'.") from None
        raise AudioError(f"{host} answered {error.code} {error.reason}. Try another result or try later.") from None
    except (urllib.error.URLError, http.client.HTTPException, OSError) as error:
        reason = getattr(error, "reason", error)
        raise AudioError(f"cannot reach {host}: {reason}. Check the network and try again.") from None


def _copy(response, sink, max_bytes):
    """Stream the body into sink, stopping at the limit and on a cut-off transfer."""
    declared = response.headers.get("Content-Length", "")
    declared = int(declared) if declared.isdigit() else None
    too_big = AudioError(f"bigger than the {max_bytes / 1_000_000:g} MB limit. Raise it with --max-mb if you mean it.")
    if declared is not None and declared > max_bytes:
        raise too_big
    total = 0
    try:
        while chunk := response.read(65536):
            total += len(chunk)
            if total > max_bytes:
                raise too_big
            sink.write(chunk)
    except (http.client.HTTPException, OSError) as error:
        raise AudioError(f"the download broke off ({type(error).__name__}). Try again.") from None
    if declared is not None and total < declared:
        raise AudioError("the download was cut off before the end. Try again.")


def get_json(url, authorization=None):
    """A JSON reply and its headers (lower-case names)."""
    body = io.BytesIO()
    with _open(url, authorization) as response:
        headers = {key.lower(): value for key, value in response.headers.items()}
        _copy(response, body, 20_000_000)
    try:
        return json.loads(body.getvalue().decode("utf-8")), headers
    except ValueError:
        host = urlsplit(url).hostname
        raise AudioError(f"{host} did not send JSON. Try again later or use another --source.") from None


def download(url, sink, max_bytes):
    with _open(url) as response:
        _copy(response, sink, max_bytes)
