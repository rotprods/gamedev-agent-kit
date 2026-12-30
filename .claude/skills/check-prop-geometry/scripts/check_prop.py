"""Check an exported prop against known answers, in Blender.

  blender -b --factory-startup --python-exit-code 1 -P check_prop.py -- prop.glb \\
    --size 4 2 0.4 --volume 2.576 --pieces 1 --holes 5
  blender -b --factory-startup --python-exit-code 1 -P check_prop.py -- --selftest

With the Python module bpy: python check_prop.py -- prop.glb --size 4 2 0.4

Size is X Y Z in metres in Blender (Z up). Every value you leave out is printed, not checked.
Volume is the sum of the closed pieces: pieces that overlap are counted twice.
"""

import argparse
import math
import sys
import tempfile
from pathlib import Path

import bpy  # isort: skip  (the module bmesh exists only after this)
import bmesh


def count_pieces(bm):
    left, pieces = set(bm.verts), 0
    while left:
        pieces += 1
        todo = [left.pop()]
        while todo:
            for edge in todo.pop().link_edges:
                for vert in edge.verts:
                    if vert in left:
                        left.remove(vert)
                        todo.append(vert)
    return pieces


def measure(objects):
    graph = bpy.context.evaluated_depsgraph_get()
    corners = []
    out = {"volume": 0.0, "pieces": 0, "holes": 0, "parts": len(objects), "bad_edges": 0}
    for ob in objects:
        evaluated = ob.evaluated_get(graph)
        bm = bmesh.new()
        bm.from_mesh(evaluated.to_mesh())
        evaluated.to_mesh_clear()
        bm.transform(ob.matrix_world)
        if ob.matrix_world.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        # glTF splits vertices at hard edges and UV seams: join them again before counting. Only
        # inside one part, because two parts that touch are still two.
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        corners += [v.co.copy() for v in bm.verts]
        pieces = count_pieces(bm)
        out["volume"] += bm.calc_volume(signed=True)
        out["pieces"] += pieces
        out["bad_edges"] += sum(len(e.link_faces) != 2 for e in bm.edges)
        out["holes"] += (2 * pieces - (len(bm.verts) - len(bm.edges) + len(bm.faces))) // 2
        bm.free()
    if out["bad_edges"]:
        out["holes"] = None  # the sum is only true for closed pieces
    axes = list(zip(*corners, strict=True)) or [(0, 0)] * 3
    out["size"] = tuple(max(axis) - min(axis) for axis in axes)
    return out


def compare(got, want):
    bad = []
    for axis, real, asked in zip("XYZ", got["size"], want.size or got["size"], strict=True):
        if abs(real - asked) > want.tol:
            bad.append(f"size {axis} is {real:.4f}, expected {asked:.4f}")
    if want.volume is not None and abs(got["volume"] - want.volume) > abs(want.volume) * want.vtol:
        bad.append(f"volume is {got['volume']:.6g}, expected {want.volume:.6g}")
    for key in ("pieces", "holes", "parts"):
        asked = getattr(want, key)
        if asked is not None and got[key] != asked:
            bad.append(f"{key} is {got[key]}, expected {asked}")
    if got["bad_edges"] and not want.open:
        bad.append(f"{got['bad_edges']} edges are open or shared by more than two faces")
    if not got["bad_edges"] and got["volume"] <= 0:
        bad.append("volume is not positive: faces point inwards")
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
    p.add_argument("--tol", type=float, default=0.001, help="tolerance of the size, in metres")
    p.add_argument(
        "--vtol", type=float, default=0.005, help="tolerance of the volume, as a fraction"
    )
    p.add_argument("--open", action="store_true", help="allow open edges, for cards and cloth")
    p.add_argument("--selftest", action="store_true", help="find mistakes made on purpose")
    return p


def plate(path, cut=True, extra=False, drop=False, flip=False, scale=1.0):
    """A plate with five holes, or with one mistake, exported and measured."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object
    ob.scale = (4 * scale, 2, 0.4)
    bpy.ops.object.transform_apply(scale=True)
    holes = [(0, 0, 0.5)] + [(x, y, 0.25) for x in (-1.5, 1.5) for y in (-0.6, 0.6)]
    for x, y, radius in holes if cut else holes[:-1]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=1, location=(x, y, 0))
        tool = bpy.context.object
        modifier = ob.modifiers.new("cut", "BOOLEAN")
        modifier.object, modifier.operation, modifier.solver = tool, "DIFFERENCE", "EXACT"
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="cut")
        bpy.data.objects.remove(tool)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    if drop:
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[0]], context="FACES")
    if flip:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    if extra:
        bpy.ops.mesh.primitive_cube_add(size=0.1, location=(0, 0, 1))
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB")
    return measure(load(path))


def selftest():
    def area(radius):  # of a circle with 32 sides
        return 0.5 * 32 * radius * radius * math.sin(2 * math.pi / 32)

    volume = 0.4 * (8 - area(0.5) - 4 * area(0.25))
    want = parser().parse_args(
        f"--size 4 2 0.4 --volume {volume} --pieces 1 --holes 5".split(),
    )
    cases = [
        ("good plate", {}, True),
        ("missing hole", {"cut": False}, False),
        ("floating piece", {"extra": True}, False),
        ("open face", {"drop": True}, False),
        ("inside out", {"flip": True}, False),
        ("5 mm too long", {"scale": 1.00125}, False),
    ]
    right = 0
    with tempfile.TemporaryDirectory() as folder:
        for name, change, good in cases:
            bad = compare(plate(Path(folder) / "plate.glb", **change), want)
            right += (not bad) == good
            print(f"{'ok  ' if (not bad) == good else 'FAIL'} {name}: {bad or 'passes'}")
    print(f"selftest: {right}/{len(cases)}")
    return 0 if right == len(cases) else 1


def main():
    args = parser().parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if args.selftest:
        return selftest()
    if not args.file:
        parser().print_usage()
        return 2
    objects = load(args.file)
    if not objects:
        print("FAIL no mesh in the file")
        return 1
    got = measure(objects)
    print("size {:.4f} {:.4f} {:.4f} m".format(*got["size"]), end="")
    print(f" | volume {got['volume']:.6g}", end="")
    print("".join(f" | {key} {got[key]}" for key in ("pieces", "holes", "parts", "bad_edges")))
    bad = compare(got, args)
    for line in bad:
        print("FAIL", line)
    print(f"{len(bad)} problems" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
