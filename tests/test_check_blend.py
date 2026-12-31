"""Tests of check_blend.py, of the skill blender-mcp. They need bpy, so CI without it skips them."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("bpy")
pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = Path(
    os.environ.get("KIT_DRAFT") or ROOT / ".claude/skills/blender-mcp/scripts/check_blend.py"
)

# A scene with nothing wrong: one cube with a material, a camera and a sun.
BASE = """
import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
def cube(name="Box", **kw):
    bpy.ops.mesh.primitive_cube_add(**kw)
    ob = bpy.context.object
    ob.name = name
    return ob
def material(ob, name="M"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ob.data.materials.append(m)
    return m
def image(name, path=None, space="sRGB", pixels=None, pack=True):
    im = bpy.data.images.new(name, 16, 16, alpha=True)
    im.pixels = pixels or [(i % 7) / 7 for i in range(16 * 16 * 4)]
    if path:
        im.filepath_raw, im.file_format = str(path), "PNG"
        im.save()
        bpy.data.images.remove(im)
        im = bpy.data.images.load(str(path))
        if pack:
            im.pack()
    elif pack:
        im.pack()
    im.colorspace_settings.name = space
    return im
def plug(m, im, socket, via=None):
    t = m.node_tree
    node = t.nodes.new("ShaderNodeTexImage")
    node.image = im
    out = node.outputs["Color"]
    if via:
        mid = t.nodes.new(via)
        t.links.new(out, mid.inputs[0] if via == "NodeReroute" else mid.inputs["Color"])
        out = mid.outputs[0]
    t.links.new(out, t.nodes["Principled BSDF"].inputs[socket])
    return node
box = cube()
mat = material(box)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
S.collection.objects.link(cam)
S.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
S.collection.objects.link(sun)
"""


def run(path, *args):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), str(path), *args], capture_output=True, text=True
    )
    assert "Traceback" not in done.stderr, done.stderr
    return done.returncode, done.stdout


def check(tmp_path, build="", *args):
    """Make the file and check it in one process, because each start of bpy costs time."""
    path = tmp_path / "s.blend"
    code = f"{BASE}\nTMP = Path({str(tmp_path)!r})\n{build}\n"
    code += f"bpy.ops.wm.save_as_mainfile(filepath={str(path)!r})\n"
    code += "import runpy, sys\nprint('CHECK', flush=True)\n"
    code += f"sys.argv = {[str(SCRIPT), str(path), *args]!r}\n"
    code += f"runpy.run_path({str(SCRIPT)!r}, run_name='__main__')\n"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert path.exists() and "CHECK" in done.stdout, done.stderr
    out = done.stdout.split("CHECK\n", 1)[1]
    assert " faults, " in out, done.stderr  # a crash also exits with 1
    return done.returncode, out


FAULTS = {
    "first slot empty": (
        "box.data.materials.clear(); box.data.materials.append(None); "
        "box.data.materials.append(mat)",
        "EMPTY_SLOT Box",
    ),
    "index out of range": (
        "for p in box.data.polygons: p.material_index = 3",
        "MATERIAL_INDEX Box",
    ),
    "image missing": (
        "plug(mat, image('a', TMP / 'a.png', pack=False), 'Base Color'); (TMP / 'a.png').unlink()",
        "IMAGE_MISSING",
    ),
    "image broken": (
        "plug(mat, image('a', TMP / 'a.png', pack=False), 'Base Color')\n"
        "(TMP / 'a.png').write_bytes(b'not a picture')",
        "IMAGE_MISSING",
    ),
    "image black": (
        "plug(mat, image('a', TMP / 'a.png', pixels=[0, 0, 0, 1] * 256), 'Base Color')",
        "IMAGE_BLANK",
    ),
    "image never saved": (
        "plug(mat, image('a', pack=False), 'Base Color')",
        "IMAGE_BLANK",
    ),
    "colour as data": (
        "plug(mat, image('a', space='Non-Color'), 'Base Color')",
        "COLOUR_AS_DATA M",
    ),
    "colour as data through reroute": (
        "plug(mat, image('a', space='Non-Color'), 'Base Color', 'NodeReroute')",
        "COLOUR_AS_DATA M",
    ),
    "normal as sRGB": (
        "plug(mat, image('n'), 'Normal', 'ShaderNodeNormalMap')",
        "NORMAL_AS_COLOUR M",
    ),
    "normal without node": (
        "plug(mat, image('n', space='Non-Color'), 'Normal')",
        "NORMAL_UNCONVERTED M",
    ),
    "driver to nothing": (
        "fc = box.driver_add('location', 0); fc.driver.expression = 'a'\n"
        "v = fc.driver.variables.new(); v.name = 'a'\n"
        "v.targets[0].id = box; v.targets[0].data_path = '[\"gone\"]'",
        "DRIVER Box",
    ),
    "driver syntax": ("box.driver_add('location', 1).driver.expression = '1+'", "DRIVER Box"),
    "driver on a lost property": (
        "box['z'] = 1.0; box.driver_add('[\"z\"]').driver.expression = '2'; del box['z']",
        "DRIVER Box",
    ),
    "driver without target": (
        "fc = box.driver_add('location', 0); fc.driver.expression = 'a'\n"
        "fc.driver.variables.new().name = 'a'",
        "DRIVER Box",
    ),
    "scale not applied": ("box.scale = (2, 1, 1)", "SCALE_NOT_APPLIED Box"),
    "scale of an empty parent": (
        "e = bpy.data.objects.new('Root', None); S.collection.objects.link(e)\n"
        "box.parent = e; e.scale = (3, 3, 3)",
        "SCALE_NOT_APPLIED Box",
    ),
    "scale negative": ("box.scale.x = -1", "SCALE_NEGATIVE Box"),
    "scale not a number": ("box.scale.x = float('nan')", "BAD_NUMBER Box"),
    "boolean without object": ("box.modifiers.new('B', 'BOOLEAN')", "MODIFIER_FAILS Box"),
    "nodes without group": ("box.modifiers.new('G', 'NODES')", "MODIFIER_FAILS Box"),
    "only in viewport": (
        "box.modifiers.new('S', 'SUBSURF').show_render = False",
        "VIEWPORT_ONLY Box",
    ),
    "subdivision zero in render": (
        "md = box.modifiers.new('S', 'SUBSURF'); md.levels = 2; md.render_levels = 0",
        "VIEWPORT_ONLY Box",
    ),
    "hidden in render": ("box.hide_render = True", "HIDDEN_IN_RENDER Box"),
    "hidden by eye": ("box.hide_set(True)", "HIDDEN_IN_VIEWPORT Box"),
    "collection off in render": (
        "c = bpy.data.collections.new('C'); S.collection.children.link(c)\n"
        "c.objects.link(box); S.collection.objects.unlink(box); c.hide_render = True",
        "HIDDEN_IN_RENDER Box",
    ),
    "position beyond any number": ("box.location.x = float('inf')", "BAD_NUMBER Box"),
    "empty first slot of a curve": (
        "c = bpy.data.curves.new('c', 'CURVE'); c.materials.append(None); c.materials.append(mat)\n"
        "S.collection.objects.link(bpy.data.objects.new('Wire', c))",
        "EMPTY_SLOT Wire",
    ),
    "driver inside a material": (
        "i = mat.node_tree.nodes['Principled BSDF'].inputs['Roughness']\n"
        "i.driver_add('default_value').driver.expression = '1+'",
        "DRIVER M:",
    ),
    "no camera": ("bpy.data.objects.remove(cam)", "NO_CAMERA"),
    "camera not set": ("S.camera = None", "NO_CAMERA"),
    "no light": ("bpy.data.objects.remove(sun)", "NO_LIGHT"),
    "keys and a modifier": (
        "box.shape_key_add(name='Basis'); box.shape_key_add(name='A').data[0].co.x += 1\n"
        "box.modifiers.new('M', 'MIRROR')",
        "SHAPE_KEYS_AT_RISK Box",
    ),
    "nothing in the file": (
        "for o in list(bpy.data.objects): bpy.data.objects.remove(o)",
        "EMPTY_SCENE",
    ),
    "index just past the last slot": (
        "for p in box.data.polygons: p.material_index = 1",
        "MATERIAL_INDEX",
    ),
}


@pytest.mark.parametrize("fault", FAULTS)
def test_each_planted_fault_is_found(tmp_path, fault):
    build, word = FAULTS[fault]
    code, out = check(tmp_path, build)
    assert code == 1, out
    assert word in out, out


GOOD = {
    "plain": "",
    "a black metallic map": (
        "plug(mat, image('a', space='Non-Color', pixels=[0, 0, 0, 1] * 256), 'Metallic')"
    ),
    "scaled linked duplicates": (
        "o = bpy.data.objects.new('Two', box.data)\n"
        "S.collection.objects.link(o); o.scale = (2, 2, 2)"
    ),
    "textures wired right": (
        "plug(mat, image('a'), 'Base Color')\n"
        "plug(mat, image('n', space='Non-Color'), 'Normal', 'ShaderNodeNormalMap')\n"
        "plug(mat, image('r', space='Non-Color'), 'Roughness')"
    ),
    "a texture file that is there": (
        "plug(mat, image('a', TMP / 'a.png', pack=False), 'Base Color')"
    ),
    "a flat grey texture": (
        "plug(mat, image('a', TMP / 'a.png', pixels=[0.5, 0.5, 0.5, 1] * 256), 'Base Color')"
    ),
    "a missing image that nothing uses": (
        "n = mat.node_tree.nodes.new('ShaderNodeTexImage')\n"
        "n.image = image('a', TMP / 'a.png', pack=False); (TMP / 'a.png').unlink()"
    ),
    "a boolean cutter shown as wire": (
        "c = cube('Cut', size=1); c.display_type = 'WIRE'; c.hide_render = True\n"
        "box.modifiers.new('B', 'BOOLEAN').object = c; material(c)"
    ),
    "a collision mesh": "c = cube('Box-colonly'); c.hide_render = True",
    "hidden in both": "box.hide_render = True; box.hide_set(True); material(cube('Other'))",
    "a driver that works": (
        "box['k'] = 0.0; box.update_tag(); bpy.context.view_layer.update()\n"
        "fc = box.driver_add('location', 0); fc.driver.expression = 'a * 2'\n"
        "v = fc.driver.variables.new(); v.name = 'a'\n"
        "v.targets[0].id = box; v.targets[0].data_path = '[\"k\"]'"
    ),
    "a bright world and no lamp": (
        "bpy.data.objects.remove(sun); S.world = bpy.data.worlds.new('W')\n"
        "S.world.use_nodes = True\n"
        "S.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)"
    ),
    "a glowing material and no lamp": (
        "bpy.data.objects.remove(sun)\n"
        "p = mat.node_tree.nodes['Principled BSDF']\n"
        "p.inputs['Emission Color'].default_value = (1, 1, 1, 1)\n"
        "p.inputs['Emission Strength'].default_value = 5"
    ),
    "keys and only an armature": (
        "box.shape_key_add(name='Basis'); box.shape_key_add(name='A').data[0].co.x += 1\n"
        "a = bpy.data.objects.new('Rig', bpy.data.armatures.new('Rig'))\n"
        "S.collection.objects.link(a); box.modifiers.new('A', 'ARMATURE').object = a"
    ),
}


@pytest.mark.parametrize("case", GOOD)
def test_a_good_file_passes(tmp_path, case):
    code, out = check(tmp_path, GOOD[case])
    assert code == 0, out


def test_shared_light_data_is_a_note_not_a_fault(tmp_path):
    code, out = check(
        tmp_path, "o = bpy.data.objects.new('Two', sun.data); S.collection.objects.link(o)"
    )
    assert code == 0, out
    assert "note SHARED_LIGHT" in out


def test_a_script_driver_is_a_note_and_never_runs(tmp_path):
    marker = tmp_path / "ran"
    build = (
        "fc = box.driver_add('location', 1)\n"
        f"fc.driver.expression = \"open({str(marker)!r}, 'w').close() or 0\""
    )
    path = tmp_path / "s.blend"
    code, out = check(tmp_path, build)
    marker.unlink(missing_ok=True)
    code, out = run(path)
    assert code == 0, out
    assert "note DRIVER_UNPROVEN" in out
    assert not marker.exists()


def test_an_asset_needs_no_camera_or_light(tmp_path):
    code, out = check(
        tmp_path, "bpy.data.objects.remove(cam); bpy.data.objects.remove(sun)", "--asset"
    )
    assert code == 0, out


def test_keys_that_were_lost_are_found_when_the_count_is_given(tmp_path):
    build = "box.shape_key_add(name='Basis'); box.shape_key_add(name='A').data[0].co.x += 1"
    assert check(tmp_path, build, "--keys", "Box=1")[0] == 0
    code, out = run(tmp_path / "s.blend", "--keys", "Box=2")
    assert code == 1 and "SHAPE_KEYS_LOST Box" in out, out
    code, out = run(tmp_path / "s.blend", "--keys", "Nobody=1")
    assert code == 1 and "SHAPE_KEYS_LOST Nobody" in out, out


@pytest.mark.parametrize("data", [b"", b"BLENDER", b"noise" * 100, None])
def test_a_file_that_cannot_be_read_is_not_a_pass(tmp_path, data):
    path = tmp_path / "x.blend"
    if data is not None:
        path.write_bytes(data)
    assert run(path)[0] == 2


def test_without_bpy_it_says_so(tmp_path):
    (tmp_path / "bpy.py").write_text("raise ImportError('not here')")
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "a.blend"],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(tmp_path)},
    )
    assert done.returncode == 2 and "bpy" in done.stdout and "Traceback" not in done.stderr


@pytest.mark.parametrize("args", [[], ["--keys", "Box"], ["--keys", "Box=x"]])
def test_wrong_use(tmp_path, args):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *([str(tmp_path / "a.blend")] if args else []), *args],
        capture_output=True,
        text=True,
    )
    assert done.returncode == 2 and "Traceback" not in done.stderr
