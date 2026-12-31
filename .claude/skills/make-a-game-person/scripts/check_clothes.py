"""Find skin through clothes, visible holes, loose garments and bad weights on a game person.

  python check_clothes.py person.blend --body Body --garment Shirt Trousers \\
    --poses poses.json --frames 1 20 --action Walk
  python check_clothes.py person.blend --body Body --garment Shirt Skirt Shoes --rigid Shoes \\
    --max-gap 0.08 Skirt=0.25 --open-group ankle eyes
  blender -b --factory-startup -P check_clothes.py -- person.blend --body Body --garment Shirt

poses.json turns named bones, in degrees XYZ in the bone's own axes, from the rest pose:
  {"crouch": {"thigh.L": [90, 0, 0]}, "arms up": {"upper_arm.L": [0, 0, 90]}}
The rest pose is always checked. --frames and --action use the animation in the file.

It does NOT check: how cloth looks or folds; textures and alpha (a see-through texel counts as
cloth); a garment through another garment; cloth within 0.5 mm of the skin; skin with another
layer or body part less than 3 cm above it; a poke smaller than the spacing of the body points
or deeper than 10 cm; a hole seen only at more than 40 degrees from the skin normal; a hole in
the middle of skin that was deleted for good (its cut edge is checked, the inside only when a
Mask modifier hides it); cloth simulation, drivers that need Python, or what an engine does with
the export. On a real person the skin at a neckline, inside a shoe or round an eye can be reported
rightly by the rules and wrongly by the eye: look at a render of each place that is named, then give
its vertex group with --open-group. Its skin is not judged, and its edges are no holes.

Exit code: 0 no fault, 1 faults, 2 wrong use or the file cannot be checked.
"""

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import bpy  # isort: skip  (mathutils exists only after this)
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

DEPTH = 0.10  # how far under the skin cloth is looked for
COVER = 0.03  # skin with cloth or skin this close above it is not seen
TOL = 0.0005  # cloth this close to the skin is touching, not under it
TILT = math.radians(40)  # how far from the normal one looks into a hole
HELPERS = ("helper", "joint")


class RefusedError(Exception):
    """The file or the request cannot be checked."""


class Mesh:
    """A mesh as it is drawn now: modifiers applied, in world metres."""

    def __init__(self, ob, scale):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        matrix = np.array(ev.matrix_world)
        co = np.array([v.co for v in me.vertices], float).reshape(-1, 3)
        self.co = (co @ matrix[:3, :3].T + matrix[:3, 3]) * scale
        turn = -1 if np.linalg.det(matrix[:3, :3]) < 0 else 1
        self.faces = [list(p.vertices)[::turn] for p in me.polygons]
        names = [g.name for g in ob.vertex_groups]
        self.weights = [
            {names[g.group]: g.weight for g in v.groups if g.group < len(names) and g.weight > 0}
            for v in me.vertices
        ]
        ev.to_mesh_clear()
        if not np.isfinite(self.co).all():
            raise RefusedError(f"{ob.name} has a coordinate that is not a number")
        self.used = sorted({i for f in self.faces for i in f})

    def tree(self, faces=None):
        return BVHTree.FromPolygons(self.co.tolist(), self.faces if faces is None else faces)


def welded(mesh, faces):
    """The faces with vertices at the same place joined, so that split seams are not openings."""
    _, first, inverse = np.unique(
        np.round(mesh.co, 5), axis=0, return_index=True, return_inverse=True
    )
    return [[int(first[inverse[i]]) for i in f] for f in faces]


def normals_of(co, faces):
    out = np.array(
        [np.cross(co[f], np.roll(co[f], -1, axis=0)).sum(axis=0) for f in faces]
    ).reshape(-1, 3)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-30)[:, None]


def boundary(faces):
    """Edges with one face only, each with that face."""
    edges = {}
    for n, f in enumerate(faces):
        for a, b in zip(f, f[1:] + f[:1], strict=True):
            if a != b:
                edges.setdefault((min(a, b), max(a, b)), []).append(n)
    return {e: n[0] for e, n in edges.items() if len(n) == 1}, list(edges)


