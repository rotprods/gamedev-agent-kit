"""Tests of check_planes.py, of the skill check-prop-geometry."""

import importlib.util
import subprocess
import sys
import time
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/check-prop-geometry/scripts/check_planes.py"


@pytest.fixture(scope="module")
def cp():
    spec = importlib.util.spec_from_file_location("check_planes", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_planes"] = module
    spec.loader.exec_module(module)
    return module


def box(low, high):
    """The twelve triangles of a box, all facing out."""
    c = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], float)
    c = np.array(low) + c * (np.array(high, float) - low)
    quads = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return np.array([c[list(t)] for a, b, d, e in quads for t in ((a, b, d), (a, d, e))])


def scene(*boxes):
    parts = [box(*b) for b in boxes]
    return np.concatenate(parts), np.repeat(np.arange(len(parts)), [len(p) for p in parts])


def sill(up=0.0):
    return scene(((-2, -2, 0), (2, 2, 0.15)), ((-0.5, -0.3, 0.05), (0.5, 0.3, 0.15 + up)))


def turn(tri, degrees, mirror=False):
    a = np.radians(degrees)
    m = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    out = tri @ m.T
    if mirror:  # a mirrored copy keeps its faces out, so its corners go the other way round
        out = (out * (-1, 1, 1))[:, ::-1]
    return out


def test_a_sill_in_the_plane_of_the_pavement(cp):
    (found,) = cp.shared_planes(*sill())
    assert (found.a, found.b) == (0, 1)
    assert found.area == pytest.approx(0.6, rel=1e-6)
    assert found.centre == pytest.approx((0, 0, 0.15), abs=1e-6)
    assert found.gap < 1e-9


def test_the_gap_decides(cp):
    assert not cp.shared_planes(*sill(0.001))
    (near,) = cp.shared_planes(*sill(0.001), near=0.0022)
    assert near.gap == pytest.approx(0.001)
    assert not cp.shared_planes(*sill(0.004), near=0.0022)


def test_boxes_that_touch_face_to_face_pass(cp):
    assert not cp.shared_planes(*scene(((0, 0, 0), (1, 1, 1)), ((1, 0.1, 0.1), (2, 0.9, 0.9))))


@pytest.mark.parametrize("degrees", [0, 0.03, 17, 45, 90])
@pytest.mark.parametrize("mirror", [False, True])
@pytest.mark.parametrize("move", [(0, 0, 0), (812.3, -455.1, 63.7)])
def test_turned_mirrored_or_far_away_is_still_found(cp, degrees, mirror, move):
    tri, piece = sill()
    # stand it up, so that the shared plane is a wall
    wall = turn(tri[:, :, [0, 2, 1]] * (1, -1, 1), degrees, mirror) + move
    (found,) = cp.shared_planes(wall.astype(np.float32), piece)
    assert found.area == pytest.approx(0.6, rel=1e-2)


def test_a_corner_under_the_least_area_passes(cp):
    tri, piece = scene(((0, 0, 0), (1, 1, 1)), ((0.995, 0.995, 0.2), (2, 2, 1)))
    assert not cp.shared_planes(tri, piece)
    assert len(cp.shared_planes(tri, piece, least=1e-5)) == 1


def test_one_mesh_can_hold_both_faces(cp):
    tri, _ = sill()
    assert len(cp.shared_planes(tri, np.zeros(len(tri), int))) == 1


def test_a_fine_grid_is_not_a_fault_and_is_quick(cp):
    n = 100
    x, y = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    p = np.stack([x, y, np.zeros_like(x)], -1).reshape(-1, 1, 3) * 0.1
    a = p + np.array([(0, 0, 0), (0.1, 0, 0), (0.1, 0.1, 0)])
    b = p + np.array([(0, 0, 0), (0.1, 0.1, 0), (0, 0.1, 0)])
    tri = np.concatenate([a, b])
    assert not cp.shared_planes(tri, np.zeros(len(tri), int))


def test_a_large_flat_floor_is_quick(cp):
    n = 260
    x, y = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    p = np.stack([x, y, np.zeros_like(x)], -1).reshape(-1, 1, 3) * 0.5
    floor = np.concatenate([p + (0, 0, 0), p + (0.5, 0, 0), p + (0.5, 0.5, 0)], axis=1)
    tri = np.concatenate([floor, box((3, 3, -1), (4, 4, 0))])
    start = time.monotonic()
    (found,) = cp.shared_planes(tri, np.repeat([0, 1], [len(floor), 12]))
    assert found.area == pytest.approx(0.5)
    assert time.monotonic() - start < 25


def test_nothing_to_look_at(cp):
    assert cp.shared_planes(np.zeros((0, 3, 3)), np.zeros(0, int)) == []


