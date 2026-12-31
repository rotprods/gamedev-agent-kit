#!/usr/bin/env python3
"""Measure the streets of a real place: road on the ground, seams between tiles, slopes, buildings.

  blender -b --factory-startup --python-exit-code 2 -P check_streets.py -- place.blend
      --ground REF_terrain --roads ROADS --walks WALKS --buildings HOUSES
  python3 check_streets.py place.blend --ground REF_terrain --roads ROADS    # with bpy installed

Each name is an object, a collection or a pattern with *. Give --ground and at least one of
--roads, --walks and --buildings. Objects with the same osm_id count as one building.

It finds road that floats over or sinks under the ground, T-junctions, cracks, small holes, steps,
triangles turned down, grade and cross slope over a limit, surfaces in the same place, and
buildings that float or are buried. Limits are options, in metres, percent for slopes and square
metres for --hole.

It does NOT check: bridges, tunnels and stairs (leave them out, they are meant to leave the
ground); gaps wider than --gap; holes larger than --hole (a tree pit looks the same); instances
made by nodes; a building whose base follows the slope (only its lowest 5 cm are compared); the
cross slope where the walk has no clear direction, such as a square. A surface steeper than
60 degrees is read as a side face. A face turned down is read as the underside of a slab if its
own object has a top within 3 m above it. It does not know if the heights of the ground are true.

Exit code 0: no fault. 1: faults. 2: wrong use, or it cannot run.
"""

import argparse
import fnmatch
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

WELD = 0.001  # metres: closer than this is the same point
FAR = 2e4  # metres: further out, single precision no longer holds millimetres
LEVEL = 1.0  # metres: further apart in height is another level, not a step
SLAB = 3.0  # metres: a face turned down this near under a top of its object is its underside
DOWN, UP = Vector((0, 0, -1)), Vector((0, 0, 1))
LIMITS = {"float": 0.25, "sink": 0.01, "gap": 0.05, "step": 0.02, "kerb": 0.2, "hole": 0.5,
          "grade": 35.0, "cross": 4.0, "flicker": 0.002, "lift": 0.05, "bury": 3.0,
          "spacing": 0.5}  # fmt: skip


class CannotRunError(Exception):
    pass


def pick(names):
    found = {}
    for name in names:
        group = bpy.data.collections.get(name)
        things = group.all_objects if group else bpy.context.scene.objects
        hits = [
            o for o in things if group or o.name == name or fnmatch.fnmatchcase(o.name, name)
        ]
        copies = [o.name for o in hits if o.instance_type != "NONE"]
        if copies:
            raise CannotRunError(f"{copies[0]} is an instance: make it real, or it is not judged")
        hits = [o for o in hits if o.type in {"MESH", "CURVE", "SURFACE"}]
        if not hits:
            raise CannotRunError(f"no mesh is called '{name}', as object or as collection")
        found.update({o.name: o for o in hits})
    return list(found.values())


def triangles(things, faults):
    """World triangles (n, 3, 3) as rendered, and the object name of each."""
    graph, scale = (
        bpy.context.evaluated_depsgraph_get(),
        bpy.context.scene.unit_settings.scale_length,
    )
    out, names = [], []
    for thing in things:
        shape = thing.evaluated_get(graph)
        mesh = shape.to_mesh()
        mesh.calc_loop_triangles()
        points = [shape.matrix_world @ v.co for v in mesh.vertices]
        turn = -1 if shape.matrix_world.determinant() < 0 else 1  # a mirrored object
        for tri in mesh.loop_triangles:
            corner = [tuple(points[i] * scale) for i in tri.vertices][::turn]
            if np.isfinite(corner).all() and np.abs(corner).max() > FAR:
                raise CannotRunError(
                    f"{thing.name} is over 20 km from the origin: move the place to it"
                )
            if np.isfinite(corner).all():
                out.append(corner)
                names.append(thing.name)
            else:
                faults.add("not a number", math.inf, (0, 0, 0), thing.name)
        if not mesh.loop_triangles:
            print(f"note   {thing.name} has no faces: nothing of it was judged")
        shape.to_mesh_clear()
    return np.array(out, float).reshape(-1, 3, 3), np.array(names)


class Faults:
    """One entry for each kind, object and 2 m square, with the worst size seen there."""

    def __init__(self):
        self.found = {}

    def add(self, kind, size, at, who):
        key = (kind, who, round(at[0] / 2), round(at[1] / 2))
        if key not in self.found or size > self.found[key][0]:
            self.found[key] = (size, tuple(float(v) for v in at), who)


