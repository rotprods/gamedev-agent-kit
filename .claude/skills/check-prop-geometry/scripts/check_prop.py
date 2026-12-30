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


def crossings(bm, piece_of, max_tris):
    """Pairs of triangles where an edge of one goes through the other.

    Returns two (count, first place), inside one piece and between pieces, or None if the mesh is
    too large. Faces that only touch, or that lie in the same plane, are not reported.
    """
    mesh = bm.copy()
    try:
        bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
        if len(mesh.faces) > max_tris:
            return None
        mesh.verts.index_update()
        mesh.faces.ensure_lookup_table()
        co = np.array([v.co[:] for v in mesh.verts], float)
        tris = np.array([[v.index for v in f.verts] for f in mesh.faces])
        tree = BVHTree.FromBMesh(mesh)
        pairs = np.array(tree.overlap(tree), dtype=np.int64).reshape(-1, 2)
    finally:
        mesh.free()
    # Both orders stay: the edges of a against b, and then those of b against a.
    pairs = pairs[pairs[:, 0] != pairs[:, 1]]
    first, second = tris[pairs[:, 0]], tris[pairs[:, 1]]
    # Two triangles with a common edge cannot cross.
    apart = (first[:, :, None] == second[:, None, :]).sum((1, 2)) < 2
    pairs, first, second = pairs[apart], first[apart], second[apart]
    tol = 1e-6 * max(np.linalg.norm(co.max(0) - co.min(0)), np.abs(co).max())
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
            through &= (np.cross(v - u, x - u) * normal).sum(1) >= -1e-6 * size
        new = through & ~hit
        hit |= new
        where[new] = x[new]
    same = piece_of[first[:, 0]] == piece_of[second[:, 0]]

    def found(mask):
        return len({(min(x), max(x)) for x in pairs[mask].tolist()}), where[mask][:1].tolist()

    return found(hit & same), found(hit & ~same)


def inside_out(pieces):
    """The pieces whose faces point inwards. A cavity, inside the box of another, is legal."""
    solids = []
    for piece in pieces:
        origin, volume = piece[0].co, 0.0
        for face in {f for v in piece for f in v.link_faces}:
            c = [v.co - origin for v in face.verts]
            volume += sum(c[0].dot(c[k].cross(c[k + 1])) for k in range(1, len(c) - 1)) / 6
        low, high = ([f(v.co[i] for v in piece) for i in range(3)] for f in (min, max))
        solids.append((volume, low, high))
    return [
        (n, low)
        for n, (volume, low, high) in enumerate(solids, 1)
        if volume < 0
        and not any(
            v > 0 and all(a[i] <= low[i] and high[i] <= b[i] for i in range(3))
            for v, a, b in solids
        )
    ]


def measure_part(bm, name, max_tris=MAX_TRIS):
    """Numbers and faults of one mesh."""
    # glTF splits vertices at hard edges and UV seams: join them again before counting. Only
    # inside one part, because two parts that touch are still two.
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    faults, notes, unsure = [], [], []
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
    if not (bad or turned or nan):
        for n, low in inside_out(pieces):
            faults.append(
                f"INVERTED {name}: piece {n} of {len(pieces)} has its faces pointing inwards, "
                f"near {place(low)}"
            )
    if bm.faces and not nan:
        bm.verts.index_update()
        piece_of = np.zeros(len(bm.verts), int)
        for n, piece in enumerate(pieces):
            piece_of[[v.index for v in piece]] = n
        found = crossings(bm, piece_of, max_tris)
        if found is None:
            unsure.append(
                f"UNVERIFIED {name}: more than {max_tris} triangles, "
                "not tested for a surface that crosses itself"
            )
        else:
            (own, own_at), (between, between_at) = found
            if own:
                faults.append(
                    f"SELF_CROSS {name}: {own} pairs of triangles cross, "
                    f"first at {place(own_at[0])}"
                )
            if between:
                notes.append(
                    f"note OVERLAP {name}: {between} pairs of triangles cross between pieces, "
                    f"first at {place(between_at[0])}: the common volume counts twice"
                )
    euler = len(bm.verts) - len(bm.edges) + len(bm.faces)
    return {
        "corners": [v.co.copy() for v in bm.verts],
        "volume": bm.calc_volume(signed=True),
        "pieces": len(pieces),
        "holes": (2 * len(pieces) - euler) // 2,
        "bad_edges": len(bad),
        "first_bad": [middle(bad[0])] if bad else [],
        "faults": faults,
        "notes": notes,
        "unsure": unsure,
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
        parts.append(measure_part(bm, ob.name, max_tris))
        bm.free()
    out = {key: sum(p[key] for p in parts) for key in ("volume", "pieces", "holes", "bad_edges")}
    for key in ("corners", "first_bad", "faults", "notes", "unsure"):
        out[key] = [x for p in parts for x in p[key]]
    out["parts"] = len(objects)
    if out["bad_edges"]:
        out["holes"] = None  # the sum is only true for closed pieces
    axes = list(zip(*out.pop("corners"), strict=True)) or [(0, 0)] * 3
    out["low"], out["high"] = [min(axis) for axis in axes], [max(axis) for axis in axes]
    out["size"] = tuple(b - a for a, b in zip(out["low"], out["high"], strict=True))
    return out


def compare(got, want):
    bad = [x for x in got["faults"] if not (want.crossing and x.startswith("SELF_CROSS"))]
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
    if not got["bad_edges"] and got["volume"] <= 0:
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
        "--crossing", action="store_true", help="allow a surface that goes through itself"
    )
    p.add_argument("--op", choices=("union", "cut"), help="the file is the result of this boolean")
    p.add_argument("--inputs", nargs=2, metavar=("A", "B"), help="its inputs. In a cut, B cuts A")
    p.add_argument(
        "--max-tris",
        type=int,
        default=MAX_TRIS,
        help="above this a part is not tested for crossings (default: %(default)s)",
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
