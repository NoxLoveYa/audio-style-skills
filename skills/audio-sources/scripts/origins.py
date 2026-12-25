"""The recorded sounds a new file is made from (`add --from`): their facts and what was done to each."""
from pathlib import Path

import licenses
import records
from errors import AudioError


def joined(before, then):
    """Two notes on changes in the order they were made; "none" says nothing."""
    return "; ".join(part for part in (before, then) if part and part != "none") or "none"


def refuse_nd(original, facts):
    for code in (licenses.from_name(facts.get("license")), licenses.from_url(facts.get("license_url"))):
        if "nd" in code.split("-"):
            raise AudioError(f"--from {original} is {code}: a changed version of an ND sound may not be shared. "
                             "Nothing was recorded.")


def read(originals):
    """The facts and changes of every recording behind these files. Each must be recorded and unchanged."""
    origins = []
    for original in originals:
        path = Path(original).resolve()
        if not path.is_file():
            raise AudioError(f"--from {original} is not a file.")
        record = records.find(records.load(path.parent), path.name)
        if not record:
            raise AudioError(f"--from {original} has no record: record it with 'add' first.")
        if records.sha256(path) != record.get("sha256"):
            raise AudioError(f"--from {original} changed since it was recorded: use the recorded file, "
                             "or renew its record with 'add --changes'.")
        # A file that was itself made from several passes each of them on, not itself.
        layers = record.get("made_from")
        for source in layers or [record]:
            origin = {key: source.get(key, "") for key in (*records.FACTS, "changes")}
            if layers:
                origin["changes"] = joined(origin["changes"], record.get("changes"))
            refuse_nd(original, origin)
            if origin not in origins:
                origins.append(origin)
    return origins
