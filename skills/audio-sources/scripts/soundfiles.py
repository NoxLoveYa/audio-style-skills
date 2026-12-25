"""Which sound files a command line or a folder means."""
import glob
import os
from pathlib import Path

from errors import AudioError
from filetype import EXTENSIONS

_SKIP = {"node_modules", "__pycache__"}


def tree(folder):
    """(folder, file names) below a folder, hidden folders left out, in a stable order."""
    for root, folders, names in os.walk(folder):
        folders[:] = sorted(name for name in folders if not name.startswith(".") and name not in _SKIP)
        yield Path(root), sorted(names, key=str.lower)


def walk(folder):
    """Every sound under a folder."""
    for root, names in tree(folder):
        for name in names:
            if not name.startswith(".") and Path(name).suffix.lower() in EXTENSIONS:
                yield root / name


def collect(arguments):
    """Files, folders and patterns (the Windows shell expands none) to a list of files."""
    found: dict[str, Path] = {}
    for argument in arguments:
        if os.path.isdir(argument):
            matches = list(walk(argument))
        elif os.path.exists(argument):
            matches = [Path(argument)]
        else:
            matches = [Path(match) for match in sorted(glob.glob(argument, recursive=True)) if os.path.isfile(match)]
            if not matches:
                raise AudioError(f"no such file: {argument}")
        for match in matches:
            found.setdefault(os.path.normcase(os.path.abspath(match)), match)
    if not found:
        raise AudioError(f"no sound files ({' '.join(EXTENSIONS)}) in: {' '.join(arguments)}")
    return list(found.values())
