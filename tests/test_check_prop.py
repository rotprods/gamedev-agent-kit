"""Tests of the skill check-prop-geometry. They need the bpy module, so CI without it skips them."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/check-prop-geometry/scripts/check_prop.py"
EXPORT = {
    ".glb": "bpy.ops.export_scene.gltf(filepath=f, export_format='GLB')",
    ".fbx": "bpy.ops.export_scene.fbx(filepath=f)",
    ".obj": "bpy.ops.wm.obj_export(filepath=f)",
    ".blend": "bpy.ops.wm.save_as_mainfile(filepath=f)",
}

pytest.importorskip("bpy")


def check(*args):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--", *map(str, args)], capture_output=True, text=True
    )
    return done.returncode, done.stdout


def make(path, build):
    code = f"""
import bpy
f = {str(path)!r}
bpy.ops.wm.read_factory_settings(use_empty=True)
cube = bpy.ops.mesh.primitive_cube_add
{build}
bpy.context.view_layer.update()
{EXPORT[path.suffix]}
"""
    subprocess.run([sys.executable, "-c", code], check=True, capture_output=True)
    return path


BOX = "cube(size=1, scale=(4, 2, 0.5))"


def test_selftest():
    code, out = check("--selftest")
    assert code == 0, out
    assert "61/61" in out


@pytest.mark.parametrize("suffix", EXPORT)
def test_every_format_keeps_size_and_axes(tmp_path, suffix):
    prop = make(tmp_path / f"box{suffix}", BOX)
    code, out = check(prop, "--size", 4, 2, 0.5, "--volume", 4, "--pieces", 1, "--holes", 0)
    assert code == 0, out
    code, out = check(prop, "--size", 4, 0.5, 2)
    assert code == 1, out


def test_parts_that_touch_are_not_one_broken_piece(tmp_path):
    build = "cube(size=1)\ncube(size=1, location=(0, 0, 1))"
    code, out = check(make(tmp_path / "stack.glb", build), "--size", 1, 1, 2, "--pieces", 2)
    assert code == 0, out


def test_a_mirrored_part_is_not_inside_out(tmp_path):
    build = "cube(size=1)\nbpy.context.object.scale.x = -1"
    code, out = check(make(tmp_path / "mirror.blend", build), "--volume", 1)
    assert code == 0, out


def test_wrong_file_is_not_a_pass(tmp_path):
    assert check(tmp_path / "nothing.glb")[0] == 2
    (tmp_path / "a.txt").write_text("x")
    assert check(tmp_path / "a.txt")[0] == 2
    (tmp_path / "broken.glb").write_text("x")
    assert check(tmp_path / "broken.glb")[0] == 2


def test_a_loose_piece_inside_out_is_found(tmp_path):
    turn = "bpy.ops.object.mode_set(mode='EDIT')\nbpy.ops.mesh.flip_normals()"
    build = f"cube(size=1)\ncube(size=0.1, location=(2, 0, 0))\n{turn}\n"
    build += "bpy.ops.object.mode_set(mode='OBJECT')"
    code, out = check(make(tmp_path / "loose.glb", build))
    assert code == 1, out
    assert "FAIL INVERTED" in out


def test_a_mesh_too_large_to_test_is_not_a_pass(tmp_path):
    prop = make(tmp_path / "box.glb", BOX)
    code, out = check(prop, "--max-tris", 10)
    assert code == 3, out
    assert "PASS" not in out
    assert check(prop, "--max-tris", 10, "--size", 1, 1, 1)[0] == 1


def test_a_cut_is_compared_with_its_inputs(tmp_path):
    part, tool = make(tmp_path / "part.glb", BOX), make(tmp_path / "tool.glb", "cube(size=1)")
    code, out = check(part, "--op", "cut", "--inputs", part, tool)
    assert code == 1, out
    assert "CUT_NOOP" in out
    assert check(part, "--op", "cut")[0] == 2
    assert check(part, "--op", "cut", "--inputs", part, tmp_path / "nothing.glb")[0] == 2