def hit(trees, start, direction, far):
    """The nearest hit of a ray on any of the trees: (distance, normal) or (inf, None)."""
    best = (math.inf, None)
    for tree in trees:
        _, normal, _, distance = tree.ray_cast(start, direction, far)
        if distance is not None and distance < best[0]:
            best = (distance, normal)
    return best


def through(skin, full, cloth, is_open):
    """Points of the visible skin that have a garment just under them and nothing above."""
    faces = welded(skin, skin.faces)
    face_n = normals_of(skin.co, faces)
    vert_n = np.zeros_like(skin.co)
    for f, n in zip(faces, face_n, strict=True):
        vert_n[f] += n
    left_out = {i for i in range(len(skin.co)) if is_open(skin, i)}
    points = [
        (skin.co[i], vert_n[i], True) for i in sorted({i for f in faces for i in f} - left_out)
    ]
    for f, n in zip(faces, face_n, strict=True):
        if not left_out.intersection(f):
            points.append((skin.co[f].mean(axis=0), n, False))
    for a, b in boundary(faces)[1]:
        if not left_out.intersection((a, b)):
            points.append(((skin.co[a] + skin.co[b]) / 2, vert_n[a] + vert_n[b], False))
    body, whole, found = skin.tree(), full.tree(), []
    for p, n, is_vertex in points:
        p, n = Vector(p), Vector(n).normalized()
        depth, normal = hit(cloth, p - n * TOL, -n, DEPTH)
        if normal is None or abs(normal.dot(n)) < 0.3:
            continue
        if hit([body], p - n * TOL, -n, depth)[1] is not None:
            continue  # the ray left the body first: that cloth belongs to the other side
        if whole.find_nearest(p - n * (depth + TOL))[1].dot(n) <= 0:
            continue  # the ray left through an opening: that cloth lies on skin that looks away
        if hit([*cloth, body], p + n * TOL, n, COVER)[1] is None:
            found.append((depth + TOL, p, is_vertex))
    return found


def holes(skin, full, cloth, is_open):
    """Places where skin was taken away and one can look in."""
    faces = welded(full, full.faces)
    original = [full.co[list(e)].mean(axis=0) for e in boundary(faces)[0]]
    shown = welded(skin, skin.faces)
    centres = KDTree(len(shown))
    for n, f in enumerate(shown):
        centres.insert(skin.co[f].mean(axis=0), n)
    centres.balance()
    masked = len(skin.faces) < len(full.faces)
    places = []
    edges, _ = boundary(shown)
    normal = normals_of(skin.co, shown)
    for e, n in edges.items():
        p = skin.co[list(e)].mean(axis=0)
        # An opening that the whole body has too is not a hole.
        if masked and any(np.linalg.norm(p - q) < 1e-4 for q in original):
            continue
        if not all(is_open(skin, i) for i in e):
            places.append((p, normal[n]))
    for f, n in zip(faces, normals_of(full.co, faces), strict=True):
        p = full.co[f].mean(axis=0)
        if all(is_open(full, i) for i in f):
            continue
        if masked and not (len(shown) and centres.find(p)[2] < 1e-4):
            places.append((p, n))
    trees = [*cloth, skin.tree()]
    found = []
    for p, n in places:
        p, n = Vector(p), Vector(n).normalized()
        side = n.orthogonal().normalized()
        looks = [n] + [
            Matrix.Rotation(k * math.pi / 3, 3, n) @ (n * math.cos(TILT) + side * math.sin(TILT))
            for k in range(6)
        ]
        if any(hit(trees, p + d * 0.001, d, 2.0)[1] is None for d in looks):
            found.append((0.0, p, True))
    return found


def gaps(cloth, full):
    """The distance of each garment vertex to the skin; nan where the nearest skin was deleted."""
    faces = welded(full, full.faces)
    tree = full.tree()
    cut = {}
    for e, n in boundary(faces)[0].items():
        cut.setdefault(n, []).append(full.co[list(e)])
    out = np.full(len(cloth.co), np.nan)
    for i in cloth.used:
        near, _, face, distance = tree.find_nearest(Vector(cloth.co[i]))
        for a, b in cut.get(face, []):
            t = np.clip(np.dot(np.array(near) - a, b - a) / max(np.dot(b - a, b - a), 1e-30), 0, 1)
            if np.linalg.norm(np.array(near) - (a + t * (b - a))) < 1e-4:
                break
        else:
            out[i] = distance
    return out


