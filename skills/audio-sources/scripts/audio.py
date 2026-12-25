#!/usr/bin/env python3
"""Find, fetch, measure, audition and credit sounds. Run from the project folder."""
# The version check and the bytecode switch must run before the tool's own modules are imported.
# ruff: noqa: E402, UP036
import argparse
import json
import sys

if sys.version_info < (3, 10):
    sys.exit("error: audio.py needs Python 3.10 or newer.")
sys.dont_write_bytecode = True  # Leave the installed skill folder as it is.

import credits_file
import fetch
import ffmpeg
import measure
import page
import search
from errors import AudioError
from soundfiles import collect
from textsafe import printable, seconds


def _search(args):
    found = search.search(args.query, args.source, args.kind, args.license, args.min, args.max, args.limit)
    lines = [f"{item['id']}  {item['license']}  {seconds(item['duration'])}  \"{item['title']}\" by {item['author']}"
             f"  page {item['source_page']}  file {item['url']}" for item in found["results"]]
    if not lines:
        lines = ["no results. Try fewer or plainer words, another --source (archive), or widen --min / --max."]
    return found, lines


def _fetch(args):
    target, entry, warning = fetch.fetch(args.reference, args.into, args.max_mb, args.force, args.ffmpeg)
    line = f"saved {target}  {entry['license']}  \"{entry['title']}\" by {entry['author']}  (recorded)"
    return {"path": str(target), "record": entry, "warnings": [warning] if warning else []}, [line]


def _add(args):
    entry, warnings = fetch.add(args.file, args.title, args.author, args.url, args.license, args.license_url,
                                args.changes, args.ffmpeg, args.originals)
    lines = [f"recorded {entry['file']}  {one['license']}  \"{one['title']}\" by {one['author']}"
             for one in entry.get("made_from") or [entry]]
    return {"record": entry, "warnings": warnings}, lines


def _measure(args):
    tools = ffmpeg.require(args.ffmpeg)
    results, lines = [], []
    failed = False
    for path in collect(args.files):
        try:
            data = measure.measure(path, tools)
            results.append(data)
            lines.append(measure.line(data))
        except AudioError as error:
            failed = True
            results.append({"file": str(path), "error": str(error)})
            lines.append(f"{path}  error: {error}")
    return {"ok": not failed, "results": results}, lines


def _page(args):
    out, count, groups, size, warnings = page.build(args.files, args.out, args.title, args.force, args.ffmpeg)
    line = f"wrote {out}  {_count(count)} in {groups} group(s), {size:.1f} MB. Open it in a browser."
    return {"path": str(out), "sounds": count, "groups": groups, "warnings": warnings}, [line]


def _credits(args):
    target, count, warnings = credits_file.write(args.dir, args.force)
    return {"path": str(target), "sounds": count, "warnings": warnings}, [f"wrote {target}  {_count(count)}"]


def _count(number):
    return f"{number} sound{'' if number == 1 else 's'}"


def parser():
    # SUPPRESS lets --json and --ffmpeg stand before or after the command.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="print everything as JSON")
    common.add_argument("--ffmpeg", default=argparse.SUPPRESS, metavar="PATH", help="ffmpeg program or folder")
    main = argparse.ArgumentParser(prog="audio.py", description=__doc__, parents=[common])
    commands = main.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def command(name, run, summary):
        sub = commands.add_parser(name, help=summary, description=summary, parents=[common])
        sub.set_defaults(run=run)
        return sub

    sub = command("search", _search, "search for sounds (licences cc0 and by unless others are named)")
    sub.add_argument("query")
    sub.add_argument("--kind", choices=("sfx", "music"), default="sfx")
    sub.add_argument("--license", metavar="cc0,by", help="comma separated; NC, ND and SA only when named here")
    sub.add_argument("--source", choices=tuple(search.PROVIDERS), default="openverse")
    sub.add_argument("--min", type=float, metavar="S", help="shortest length in seconds")
    sub.add_argument("--max", type=float, metavar="S", help="longest length in seconds")
    sub.add_argument("--limit", type=int, default=10, metavar="N")

    sub = command("fetch", _fetch, "download a search result and record it")
    sub.add_argument("reference", metavar="ID_OR_RESULT")
    sub.add_argument("--into", required=True, metavar="DIR")
    sub.add_argument("--max-mb", type=float, default=fetch.DEFAULT_MAX_MB, help="size limit (default %(default)s)")
    sub.add_argument("--force", action="store_true", help="replace a file of the same name")

    sub = command("add", _add, "record a file got by hand or made from recorded ones, or renew an edited one's record")
    sub.add_argument("file", metavar="FILE")
    sub.add_argument("--from", dest="originals", action="append", default=[], metavar="ORIGINAL",
                     help="recorded file it was made from: takes its facts (needs --changes; repeat for a mix)")
    sub.add_argument("--title")
    sub.add_argument("--author")
    sub.add_argument("--url", help="the page it came from")
    sub.add_argument("--license")
    sub.add_argument("--license-url")
    sub.add_argument("--changes", help="what was changed, e.g. \"trimmed, made quieter\"")

    sub = command("measure", _measure, "length, loudness, peak, silence, onsets, brightness, channels")
    sub.add_argument("files", nargs="+", metavar="FILE")

    sub = command("page", _page, "make one self-contained listening page")
    sub.add_argument("files", nargs="+", metavar="FILES_OR_DIR")
    sub.add_argument("--out", required=True, metavar="FILE.html")
    sub.add_argument("--title")
    sub.add_argument("--force", action="store_true", help="replace a file this tool did not make")

    sub = command("credits", _credits, "write CREDITS.md from the records; fails on unrecorded or changed sounds")
    sub.add_argument("dir", nargs="?", default=".", metavar="DIR")
    sub.add_argument("--force", action="store_true", help="replace a CREDITS.md this tool did not make")
    return main


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args(argv)
    args.json, args.ffmpeg = getattr(args, "json", False), getattr(args, "ffmpeg", None)
    try:
        data, lines = args.run(args)
    except (AudioError, OSError) as error:
        message = str(error) if isinstance(error, AudioError) else f"{error.strerror}: {error.filename}"
        if args.json:
            print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
        else:
            print(f"error: {printable(message)}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    ok = data.pop("ok", True)
    if args.json:
        print(json.dumps({"ok": ok, **data}, ensure_ascii=False))
    else:
        for line in lines:
            print(printable(line).replace("\n", " "))
        for note in data.get("notes", []):
            print(f"note: {printable(note)}")
        for warning in data.get("warnings", []):
            print(f"warning: {printable(warning)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
