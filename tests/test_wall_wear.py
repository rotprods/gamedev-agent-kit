"""Tests of wall_wear.py, of the skill build-city-block. They need bpy: without it, they are skipped."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("bpy")
SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "plugins/game-studio/skills/build-city-block/scripts/wall_wear.py"
)
spec = importlib.util.spec_from_file_location("wall_wear", SCRIPT)
ww = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ww)
BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box(low, high):
    p = np.array([[(low, high)[k >> i & 1][i] for i in range(3)] for k in range(8)], float)
    return np.concatenate([[p[[a, b, c]], p[[a, c, d]]] for a, b, c, d in BOX])


def quad(x0, x1, z0, z1):
    a, b, c, d = (x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0)
    return np.array([[a, b, c], [a, c, d]], float)


WALL = np.concatenate(
    [quad(-2, 2, 0, 1.5), quad(-2, 0, 1.5, 2.5), quad(1, 2, 1.5, 2.5), quad(-2, 2, 2.5, 4)]
)
GROUND = box((-3, -0.5, -0.2), (3, 3, 0))
SILL = box((-0.1, -0.02, 1.38), (1.1, 0.12, 1.5))
PIPE = box((-1.55, 0.03, 0.1), (-1.45, 0.13, 3.9))
BRACKET = box((-1.57, -0.01, 2), (-1.43, 0.14, 2.04))
SUN = (0.3, 0.8, 0.9)


def masks(*others):
    return ww.compute(WALL, np.concatenate(others), SUN)


@pytest.fixture(scope="module")
def whole():
    return masks(GROUND, SILL, PIPE, BRACKET)


def test_each_cause_is_found(whole):
    _, _, found = whole
    assert [len(found[k]) for k in ("ledges", "pipes", "brackets")] == [1, 1, 1]


def test_the_marks_are_where_their_cause_is(whole):
    m, (x, z), _ = whole
    under = (x > -0.2) & (x < 1.2) & (z < 1.38)
    assert m["runoff"][under].max() > 0.5 and m["runoff"][~under].max() < 0.01
    assert m["rust"][abs(x + 1.5) < 0.4].max() > 0.5 and m["rust"][abs(x + 1.5) > 0.4].max() < 0.01
    assert m["soot"][(z > 1.3) & (z < 1.36) & (x > 0.1) & (x < 0.9)].min() > 0.3
    assert m["splash"][z > 2].max() < 0.01
    assert max(v[(x > 0.05) & (x < 0.95) & (z > 1.55) & (z < 2.45)].max() for v in m.values()) == 0


def test_without_the_sill_only_its_marks_go(whole):
    m, (x, z), _ = whole
    less, _, found = masks(GROUND, PIPE, BRACKET)
    assert not found["ledges"] and less["runoff"].max() == 0
    away = (x < -0.6) | (z > 1.9)
    for k in ww.MARKS:
        assert abs(less[k] - m[k])[away].max() < 1e-6, k


def test_a_thin_frame_makes_no_dirty_outline(whole):
    m, _, _ = whole
    more, _, _ = masks(GROUND, SILL, PIPE, BRACKET, box((-0.1, -0.01, 2.5), (1.1, 0.03, 2.6)))
    assert abs(more["soot"] - m["soot"]).max() < 1e-6


def test_no_ground_and_no_causes():
    m, _, found = ww.compute(WALL, np.zeros((0, 3, 3)))
    assert not any(found.values()) and m["soot"].max() == 0 and m["fade"].max() == 0


def test_the_ground_can_be_high():
    m, (_, z), _ = masks(box((-3, -0.5, -0.2), (3, 3, 0.4)))
    assert m["splash"][(z > 0.4) & (z < 0.45)].mean() > 0.3


def test_fallen_coat_has_an_edge():
    flake = np.zeros((40, 40))
    flake[10:30, 10:30] = 1
    n = ww.relief(flake, 0.0125)
    assert np.allclose(n[20, 20], (0, 0, 1)) and np.allclose(n[5, 5], (0, 0, 1))
    assert n[20, 10, 0] > 0.05 and n[20, 29, 0] < -0.05  # the left edge goes down to the right
    assert n[10, 20, 1] > 0.05 and n[29, 20, 1] < -0.05
    assert np.allclose(np.linalg.norm(n, axis=2), 1)


def test_a_scene_in_blender(tmp_path):
    scene = tmp_path / "house.blend"
    make = f"""
import bpy, numpy as np, math
bpy.ops.wm.read_factory_settings(use_empty=True)
def add(name, tri):
    me = bpy.data.meshes.new(name)
    v = np.array(tri).reshape(-1, 3)
    me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler.z = 2; ob.location = (5, 7, 0)
add("Wall", {WALL.tolist()!r}); add("Sill", {SILL.tolist()!r}); add("Ground", {GROUND.tolist()!r})
bpy.ops.wm.save_as_mainfile(filepath={str(scene)!r})
"""
    subprocess.run([sys.executable, "-c", make], check=True, capture_output=True)
    out = tmp_path / "maps"
    args = ["--out", out, "--save", tmp_path / "worn.blend", "--without", "damp"]
    done = subprocess.run(
        [sys.executable, SCRIPT, scene, "--", "Wall", *args], capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    assert "1 ledges, 0 pipes, 0 brackets" in done.stdout
    assert (
        (out / "wear_normal.png").exists()
        and (out / "wear_colour.png").exists()
        and (tmp_path / "worn.blend").exists()
    )
    assert not (out / "mask_damp.png").exists()
    wrong = subprocess.run(
        [sys.executable, SCRIPT, scene, "--", "Ground", "--out", out],
        capture_output=True,
        text=True,
    )
    assert wrong.returncode == 2 and "Traceback" not in wrong.stderr