class Tree:
    def __init__(self, points, faces, top):
        self.bvh, self.top = BVHTree.FromPolygons(points, faces), top
        self.ray_cast, self.find_nearest_range = self.bvh.ray_cast, self.bvh.find_nearest_range


def bvh(tris):
    if not len(tris):
        return None
    faces = [(i, i + 1, i + 2) for i in range(0, 3 * len(tris), 3)]
    return Tree(tris.reshape(-1, 3).tolist(), faces, float(tris[..., 2].max()) + 1)


def cast(tree, x, y, z=None, way=DOWN, far=1e5):
    if z is None:  # just above the tree: a ray from very high loses millimetres
        z = tree.top if tree else 0
    hit = tree.ray_cast(Vector((x, y, z)), way, far)[0] if tree else None
    return None if hit is None else hit.z


def samples(tris, spacing):
    """Halve the longest edge until all are short. Returns small triangles and their parent."""
    parent, done, of = np.arange(len(tris)), [], []
    while len(tris):
        length = np.linalg.norm(tris - np.roll(tris, -1, axis=1), axis=2)
        long = length.max(axis=1) > spacing
        done.append(tris[~long])
        of.append(parent[~long])
        tris, parent, length = tris[long], parent[long], length[long]
        order = (length.argmax(axis=1)[:, None] + np.arange(3)) % 3
        a, b, c = np.moveaxis(tris[np.arange(len(tris))[:, None], order], 1, 0)
        mid = (a + b) / 2
        tris = np.concatenate([np.stack([a, mid, c], 1), np.stack([mid, b, c], 1)])
        parent = np.concatenate([parent, parent])
    return np.concatenate(done), np.concatenate(of)


def surfaces(tris, names, faults):
    """Split into the walkable top and the undersides of solid slabs. Sides are left out."""
    cross = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    size = np.linalg.norm(cross, axis=1)
    normal = cross / np.maximum(size, 1e-12)[:, None]
    up, down = (normal[:, 2] > 0.5) & (size > 1e-8), (normal[:, 2] < -0.5) & (size > 1e-8)
    above = {n: bvh(tris[up & (names == n)]) for n in set(names[down])}
    under = np.zeros(len(tris), bool)
    for i in np.flatnonzero(down):
        c = tris[i].mean(axis=0)
        under[i] = cast(above[names[i]], c[0], c[1], c[2] + WELD, UP, SLAB) is not None
        if not under[i]:
            faults.add("turned down", size[i] / 2, c, names[i])
    top = up | (down & ~under)
    normal[down] *= -1
    return top, under, normal


def on_ground(o, tris, names, kinds, ground, low, faults):
    """Float and sink: under every small triangle, and at every ground point below the road."""
    area = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1) / 2
    spacing = max(o.spacing, math.sqrt(area.sum() / 4e5))
    small, of = samples(tris, spacing)
    if spacing > o.spacing:
        print(f"note   large area: sampled every {spacing:.2f} m")
    centres = small.mean(axis=1)
    every = np.concatenate([centres, small.reshape(-1, 3)])
    index = np.concatenate([of, np.repeat(of, 3)])
    _, first = np.unique(np.round(every, 3), axis=0, return_index=True)
    for point, i in zip(every[first].tolist(), index[first]):
        x, y, z = point
        land = cast(ground, x, y)
        if land is None:
            faults.add("no ground under", 0, point, names[i])
            continue
        inner = tris[i].mean(axis=0)  # a ray right on the rim of a slab can slip past it
        nx, ny = x + (inner[0] - x) * 1e-4, y + (inner[1] - y) * 1e-4
        bottom = cast(low.get(names[i]), nx, ny, z - WELD, DOWN, LEVEL)
        high = (z if bottom is None else bottom) - land
        limit = o.float + (o.kerb if kinds[i] == "walk" else 0)
        if high > limit:
            faults.add("float over the ground", high, point, names[i])
        if land - z > o.sink:
            faults.add("sinks under the ground", land - z, point, names[i])
    return small, of, spacing


