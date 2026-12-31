#!/usr/bin/env python3
"""Compare the repeated things of a scene with its export, copy by copy. Exit code 1 if they differ.

    python3 check_copies.py scene.blend export.glb            # with bpy installed
    python3 check_copies.py scene.blend --write copies.json   # a list for your exporter or engine
    python3 check_copies.py scene.blend copies.json           # and the check of that list
    blender -b --factory-startup --python-exit-code 2 -P check_copies.py -- scene.blend export.glb

For each copy it looks for one in the export at the same place, and compares the kind (the name of
the mesh), the turn and the size. A total can be right while one kind stands where another should.
Meshes called Plane and Plane.001 are two kinds: the export has to keep the whole name.

  --move 0.002    metres that a copy may be away
  --turn 0.002    largest difference in a cell of the 3x3 matrix (turn and size)
  --only TEXT     only meshes whose name has this text

The list is {"copies": [{"kind": "pine", "matrix": [[4 numbers] x 4 rows]}]}, in metres, Z up.
Before it says PASS it spoils the list in up to five ways and has to notice each one.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SUFFIX = re.compile(r"\.\d{3,}$")  # Blender adds .001 to a name that is taken


def same_names(scene: list[str], export: list[str]) -> tuple[list[str], list[str]]:
    """Drop the .001 that an import adds, but only where the scene has one mesh with that name.

    Plane and Plane.001 in the scene are two shapes: without the ending, one passes for the other.
    """
    shapes: dict[str, set[str]] = {}
    for kind in scene:
        shapes.setdefault(SUFFIX.sub("", kind), set()).add(kind)

    def name(kind: str) -> str:
        short = SUFFIX.sub("", kind)
        return short if len(shapes.get(short, ())) == 1 else kind

    return [name(k) for k in scene], [name(k) for k in export]


def compare(kinds_a, mats_a, kinds_b, mats_b, move=0.002, turn=0.002) -> dict:
    """Pair each copy of A with one of B at the same place. The best pairs are taken first."""
    a, b = np.asarray(mats_a, float).reshape(-1, 4, 4), np.asarray(mats_b, float).reshape(-1, 4, 4)
    cells: dict[tuple, list[int]] = {}
    for j, cell in enumerate(np.floor(b[:, :3, 3] / move).astype(np.int64).tolist()):
        cells.setdefault(tuple(cell), []).append(j)
    pairs = []
    for i, cell in enumerate(np.floor(a[:, :3, 3] / move).astype(np.int64).tolist()):
        x, y, z = cell
        for near in (
            (x + p, y + q, z + r) for p in (-1, 0, 1) for q in (-1, 0, 1) for r in (-1, 0, 1)
        ):
            for j in cells.get(near, ()):
                away = float(np.linalg.norm(a[i, :3, 3] - b[j, :3, 3]))
                if away <= move:
                    bent = float(np.abs(a[i, :3, :3] - b[j, :3, :3]).max())
                    pairs.append((kinds_a[i] != kinds_b[j], bent > turn, away, bent, i, j))
    used_a, used_b, other, turned = set(), set(), Counter(), Counter()
    for wrong, bent, _, _, i, j in sorted(pairs):
        if i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        if wrong:
            other[f"{kinds_a[i]} -> {kinds_b[j]}"] += 1
        elif bent:
            turned[kinds_a[i]] += 1
    return {
        "missing": Counter(k for i, k in enumerate(kinds_a) if i not in used_a),
        "extra": Counter(k for j, k in enumerate(kinds_b) if j not in used_b),
        "other kind": other,
        "turned or resized": turned,
    }


def self_test(kinds, mats, move, turn) -> tuple[int, int]:
    """Spoil the list on purpose. Returns (faults noticed, faults planted)."""
    mats = np.asarray(mats, float).reshape(-1, 4, 4)
    cases = []
    moved = mats.copy()
    moved[0, 0, 3] += 1000.0
    cases.append((kinds, moved, "missing"))
    cases.append((kinds[1:], mats[1:], "missing"))
    cases.append(([*kinds, kinds[0]], np.concatenate([mats, mats[:1]]), "extra"))
    resized = mats.copy()
    resized[0, :3, :3] = resized[0, :3, :3] * 1.5 + 10 * turn
    cases.append((kinds, resized, "turned or resized"))
    # two kinds changed for each other: every total stays right
    second = next((i for i, k in enumerate(kinds) if k != kinds[0]), None)
    if second is not None:
        swapped = list(kinds)
        swapped[0], swapped[second] = swapped[second], swapped[0]
        cases.append((swapped, mats, "other kind"))
    seen = sum(bool(compare(kinds, mats, k, m, move, turn)[name]) for k, m, name in cases)
    return seen, len(cases)


def read(path: Path, only: str = "") -> tuple[list[str], np.ndarray]:
    """Kind and world matrix of every mesh that would be drawn, copies included."""
    if path.suffix == ".json":
        rows = json.loads(path.read_text())["copies"]
        kinds, mats = [r["kind"] for r in rows], [r["matrix"] for r in rows]
    else:
        import bpy

        if path.suffix == ".blend":
            bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        kinds, mats = [], []
        for item in bpy.context.evaluated_depsgraph_get().object_instances:
            thing = item.object
            if thing.type == "MESH" and item.show_self and len(thing.data.polygons):
                kinds.append(thing.original.data.name)
                mats.append([list(row) for row in item.matrix_world])
    keep = [i for i, k in enumerate(kinds) if only.lower() in k.lower()]
    return [kinds[i] for i in keep], np.asarray(mats, float).reshape(-1, 4, 4)[keep]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("scene", type=Path)
    parser.add_argument("export", type=Path, nargs="?")
    parser.add_argument("--write", type=Path)
    parser.add_argument("--move", type=float, default=0.002)
    parser.add_argument("--turn", type=float, default=0.002)
    parser.add_argument("--only", default="")
    args = parser.parse_args(argv)
    if (args.export is None) == (args.write is None):
        parser.error("give an export to compare, or --write a list")
    kinds, mats = read(args.scene, args.only)
    if not kinds:
        print("FAIL - no mesh to compare in the scene")
        return 1
    if args.write:
        kinds, _ = same_names(kinds, [])
        rows = [{"kind": k, "matrix": m.tolist()} for k, m in zip(kinds, mats, strict=True)]
        args.write.write_text(json.dumps({"copies": rows}))
        print(f"wrote {len(rows)} copies of {len(set(kinds))} kinds")
        return 0
    export, placed = read(args.export, args.only)
    kinds, export = same_names(kinds, export)
    result = compare(kinds, mats, export, placed, args.move, args.turn)
    for name, counts in result.items():
        for kind, number in counts.most_common(12):
            print(f"ERROR  {name}: {number} x {kind}")
    seen, planted = self_test(kinds, mats, args.move, args.turn)
    bad = sum(sum(c.values()) for c in result.values())
    print(f"self test: {seen} of {planted} planted faults noticed")
    good = not bad and seen == planted
    print(
        "PASS" if good else "FAIL", f"- {len(kinds)} copies, {len(set(kinds))} kinds, {bad} differ"
    )
    return 0 if good else 1


if __name__ == "__main__":
    code = main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    sys.stdout.flush()
    sys.exit(code)