def weights(cloth, full, bones):
    """Garment vertices with no bone, or mostly on bones that the skin near them does not use."""

    def shares(w):
        mine = {n: v for n, v in w.items() if n in bones}
        total = sum(mine.values())
        return {n: v / total for n, v in mine.items()} if total > 0.01 else {}

    skin = [shares(w) for w in full.weights]
    near = KDTree(len(full.used))
    for i in full.used:
        near.insert(full.co[i], i)
    near.balance()
    none, wrong = [], []
    for i in cloth.used:
        p, mine = cloth.co[i], shares(cloth.weights[i])
        if not mine:
            none.append(i)
            continue
        around = near.find_range(p, max(1.5 * near.find(p)[2], 0.05))
        there = {n for _, j, _ in around for n, v in skin[j].items() if v > 0.05}
        if sum(v for n, v in mine.items() if n not in there) > 0.3:
            wrong.append(i)
    return none, wrong


def nearest_bone(arm, p, scale):
    best = (math.inf, "-")
    for bone in arm.pose.bones if arm else []:
        if not bone.bone.use_deform:
            continue
        a, b = (arm.matrix_world @ v * scale for v in (bone.head, bone.tail))
        t = max(0.0, min(1.0, (p - a).dot(b - a) / max((b - a).length_squared, 1e-30)))
        best = min(best, ((p - a.lerp(b, t)).length, bone.name))
    return best[1]


def rig_of(ob):
    for m in ob.modifiers:
        if m.type == "ARMATURE" and m.object and m.show_viewport:
            return m.object
    return None


def read_poses(args, arm):
    poses = []
    for frame in args.frames or []:
        poses.append((f"frame {frame}", "frame", frame))
    if args.action:
        action = bpy.data.actions.get(args.action)
        if not action or not arm:
            raise RefusedError(f"no action {args.action!r} for an armature in the file")
        first, last = action.frame_range
        arm.animation_data_create().action = action
        if getattr(action, "slots", None):
            arm.animation_data.action_slot = action.slots[0]
        if not args.frames:
            poses = [
                (f"frame {f}", "frame", f)
                for f in sorted({round(first + (last - first) * k / 4) for k in range(5)})
            ]
    if args.poses:
        try:
            spec = json.loads(Path(args.poses).read_text(encoding="utf-8"))
            items = [(str(name), dict(turns)) for name, turns in spec.items()]
        except (OSError, ValueError, TypeError, AttributeError) as error:
            raise RefusedError(f"cannot read the poses in {args.poses}: {error}") from None
        if not items:
            raise RefusedError(f"no pose in {args.poses}")
        for name, turns in items:
            for bone, turn in turns.items():
                if not arm or bone not in arm.pose.bones:
                    raise RefusedError(f"pose {name}: no bone {bone!r} in the armature")
                if not (
                    isinstance(turn, list)
                    and len(turn) == 3
                    and all(type(v) in (int, float) and -3600 <= v <= 3600 for v in turn)
                ):
                    raise RefusedError(f"pose {name}: {bone} needs three finite numbers in degrees")
            poses.append((name, "turn", turns))
    return poses


def apply(arm, kind, value):
    if not arm:
        if kind == "frame":
            bpy.context.scene.frame_set(value)
        return
    arm.data.pose_position = "REST" if kind == "rest" else "POSE"
    if kind == "frame":
        bpy.context.scene.frame_set(value)
    elif kind == "turn":
        if arm.animation_data:
            arm.animation_data.action = None
            arm.animation_data.use_nla = False
        for bone in arm.pose.bones:
            bone.matrix_basis = Matrix()
        for name, turn in value.items():
            bone = arm.pose.bones[name]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler = Euler([math.radians(v) for v in turn])
    bpy.context.view_layer.update()


def place(found, arm, scale):
    depth, p, _ = max(found, key=lambda f: (f[0], f[1][2]))
    xyz = "({:.3f}, {:.3f}, {:.3f})".format(*p)
    return depth, f"at {xyz} m, bone {nearest_bone(arm, Vector(p), scale)}"


def by_bone(found, arm, scale):
    """Every place that has some of them, or one false place would hide the true ones."""
    count = Counter(nearest_bone(arm, Vector(f[1]), scale) for f in found)
    return "    near " + ", ".join(f"{name} {n}" for name, n in count.most_common())