def flicker(o, small, of, tris, normal, names, ground_tris, faults):
    """Small triangles that lie on another surface, road or ground."""
    both = np.concatenate([tris, ground_tris])
    n = np.cross(both[:, 1] - both[:, 0], both[:, 2] - both[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    tree, shared = bvh(both), {}
    areas = np.linalg.norm(np.cross(small[:, 1] - small[:, 0], small[:, 2] - small[:, 0]), axis=1)
    for point, i, area in zip(small.mean(axis=1), of, areas / 2):
        for _, _, j, _ in tree.find_nearest_range(Vector(point), o.flicker):
            a, b, c = both[j][:, :2]
            turn = np.array([cross2(b - a, point[:2] - a), cross2(c - b, point[:2] - b),
                             cross2(a - c, point[:2] - c)])  # fmt: skip
            inside = (turn >= -1e-9).all() or (turn <= 1e-9).all()
            if j != i and inside and abs(n[j] @ normal[i]) > 0.9:
                other = names[j] if j < len(tris) else "the ground"
                key = (names[i], other, round(point[0] / 2), round(point[1] / 2))
                shared[key] = (shared.get(key, (0, point))[0] + area, point)
                break
    for (who, other, *_), (area, point) in shared.items():
        if area >= 0.02:
            faults.add("two surfaces in the same place", area, point, f"{who} and {other}")


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def welded(tris):
    points = tris.reshape(-1, 3)
    near = KDTree(len(points))
    for i, p in enumerate(points):
        near.insert(p, i)
    near.balance()
    ids = np.full(len(points), -1)
    for i, p in enumerate(points):
        if ids[i] < 0:
            for _, j, _ in near.find_range(p, WELD):
                ids[j] = i if ids[j] < 0 else ids[j]
    return points, ids.reshape(-1, 3)


def border(ids):
    """Edges that only one triangle uses, with that triangle."""
    used = {}
    for i, (a, b, c) in enumerate(ids.tolist()):
        for edge in ((a, b), (b, c), (c, a)):
            used.setdefault(tuple(sorted(edge)), []).append(i)
    return {e: t[0] for e, t in used.items() if len(t) == 1 and e[0] != e[1]}


def covered(tree, a, b):
    """Is anything between two points? Also looks beside the line, which may run along a border."""
    side = np.array([a[1] - b[1], b[0] - a[0]]) * WELD * 0.8 / np.linalg.norm(a - b)
    return any(cast(tree, *((a + b) / 2 + side * k)) is not None for k in (0, 1, -1))


def seams(o, points, edges, names, kinds, everything, faults):
    links, cells, of_kind, size = {}, {}, {}, max(0.25, 2 * o.gap)
    for (a, b), t in edges.items():
        for v, w in ((a, b), (b, a)):
            links.setdefault(v, []).append(w)
            of_kind.setdefault(v, set()).add(kinds[t])
        start, line = points[a][:2], points[b][:2] - points[a][:2]
        count = max(1, math.ceil(np.linalg.norm(line) / (4 * size)))
        cuts = start + line * (np.arange(count + 1) / count)[:, None]
        near = set()  # in short pieces: the box round a long slanted edge is mostly empty
        for p, q in zip(cuts, cuts[1:]):
            lo = np.floor((np.minimum(p, q) - o.gap) / size).astype(int)
            hi = np.floor((np.maximum(p, q) + o.gap) / size).astype(int)
            near |= {(x, y) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1)}
        for cell in near:
            cells.setdefault(cell, []).append((a, b))
    for v in links:
        p = points[v]
        along, queue = {v: 0.0}, [v]  # the border next to v is near it, and is not a seam
        for u in queue:
            for w in links[u]:
                d = along[u] + np.linalg.norm(points[w] - points[u])
                if d < 3 * o.gap and d < along.get(w, math.inf):
                    along[w] = d
                    queue.append(w)
        for a, b in cells.get(tuple(np.floor(p[:2] / size).astype(int)), []):
            if a in along or b in along:
                continue
            line = points[b] - points[a]
            flat = line[:2] @ line[:2]
            t = min(max((p[:2] - points[a][:2]) @ line[:2] / flat, 0), 1) if flat else 0
            foot = points[a] + t * line
            apart, rise = np.linalg.norm(p[:2] - foot[:2]), abs(p[2] - foot[2])
            if apart > o.gap or rise > LEVEL:
                continue
            tri = edges[a, b]
            who, mixed = names[tri], kinds[tri] not in of_kind[v]
            if rise > (o.kerb if mixed else o.step):
                faults.add("step in height", rise, p, who)
            elif apart <= WELD:
                if mixed and rise > WELD:
                    continue  # the two sides of a kerb, however each one is cut
                inner = min(t, 1 - t) * math.sqrt(flat) > WELD
                if inner or rise > WELD:
                    faults.add("T-junction or open seam", rise, p, who)
            elif not covered(everything, p[:2], foot[:2]):
                faults.add("crack between surfaces", apart, p, who)


def holes(o, points, edges, names, tree, faults):
    links = {}
    for (a, b), t in edges.items():
        links.setdefault(a, []).append((b, t))
        links.setdefault(b, []).append((a, t))
    seen = set()
    for start in links:
        loop, v, last = [], start, None
        while v not in seen and len(links[v]) == 2:
            seen.add(v)
            loop.append(v)
            step = links[v][0][0] if links[v][0][0] != last else links[v][1][0]
            last, v = v, step
        if v != start or len(loop) < 3:
            continue
        ring = points[loop]
        flat = ring[:, :2] - ring[0, :2]
        area = abs(sum(cross2(a, b) for a, b in zip(flat, np.roll(flat, -1, axis=0)))) / 2
        centre = ring.mean(axis=0)
        if area < o.hole and cast(tree, centre[0], centre[1]) is None:
            faults.add("hole", area, centre, names[links[start][0][1]])


def slopes(o, tris, normal, names, kinds, edges, points, faults):
    """Grade of roads. Of walks, the part along the walk and the part across it."""
    marks, ways = [], []
    for (a, b), t in edges.items():
        line = points[b] - points[a]
        length = np.linalg.norm(line[:2])
        if kinds[t] == "walk" and length:
            count = math.ceil(length / 0.25)
            turn = 2 * math.atan2(line[1], line[0])  # doubled: both sides of a walk then add
            for k in range(count):
                marks.append(points[a] + line * (k + 0.5) / count)
                ways.append(complex(math.cos(turn), math.sin(turn)) * length / count)
    near = KDTree(len(marks))
    for i, p in enumerate(marks):
        near.insert((p[0], p[1], 0), i)
    near.balance()
    unjudged = 0
    for tri, n, who, kind in zip(tris, normal, names, kinds):
        sides = np.linalg.norm(tri - np.roll(tri, -1, axis=0), axis=1)
        area = np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) / 2
        if 2 * area / sides.max() < 0.01:
            continue  # a sliver has no slope worth reading
        slope = -n[:2] / n[2] * 100
        centre = tri.mean(axis=0)
        grade = np.linalg.norm(slope)
        if kind == "walk":
            hits = near.find_range((centre[0], centre[1], 0), 5.0)
            total = sum(ways[i] for _, i, _ in hits)
            if not hits or abs(total) < 0.4 * sum(abs(ways[i]) for _, i, _ in hits):
                unjudged += 1
            else:
                angle = math.atan2(total.imag, total.real) / 2
                way = np.array([math.cos(angle), math.sin(angle)])
                grade, tilt = abs(slope @ way), abs(cross2(way, slope))
                if tilt > o.cross:
                    faults.add("cross slope of a walk", tilt, centre, who)
        if grade > o.grade:
            faults.add("grade", grade, centre, who)
    if unjudged:
        print(f"note   cross slope not judged on {unjudged} triangles with no clear direction")


