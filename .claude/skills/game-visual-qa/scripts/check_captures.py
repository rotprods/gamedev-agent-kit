#!/usr/bin/env python3
"""Refuse captures that prove nothing, and tell a real change from noise. Needs numpy and Pillow.

  check_captures.py gate shots/*.png --size 1920x1080 --log run.log
  check_captures.py floor a1.png a2.png a3.png -o floor.json     the same view, nothing changed
  check_captures.py compare before.png after.png --floor floor.json

gate: every picture opens, has the size, is not one flat colour and is not a copy of another one,
and the log names no crash. floor: how much two captures of the same thing differ, in nine cells.
compare: which cells changed more than that.

Exit code 0: the set is good, or something changed. 1: a capture is refused, or the difference is
within the noise. 2: wrong usage.
"""

import argparse
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CELLS = [f"{v} {h}" for v in ("top", "middle", "bottom") for h in ("left", "centre", "right")]
FLAT = 2.0  # spread of the levels, of 255, under which a picture shows nothing
CRASH = re.compile(
    r"device (lost|removed)|out of memory|panicked|segmentation fault|fatal error", re.I
)
MARGIN = 1.1  # a cell has changed when it passes the floor by 10 %...
STEP = {"mean": 0.05, "p99": 1.0}  # ...and by this many levels: a percentile moves in whole ones


def load(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB")).astype(np.float64)


def gate(files, size, logs):
    bad, seen = [], {}
    for name in files:
        if not Path(name).is_file():
            bad.append(f"{name}: no such file")
            continue
        try:
            pixels = load(name)
        except Exception as error:  # Pillow raises many kinds for a broken file
            bad.append(f"{name}: cannot be opened ({type(error).__name__})")
            continue
        h, w = pixels.shape[:2]
        if size and (w, h) != size:
            bad.append(f"{name}: the size is {w}x{h}, not {size[0]}x{size[1]}")
        low, high = np.percentile(pixels, (1, 99), axis=(0, 1))
        if (high - low).max() <= FLAT:
            bad.append(f"{name}: one flat colour")
        key = hashlib.sha256(
            pixels.astype(np.uint8).tobytes() + bytes(str((w, h)), "ascii")
        ).digest()
        if key in seen:
            bad.append(f"{name}: the same picture as {seen[key]}")
        seen.setdefault(key, name)
    for log in logs:
        for n, line in enumerate(
            Path(log).read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if CRASH.search(line):
                bad.append(f"{log}:{n}: {line.strip()[:120]}")
    return bad


def measure(a, b):
    """How much two pictures differ in each of the nine cells, in levels of 255."""
    d = np.abs(a - b).max(axis=2)
    rows = [np.array_split(band, 3, axis=1) for band in np.array_split(d, 3, axis=0)]
    return {
        name: {"mean": float(cell.mean()), "p99": float(np.percentile(cell, 99))}
        for name, cell in zip(CELLS, itertools.chain(*rows), strict=True)
    }


def changes(now, floor):
    """The cells that differ more than two captures of the same thing do."""
    return [
        f"{name}: {key} {value:.2f}, noise {floor[name][key]:.2f}"
        for name, cell in now.items()
        for key, value in cell.items()
        if value > floor[name][key] * MARGIN + STEP[key]
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("gate")
    p.add_argument("files", nargs="+")
    p.add_argument("--size", help="WIDTHxHEIGHT that every picture must have")
    p.add_argument("--log", action="append", default=[], help="log of the run, to look for crashes")
    p = sub.add_parser("floor")
    p.add_argument("files", nargs="+")
    p.add_argument("-o", "--output", required=True)
    p = sub.add_parser("compare")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--floor", required=True)
    o = parser.parse_args(argv)

    if o.command == "gate":
        size = tuple(int(v) for v in o.size.lower().split("x")) if o.size else None
        bad = gate(o.files, size, o.log)
        print("\n".join(bad) or f"{len(o.files)} captures can be used")
        return int(bool(bad))

    files = o.files if o.command == "floor" else [o.before, o.after]
    if o.command == "floor" and len({Path(f).resolve() for f in files}) < 3:
        print("A floor needs three captures of the same view, each one taken again")
        return 2
    try:
        pictures = [load(f) for f in files]
    except Exception as error:
        print(f"A capture cannot be opened: {error}")
        return 2
    if len({p.shape for p in pictures}) > 1:
        print("The captures have different sizes")
        return 2
    h, w = pictures[0].shape[:2]

    if o.command == "floor":
        pairs = [measure(a, b) for a, b in itertools.combinations(pictures, 2)]
        cells = {c: {k: max(p[c][k] for p in pairs) for k in ("mean", "p99")} for c in CELLS}
        Path(o.output).write_text(json.dumps({"size": [w, h], "cells": cells}, indent=1) + "\n")
        print(f"Noise of this view: mean up to {max(c['mean'] for c in cells.values()):.2f} of 255")
        return 0

    floor = json.loads(Path(o.floor).read_text())
    if floor["size"] != [w, h]:
        print("The floor is of another size: take it again with this view")
        return 2
    changed = changes(measure(*pictures), floor["cells"])
    print("\n".join(changed) or "No cell changed: the difference is within the noise")
    return int(not changed)


if __name__ == "__main__":
    sys.exit(main())
