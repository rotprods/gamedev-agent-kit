"""Cases of "check_prop.py -- --selftest": good meshes, and meshes with one mistake each."""

import math
import random
import tempfile
from pathlib import Path

import bpy  # isort: skip  (the modules bmesh and mathutils exist only after this)
import bmesh
from check_prop import compare, compare_op, load, measure, parser
from mathutils import Euler, Matrix, Vector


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


def scene(build):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n, bm in enumerate(build()):
        mesh = bpy.data.meshes.new(f"mesh{n}")
        bm.to_mesh(mesh)
        bm.free()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"part{n}", mesh))
    bpy.context.view_layer.update()


def exported(path, build):
    scene(build)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB")
    return measure(load(path))


def cube(bm=None, size=1.0, at=(0, 0, 0), flip=False):
    bm = bm or bmesh.new()
    before = set(bm.faces)
    bmesh.ops.create_cube(bm, size=size, matrix=Matrix.Translation(at))
    if flip:
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f not in before])
    return bm


def with_card(bm):
    """Adds a loose square with open edges to the same mesh."""
    at = Matrix.Translation((3, 0, 0))
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, matrix=at)
    return bm


def moved(bm, x):
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(x, 0, 0))
    return bm


def one_face_turned():
    bm = cube()
    bmesh.ops.reverse_faces(bm, faces=[max(bm.faces, key=lambda f: f.calc_center_median().z)])
    return bm


def cut_on_a_grid(bm, step):
    """The same shape, with an edge on each plane of a grid."""
    for axis in range(3):
        normal = [float(k == axis) for k in range(3)]
        for k in range(-20, 21):
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            at = [n * k * step for n in normal]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=normal, dist=1e-6)
    return bm


def turned(bm):
    bm.transform(Euler((0.3, 0.5, 0.7)).to_matrix().to_4x4())
    return bm


def clamp(gap):
    """One piece like a C, with a tongue that comes down to the base."""
    ring = [(0, 0), (1, 0), (1, 0.1), (0.1, 0.1), (0.1, 0.5), (0.6, 0.5)]
    ring += [(0.6, 0.1 + gap), (0.7, 0.1 + gap), (0.7, 0.6), (0, 0.6)]
    return prism(ring, 0, 0.3)


def bricks():
    """A wall where each brick is a part and touches those around it."""
    wall = []
    for n in range(120):
        row, column = divmod(n, 12)
        at = Matrix.Translation(((column + row % 2 / 2) * 0.25, 0, row * 0.07))
        wall.append(bmesh.new())
        size = Matrix.Diagonal((0.25, 0.12, 0.07, 1))
        bmesh.ops.create_cube(wall[-1], size=1, matrix=at @ size)
    return wall


def scattered(shape, seed):
    """The same shape, turned and moved up to 30 m, where numbers have fewer decimals."""
    chance = random.Random(seed)
    at = Matrix.Translation([chance.uniform(-30, 30) for _ in range(3)])
    shape.transform(at @ Euler([chance.uniform(0, 6) for _ in range(3)]).to_matrix().to_4x4())
    return shape


def stacked():
    """Two bricks, one on the other, half a brick to the side."""
    bm = bmesh.new()
    for x, z in ((0, 0), (0.125, 0.07)):
        at = Matrix.Translation((x, 0, z))
        bmesh.ops.create_cube(bm, size=1, matrix=at @ Matrix.Diagonal((0.25, 0.12, 0.07, 1)))
    return bm


def lamp():
    """A block, and a long thin cable that is inside out."""
    bm = cube()
    before = set(bm.faces)
    at = Matrix.Translation((3, 0, 0))
    size = {"segments": 12, "radius1": 0.002, "radius2": 0.002, "depth": 5}
    bmesh.ops.create_cone(bm, cap_ends=True, matrix=at, **size)
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f not in before])
    return bm