def buildings(o, things, ground, faults):
    groups = {}
    for thing in things:
        groups.setdefault(str(thing.get("osm_id", thing.name)), []).append(thing)
    for name, parts in groups.items():
        tris, _ = triangles(parts, faults)
        if not len(tris):
            raise CannotRunError(f"building {name} has no faces")
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        walls = tris[np.abs(n[:, 2]) < 0.7 * np.linalg.norm(n, axis=1)]
        walls = walls if len(walls) else tris
        low, high = tris[..., 2].min(), tris[..., 2].max()
        for tri in walls:
            for a, b in zip(tri, np.roll(tri, -1, axis=0)):
                count = max(1, math.ceil(np.linalg.norm(b - a) / o.spacing))
                for k in range(count + 1):
                    p = a + (b - a) * k / count
                    if p[2] > low + 0.05:
                        continue
                    land = cast(ground, p[0], p[1])
                    if land is None:
                        faults.add("no ground under", 0, p, name)
                    elif p[2] - land > o.lift:
                        faults.add("building floats", p[2] - land, p, name)
                    elif land - p[2] > min(o.bury, (high - low) / 2):
                        faults.add("ground buries a building", land - p[2], p, name)


def check(o):
    faults = Faults()
    taken = {}
    for role in ("ground", "roads", "walks", "buildings"):
        for thing in pick(getattr(o, role)):
            if taken.setdefault(thing.name, role) != role:
                raise CannotRunError(f"{thing.name} is in --{taken[thing.name]} and in --{role}")
    ground_tris, _ = triangles(pick(o.ground), faults)
    ground = bvh(ground_tris)
    if ground is None:
        raise CannotRunError("the ground has no faces")
    parts = [(k, pick(v)) for k, v in (("road", o.roads), ("walk", o.walks)) if v]
    if parts:
        got = [(*triangles(things, faults), kind) for kind, things in parts]
        tris = np.concatenate([g[0] for g in got])
        names = np.concatenate([g[1] for g in got])
        kinds = np.concatenate([[g[2]] * len(g[0]) for g in got])
        top, under, normal = surfaces(tris, names, faults) if len(tris) else (np.array([]),) * 3
        for kind in ("road", "walk"):
            if (kind == "road" and o.roads) or (kind == "walk" and o.walks):
                if not len(tris) or not (top & (kinds == kind)).any():
                    raise CannotRunError(f"no {kind} surface to judge (only side faces, or none)")
        low = {n: bvh(tris[under & (names == n)]) for n in set(names[under])}
        everything = bvh(tris)
        tris, names, kinds, normal = tris[top], names[top], kinds[top], normal[top]
        small, of, _ = on_ground(o, tris, names, kinds, ground, low, faults)
        tree = bvh(tris)
        for x, y, z in np.unique(ground_tris.reshape(-1, 3), axis=0).tolist():
            hit = tree.ray_cast(Vector((x, y, tree.top)), DOWN)
            if hit[0] is not None and z - hit[0].z > o.sink:
                faults.add("sinks under the ground", z - hit[0].z, (x, y, hit[0].z), names[hit[2]])
        flicker(o, small, of, tris, normal, names, ground_tris, faults)
        points, ids = welded(tris)
        edges = border(ids)
        seams(o, points, edges, names, kinds, everything, faults)
        holes(o, points, edges, names, tree, faults)
        slopes(o, tris, normal, names, kinds, edges, points, faults)
    if o.buildings:
        buildings(o, pick(o.buildings), ground, faults)
    return faults


