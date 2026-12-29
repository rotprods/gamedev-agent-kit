#!/usr/bin/env python3
"""Make the folder of a new place, with its brief, progress, decisions, sources and taste.

    python3 new_project.py my-project --place "Temple of Debod, Madrid" --kinds building interior

It never overwrites a file that exists.
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
KINDS = sorted(p.stem for p in (SKILL / "taste").glob("*.md") if p.stem != "core")
FOLDERS = ("refs", "data", "scene", "assets", "renders")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--place", required=True)
    parser.add_argument("--kinds", nargs="+", choices=KINDS, default=["building"])
    args = parser.parse_args()
    for name in FOLDERS:
        (args.folder / name).mkdir(parents=True, exist_ok=True)
    texts = {p.name: p.read_text() for p in (SKILL / "templates").glob("*.md")}
    parts = [(SKILL / "taste" / f"{kind}.md").read_text() for kind in ["core", *args.kinds]]
    texts["TASTE.md"] = texts["TASTE.md"] + "\n" + "\n".join(parts)
    today = datetime.date.today().isoformat()
    for name, text in sorted(texts.items()):
        file = args.folder / name
        if file.exists():
            print(f"kept   {file}")
            continue
        file.write_text(text.replace("{{place}}", args.place).replace("{{date}}", today))
        print(f"made   {file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