def leaves():
    """A trunk, and flat leaves with two sides that are split along different diagonals."""
    bm, chance = cube(), random.Random(2)
    for _ in range(50):
        turn = Euler([chance.uniform(0, 6) for _ in range(3)]).to_matrix().to_4x4()
        at = Matrix.Translation([chance.uniform(2, 4) for _ in range(3)])
        corners = [(0, 0, 0), (0.05, 0, 0), (0.05, 0.1, 0), (0, 0.1, 0)]
        a, b, c, d = (bm.verts.new((at @ turn @ Vector(x))[:]) for x in corners)
        for face in ((a, b, c), (a, c, d), (d, c, b), (d, b, a)):
            bm.faces.new(face)
    return bm


def not_a_number():
    bm = cube()
    bm.verts.ensure_lookup_table()
    bm.verts[0].co.x = math.nan
    return bm


def pockets(top, bottom):
    """A cube with a blind pocket above and one below. Deep ones go through each other."""
    bm = cube()
    for sign, half, deep in ((1, 0.25, top), (-1, 0.2, bottom)):
        face = next(f for f in bm.faces if f.calc_center_median().z * sign > 0.49)
        bmesh.ops.inset_region(bm, faces=[face], thickness=0.5 - half, use_even_offset=True)
        floor = bmesh.ops.extrude_discrete_faces(bm, faces=[face])["faces"][0]
        for vert in floor.verts:
            vert.co.z -= sign * deep
    return bm


def prism(ring, low, high, hole=0.0, sides=96):
    bm = bmesh.new()
    rings = [ring]
    if hole:
        turns = [2 * math.pi * k / sides for k in range(sides)]
        rings.append([(hole * math.cos(t), hole * math.sin(t)) for t in turns])
    edges = []
    for points in rings:
        verts = [bm.verts.new((x, y, low)) for x, y in points]
        edges += [bm.edges.new((v, verts[k - 1])) for k, v in enumerate(verts)]
    filled = bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False)
    cap = [g for g in filled["geom"] if isinstance(g, bmesh.types.BMFace)]
    raised = bmesh.ops.extrude_face_region(bm, geom=cap, use_keep_orig=True)
    for vert in raised["geom"]:
        if isinstance(vert, bmesh.types.BMVert):
            vert.co.z = high
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def boolean(a, b, how):
    """The real boolean of Blender."""
    objects = []
    for bm in (a, b):
        mesh = bpy.data.meshes.new("input")
        bm.to_mesh(mesh)
        bm.free()
        objects.append(bpy.data.objects.new("input", mesh))
        bpy.context.scene.collection.objects.link(objects[-1])
    modifier = objects[0].modifiers.new("boolean", "BOOLEAN")
    modifier.object, modifier.operation, modifier.solver = objects[1], how, "EXACT"
    result = bmesh.new()
    result.from_object(objects[0], bpy.context.evaluated_depsgraph_get())
    for ob in objects:
        bpy.data.objects.remove(ob)
    return result


def in_a_thin_frame():
    """A box inside out that fits in the box of a thin piece, but not in the piece."""
    ring = [(-1, -1), (1, -1), (1, 1), (0.99, 1), (0.99, -0.99), (-1, -0.99)]
    bm = prism(ring, -1, -0.99)
    for vert in bm.verts:
        if vert.co.z > -0.995 and vert.co.x > 0.98 and vert.co.y > 0.98:
            vert.co.z = 1
    return cube(cube(bm, 1.5, (-0.1, 0.1, 0), True), 3, (10, 0, 0))


# A box with a round bore. Its lid is right, or was pushed out to the circle around the corners.
RING = [(55, -60), (60, -55), (60, 55), (55, 60), (-55, 60), (-60, 55), (-60, -55), (-55, -60)]
RING = [(x / 1000, y / 1000) for x, y in RING]
R = math.hypot(0.055, 0.06)
PUSHED = [*RING[:2], (R, 0), *RING[2:4], (0, R), *RING[4:6], (-R, 0), *RING[6:], (0, -R)]


def lid(ring=RING):
    return prism(ring, 0.0092, 0.012)


def body():
    return prism(RING, -0.0092, 0.0092, 0.057)


def rod(x=0.0):
    return cube(size=0.4, at=(x, 0, 0))


def area(radius):  # of a circle with 32 sides
    return 0.5 * 32 * radius * radius * math.sin(2 * math.pi / 32)