MAKE = """
import sys, bpy
up, how, out = float(sys.argv[1]), sys.argv[2], sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
def box(name, low, high, link=True):
    v = [(x, y, z) for z in (low[2], high[2]) for y in (low[1], high[1]) for x in (low[0], high[0])]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, me)
    if link: S.collection.objects.link(ob)
    return ob
box("Pavement", (-2, -2, 0), (2, 2, .15))
s = box("Sill", (-.5, -.3, .05), (.5, .3, .15 + up), how not in ("nodes", "scatter"))
if how == "mirror": s.scale.x = -1
if how == "hidden": s.hide_render = True
if how == "inside": box("House", (-1, -1, -1), (1, 1, 3))
if how == "base": box("Cellar", (-1, -1, 0), (1, 1, .1))
if how == "awning":  # one-sided, and it faces up
    me = bpy.data.meshes.new("Awning")
    me.from_pydata([(-1, -1, 2), (1, -1, 2), (1, 1, 2), (-1, 1, 2)], [], [(0, 1, 2, 3)])
    S.collection.objects.link(bpy.data.objects.new("Awning", me))
if how == "block": box("Block", (-.4, -.2, .15 + up), (.4, .2, .6))
if how == "hidden in viewport": s.hide_viewport = True
if how == "eye": s.hide_set(True)
if how == "collection":
    c = bpy.data.collections.new("Backup"); S.collection.children.link(c); c.objects.link(s)
    S.collection.objects.unlink(s); c.hide_render = True
if how == "array in render":
    s.location.x = 5
    m = s.modifiers.new("a", "ARRAY"); m.count = 2; m.use_relative_offset = False
    m.use_constant_offset = True; m.constant_offset_displace = (-5, 0, 0); m.show_viewport = False
if how in ("pipe", "text"):
    bpy.data.objects.remove(s)
    if how == "pipe":
        cu = bpy.data.curves.new("Pipe", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .05
        sp = cu.splines.new("POLY"); sp.points.add(1); sp.points[1].co = (0, 0, 2, 1)
        sp.points[0].co = (0, 0, 1, 1)
    else:
        cu = bpy.data.curves.new("Sign", "FONT"); cu.body = "I"; cu.extrude = .02
    ob = bpy.data.objects.new("X", cu); ob.location.z = 1; S.collection.objects.link(ob)
if how in ("nodes", "scatter"):
    g = bpy.data.node_groups.new("g", "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        g.interface.new_socket("G", in_out=way, socket_type="NodeSocketGeometry")
    N, L = g.nodes.new, g.links.new
    i, o, oi, ip = map(N, ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeObjectInfo",
                           "GeometryNodeInstanceOnPoints"))
    oi.inputs["Object"].default_value = s
    L(i.outputs[0], ip.inputs["Points"]); L(oi.outputs["Geometry"], ip.inputs["Instance"])
    L(ip.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new("P"); me.from_pydata([(0, 0, 0)] if how == "nodes" else [(k, 9, 0) for k in range(-9, 9, 2)], [], [])
    ob = bpy.data.objects.new("P", me); S.collection.objects.link(ob)
    ob.modifiers.new("g", "NODES").node_group = g
bpy.ops.wm.save_as_mainfile(filepath=out)
"""


def run(tmp_path, up, how, *options):
    pytest.importorskip("bpy")
    make, blend = tmp_path / "make.py", tmp_path / "s.blend"
    make.write_text(MAKE)
    args = [sys.executable, make, str(up), how, blend]
    subprocess.run(args, check=True, capture_output=True)
    return subprocess.run([sys.executable, SCRIPT, blend, *options], capture_output=True, text=True)


@pytest.mark.parametrize(
    ("up", "how", "code", "word"),
    [
        (0, "plain", 1, "SAME_PLANE"),
        (0, "mirror", 1, "SAME_PLANE"),
        (0, "nodes", 1, "SAME_PLANE"),
        (0.001, "plain", 0, "note"),
        (0.004, "plain", 0, "0 faults, 0 notes"),
        (0, "hidden", 0, "0 faults, 0 notes"),
        (0, "scatter", 0, "0 faults, 0 notes"),
        (0, "awning", 1, "SAME_PLANE"),
        (0, "block", 1, "SAME_PLANE"),  # it stands on the middle of the sill
        (0, "hidden in viewport", 1, "SAME_PLANE"),
        (0, "eye", 1, "SAME_PLANE"),
        (0, "collection", 0, "0 faults, 0 notes"),
        (0, "array in render", 1, "SAME_PLANE"),
        (0, "pipe", 0, "0 faults, 0 notes"),
        (0, "text", 0, "0 faults, 0 notes"),
        (0, "inside", 0, "note"),  # a house stands over both
        (0.004, "base", 0, "note"),  # two undersides at the same height
    ],
)
def test_a_scene_in_blender(tmp_path, up, how, code, word):
    done = run(tmp_path, up, how)
    assert done.returncode == code, done.stdout + done.stderr
    assert word in done.stdout


def test_a_file_that_is_not_there_or_empty_is_not_a_pass(tmp_path):
    pytest.importorskip("bpy")
    (tmp_path / "bad.glb").write_bytes(b"no")
    for name in ("none.blend", "bad.glb"):
        done = subprocess.run([sys.executable, SCRIPT, tmp_path / name], capture_output=True)
        assert done.returncode == 2