def report(faults, show):
    by_kind = {}
    for (kind, *_), entry in faults.found.items():
        by_kind.setdefault(kind, []).append(entry)
    for kind, entries in sorted(by_kind.items()):
        print(f"ERROR  {kind}: {len(entries)} places, the worst:")
        unit = "%" if kind in ("grade", "cross slope of a walk") else "m"
        unit = "m2" if kind in ("hole", "turned down", "two surfaces in the same place") else unit
        for size, at, who in sorted(entries, key=lambda e: -e[0])[:show]:
            print(f"         ({at[0]:.1f}, {at[1]:.1f}, {at[2]:.2f}) {size:.3f} {unit}  {who}")
    print(f"FAIL - {len(by_kind)} kinds of fault" if by_kind else "PASS - no fault found")
    return int(bool(by_kind))


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("blend")
    parser.add_argument("--ground", nargs="+", required=True)
    for name in ("roads", "walks", "buildings"):
        parser.add_argument(f"--{name}", nargs="+", default=[])
    for name, value in LIMITS.items():
        parser.add_argument(f"--{name}", type=float, default=value, help=f"default {value}")
    parser.add_argument("--show", type=int, default=3, help="places shown for each kind")
    o = parser.parse_args(argv)
    try:
        if not (o.roads or o.walks or o.buildings):
            raise CannotRunError("give --roads, --walks or --buildings")
        if not all(math.isfinite(getattr(o, n)) and getattr(o, n) >= 0 for n in LIMITS):
            raise CannotRunError("a limit is not a number of 0 or more")
        if not 0.02 <= o.spacing <= 2 or o.gap > 1:
            raise CannotRunError("--spacing is from 0.02 to 2 and --gap at most 1")
        if not Path(o.blend).is_file():
            raise CannotRunError(f"{o.blend}: no such file")
        bpy.ops.wm.open_mainfile(filepath=str(Path(o.blend).resolve()), use_scripts=False)
        faults = check(o)
    except Exception as error:  # a broken file must give a message and never a pass
        print(f"Cannot run: {error}" if str(error) else f"Cannot run: {type(error).__name__}")
        return 2
    return report(faults, o.show)


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
