#!/usr/bin/env python3
"""Search the free Blendkit assets of AssetGraph before you make a material or a prop.

    python3 find_assets.py stone wall --type material
    python3 find_assets.py bench --type model --max-faces 50000

It only searches. Download the asset in Blender with the BlenderKit add-on, or from its page.
Catalogue: https://github.com/rotprods/gamedev-assetgraph (page:
https://rotprods.github.io/gamedev-assetgraph/). Pass --catalog to use your own CSV.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
import urllib.request
from pathlib import Path

CATALOG = (
    "https://raw.githubusercontent.com/rotprods/gamedev-assetgraph/main/"
    "assetgraph/data/blendkit-free-catalog.csv"
)
FIELDS = ("name", "family", "use_cases", "type")


def search(rows: list[dict], words: list[str], kind: str | None, faces: int | None, cc0: bool):
    found = []
    for row in rows:
        text = " ".join(row[f] for f in FIELDS).lower().replace("-", " ")
        score = sum(w.lower() in text for w in words)
        if words and not score:
            continue
        if kind and row["type"] != kind or cc0 and row["license"] != "cc_zero":
            continue
        count = row["face_count"]
        if faces and count and int(float(count)) > faces:
            continue
        found.append((-score, row["name"], row))
    return [row for _, _, row in sorted(found, key=lambda item: item[:2])]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("words", nargs="*")
    parser.add_argument("--type", help="model, material, hdr, scene, nodegroup...")
    parser.add_argument("--max-faces", type=int)
    parser.add_argument("--cc0", action="store_true", help="only CC0")
    parser.add_argument("--catalog", default=CATALOG, help="address or path of the CSV")
    args = parser.parse_args()
    if args.catalog.startswith("https://"):
        with urllib.request.urlopen(args.catalog, timeout=60) as answer:
            text = answer.read().decode()
    else:
        text = Path(args.catalog).read_text()
    rows = search(
        list(csv.DictReader(io.StringIO(text))), args.words, args.type, args.max_faces, args.cc0
    )
    for row in rows[:25]:
        faces = row["face_count"] or "not measured"
        print(f"{row['name']} | {row['type']} | {row['family']} | faces: {faces}")
        print(f"    {row['license']} | by {row['author']} | {row['page_url']}")
    print(f"{len(rows)} found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
