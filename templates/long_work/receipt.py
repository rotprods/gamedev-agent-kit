#!/usr/bin/env python3
"""Receipts of tests, so that nobody builds or renders again what was already checked.

    receipt.py look PLACE     0 = tested and unchanged, 1 = changed or it failed, 2 = no receipt
    receipt.py write PLACE --did "what ran" --result "what came out" --by NAME
                           [--missing "what was not tested"] [--with OTHER_PATH ...] [--failed]
    receipt.py list

PLACE is a file or folder of a git repository. The receipt keeps the hash of each committed file,
without the .md files: a change of text does not cancel it. --with adds paths outside that the work
uses. Receipts are JSON files in receipts/, and they are committed like the rest.
"""

from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path


def git(root, *args) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotepath=off", *args], capture_output=True, text=True
    )
    if done.returncode:
        raise SystemExit("git: " + done.stderr.strip())
    return done.stdout


def files(root, paths) -> dict[str, str]:
    """{path: hash} of what HEAD holds, without documents"""
    found: dict[str, str] = {}
    for path in paths:
        rows = [r for r in git(root, "ls-tree", "-r", "-z", "HEAD", "--", path).split("\0") if r]
        if not rows and path not in found:
            raise SystemExit(f"nothing committed in {path}")
        for row in rows:
            data, name = row.split("\t", 1)
            found[name] = data.split()[2]
    return {name: mark for name, mark in found.items() if not name.endswith(".md")}


def uncommitted(root, paths) -> list[str]:
    rows = git(root, "status", "--porcelain", "--", *paths).splitlines()
    return [r[3:] for r in rows if not r.strip('"').endswith(".md")]


def receipt(root, place) -> Path:
    return Path(root) / "receipts" / (place.strip("/").replace("/", "__") + ".json")


def look(root, place) -> tuple[int, str]:
    path = receipt(root, place)
    if not path.is_file():
        return 2, f"NO RECEIPT of {place}"
    old = json.loads(path.read_text(encoding="utf-8"))
    names = " ".join(old["paths"])
    try:
        now = files(root, old["paths"])
    except SystemExit:
        return 1, f"CHANGED since {old['date']}: some of these paths are gone: {names}"
    changed = sorted(
        n for n in now.keys() | old["files"].keys() if now.get(n) != old["files"].get(n)
    )
    changed += [f"{n} (not committed)" for n in uncommitted(root, old["paths"])]
    if changed:
        rows = "\n  ".join(changed[:20])
        return (
            1,
            f"CHANGED since {old['date']}. Test only what these {len(changed)} touch:\n  {rows}",
        )
    if not old["passed"]:
        return 1, f"IT FAILED on {old['date']} and nothing has changed: {old['result']}"
    return 0, (
        f"ALREADY TESTED on {old['date']} by {old['by']}\n  Ran: {old['did']}\n"
        f"  Result: {old['result']}\n  Not tested: {old['missing']}"
    )


def write(root, place, did, result, by, missing="not said", extra=(), passed=True) -> Path:
    paths = [place.strip("/"), *extra]
    if dirty := uncommitted(root, paths):
        raise SystemExit("commit first: " + ", ".join(dirty[:10]))
    held = files(root, paths)
    if not held:
        raise SystemExit(f"{place} has only documents: it needs no receipt")
    today = datetime.date.today().isoformat()
    data = {"place": paths[0], "date": today, "by": by, "did": did, "result": result}
    data |= {"missing": missing, "passed": passed, "paths": paths, "files": held}
    path = receipt(root, place)
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def main(argv) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    orders = parser.add_subparsers(dest="order", required=True)
    orders.add_parser("look").add_argument("place")
    orders.add_parser("list")
    new = orders.add_parser("write")
    new.add_argument("place")
    for name in ("--did", "--result", "--by"):
        new.add_argument(name, required=True)
    new.add_argument("--missing", default="not said")
    new.add_argument("--with", dest="extra", nargs="*", default=[])
    new.add_argument("--failed", action="store_true")
    args = parser.parse_args(argv)
    root = Path(git(".", "rev-parse", "--show-toplevel").strip())
    if args.order == "look":
        code, text = look(root, args.place)
        print(text)
        return code
    if args.order == "write":
        said = (args.did, args.result, args.by, args.missing, args.extra, not args.failed)
        print(write(root, args.place, *said).relative_to(root))
        return 0
    for path in sorted((root / "receipts").glob("*.json")):
        place = json.loads(path.read_text(encoding="utf-8"))["place"]
        print(f"{place}: {look(root, place)[1].splitlines()[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
