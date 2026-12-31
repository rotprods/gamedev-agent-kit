"""Tests of check_clothes.py. They need the bpy module, so CI without it skips them."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/make-a-game-person/scripts/check_clothes.py"
if os.environ.get("KIT_DRAFT"):
    SCRIPT = Path(__file__).resolve().parent / "check_clothes.py"

pytest.importorskip("bpy")

# A tube body with two bones and a wider open tube around it. Each test changes one thing.
BUILD = """
import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
def tube(name, radius, z0, z1, caps, segments=32, step=0.025):
    n, turn = round((z1 - z0) / step), 2 * math.pi / segments
    v = [(radius * math.cos(turn * i), radius * math.sin(turn * i), z0 + (z1 - z0) * k / n)
         for k in range(n + 1) for i in range(segments)]
    def at(k, i):
        return k * segments + i % segments
    f = [(at(k, i), at(k, i + 1), at(k + 1, i + 1), at(k + 1, i))
         for k in range(n) for i in range(segments)]
    if caps:
        f += [tuple(reversed(range(segments))), tuple(range(n * segments, (n + 1) * segments))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob
arm = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for name, a, b in (("lower", 0, 0.5), ("upper", 0.5, 1.0), ("far", 2.0, 2.5)):
    bone = arm.data.edit_bones.new(name)
    bone.head, bone.tail = (0, 0, a), (0, 0, b)
    if name == "upper":
        bone.parent = arm.data.edit_bones["lower"]
bpy.ops.object.mode_set(mode="OBJECT")
def bind(ob, weights=None):
    groups = {n: ob.vertex_groups.new(name=n) for n in ("lower", "upper", "far")}
    for v in ob.data.vertices:
        t = min(1.0, max(0.0, (v.co.z - 0.3) / 0.4))
        for n, w in (weights(v) if weights else {"lower": 1 - t, "upper": t}).items():
            if w > 0:
                groups[n].add([v.index], w, "REPLACE")
    ob.modifiers.new("arm", "ARMATURE").object = arm
body = tube("Body", 0.1, 0.0, 1.0, True)
shirt = tube("Shirt", 0.115, 0.2, 0.8, False)
bind(body)
"""
SKIN = """
def mask(test):
    g = body.vertex_groups.new(name='hide')
    g.add([v.index for v in body.data.vertices if test(v.co)], 1, 'REPLACE')
    m = body.modifiers.new('m', 'MASK')
    m.vertex_group, m.invert_vertex_group = 'hide', True
"""


def make(tmp_path, extra="", weights="bind(shirt)"):
    path = tmp_path / "person.blend"
    code = f"{BUILD}\n{weights}\n{SKIN}{extra}\nbpy.ops.wm.save_as_mainfile(filepath={str(path)!r})"
    subprocess.run([sys.executable, "-c", code], check=True, capture_output=True)
    return path


def check(path, *args, poses=None, names=("--body", "Body", "--garment", "Shirt")):
    if poses is not None:
        spec = path.with_suffix(".json")
        spec.write_text(poses if isinstance(poses, str) else json.dumps(poses))
        args = (*args, "--poses", str(spec))
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--", str(path), *names, *map(str, args)],
        capture_output=True,
        text=True,
    )
    assert "Traceback" not in done.stderr, done.stderr
    return done.returncode, done.stdout


BEND = {"bend": {"upper": [30, 0, 0]}}


def test_a_good_person_passes_in_rest_and_bent(tmp_path):
    code, out = check(make(tmp_path), poses=BEND)
    assert code == 0, out
    assert "rest" in out and "bend" in out


def test_skin_through_the_garment_is_counted_and_placed(tmp_path):
    bulge = "for v in body.data.vertices:\n    if abs(v.co.z - 0.65) < 0.03 and v.co.x > 0.08:\n"
    bulge += "        v.co.x += 0.03"
    code, out = check(make(tmp_path, bulge))
    assert code == 1 and "through" in out and "bone upper" in out, out


THIN = """
import bmesh
for ob in (body, shirt):
    for v in ob.data.vertices:
        v.co.x *= 0.4; v.co.y *= 0.4
def cut(ob, test):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if test(v.co)], context="VERTS")
    bm.to_mesh(ob.data); bm.free()
