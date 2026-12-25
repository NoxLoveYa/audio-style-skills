"""One search over one source, with the licence and length filters applied here whatever the server did."""
import archive
import cache
import freesound
import licenses
import openverse

PROVIDERS = {"openverse": openverse, "archive": archive, "freesound": freesound}


def search(query, source="openverse", kind="sfx", license_text=None, minimum=None, maximum=None, limit=10):
    wanted = licenses.parse_wanted(license_text)
    results, notes = PROVIDERS[source].search(query, kind, wanted, minimum, maximum)
    kept = []
    for result in results:
        length = result["duration"]
        if result["license"] not in wanted or not result["url"]:
            continue
        if (minimum is not None or maximum is not None) and (
                length is None or (minimum is not None and length < minimum)
                or (maximum is not None and length > maximum)):
            continue
        kept.append(result)
    cache.put_results(kept)
    shown = kept[:max(limit, 0)]
    warnings = [text for text in (licenses.warning(code) for code in wanted) if text]
    if any(result["preview"] for result in shown):
        notes.append("Freesound files here are MP3 previews, not the uploaded originals.")
    return {"results": shown, "matched": len(kept), "notes": notes, "warnings": warnings}
