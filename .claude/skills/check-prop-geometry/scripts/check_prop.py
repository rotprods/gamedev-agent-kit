"""Check an exported prop against known answers, in Blender.

  blender -b --factory-startup --python-exit-code 1 -P check_prop.py -- prop.glb \\
    --size 4 2 0.4 --volume 2.576 --pieces 1 --holes 5
  blender -b --factory-startup --python-exit-code 1 -P check_prop.py -- result.glb \\
    --op cut --inputs part.glb tool.glb
  blender -b --factory-startup --python-exit-code 1 -P check_prop.py -- --selftest

With the Python module bpy: python check_prop.py -- prop.glb --size 4 2 0.4

Size is X Y Z in metres in Blender (Z up). Every value you leave out is printed, not checked.
Volume is the sum of the closed pieces: pieces that overlap are counted twice.
--op compares the result of one boolean with what went in: it needs no numbers from the brief.
Exit code: 0 passes, 1 fails, 2 wrong command or file, 3 nothing failed but a check did not finish.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy  # isort: skip  (the modules bmesh and mathutils exist only after this)
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

MAX_TRIS = 200_000
PLACES = 12  # where two pieces touch, how many places are looked at
TURN = np.linalg.qr(np.array([[0.36, 0.48, -0.8], [-0.71, 0.61, 0.13], [0.55, 0.52, 0.65]]))[0]
TURN = TURN * np.linalg.det(TURN)
# Directions with no zero and no equal numbers, so that they do not run along the faces.
AROUND = [
    (x * a, y * b, z * c)
    for x in (-1, 1)
    for y in (-1, 1)
    for z in (-1, 1)
    for a, b, c in ((0.51, 0.62, 0.59), (0.93, 0.21, 0.29), (0.23, 0.94, 0.27), (0.28, 0.22, 0.92))
]


def place(co):
    return "({:.3f}, {:.3f}, {:.3f})".format(*co)


def middle(edge):
    return place((edge.verts[0].co + edge.verts[1].co) / 2)


def split_pieces(bm):
    """The vertices of each connected piece."""
    left, pieces = set(bm.verts), []
    while left:
        piece = [left.pop()]
        for vert in piece:  # the list grows while it is read
            for edge in vert.link_edges:
                other = edge.other_vert(vert)
                if other in left:
                    left.remove(other)
                    piece.append(other)
        pieces.append(piece)
    return pieces


def triangles(bm, pieces, broken):
    """Corners, triangles, the piece of each corner and which pieces are closed, as arrays."""
    bm.verts.index_update()
    piece_of = np.zeros(len(bm.verts), int)
    for n, piece in enumerate(pieces):
        piece_of[[v.index for v in piece]] = n
    co = np.array([v.co[:] for v in bm.verts], float)
    tris = [[corner.vert.index for corner in tri] for tri in bm.calc_loop_triangles()]
    closed = np.array([broken.isdisjoint(piece) for piece in pieces])
    return co, np.array(tris), piece_of, closed


class Solid:
    """A closed piece that can say how many times it goes round a point."""

    def __init__(self, corners):
        self.origin, self.tree = corners[0, 0], None
        self.corners = corners - self.origin
        # Turned, so that the line that goes up from a point does not run along the faces.
        self.turned = self.corners @ TURN.T
        self.low, self.high = self.turned[..., :2].min(1), self.turned[..., :2].max(1)

    def rounds(self, points):
        """1 inside, 0 outside, 2 if it folds: the faces above each point, by where they look."""
        points = (points - self.origin) @ TURN.T
        near = (self.low <= points[:, :2].max(0)).all(1) & (self.high >= points[:, :2].min(0)).all(
            1
        )
        a, b, c = (self.turned[near, n] for n in range(3))
        flat = points[:, None, :2]
        side = []
        for u, v in ((b, c), (c, a), (a, b)):
            way, to = (v - u)[None, :, :2], flat - u[None, :, :2]
            side.append(way[..., 0] * to[..., 1] - way[..., 1] * to[..., 0])
        side = np.array(side)
        over = (side > 0).all(0).astype(int) - (side < 0).all(0)
        total = side.sum(0)
        up = (side[0] * a[:, 2] + side[1] * b[:, 2] + side[2] * c[:, 2]) / np.where(total, total, 1)
        return np.where(up > points[:, 2:], over, 0).sum(1)

    def deeper(self, points, tol):
        """Which points are further than tol from the surface."""
        if self.tree is None:
            faces = np.arange(len(self.corners) * 3).reshape(-1, 3)
            self.tree = BVHTree.FromPolygons(self.corners.reshape(-1, 3).tolist(), faces.tolist())
        nearest = [self.tree.find_nearest(p)[3] for p in (points - self.origin).tolist()]
        return np.array(nearest) > tol


def shared_line(one, two, normal_one, normal_two, tol):
    """Middle and length of the line where the planes of two triangles meet inside both."""
    along = np.cross(normal_one, normal_two)
    slope = np.linalg.norm(along, axis=1)
    along /= np.maximum(slope, 1e-300)[:, None]
    ends = []
    for tri, plane, other in ((one, two, normal_two), (two, one, normal_one)):
        d = ((tri - plane[:, :1]) * other[:, None]).sum(2)
        d[np.abs(d) <= tol[:, None]] = 0
        spots, there = [tri], [d == 0]
        for k in range(3):
            p, q, dp, dq = tri[:, k], tri[:, k - 2], d[:, k], d[:, k - 2]
            cut = dp * dq < 0
            spots.append((p + (q - p) * (dp / np.where(cut, dp - dq, 1))[:, None])[:, None])
            there.append(cut[:, None])
        spots, there = np.concatenate(spots, 1), np.concatenate(there, 1)
        t = (spots * along[:, None]).sum(2)
        ends.append((np.where(there, t, np.inf).min(1), np.where(there, t, -np.inf).max(1)))
        if len(ends) == 1:
            start = np.arange(len(t)), there.argmax(1)
            base, base_t = spots[start], t[start]
    low, high = np.maximum(ends[0][0], ends[1][0]), np.minimum(ends[0][1], ends[1][1])
    real = np.isfinite(low) & np.isfinite(high) & (slope > 1e-4)
    low, high = np.where(real, low, 0), np.where(real, high, 0)
    return base + ((low + high) / 2 - base_t)[:, None] * along, high - low


def goes_in(one, two, normals, at, length, tol):
    """Whether two closed surfaces that meet on a line share volume there, or only touch.

    With the same piece twice, whether it folds over itself.
    """
    ways = np.array([*AROUND, -normals.sum(0)])
    ways /= np.maximum(np.linalg.norm(ways, axis=1), 1e-300)[:, None]
    points = np.concatenate([at + ways * max(length * step, 10 * tol) for step in (0.05, 0.002)])
    rounds = one.rounds(points)
    if one is two:
        points = points[(rounds > 1) | (rounds < 0)]
    else:
        points = points[(rounds > 0) & (two.rounds(points) > 0)]
    return len(points) > 0 and bool((one.deeper(points, tol) & two.deeper(points, tol)).any())


def crossings(meshes):
    """Pairs of triangles where an edge of one goes through the other.

    Takes the arrays of each part. Returns (part, first place, pairs) for the pairs inside one
    piece, and the same for the pairs between pieces. Faces that only touch, or that lie in the
    same plane, are not reported. An edge that meets the other triangle exactly on its border can
    be either thing: there, closed pieces are asked if a point close by is inside both.
    """
    corners = np.cumsum([0] + [len(m[0]) for m in meshes])
    counts = np.cumsum([0] + [m[2].max() + 1 for m in meshes])
    co = np.concatenate([m[0] for m in meshes])
    tris = np.concatenate([m[1] + n for m, n in zip(meshes, corners[:-1], strict=True)])
    piece_of = np.concatenate([m[2] + n for m, n in zip(meshes, counts[:-1], strict=True)])
    part_of = np.repeat(np.arange(len(meshes)), [len(m[1]) for m in meshes])
    closed = np.concatenate([m[3] for m in meshes])
    slack = np.array([max(*precision(m[0])) for m in meshes])[part_of]
    tree = BVHTree.FromPolygons(co.tolist(), tris.tolist(), all_triangles=True)
    pairs = np.array(tree.overlap(tree), dtype=np.int64).reshape(-1, 2)
    # Both orders stay: the edges of a against b, and then those of b against a.
    pairs = pairs[pairs[:, 0] != pairs[:, 1]]
    first, second = tris[pairs[:, 0]], tris[pairs[:, 1]]
    # Two triangles with a common edge cannot cross.
    apart = (first[:, :, None] == second[:, None, :]).sum((1, 2)) < 2
    pairs, first, second = pairs[apart], first[apart], second[apart]
    tol = slack[pairs].max(1)
    a, b, c = (co[second[:, k]] for k in range(3))
    normal = np.cross(b - a, c - a)
    size = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(size, 1e-300)[:, None]
    hit, where = np.zeros(len(pairs), bool), np.zeros((len(pairs), 3))
    for k in range(3):
        p, q = co[first[:, k]], co[first[:, (k + 1) % 3]]
        dp, dq = ((p - a) * normal).sum(1), ((q - a) * normal).sum(1)
        through = (np.minimum(dp, dq) < -tol) & (np.maximum(dp, dq) > tol) & (size > 0)
        x = p + (q - p) * (dp / np.where(through, dp - dq, 1))[:, None]
        for u, v in ((a, b), (b, c), (c, a)):
            through &= (np.cross(v - u, x - u) * normal).sum(1) > np.maximum(
                tol * np.linalg.norm(v - u, axis=1), 1e-6 * size
            )
        new = through & ~hit
        hit |= new
        where[new] = x[new]
    ours, theirs = piece_of[first[:, 0]], piece_of[second[:, 0]]
    same = ours == theirs
    doubt = ~hit & closed[ours] & closed[theirs] & (pairs[:, 0] < pairs[:, 1])
    known = set(zip(ours[hit].tolist(), theirs[hit].tolist(), strict=True))
    rows = np.flatnonzero(doubt)
    solid = {}
    if len(rows):
        one, two = co[first[rows]], co[second[rows]]
        normals = [np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) for t in (one, two)]
        normals = [n / np.maximum(np.linalg.norm(n, axis=1), 1e-300)[:, None] for n in normals]
        at, length = shared_line(one, two, *normals, tol[rows])
        groups = {}
        for k in np.flatnonzero(length > 200 * tol[rows]).tolist():
            groups.setdefault((int(ours[rows[k]]), int(theirs[rows[k]])), []).append(k)
        for (i, j), places in groups.items():
            if (i, j) in known or (j, i) in known:
                continue
            for n in (i, j):
                if n not in solid:
                    solid[n] = Solid(co[tris[piece_of[tris[:, 0]] == n]])
            few = np.unique(np.linspace(0, len(places) - 1, PLACES).round().astype(int))
            for k in (places[n] for n in few):
                around = np.array([normals[0][k], normals[1][k]])
                if goes_in(solid[i], solid[j], around, at[k], length[k], tol[rows[k]]):
                    hit[rows[k]], where[rows[k]] = True, at[k]
                    known.add((i, j))
                    break

    def found(mask):
        out = []
        for part in np.unique(part_of[pairs[mask, 0]]).tolist():
            here = mask & (part_of[pairs[:, 0]] == part)
            unique = {(min(x), max(x)) for x in pairs[here].tolist()}
            out.append((part, where[here][0].tolist(), unique))
        return out

    return found(hit & same), found(hit & ~same)


def precision(co):
    """Smallest depth that can be seen, for the size of the part and for its place."""
    return 1e-6 * np.linalg.norm(np.ptp(co, axis=0)), 1e-6 * np.abs(co).max()


def solids(name, pieces, broken):
    """Name, volume, box and least volume that means something, of each closed piece.

    Leaves out those that touch a broken edge.
    """
    out = []
    for n, piece in enumerate(pieces, 1):
        if not broken.isdisjoint(piece):
            continue
        origin, volume, area = piece[0].co, 0.0, 0.0
        for face in {f for v in piece for f in v.link_faces}:
            c = [v.co - origin for v in face.verts]
            area += face.calc_area()
            volume += sum(c[0].dot(c[k].cross(c[k + 1])) for k in range(1, len(c) - 1)) / 6
        low, high = ([f(v.co[i] for v in piece) for i in range(3)] for f in (min, max))
        least = area * max(precision(np.array([low, high])))  # a flat leaf with two sides has less
        out.append((f"{name}: piece {n} of {len(pieces)}", volume, low, high, least))
    return out


def inside_out(pieces):
    """Faults of the pieces whose faces point inwards. A cavity in a larger piece is legal."""
    return [
        f"INVERTED {name} has its faces pointing inwards, near {place(low)}"
        for name, volume, low, high, least in pieces
        if volume < -least
        and not any(
            v > -volume and all(a[i] <= low[i] and high[i] <= b[i] for i in range(3))
            for _, v, a, b, _ in pieces
        )
    ]


def cross_faults(parts, max_tris):
    """Faults, notes and unfinished checks about surfaces that cross, for the whole file."""
    faults, notes, unsure = [], [], []
    parts = [(p["name"], p["mesh"]) for p in parts if p["mesh"]]
    for name, (co, *_) in parts:
        size, far = precision(co)
        if far > 1000 * size:
            unsure.append(
                f"UNVERIFIED {name}: too far from the origin to see crossings of less than "
                f"{far:.2g} m"
            )
    groups = [parts] if parts else []
    if sum(len(mesh[1]) for _, mesh in parts) > max_tris:
        groups = [[p] for p in parts if len(p[1][1]) <= max_tris]
        unsure.append(f"UNVERIFIED: more than {max_tris} triangles, crossings not tested in full")
    for group in groups:
        own, between = crossings([mesh for _, mesh in group])
        for part, at, pairs in own:
            faults.append(
                f"SELF_CROSS {group[part][0]}: {len(pairs)} pairs of triangles cross, "
                f"first at {place(at)}"
            )
        if between:
            count = len(set().union(*(pairs for _, _, pairs in between)))
            notes.append(
                f"note OVERLAP {group[between[0][0]][0]}: {count} pairs of triangles cross between "
                f"pieces, first at {place(between[0][1])}: the common volume counts twice"
            )
    return faults, notes, unsure


def measure_part(bm, name):
    """Numbers and faults of one mesh."""
    # glTF splits vertices at hard edges and UV seams: join them again before counting. Only
    # inside one part, because two parts that touch are still two.
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    faults = []
    nan = sum(not all(math.isfinite(c) for c in v.co) for v in bm.verts)
    if nan:
        faults.append(f"NAN {name}: {nan} vertices have a position that is not a number")
    bad = [e for e in bm.edges if len(e.link_faces) != 2]
    turned = [e for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous]
    if turned:
        faults.append(
            f"WINDING {name}: {len(turned)} edges join faces that point opposite ways, "
            f"first at {middle(turned[0])}"
        )
    known = set(bad)
    pinch = [
        v
        for v in bm.verts
        if v.link_faces and not v.is_manifold and not known.intersection(v.link_edges)
    ]
    if pinch:
        faults.append(
            f"PINCH {name}: {len(pinch)} vertices join bodies at a single point, "
            f"first at {place(pinch[0].co)}"
        )
    pieces = split_pieces(bm)
    broken = {v for e in bad + turned for v in e.verts}
    euler = len(bm.verts) - len(bm.edges) + len(bm.faces)
    return {
        "corners": [v.co.copy() for v in bm.verts],
        "volume": bm.calc_volume(signed=True),
        "pieces": len(pieces),
        "holes": (2 * len(pieces) - euler) // 2,
        "bad_edges": len(bad),
        "first_bad": [middle(bad[0])] if bad else [],
        "faults": faults,
        "name": name,
        "solids": [] if nan else solids(name, pieces, broken),
        "mesh": triangles(bm, pieces, broken) if bm.faces and not nan else None,
    }


def measure(objects, max_tris=MAX_TRIS):
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    for ob in objects:
        evaluated = ob.evaluated_get(graph)
        bm = bmesh.new()
        bm.from_mesh(evaluated.to_mesh())
        evaluated.to_mesh_clear()
        bm.transform(ob.matrix_world)
        if ob.matrix_world.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        parts.append(measure_part(bm, ob.name))
        bm.free()
    out = {key: sum(p[key] for p in parts) for key in ("volume", "pieces", "holes", "bad_edges")}
    for key in ("corners", "first_bad", "faults", "solids"):
        out[key] = [x for p in parts for x in p[key]]
    out["faults"] += inside_out(out.pop("solids"))
    crossed, out["notes"], out["unsure"] = cross_faults(parts, max_tris)
    out["faults"] += crossed
    out["parts"] = len(objects)
    if out["bad_edges"]:
        out["holes"] = None  # the sum is only true for closed pieces
    axes = list(zip(*out.pop("corners"), strict=True)) or [(0, 0)] * 3
    out["low"], out["high"] = [min(axis) for axis in axes], [max(axis) for axis in axes]
    out["size"] = tuple(b - a for a, b in zip(out["low"], out["high"], strict=True))
    return out


def compare(got, want):
    bad = [
        x for x in got["faults"] if not (want.crossing and x.startswith(("SELF_CROSS", "PINCH")))
    ]
    # 1 mm is too loose for a small bolt.
    tol = min(0.001, 0.001 * math.hypot(*got["size"])) if want.tol is None else want.tol
    for axis, real, asked in zip("XYZ", got["size"], want.size or got["size"], strict=True):
        if abs(real - asked) > tol:
            bad.append(f"size {axis} is {real:.5f}, expected {asked:.5f} within {tol:.2g}")
    if want.volume is not None and abs(got["volume"] - want.volume) > abs(want.volume) * want.vtol:
        bad.append(f"volume is {got['volume']:.6g}, expected {want.volume:.6g}")
    for key in ("pieces", "holes", "parts"):
        asked = getattr(want, key)
        if asked is not None and got[key] != asked:
            bad.append(f"{key} is {got[key]}, expected {asked}")
    if got["bad_edges"] and not want.open:
        bad.append(
            f"{got['bad_edges']} edges are open or shared by more than two faces, "
            f"first at {got['first_bad'][0]}"
        )
    if not got["bad_edges"] and not want.open and got["volume"] <= 0:
        bad.append("volume is not positive: faces point inwards")
    return bad


def compare_op(op, got, a, b):
    """The result of one boolean against its inputs. All three come from measure()."""
    bad = []
    for name, part in (("a", a), ("b", b)):  # a broken input makes a good boolean look guilty
        if part["faults"]:
            bad.append(f"INPUT {name}: {part['faults'][0]}")
        elif part["bad_edges"] or part["volume"] <= 0:
            bad.append(f"INPUT {name}: open edges or no positive volume")
        elif part["notes"]:
            bad.append(f"INPUT {name}: its pieces overlap, so its volume is not reliable")
    if bad:
        return bad
    if got["bad_edges"]:
        return [f"OPEN_RESULT: {got['bad_edges']} bad edges, first at {got['first_bad'][0]}"]
    if got["notes"]:
        return [f"OVERLAP_RESULT: pieces of the result cross, so this is not a finished {op}"]
    va, vb, volume = a["volume"], b["volume"], got["volume"]
    tol = 1e-4 * (va + vb)
    low, high = a["low"], a["high"]
    if op == "union":
        if not max(va, vb) - tol <= volume <= va + vb + tol:
            bad.append(f"UNION_VOLUME: {volume:.6g}, must be {max(va, vb):.6g} to {va + vb:.6g}")
        low = [min(x) for x in zip(low, b["low"], strict=True)]
        high = [max(x) for x in zip(high, b["high"], strict=True)]
    elif volume > va + tol:
        bad.append(f"CUT_GREW: {volume:.6g}, more than the {va:.6g} before")
    elif volume >= va * (1 - 1e-6):
        apart = any(high[i] <= b["low"][i] or b["high"][i] <= low[i] for i in range(3))
        why = "the tool is outside the part" if apart else "although the two boxes overlap"
        bad.append(f"CUT_NOOP: nothing was cut, {why}")
    elif volume < va - vb - tol:
        bad.append(f"CUT_LOST: {volume:.6g}, less than the {va - vb:.6g} that the tool can leave")
    slack = 1e-5 * math.dist(low, high)
    for i, axis in enumerate("XYZ"):
        grew = max(low[i] - got["low"][i], got["high"][i] - high[i])
        lost = max(got["low"][i] - low[i], high[i] - got["high"][i])
        if grew > slack:
            bad.append(f"BOX_GREW: {grew:.5f} m outside its inputs on {axis}")
        if op == "union" and lost > slack:
            bad.append(f"BOX_LOST: {lost:.5f} m of an input is missing on {axis}")
    return bad


def load(path):
    path = Path(path)
    kind = path.suffix.lower()
    if not path.is_file() or kind not in (".blend", ".glb", ".gltf", ".fbx", ".obj"):
        print(f"cannot read {path}: it must be a .glb, .gltf, .fbx, .obj or .blend that exists")
        sys.exit(2)
    try:
        if kind == ".blend":
            bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            if kind == ".fbx":
                bpy.ops.import_scene.fbx(filepath=str(path))
            elif kind == ".obj":
                bpy.ops.wm.obj_import(filepath=str(path))
            else:
                bpy.ops.import_scene.gltf(filepath=str(path))
    except RuntimeError as error:
        print(f"cannot read {path}: {error}")
        sys.exit(2)
    bpy.context.view_layer.update()
    return [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]


def parser():
    p = argparse.ArgumentParser(prog="check_prop.py")
    p.add_argument("file", nargs="?")
    p.add_argument("--size", nargs=3, type=float, metavar=("X", "Y", "Z"), help="metres")
    p.add_argument("--volume", type=float, help="cubic metres")
    p.add_argument("--pieces", type=int, help="closed shells that do not touch")
    p.add_argument("--holes", type=int, help="holes that go through the solid")
    p.add_argument("--parts", type=int, help="mesh objects in the file")
    p.add_argument(
        "--tol",
        type=float,
        help="tolerance of the size, in metres (default: 0.001, or 0.1%% of the diagonal if less)",
    )
    p.add_argument(
        "--vtol", type=float, default=0.005, help="tolerance of the volume, as a fraction"
    )
    p.add_argument("--open", action="store_true", help="allow open edges, for cards and cloth")
    p.add_argument(
        "--crossing",
        action="store_true",
        help="allow a surface that goes through itself or joins at one point",
    )
    p.add_argument("--op", choices=("union", "cut"), help="the file is the result of this boolean")
    p.add_argument("--inputs", nargs=2, metavar=("A", "B"), help="its inputs. In a cut, B cuts A")
    p.add_argument(
        "--max-tris",
        type=int,
        default=MAX_TRIS,
        help="above this many triangles in the file, crossings are not tested in full "
        "(default: %(default)s)",
    )
    p.add_argument("--selftest", action="store_true", help="find mistakes made on purpose")
    return p


def main():
    args = parser().parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if args.selftest:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_prop_cases

        return check_prop_cases.selftest()
    if not args.file or bool(args.op) != bool(args.inputs):
        parser().print_usage()
        return 2
    measured = []
    for path in [*(args.inputs or []), args.file]:
        objects = load(path)
        if not objects:
            print(f"FAIL no mesh in {path}")
            return 1
        measured.append(measure(objects, args.max_tris))
    got = measured[-1]
    print("size {:.5f} {:.5f} {:.5f} m".format(*got["size"]), end="")
    print(f" | volume {got['volume']:.6g}", end="")
    print("".join(f" | {key} {got[key]}" for key in ("pieces", "holes", "parts", "bad_edges")))
    bad = compare(got, args)
    if args.op:
        bad += compare_op(args.op, got, *measured[:2])
    unsure = [line for part in measured for line in part["unsure"]]
    allowed = [f"allowed {x}" for x in got["faults"] if x not in bad]
    for line in got["notes"] + allowed + unsure:
        print(line)
    for line in bad:
        print("FAIL", line)
    print(f"{len(bad)} problems" if bad else "UNVERIFIED" if unsure else "PASS")
    return 1 if bad else 3 if unsure else 0


if __name__ == "__main__":
    sys.exit(main())