def check(args):
    path = Path(args.file)
    if not path.is_file() or path.suffix.lower() != ".blend":
        raise RefusedError(f"cannot read {path}: it must be a .blend that exists")
    try:
        bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    except RuntimeError as error:
        raise RefusedError(f"cannot read {path}: {error}") from None
    names = [args.body, *args.garment]
    if len(set(names)) < len(names):
        raise RefusedError("the body and each garment must be different objects")
    objects = []
    for name in names:
        ob = bpy.context.view_layer.objects.get(name)
        if not ob or ob.type != "MESH":
            raise RefusedError(f"no mesh object {name!r} in the view layer of the file")
        ob.hide_viewport = False
        ob.hide_set(False)
        objects.append(ob)
    body, garments = objects[0], objects[1:]
    args.gap = next((v for n, v in args.max_gap if not n), 0.08)
    args.gap_of = {n: v for n, v in args.max_gap if n}
    for name in [*args.gap_of, *args.rigid]:
        if name not in args.garment:
            raise RefusedError(f"{name!r} is not one of the garments")
    for group in args.open_group or []:
        if group not in body.vertex_groups:
            raise RefusedError(f"{body.name} has no vertex group {group!r}")
    scale = bpy.context.scene.unit_settings.scale_length
    arm = rig_of(body) or next(filter(None, map(rig_of, garments)), None)
    bad = []
    for ob in objects:
        for m in ob.modifiers:
            if m.type == "MASK" and m.show_viewport != m.show_render:
                bad.append(f"{ob.name}: mask {m.name} differs between viewport and render")
    poses = [("rest", "rest", None), *read_poses(args, arm)]

    def is_open(skin, i):
        return any(n in skin.weights[i] for n in args.open_group or [])

    def whole():
        masks = [m for m in body.modifiers if m.type == "MASK" and m.show_viewport]
        for m in masks:
            m.show_viewport = False
        mesh = Mesh(body, scale)
        for m in masks:
            m.show_viewport = True
        mesh.faces = [
            f
            for f in mesh.faces
            if not any(n.lower().startswith(HELPERS) for i in f for n in mesh.weights[i])
        ]
        mesh.used = sorted({i for f in mesh.faces for i in f})
        return mesh

    rest_co, rest_gaps, report, notes = None, {}, [], []
    for name, kind, value in poses:
        apply(arm, kind, value)
        skin, full = Mesh(body, scale), whole()
        cloth = [Mesh(g, scale) for g in garments]
        for ob, mesh in zip(objects, [full, *cloth], strict=True):
            if not mesh.faces:
                raise RefusedError(f"{ob.name} has no faces")
        lines = []
        if kind == "rest":
            rest_co = full.co
            size = np.ptp(full.co[full.used], axis=0).max()
            if not 0.2 < size < 5:
                raise RefusedError(f"the body is {size:.3g} metres: check scale and units")
            volume = sum(
                np.dot(full.co[f[0]], np.cross(full.co[f[i]], full.co[f[i + 1]]))
                for f in full.faces
                for i in range(1, len(f) - 1)
            )
            if volume < 0:
                raise RefusedError(f"the normals of {body.name} point inward")
            meshes = list(zip(objects, [Mesh(body, scale), *cloth], strict=True))
            for ob, mesh in meshes:
                loose = len(mesh.co) - len(mesh.used)
                if loose:
                    bad.append(f"{ob.name}: {loose} vertices left over that are in no face")
            helpers = sum(
                any(n.lower().startswith(HELPERS) for n in skin.weights[i]) for i in skin.used
            )
            if helpers:
                bad.append(f"{body.name}: {helpers} visible vertices of helper or joint groups")
            low, high = full.co[full.used].min(axis=0), full.co[full.used].max(axis=0)
            for ob in bpy.context.scene.objects:
                if ob.type != "MESH" or ob in objects or not (ob.hide_render or ob.hide_get()):
                    continue
                box = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box]) * scale
                if (box.max(axis=0) >= low).all() and (box.min(axis=0) <= high).all():
                    bad.append(f"{ob.name}: hidden object left inside the person")
            bones = {b.name for b in arm.data.bones if b.use_deform} if rig_of(body) else set()
            for ob, mesh in zip(garments, cloth, strict=True):
                if not bones or (ob.parent_type == "BONE" and ob.parent == arm):
                    continue
                if rig_of(ob) != arm:
                    bad.append(f"{ob.name}: no armature of the body, it will not follow")
                    continue
                none, wrong = weights(mesh, full, bones)
                unknown = np.isnan(gaps(mesh, full))
                wrong = [i for i in wrong if not unknown[i]]
                skipped = int(unknown[mesh.used].sum())
                if skipped:
                    notes.append(
                        f"note: {ob.name}: {skipped} vertices lie over deleted "
                        "skin, their gap and bones are not judged"
                    )
                if none:
                    bad.append(f"{ob.name}: {len(none)} vertices with no weight to a bone")
                if wrong and ob.name not in args.rigid:
                    bad.append(
                        f"{ob.name}: {len(wrong)} vertices weighted to bones that the "
                        "skin there does not use"
                    )
        elif np.abs(full.co - rest_co).max() < 1e-4:
            raise RefusedError(f"pose {name} did not move the body, so it tests nothing")
        trees = [c.tree() for c in cloth]
        found = through(skin, full, trees, is_open)
        if found:
            depth, where = place(found, arm, scale)
            count = sum(f[2] for f in found)
            lines.append(
                f"skin through the clothes: {count} vertices, {len(found) - count} other "
                f"points, deepest {depth * 1000:.1f} mm {where}"
            )
            lines.append(by_bone(found, arm, scale))
        found = holes(skin, full, trees, is_open)
        if found:
            lines.append(
                f"hole: {len(found)} places where one sees inside, highest "
                f"{place(found, arm, scale)[1]}"
            )
            lines.append(by_bone(found, arm, scale))
        for ob, mesh in zip(garments, cloth, strict=True):
            d = gaps(mesh, full)
            rest = rest_gaps.setdefault(ob.name, d)
            if len(d) != len(rest):
                raise RefusedError(f"{ob.name} changes its vertex count between poses")
            with np.errstate(invalid="ignore"):
                limit = args.gap_of.get(ob.name, args.gap)
                far = np.flatnonzero((d > limit) | (d - rest > args.max_drift))
            if len(far):
                found = [(d[i], mesh.co[i], True) for i in far]
                depth, where = place(found, arm, scale)
                lines.append(
                    f"{ob.name} too far from the body: {len(far)} vertices, up to "
                    f"{depth * 1000:.0f} mm {where}"
                )
        report.append((name, lines))
    for line in bad + notes:
        print(line)
    for name, lines in report:
        print(f"pose {name}: {'ok' if not lines else 'FAIL'}")
        for line in lines:
            print(f"  {line}")
    if len(poses) == 1:
        print("only the rest pose was checked: give --poses, --frames or --action")
    return int(bool(bad or any(lines for _, lines in report)))