PLATE = f"--size 4 2 0.4 --volume {0.4 * (8 - area(0.5) - 4 * area(0.25))} --pieces 1 --holes 5"
PLATES = [
    ("good plate", {}, set()),
    ("missing hole", {"cut": False}, {"volume", "holes"}),
    ("floating piece", {"extra": True}, {"size", "pieces"}),
    ("open face", {"drop": True}, {"volume", "holes", "edges"}),
    ("inside out", {"flip": True}, {"INVERTED", "volume"}),
    ("5 mm too long", {"scale": 1.00125}, {"size"}),
]
UNIT = "--size 1 1 1 --pieces 1 --holes 0 --volume "
MESHES = [
    ("good cube", lambda: [cube()], UNIT + "1", set()),
    ("one face turned", lambda: [one_face_turned()], "", {"WINDING"}),
    ("two cubes on one corner", lambda: [cube(cube(), at=(1, 1, 1))], "--volume 2", {"PINCH"}),
    (
        "small loose piece inside out",
        lambda: [cube(cube(), 0.1, (1, 0, 0), True)],
        "--volume 1 --pieces 2",
        {"INVERTED"},
    ),
    ("hollow cube", lambda: [cube(cube(), 0.5, flip=True)], "--volume 0.875 --pieces 2", set()),
    ("two parts that touch", lambda: [cube(), cube(at=(1, 0, 0))], "--volume 2 --parts 2", set()),
    ("0.5 mm in 2 cm", lambda: [cube(size=0.0205)], "--size 0.02 0.02 0.02", {"size"}),
    ("pockets that cross", lambda: [pockets(0.6, 0.6)], UNIT + "0.754", {"SELF_CROSS"}),
    ("allowed", lambda: [pockets(0.6, 0.6)], UNIT + "0.754 --crossing", set()),
    ("shallow pockets", lambda: [pockets(0.4, 0.4)], UNIT + "0.836", set()),
    ("1 mm between pockets", lambda: [pockets(0.6, 0.399)], UNIT + "0.78616", set()),
    ("pieces that overlap", lambda: [cube(cube(), at=(0.5, 0.3, 0.2))], "--volume 2", {"note"}),
]
MESHES += [
    ("inside out, with a card", lambda: [with_card(cube(flip=True))], "--open", {"INVERTED"}),
    ("inside out, in a thin frame", lambda: [in_a_thin_frame()], "", {"INVERTED"}),
    (
        "cavity as a part",
        lambda: [cube(), cube(size=0.5, flip=True)],
        "--volume 0.875",
        set(),
    ),
    ("parts that overlap", lambda: [cube(), cube(at=(0.5, 0.3, 0.2))], "--volume 2", {"note"}),
    ("a box on a table", lambda: [cube(), cube(None, 3, (0.2, 0.3, -2))], "--parts 2", set()),
    (
        "a box on a table, turned",
        lambda: [turned(cube()), turned(cube(None, 3, (0.2, 0.3, -2)))],
        "",
        set(),
    ),
    ("a tongue that touches its base", lambda: [clamp(0)], "--pieces 1", set()),
    ("the same, turned", lambda: [turned(clamp(0))], "--pieces 1", set()),
    ("a tongue that goes into its base", lambda: [clamp(-0.02)], "", {"SELF_CROSS"}),
    (
        "overlap on a shared grid",
        lambda: [cut_on_a_grid(cube(at=(x, x, x)), 0.25) for x in (0, 0.5)],
        "",
        {"note"},
    ),
    (
        "pockets that cross, on a grid",
        lambda: [cut_on_a_grid(pockets(0.6, 0.6), 0.05)],
        "",
        {"edges"},  # the corners fall in the same place and become one
    ),
    ("a tree with flat leaves", lambda: [leaves()], "--open", set()),
    ("a wall of bricks that touch", bricks, "--parts 120", set()),
    *(
        (f"two bricks that touch, place {n}", lambda n=n: [scattered(stacked(), n)], "", set())
        for n in range(6)
    ),
    *(
        (f"tongue that touches, place {n}", lambda n=n: [scattered(clamp(0), n)], "", set())
        for n in range(6)
    ),
    ("a thin cable inside out", lambda: [lamp()], "", {"INVERTED"}),
    ("one corner, allowed", lambda: [cube(cube(), at=(1, 1, 1))], "--crossing", set()),
    ("far away", lambda: [moved(pockets(0.6, 0.41), 100_000)], "", {"UNVERIFIED"}),
    ("small and not far", lambda: [moved(cube(size=0.05), 20)], "", set()),
]
# Name, operation, result, input a, input b, and the faults that must appear
BOOLEANS = [
    ("union", "union", lambda: boolean(cube(), rod(0.5), "UNION"), cube, lambda: rod(0.5), set()),
    ("union of the lid", "union", lambda: boolean(lid(), body(), "UNION"), lid, body, set()),
    (
        "union with the lid pushed out",
        "union",
        lambda: boolean(lid(PUSHED), body(), "UNION"),
        lid,
        body,
        {"UNION_VOLUME", "BOX_GREW"},
    ),
    ("union that lost one input", "union", cube, cube, lambda: rod(0.5), {"BOX_LOST"}),
    ("cut", "cut", lambda: boolean(cube(), rod(0.4), "DIFFERENCE"), cube, lambda: rod(0.4), set()),
    (
        "cut that joined",
        "cut",
        lambda: boolean(cube(), rod(0.4), "UNION"),
        cube,
        lambda: rod(0.4),
        {"CUT_GREW", "BOX_GREW"},
    ),
    ("cut that did nothing", "cut", cube, cube, lambda: rod(0.4), {"CUT_NOOP"}),
    (
        "cut that took too much",
        "cut",
        lambda: boolean(cube(), cube(size=0.8), "DIFFERENCE"),
        cube,
        rod,
        {"CUT_LOST"},
    ),
    (
        "union that was not made",
        "union",
        lambda: cube(cube(), at=(0.5, 0.3, 0.2)),
        cube,
        lambda: cube(at=(0.5, 0.3, 0.2)),
        {"OVERLAP_RESULT"},
    ),
    (
        "union that was not made, on a grid",
        "union",
        lambda: cut_on_a_grid(cube(cube(), at=(0.5, 0.5, 0.5)), 0.25),
        cube,
        lambda: cube(at=(0.5, 0.5, 0.5)),
        {"edges", "OPEN_RESULT"},
    ),
    (
        "input with pieces that touch",
        "union",
        lambda: cube(cube(cube(), 3, (0.2, 0.3, -2)), at=(5, 0, 0)),
        lambda: cube(cube(), 3, (0.2, 0.3, -2)),
        lambda: cube(at=(5, 0, 0)),
        set(),
    ),
    ("input already broken", "union", cube, cube, one_face_turned, {"INPUT"}),
]


