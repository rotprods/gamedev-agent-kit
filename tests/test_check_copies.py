"""Tests of check_copies.py, of the skill model-real-place."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/real-place-modeler/skills/model-real-place/scripts/check_copies.py"
spec = importlib.util.spec_from_file_location("check_copies", SCRIPT)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)


def field(n=60):
    rng = np.random.default_rng(1)
    mats = np.tile(np.eye(4), (n, 1, 1))
    mats[:, :3, 3] = rng.uniform(-50, 50, (n, 3))
    mats[:, :3, :3] *= rng.uniform(0.5, 2, n)[:, None, None]
    return [("pine", "oleander", "reed")[i % 3] for i in range(n)], mats


def bad(result):
    return {name: sum(c.values()) for name, c in result.items() if c}


def test_equal_in_another_order():
    kinds, mats = field()
    order = np.random.default_rng(2).permutation(len(kinds))
    assert not bad(cc.compare(kinds, mats, [kinds[i] for i in order], mats[order]))


def test_swapped_kinds_keep_the_total_and_are_seen():
    kinds, mats = field()
    other = [{"pine": "oleander", "oleander": "pine"}.get(k, k) for k in kinds]
    assert sorted(other) == sorted(kinds)
    assert bad(cc.compare(kinds, mats, other, mats)) == {"other kind": 40}


def test_two_kinds_at_one_place_are_not_an_error():
    mats = np.tile(np.eye(4), (2, 1, 1))
    assert not bad(cc.compare(["pot", "plant"], mats, ["plant", "pot"], mats))


def test_moved_and_resized():
    kinds, mats = field()
    moved, big = mats.copy(), mats.copy()
    moved[4, 2, 3] += 0.5
    big[7, :3, :3] *= 1.1
    assert bad(cc.compare(kinds, mats, kinds, moved)) == {"missing": 1, "extra": 1}
    assert bad(cc.compare(kinds, mats, kinds, big)) == {"turned or resized": 1}


def test_a_copy_on_the_border_of_a_cell():
    a = np.eye(4)[None].repeat(1, 0)
    b = a.copy()
    a[0, 0, 3], b[0, 0, 3] = 0.0019999, 0.0020001
    assert not bad(cc.compare(["x"], a, ["x"], b))


def test_self_test_notices_every_fault():
    kinds, mats = field()
    assert cc.self_test(kinds, mats, 0.002, 0.002) == (5, 5)


def test_two_shapes_with_the_name_that_blender_gives_them():
    """Plane and Plane.001 are two plants here, not two copies of one."""
    scene, export = cc.same_names(["Plane", "Plane.001"], ["Plane.001", "Plane"])
    mats = np.tile(np.eye(4), (2, 1, 1))
    mats[1, 0, 3] = 5
    assert bad(cc.compare(scene, mats, export, mats)) == {"other kind": 2}


def test_a_suffix_that_only_the_import_added_is_not_a_kind():
    assert cc.same_names(["pine", "pine"], ["pine", "pine.001"]) == (["pine"] * 2, ["pine"] * 2)
    assert cc.same_names(["pine.001"], ["pine"]) == (["pine"], ["pine"])


SCENE = """
import re, sys, bpy
blend, glb, order = sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
names = ["pino10", "pino2", "Adelfa", "zarza"]
lib = bpy.data.collections.new("LIB")
for i, n in enumerate(names):
    me = bpy.data.meshes.new(n)
    me.from_pydata([(0, 0, 0), (1 + i, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
    lib.objects.link(bpy.data.objects.new(n, me))
g = bpy.data.node_groups.new("g", "GeometryNodeTree")
for way in ("INPUT", "OUTPUT"):
    g.interface.new_socket("G", in_out=way, socket_type="NodeSocketGeometry")
N, L = g.nodes.new, g.links.new
i, o, ci, ip, ix = map(N, ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeCollectionInfo",
                           "GeometryNodeInstanceOnPoints", "GeometryNodeInputIndex"))
ci.inputs["Collection"].default_value = lib
ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True
ip.inputs["Pick Instance"].default_value = True
L(i.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"])
L(ix.outputs[0], ip.inputs["Instance Index"]); L(ip.outputs[0], o.inputs[0])
pts = [(k * 3.0, 1.0, 0.0) for k in range(4)]
me = bpy.data.meshes.new("P"); me.from_pydata(pts, [], [])
ob = bpy.data.objects.new("P", me); S.collection.objects.link(ob)
ob.rotation_euler = (0, 0, 0.4); ob.location = (5, 2, 1)
ob.modifiers.new("g", "NODES").node_group = g
bpy.ops.wm.save_as_mainfile(filepath=blend)
# an exporter that trusts its own order of the names
bpy.context.view_layer.update()
world = ob.matrix_world.copy()
def natural(n):
    parts = re.split(r"(\\d+)", n.lower())
    return [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in parts if t]
listed = sorted(names, key=natural) if order == "blender" else sorted(names)
bpy.data.objects.remove(ob)
from mathutils import Matrix
for p, n in zip(pts, listed):
    c = bpy.data.objects.new(n, bpy.data.meshes[n]); S.collection.objects.link(c)
    c.matrix_world = world @ Matrix.Translation(p)
bpy.ops.export_scene.gltf(filepath=glb)
"""


@pytest.mark.parametrize(("order", "code"), [("blender", 0), ("python", 1)])
def test_on_a_real_scene_and_a_real_glb(tmp_path, order, code):
    pytest.importorskip("bpy")
    make, blend, glb = tmp_path / "make.py", tmp_path / "s.blend", tmp_path / "s.glb"
    make.write_text(SCENE)
    subprocess.run([sys.executable, make, blend, glb, order], check=True, capture_output=True)
    run = subprocess.run([sys.executable, SCRIPT, blend, glb], capture_output=True, text=True)
    assert run.returncode == code, run.stdout + run.stderr
    assert "5 of 5 planted" in run.stdout
    assert ("other kind" in run.stdout) == bool(code)
    copies = tmp_path / "c.json"
    subprocess.run(
        [sys.executable, SCRIPT, blend, "--write", copies], check=True, capture_output=True
    )
    assert len(json.loads(copies.read_text())["copies"]) == 4
    assert (
        subprocess.run([sys.executable, SCRIPT, blend, copies], capture_output=True).returncode == 0
    )