def metres(text):
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("needs a number of metres above 0")
    return value


def gap(text):
    name, _, value = text.rpartition("=")
    return name, metres(value)


def main():
    p = argparse.ArgumentParser(prog="check_clothes.py")
    p.add_argument("file")
    p.add_argument("--body", required=True)
    p.add_argument("--garment", required=True, nargs="+")
    p.add_argument("--poses", help="JSON of bone rotations")
    p.add_argument("--frames", type=int, nargs="+")
    p.add_argument("--action")
    p.add_argument(
        "--max-gap",
        type=gap,
        nargs="+",
        default=[],
        help="metres (default 0.08); NAME=metres for one garment that hangs loose",
    )
    p.add_argument(
        "--rigid", nargs="+", default=[], help="garments that follow one bone: shoes, hats"
    )
    p.add_argument(
        "--max-drift",
        type=metres,
        default=0.05,
        help="how much a gap may grow in a pose, in metres (default %(default)s)",
    )
    p.add_argument(
        "--open-group", nargs="+", action="extend", help="body vertex groups of real openings"
    )
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    try:
        return check(p.parse_args(argv))
    except RefusedError as error:
        print(error)
    except Exception as error:  # an odd file must give a message, never a traceback or a pass
        print(f"cannot check this file: {type(error).__name__}: {error}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
