#!/usr/bin/env python3
"""Measure the UV map of a .glb or .gltf: faces on one place, stretch, mirror and pixel density.

  check_uv.py SM_Crate_01.glb
  check_uv.py SM_Wall_01.glb --allow-overlap       shares its texture on purpose, or repeats it
  check_uv.py SM_Rocks_01.glb --palette-uv         each face is one point of a palette

It needs numpy, and check_glb.py in the same folder. It measures each material apart, because two
faces only compete for the same pixels when they use one texture. Every mesh counts once, however
many times the scene shows it.

Faults: OVERLAP, over 0.1 % of the used area has two faces on it; COLLAPSED, over 1 % of the
triangles have no area in the map; NO_UV; BROKEN file. The rest are numbers for you to judge:
  stretch   longest side over shortest of a small square of the map laid on the model. 1 is perfect
  mirrored  triangles that are turned over in the map. Fine for colour; a text reads backwards
  spread    how much the pixel density changes, as a part of its mean. 0 is the same everywhere

It does NOT know the shape of the picture: on a texture that is not square, stretch is wrong by the
ratio of its sides. Nor does it see the space between islands, seams in bad places, or an overlap
narrower than 1/2048 of the map (or wider, when faces pile up or the map repeats often). Two faces
one whole tile apart use the same pixels and are not counted: a note says that the map repeats.

Exit code 0: no fault. 1: faults found. 2: wrong use, or it cannot be read.
"""

import argparse
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_glb as cg  # noqa: E402

GRID = 2048
WORK = 15_000_000  # cells to fill at most: with more, the grid gets coarser


def _overlap(uv):
    """The part of the used area that has two triangles or more, counted on a grid of cells."""
    low = uv.min((0, 1))
    size = float((uv.max((0, 1)) - low).max())
    boxes = float(np.prod(uv.max(1) - uv.min(1), axis=1).sum())
    cells = min(GRID / min(size, 1), (WORK / max(boxes, 1e-30)) ** 0.5)
    p = (uv - low) * cells
    wide = int(np.ceil(size * cells)) + 2
    found = []
    for t in p:
        a = np.maximum(np.floor(t.min(0) - 0.5).astype(int), 0)
        b = np.ceil(t.max(0) + 0.5).astype(int)
        x = np.arange(a[0], b[0])
        y = np.arange(a[1], b[1])[:, None]
        inside = True
        for k in range(3):
            q, r, last = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
            # both owners of an edge must compute the same number, so its ends go in one order
            if (q[0], q[1]) > (r[0], r[1]):
                q, r = r, q
            dx, dy = r - q
            over = dx * (y + 0.5 - q[1]) - dy * (x + 0.5 - q[0]) >= 0
            third = dx * (last[1] - q[1]) - dy * (last[0] - q[0]) >= 0
            inside = inside & (over == third)
        found.append((y * wide + x)[inside])
    count = np.unique(np.concatenate(found), return_counts=True)[1]
    return float((count > 1).sum() / max(len(count), 1))