cut(shirt, lambda co: co.y > 0.001)
"""


@pytest.mark.parametrize("take", ["mask(", "cut(body, "])
def test_cloth_seen_through_an_opening_is_on_the_other_side(tmp_path, take):
    """An eye socket, or skin hidden on the back: the ray leaves the body and meets a scarf."""
    code, out = check(make(tmp_path, THIN + take + "lambda co: co.y < -0.02 and 0.3 < co.z < 0.7)"))
    assert "skin through" not in out, out


def test_every_place_with_skin_through_is_named(tmp_path):
    bulge = "for v in body.data.vertices:\n    x = v.co.x\n"
    bulge += "    if (abs(v.co.z - 0.7) < 0.03 and x > 0.08) or (abs(v.co.z - 0.3) < 0.03 and x < -0.08):\n"
    bulge += "        v.co.x *= 1.3"
    code, out = check(make(tmp_path, bulge))
    assert code == 1 and "upper " in out and "lower " in out, out


def test_skin_of_an_open_group_is_not_judged(tmp_path):
    bulge = "g = body.vertex_groups.new(name='ankle')\nfor v in body.data.vertices:\n"
    bulge += "    if abs(v.co.z - 0.65) < 0.03 and v.co.x > 0.08:\n        v.co.x += 0.03\n"
    bulge += "    if abs(v.co.z - 0.65) < 0.06:\n        g.add([v.index], 1, 'REPLACE')"
    path = make(tmp_path, bulge)
    assert check(path)[0] == 1
    code, out = check(path, "--open-group", "ankle")
    assert code == 0, out


def test_hidden_skin_of_an_open_group_is_no_hole(tmp_path):
    more = "g = body.vertex_groups.new(name='neck')\n"
    more += "g.add([v.index for v in body.data.vertices if v.co.z > 0.7], 1, 'REPLACE')\n"
    path = make(tmp_path, more + "mask(lambda co: 0.5 < co.z < 0.9)")
    assert check(path)[0] == 1
    code, out = check(path, "--open-group", "neck")
    assert code == 0, out


def test_one_garment_may_stand_off_more_than_the_others(tmp_path):
    more = "skirt = tube('Skirt', 0.25, 0.1, 0.15, False); bind(skirt)"
    names = ("--body", "Body", "--garment", "Shirt", "Skirt")
    path = make(tmp_path, more)
    assert check(path, names=names)[0] == 1
    code, out = check(path, "--max-gap", "0.08", "Skirt=0.25", names=names)
    assert code == 0, out
    code, out = check(path, "--max-gap", "0.01", "Skirt=0.25", names=names)
    assert code == 1 and "Shirt too far" in out and "Skirt too far" not in out, out
    assert check(path, "--max-gap", "Coat=0.25", names=names)[0] == 2


def test_a_rigid_garment_keeps_its_own_bone(tmp_path):
    path = make(tmp_path, weights="bind(shirt, lambda v: {'far': 1})")
    assert "does not use" in check(path)[1]
    code, out = check(path, "--rigid", "Shirt")
    assert code == 0 and "does not use" not in out, out


def test_a_garment_that_does_not_follow_the_bend(tmp_path):
    code, out = check(make(tmp_path, weights="bind(shirt, lambda v: {'lower': 1})"), poses=BEND)
    assert code == 1, out
    rest, bent = out.split("pose bend")
    assert "through" not in rest and "through" in bent, out


def test_hidden_skin_under_cloth_is_no_hole(tmp_path):
    code, out = check(make(tmp_path, "mask(lambda co: 0.3 < co.z < 0.7)"), poses=BEND)
    assert code == 0, out


def test_hidden_skin_past_the_hem_is_a_hole(tmp_path):
    code, out = check(make(tmp_path, "mask(lambda co: 0.5 < co.z < 0.9)"))
    assert code == 1 and "hole" in out, out


def test_deleted_skin_past_the_hem_is_a_hole(tmp_path):
    cut = "import bmesh\nbm=bmesh.new(); bm.from_mesh(body.data)\n"
    cut += "bmesh.ops.delete(bm, geom=[v for v in bm.verts if 0.5<v.co.z<0.9], context='VERTS')\n"
    cut += "bm.to_mesh(body.data)"
    code, out = check(make(tmp_path, cut))
    assert code == 1 and "hole" in out, out


def test_deleted_skin_under_cloth_is_no_fault(tmp_path):
    cut = "import bmesh\nbm=bmesh.new(); bm.from_mesh(body.data)\n"
    cut += "bmesh.ops.delete(bm, geom=[v for v in bm.verts if 0.3<v.co.z<0.7], context='VERTS')\n"
    cut += "bm.to_mesh(body.data)"
    code, out = check(make(tmp_path, cut), poses=BEND)
    assert code == 0 and "not judged" in out, out


def test_split_seams_are_no_holes(tmp_path):
    split = "import bmesh\nbm=bmesh.new(); bm.from_mesh(body.data)\n"
    split += "bmesh.ops.split_edges(bm, edges=bm.edges[:]); bm.to_mesh(body.data)"
    code, out = check(make(tmp_path, split))
    assert code == 0, out


def test_a_garment_far_from_the_body(tmp_path):
    flap = "for v in shirt.data.vertices:\n    if v.co.z>0.77 and v.co.x>0.1: v.co.x+=0.2"
    code, out = check(make(tmp_path, flap))
    assert code == 1 and "far" in out, out


@pytest.mark.parametrize(
    ("weights", "word"),
    [
        ("bind(shirt, lambda v: {} if v.co.z > 0.75 else {'lower': 1})", "no weight"),
        ("bind(shirt, lambda v: {'far': 1})", "bones that the skin there does not use"),
        ("pass", "no armature"),
    ],
)
def test_bad_weights(tmp_path, weights, word):
    code, out = check(make(tmp_path, weights=weights))
    assert code == 1 and word in out, out


@pytest.mark.parametrize(
    ("extra", "word"),
    [
        ("shirt.data.vertices.add(3)", "in no face"),
        ("tube('cage', 0.12, 0.3, 0.6, False).hide_render = True", "hidden"),
        ("body.vertex_groups.new(name='helper-skirt').add([0, 1, 2], 1, 'REPLACE')", "helper"),
    ],
)
def test_geometry_left_over(tmp_path, extra, word):
    code, out = check(make(tmp_path, extra))
    assert code == 1 and word in out, out


def test_frames_of_an_action(tmp_path):
    key = "arm.pose.bones['upper'].rotation_mode='XYZ'\n"
    key += "for f, a in ((1, 0), (10, 1.4)):\n    arm.pose.bones['upper'].rotation_euler.x=a\n"
    key += "    arm.pose.bones['upper'].keyframe_insert('rotation_euler', frame=f)"
    path = make(tmp_path, key, weights="bind(shirt, lambda v: {'lower': 1})")
    code, out = check(path, "--frames", 10)
    assert code == 1 and "pose frame 10" in out, out


@pytest.mark.parametrize(
    ("poses", "word"),
    [
        ({"x": {"nobone": [1, 0, 0]}}, "no bone"),
        ({"x": {"upper": [0, 0, 0]}}, "did not move"),
        ({"x": {"upper": [float("nan"), 0, 0]}}, "three finite"),
        ({"x": {"upper": "90"}}, "three finite"),
        ({"x": {"upper": [1e300, 0, 0]}}, "three finite"),
        ({"x": {"upper": [10**400, 0, 0]}}, "three finite"),
        ({}, "no pose"),
        ("[", "cannot read"),
    ],
)
def test_a_pose_that_tests_nothing_is_no_pass(tmp_path, poses, word):
    code, out = check(make(tmp_path), poses=poses)
    assert code == 2 and word in out, out


@pytest.mark.parametrize(
    ("extra", "word"),
    [
        ("body.data.flip_normals()", "inward"),
        ("body.data.vertices[0].co.x = float('nan')", "not a number"),
        ("body.scale = (100, 100, 100)", "metres"),
        ("shirt.data.clear_geometry()", "no faces"),
    ],
)
def test_broken_input(tmp_path, extra, word):
    code, out = check(make(tmp_path, extra))
    assert code == 2 and word in out, out


def test_wrong_use(tmp_path):
    path = make(tmp_path)
    assert check(path, names=("--body", "Body", "--garment", "Nothing"))[0] == 2
    assert check(path, names=("--body", "Body", "--garment", "Body"))[0] == 2
    assert check(path, "--frames", "x")[0] == 2
    assert check(path, "--max-gap", "nan")[0] == 2
    assert check(path, "--open-group", "mouht")[0] == 2
    assert check(tmp_path / "none.blend")[0] == 2
    (tmp_path / "bad.blend").write_text("x")
    assert check(tmp_path / "bad.blend")[0] == 2
