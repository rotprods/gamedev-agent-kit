#!/usr/bin/env python3
"""Find faces that lie in one plane, over each other. Needs bpy.

  blender -b --factory-startup --python-exit-code 2 -P check_planes.py -- scene.blend
  python check_planes.py model.glb                  with the Python module bpy
  python check_planes.py scene.blend --only door    only pairs where one name has this text

Two faces in one plane that look the same way draw black or speckled in Cycles, and flicker in an
engine. A door sill level with the pavement is the usual case. It reads every mesh that the render
draws, copies placed by nodes or collections included, and compares the triangles of all of them.

SAME_PLANE is a fault: closer than --near (0.1 mm) over more than --least (1 cm2). A note does not
fail: a gap up to --far (2.2 mm), which can flicker in an engine from some distance; faces that look
down with nothing near them, such as the undersides of two houses; and faces inside a closed shape,
which matter only if the camera goes in. A room, or a house with a wall inside out, counts as seen.

Subdivision has the detail of the viewport. What the camera cannot see (ray visibility) is left out.

It does NOT see: faces that look opposite ways, such as two boxes side by side; curved surfaces that
nearly touch; planes at a small angle; what a material makes see-through; hair and curves.

Exit code: 0 no fault, 1 faults found, 2 wrong use, or it could not finish.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ALIKE = 0.99995  # cosine: normals closer than half a degree look the same way
MOST = 200_000_000  # pairs of boxes: more than this would take many minutes


@dataclass
class Shared:
    a: int
    b: int
    area: float
    centre: tuple
    gap: float
    normal: tuple


def _pairs_in(low, high, budget):
    """Pairs of boxes that overlap: a sweep along one axis, in strips along another one."""
    n, every = len(low), []
    for axis in range(3):
        order = np.argsort(low[:, axis], kind="stable")
        last = np.searchsorted(low[order, axis], high[order, axis], side="right")
        every.append((int((last - np.arange(n) - 1).clip(0).sum()), axis))
    (_, main), (_, side), _ = sorted(every)
    start, span = low[:, side].min(), max(np.ptp([low[:, side].min(), high[:, side].max()]), 1e-12)
    strips = int(n**0.5)
    while True:  # as many strips as fit without cutting most boxes in several
        first, last = (
            np.floor((v - start) / span * strips).astype(int) for v in (low[:, side], high[:, side])
        )
        copies = last - first + 1
        if copies.sum() <= 3 * n or strips <= 1:
            break
        strips //= 2
    box = np.repeat(np.arange(n), copies)
    strip = first[box] + np.arange(len(box)) - np.repeat(np.cumsum(copies) - copies, copies)
    wide = np.ptp([low[:, main].min(), high[:, main].max()]) + 1
    left = low[box, main] - low[:, main].min() + strip * wide
    order = np.argsort(left, kind="stable")
    box, strip, left = box[order], strip[order], left[order]
    right = left + (high[box, main] - low[box, main])
    count = np.searchsorted(left, right, side="right") - np.arange(len(box)) - 1
    count = np.maximum(count, 0)
    if count.sum() > budget:
        raise RuntimeError("too many triangles in one plane: check the scene in parts")
    total, begin = np.cumsum(count), 0
    while begin < len(box):
        done = total[begin - 1] if begin else 0
        end = max(begin + 1, int(np.searchsorted(total, done + 4_000_000)))
        m = count[begin:end]
        i = np.repeat(np.arange(begin, end), m)
        j = i + 1 + np.arange(len(i)) - np.repeat(np.cumsum(m) - m, m)
        a, b = box[i], box[j]
        ok = ((low[a] <= high[b]) & (low[b] <= high[a])).all(1)
        ok &= strip[i] == np.maximum(first[a], first[b])  # each pair in one strip only
        yield a[ok], b[ok]
        begin = end


def _apart(p, q):
    """True where an edge of p has all of q on its outer side. Both are (n, 3, 2).
    Neighbours in one mesh only touch, and they are most of the pairs."""
    ahead = np.roll(p, -1, axis=1) - p
    turn = np.sign(ahead[:, 0, 0] * ahead[:, 1, 1] - ahead[:, 0, 1] * ahead[:, 1, 0])
    away = q[:, None] - p[:, :, None]
    side = ahead[:, :, None, 0] * away[..., 1] - ahead[:, :, None, 1] * away[..., 0]
    side *= turn[:, None, None] / np.maximum(np.linalg.norm(ahead, axis=2), 1e-12)[:, :, None]
    return (side.max(2) < 1e-6).any(1)


def _clip(p, q):
    """The part of triangle p that lies in triangle q, both in 2D. Corners in order, or empty."""
    if (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) < (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0]):
        q = q[::-1]
    out = [tuple(c) for c in p]
    for k in range(3):
        ax, ay = q[k]
        dx, dy = q[(k + 1) % 3] - q[k]
        side = [dx * (y - ay) - dy * (x - ax) for x, y in out]
        kept = []
        for m, (now, here) in enumerate(zip(out, side, strict=True)):
            before, there = out[m - 1], side[m - 1]
            if (here >= 0) != (there >= 0):
                t = there / (there - here)
                kept.append(tuple(b + t * (n - b) for b, n in zip(before, now, strict=True)))
            if here >= 0:
                kept.append(now)
        out = kept
        if not out:
            break
    return np.array(out).reshape(-1, 2)


def _area(poly):
    if len(poly) < 3:
        return 0.0, None
    x, y = (poly - poly[0]).T
    cross = x * np.roll(y, -1) - np.roll(x, -1) * y
    whole = cross.sum() / 2
    if abs(whole) < 1e-14:
        return 0.0, None
    middle = [((v + np.roll(v, -1)) * cross).sum() / (6 * whole) for v in (x, y)]
    return abs(whole), poly[0] + middle


def overlaps(tri, near):
    """Every (i, j, area, spots, gap, normal) of two triangles in one plane, looking one way."""
    tri = np.asarray(tri, float).reshape(-1, 3, 3)
    if not len(tri):
        return []
    middle = (tri.min((0, 1)) + tri.max((0, 1))) / 2
    tri = tri - middle
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(cross, axis=1)
    keep = np.flatnonzero(size > 1e-10)
    tri, normal = tri[keep], cross[keep] / size[keep, None]
    found, seen, budget, before = [], set(), MOST, []
    # Equal normals can fall on two sides of a cell. Of four shifted grids, one keeps them together.
    for shift in range(4):
        cell = np.floor(normal / 0.04 + shift / 4 + 0.5).astype(np.int64)
        _, group = np.unique(cell, axis=0, return_inverse=True)
        group = group.ravel()
        order = np.argsort(group, kind="stable")
        for part in np.split(order, np.flatnonzero(np.diff(group[order])) + 1):
            # already together in an earlier grid: nothing new to compare
            if len(part) < 2 or any((g[part] == g[part[0]]).all() for g in before):
                continue
            n = normal[part].mean(0)
            n /= np.linalg.norm(n)
            u = np.cross(n, (1, 0, 0) if abs(n[0]) < 0.7 else (0, 1, 0))
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            flat = tri[part] @ np.stack([u, v, n], axis=1)
            low, high = flat.min(1), flat.max(1)
            low[:, 2] -= near / 2
            high[:, 2] += near / 2
            for i, j in _pairs_in(low, high, budget):
                budget -= len(i)
                ok = ~(
                    _apart(flat[i, :, :2], flat[j, :, :2]) | _apart(flat[j, :, :2], flat[i, :, :2])
                )
                i, j = part[i[ok]], part[j[ok]]
                ok = (normal[i] * normal[j]).sum(1) > ALIKE
                i, j = i[ok], j[ok]
                # the corners of j over the plane of i: all on one side and further than near
                over = ((tri[j] - tri[i][:, :1]) * normal[i][:, None]).sum(2)
                ok = (over.min(1) <= near) & (over.max(1) >= -near)
                for a, b in zip(i[ok].tolist(), j[ok].tolist(), strict=True):
                    if (min(a, b), max(a, b)) in seen:
                        continue
                    seen.add((min(a, b), max(a, b)))
                    hit = _one(tri[a], tri[b], normal[a], normal[b], near)
                    if hit:
                        area, spots, gap = hit
                        spots = [s + middle for s in spots]
                        who = int(keep[a]), int(keep[b])
                        found.append((*who, area, spots, gap, normal[a]))
        before.append(group)
    return found


def _one(p, q, n, m, near):
    u = np.cross(n, (1, 0, 0) if abs(n[0]) < 0.7 else (0, 1, 0))
    u /= np.linalg.norm(u)
    axes = np.stack([u, np.cross(n, u)], axis=1)
    origin = p[0]
    poly = _clip((p - origin) @ axes, (q - origin) @ axes)
    area, spot = _area(poly)
    if not area:
        return None
    centre = origin + axes @ spot
    gap = float((q[0] - centre) @ m / (n @ m))
    if abs(gap) > near:
        return None
    # the centre, and a point near each corner: something can stand on a part of it
    flat = [spot, *(spot + 0.9 * (poly - spot))]
    return area, [origin + axes @ s + n * max(gap, 0.0) for s in flat], abs(gap)


def shared_planes(tri, piece, near=0.0001, least=1e-4):
    """Pairs of pieces with faces in one plane. `tri` is (n, 3, 3) in metres."""
    piece = np.asarray(piece)
    return _join(overlaps(tri, near), piece, least)


def _join(rows, piece, least):
    pairs = {}
    for i, j, area, (centre, *_), gap, normal in rows:
        key = tuple(sorted((int(piece[i]), int(piece[j]))))
        pairs.setdefault(key, []).append((area, centre, gap, normal))
    out = []
    for (a, b), hits in pairs.items():
        area = sum(h[0] for h in hits)
        if area >= least:
            centre = sum(h[0] * h[1] for h in hits) / area
            best = max(hits, key=lambda h: h[0])
            gap = min(h[2] for h in hits)
            out.append(Shared(a, b, area, tuple(centre.tolist()), gap, tuple(best[3].tolist())))
    return sorted(out, key=lambda s: -s.area)


def as_rendered(bpy):
    """Show in the viewport what the render shows: Python can only ask for the viewport."""
    for ob in bpy.data.objects:
        ob.hide_viewport = ob.hide_render
        ob.show_instancer_for_viewport = ob.show_instancer_for_render
        for modifier in ob.modifiers:
            modifier.show_viewport = modifier.show_render
    for collection in bpy.data.collections:
        collection.hide_viewport = collection.hide_render
    todo = [bpy.context.view_layer.layer_collection]
    while todo:
        layer = todo.pop()
        layer.hide_viewport = False
        todo += layer.children
    for ob in bpy.context.view_layer.objects:
        ob.hide_set(False)
    bpy.context.view_layer.update()


def read(path):
    """Triangles in world metres, the piece of each one, and the names of the pieces."""
    import bpy

    if path.suffix.lower() == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
    as_rendered(bpy)
    tris, pieces, names = [], [], []
    # A curve or a text comes twice: as itself, and as the mesh that Blender made from it. Only
    # that mesh is read. The evaluated mesh is only borrowed: to free that of a copy breaks Blender.
    for item in bpy.context.evaluated_depsgraph_get().object_instances:
        ob, mesh = item.object, item.object.data
        if not item.show_self or ob.type != "MESH" or not ob.visible_camera:
            continue
        if not len(mesh.polygons):
            continue
        mesh.calc_loop_triangles()
        points = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", points)
        index = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get("vertices", index)
        m = np.array(item.matrix_world)
        world = points.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        tri = world[index.reshape(-1, 3)]
        if np.linalg.det(m[:3, :3]) < 0:
            tri = tri[:, ::-1]
        tris.append(tri)
        pieces.append(np.full(len(tri), len(names)))
        names.append(ob.name)
    if not tris:
        raise ValueError("no mesh that the render draws")
    return np.concatenate(tris), np.concatenate(pieces), names


def covered(tri):
    """A function that says how a place is seen: "covered", "inside", "open below" or "" (well)."""
    from mathutils import Quaternion, Vector
    from mathutils.bvhtree import BVHTree

    origin = tri.reshape(-1, 3).mean(0)
    points = (tri - origin).reshape(-1, 3)
    tree = BVHTree.FromPolygons(points.tolist(), np.arange(len(points)).reshape(-1, 3).tolist())

    def look(spots, normal):
        n = Vector(normal)
        side = n.orthogonal().normalized()
        ways = [n]  # straight out, and two rings around it
        for lean in (0.7, 1.2):
            for k in range(6):
                around = Quaternion(n, np.pi * k / 3) @ side
                ways.append(n * float(np.cos(lean)) + around * float(np.sin(lean)))
        seen = "covered"
        for spot in spots:
            start = Vector((np.array(spot) - origin).tolist()) + n * 0.0004
            distance = tree.ray_cast(start, n)[3]
            if distance is not None and distance < 0.005:
                continue
            backs = 0  # faces that are seen from behind
            for way in ways:
                face = tree.ray_cast(start, way)[1]
                backs += face is not None and face.dot(way) > 0
            if backs >= 0.8 * len(ways):
                seen = "inside"
            elif n.z < -0.99 and distance is None:
                seen = "open below"
            else:
                return ""
        return seen

    return look


def main(argv):
    parser = argparse.ArgumentParser(
        prog="check_planes.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file", type=Path)
    parser.add_argument("--near", type=float, default=0.0001, help="metres: closer is a fault")
    parser.add_argument("--far", type=float, default=0.0022, help="metres: closer is a note")
    parser.add_argument("--least", type=float, default=1e-4, help="square metres in one plane")
    parser.add_argument("--only", default="", help="only pairs where one name has this text")
    parser.add_argument("--show", type=int, default=30, help="lines to print of each kind")
    args = parser.parse_args(argv)
    if not args.file.is_file():
        print(f"{args.file}: no such file")
        return 2
    try:
        tri, piece, names = read(args.file.resolve())
        rows = overlaps(tri, max(args.near, args.far))
        look = covered(tri) if rows else None
        kinds = {"fault": [], "gap": [], "inside": [], "open below": []}
        for row in rows:
            seen = look(row[3], row[5])
            if seen != "covered":
                kinds[seen or ("fault" if row[4] < args.near else "gap")].append(row)
        found = {k: _join(v, piece, args.least) for k, v in kinds.items()}
    except Exception as error:  # an odd file must not look like a pass
        print(f"{args.file}: the check did not finish: {type(error).__name__}: {error}")
        return 2
    why = {
        "gap": "can flicker in an engine",
        "inside": "inside a closed shape",
        "open below": "both look down",
    }
    total = {}
    for kind, pairs in found.items():
        pairs = [p for p in pairs if args.only.lower() in f"{names[p.a]}\n{names[p.b]}".lower()]
        total[kind] = len(pairs)
        alike = {}  # dust.001 and dust.002, dust.001 and dust.007...: one line is enough
        for p in pairs:
            key = tuple(sorted(re.sub(r"\.\d{3,}$", "", names[k]) for k in (p.a, p.b)))
            alike.setdefault((key, p.a == p.b), []).append(p)
        for group in list(alike.values())[: args.show]:
            p = group[0]
            who = names[p.a] if p.a == p.b else f"{names[p.a]} and {names[p.b]}"
            where = ", ".join(f"{c:.3f}" for c in p.centre)
            text = f"{who}: {p.area:.4f} m2 with {p.gap * 1000:.2f} mm between, around ({where})"
            text += f", and {len(group) - 1} more pairs like it" * (len(group) > 1)
            print(f"SAME_PLANE {text}" if kind == "fault" else f"note: {text}, {why[kind]}")
        if len(alike) > args.show:
            print(f"... and {len(alike) - args.show} more lines: see them with --show")
    notes = sum(total.values()) - total["fault"]
    print(f"{total['fault']} faults, {notes} notes in {args.file.name}: {len(tri)} triangles")
    return int(bool(total["fault"]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]))