def codes(lines):
    """The first word of each line. A line that starts with a number is about edges."""
    words = [line.split()[0].rstrip(":") for line in lines]
    return {"edges" if word.isdigit() else word for word in words}


def selftest():
    right = total = 0

    def case(name, lines, expected):
        nonlocal right, total
        good = codes(lines) == expected
        right, total = right + good, total + 1
        print(f"{'ok  ' if good else 'FAIL'} {name}: {lines or 'passes'}")

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "case.glb"
        want = parser().parse_args(PLATE.split())
        for name, change, expected in PLATES:
            case(name, compare(plate(path, **change), want), expected)
        for name, build, args, expected in MESHES:
            got = exported(path, build)
            bad = compare(got, parser().parse_args(args.split()))
            case(name, bad + got["notes"] + got["unsure"], expected)
        for name, op, *builds, expected in BOOLEANS:
            parts = [exported(path, lambda build=build: [build()]) for build in builds]
            bad = compare(parts[0], parser().parse_args([])) + compare_op(op, *parts)
            case(name, bad, expected)
    scene(lambda: [not_a_number()])  # not exported: a file cannot always hold it
    case("not a number", measure(bpy.context.scene.objects[:])["faults"], {"NAN"})
    scene(lambda: [cube()])
    got = measure(bpy.context.scene.objects[:], max_tris=10)
    case("too large to test", got["faults"] + got["unsure"], {"UNVERIFIED"})
    print(f"selftest: {right}/{total}")
    return 0 if right == total else 1