def measure(uv, tri):
    """Numbers of one map. `uv` is (n, 3, 2) with V up, `tri` is (n, 3, 3) in metres."""
    uv, tri = np.asarray(uv, float), np.asarray(tri, float)
    e, f = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    signed = (e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2
    a, b = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    area = np.linalg.norm(np.cross(a, b), axis=1) / 2
    longest = np.linalg.norm(uv - np.roll(uv, 1, axis=1), axis=2).max(1)
    flat = (longest < 1e-6) | (np.abs(signed) <= cg.THIN * longest**2)
    good = ~flat & (area > 1e-14)
    out = {"triangles": len(uv), "collapsed": int((flat & (area > 1e-14)).sum())}
    out["mirrored"] = int((signed[good] < 0).sum())
    if not good.any():
        return out | {"overlap": 0.0, "stretch_mean": 1.0, "stretch_worst": 1.0, "spread": 0.0}
    out["overlap"] = _overlap(uv[good])
    # how the map is laid on the model: two directions in 3D for one step in U and one in V
    e, f, a, b, s = e[good], f[good], a[good], b[good], 2 * signed[good, None]
    du = (a * f[:, 1:] - b * e[:, 1:]) / s
    dv = (b * e[:, :1] - a * f[:, :1]) / s
    uu, vv, mix = (du * du).sum(1), (dv * dv).sum(1), (du * dv).sum(1)
    root = np.sqrt((uu - vv) ** 2 + 4 * mix**2)
    stretch = np.sqrt((uu + vv + root) / np.maximum(uu + vv - root, 1e-12 * (uu + vv)))
    weight = area[good] / area[good].sum()
    density = np.sqrt(np.abs(signed[good]) / area[good])
    mean = (density * weight).sum()
    out["stretch_mean"] = float((stretch * weight).sum())
    out["stretch_worst"] = float(stretch.max())
    out["spread"] = float(np.sqrt((weight * (density - mean) ** 2).sum()) / mean)
    return out


def _moved(uv, material):
    """The map as the picture sees it, after the transform of the first texture that has one."""
    parts = [material.get("pbrMetallicRoughness", {}), material]
    for info in (v for part in parts for v in part.values() if isinstance(v, dict)):
        move = info.get("extensions", {}).get("KHR_texture_transform")
        if "index" in info and move:
            turn = move.get("rotation", 0)
            c, s = np.cos(turn), np.sin(turn)
            uv = uv * np.array(move.get("scale", (1, 1)), float)
            return uv @ np.array([[c, -s], [s, c]]) + np.array(move.get("offset", (0, 0)), float)
    return uv


def read(path, layer):
    """{material: [(mesh, uv or None, triangles)]} of the default scene."""
    m = cg.Model(path)
    j, found, seen = m.j, {}, set()
    world = cg.walk(j)
    for i, matrix in sorted(world.items()):
        node = j["nodes"][i]
        number = node.get("mesh")
        if number is None or number in seen:
            continue
        seen.add(number)
        mesh = cg.at(j["meshes"], number)
        for prim in mesh["primitives"]:
            mode, attributes = prim.get("mode", 4), prim["attributes"]
            if mode not in (4, 5, 6):
                continue
            points = m.read(attributes["POSITION"])
            if "skin" in node:  # then the place of its own node does not count
                points = cg.skinned(m, world, node["skin"], attributes, points, lambda text: None)
            else:
                points = [cg.move(matrix, p) for p in points]
            points = np.array(points, float)
            rows = (
                m.read(prim["indices"]) if "indices" in prim else [[k] for k in range(len(points))]
            )
            index = np.array(list(cg.triangles([r[0] for r in rows], mode)), int).reshape(-1, 3)
            if not len(index):
                continue
            if index.min() < 0 or index.max() >= len(points):
                raise cg.Fault("an index points past the last vertex")
            if "skin" not in node and np.linalg.det(np.array(matrix, float)[:3, :3]) < 0:
                index = index[:, ::-1]  # a mirrored object is seen from the other side
            number, material = prim.get("material"), {}
            if number is not None:
                material = cg.at(j["materials"], number)
            key = (number, material.get("name") or f"material {number}")
            if number is None:
                key = (None, "no material")
            uv = None
            if f"TEXCOORD_{layer}" in attributes:
                flat = np.array(m.read(attributes[f"TEXCOORD_{layer}"]), float).reshape(-1, 2)
                flat = _moved(flat, material)
                if len(flat) != len(points):
                    raise cg.Fault("UVs and positions differ in number")
                uv = (flat * (1, -1) + (0, 1))[index]  # V goes down in glTF
            name = mesh.get("name") or f"mesh {j['nodes'][i]['mesh']}"
            found.setdefault(key, []).append((name, uv, points[index]))
    return found


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="check_uv.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("file", type=Path)
    p.add_argument(
        "--layer", type=int, default=0, help="which TEXCOORD to read, such as 1 for baked light"
    )
    p.add_argument("--allow-overlap", action="store_true")
    p.add_argument("--palette-uv", action="store_true")
    o = p.parse_args(argv)
    if not o.file.is_file():
        print(f"{o.file}: no such file")
        return 2
    try:
        found = read(o.file, o.layer)
    except cg.Cannot as error:
        print(f"{o.file}: {error}")
        return 2
    except cg.Fault as error:  # the same answer as check_glb.py: the file itself is broken
        print(f"BROKEN {error}")
        return 1
    except (
        LookupError,
        TypeError,
        ValueError,
        AttributeError,
        RecursionError,
        OSError,
        struct.error,
    ) as error:
        print(f"{o.file}: cannot be read: {error}")
        return 2
    if not found:
        print(f"{o.file}: no triangles to look at")
        return 2
    faults = 0

    def say(word, text):
        nonlocal faults
        faults += 1
        print(f"{word} {text}")

    for (_, material), parts in found.items():
        who = ", ".join(sorted({name for name, _, _ in parts}))
        who = f"{material} ({who if len(who) < 80 else str(len(parts)) + ' surfaces'})"
        bare = sorted({name for name, uv, _ in parts if uv is None})
        if bare:
            say("NO_UV", f"{material}: {', '.join(bare[:5])} has no TEXCOORD_{o.layer}")
        parts = [(uv, tri) for _, uv, tri in parts if uv is not None]
        if not parts:
            continue
        uv, tri = (np.concatenate(k) for k in zip(*parts, strict=True))
        m = measure(uv, tri)
        print(
            f"{who}: {m['triangles']} triangles, overlap {m['overlap']:.2%}, "
            f"collapsed {m['collapsed']}, mirrored {m['mirrored']}, "
            f"stretch {m['stretch_mean']:.2f} mean {min(m['stretch_worst'], 1000):.1f} worst, "
            f"spread {m['spread']:.2f}"
        )
        if uv.min() < -0.001 or uv.max() > 1.001:
            print("note: the map leaves the square 0 to 1, so its texture has to repeat")
        if m["collapsed"] > 0.01 * m["triangles"] and not o.palette_uv:
            text = f"{material}: {m['collapsed']} triangles without area (meant? --palette-uv)"
            say("COLLAPSED", text)
        if m["overlap"] > 0.001 and not (o.allow_overlap or o.palette_uv):
            text = f"{material}: {m['overlap']:.2%} of its area is used twice"
            say("OVERLAP", f"{text} (meant? --allow-overlap)")
    print(f"{faults} faults in {o.file.name}")
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
