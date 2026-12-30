"""The plan checker and finish.py of the skill model-real-building, without network. Scenes need bpy."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins/real-place-modeler/skills/model-real-building"
FINISH = SKILL / "scripts/finish.py"

TOY = """
import sys, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(name, x, metal=0.0, emit=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0))
    m = bpy.data.materials.new(name); m.use_nodes = True
    i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (.6, .1, .1, 1); i["Metallic"].default_value = metal
    i["Emission Color"].default_value = (1, .05, .05, 1); i["Emission Strength"].default_value = emit
    bpy.context.object.data.materials.append(m)
box("paint", 0); box("steel", 2, metal=1.0); box("sign", 4, emit=6.0)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1])
"""


def finish(*args):
    return subprocess.run(
        [sys.executable, str(FINISH), *map(str, args)], capture_output=True, text=True
    )


def test_plan_checker_of_the_page_runs_and_catches_its_fault():
    pytest.importorskip("shapely")
    code = re.search(r"```python\n(.*?)```", (SKILL / "SKILL.md").read_text(), re.S).group(1)
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "OK"


def test_skill_names_its_files_and_is_linked():
    text = (SKILL / "SKILL.md").read_text()
    for path in [*(SKILL / "references").iterdir(), FINISH]:
        assert path.name in text, path.name
    assert (ROOT / ".claude/skills/model-real-building").resolve() == SKILL


def test_finish_gives_grain_and_keeps_the_original(tmp_path):
    for name in ("bpy", "numpy", "scipy", "PIL"):
        pytest.importorskip(name)
    scene, out, tex = tmp_path / "a.blend", tmp_path / "b.blend", tmp_path / "tex"
    done = subprocess.run([sys.executable, "-c", TOY, str(scene)], capture_output=True, text=True)
    assert scene.exists(), done.stderr
    before = scene.read_bytes()
    assert "textures missing" in finish("apply", scene, out, "--tex", tex).stderr
    assert finish("textures", tex, "--px", 128).returncode == 0
    assert "OUT must be another file" in finish("apply", scene, scene, "--tex", tex).stderr
    first = finish("audit", scene).stdout
    assert "FLAT COLOUR: 2 of 3 materials, 12 m2" in first
    assert re.search(r"COLOURED LIGHT.*: 1\n", first)
    assert re.search(r"PURE METAL.*: 1\n", first)
    done = finish("apply", scene, out, "--tex", tex, "--bevel", 0.004)
    assert "'paint': 1, 'plastic': 0, 'metal': 1" in done.stdout, done.stderr
    assert "FLAT COLOUR: 0 of 3 materials" in finish("audit", out).stdout
    assert scene.read_bytes() == before


LOOK = """
import json, struct, sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in bpy.data.objects:
    uv = [d.uv[:] for d in o.data.uv_layers["finish_m"].data]
    size = max(max(q[k] for q in uv) - min(q[k] for q in uv) for k in (0, 1)) * 0.8
    print("SIZE", o.name, round(size, 2), [round(m.width, 3) for m in o.modifiers])
bpy.ops.export_scene.gltf(filepath=sys.argv[2])
data = open(sys.argv[2], "rb").read()
found = json.loads(data[20 : 20 + struct.unpack("<I", data[12:16])[0]])
for m in found["materials"]:
    print("ROUGH", m["name"], round(m["pbrMetallicRoughness"].get("roughnessFactor", 1), 2))
"""


def test_finish_measures_scaled_objects_and_exports_a_valid_gloss(tmp_path):
    for name in ("bpy", "numpy", "scipy", "PIL"):
        pytest.importorskip(name)
    scene, out, tex = tmp_path / "a.blend", tmp_path / "b.blend", tmp_path / "tex"
    toy = TOY.replace(
        "bpy.ops.wm.save",
        """box("matt", 6)
bpy.data.materials["matt"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
for n in bpy.data.objects[:]:
    n.name = n.data.materials[0].name
    n.scale = {"paint": (8, 0.2, 3), "steel": (2, 2, 2)}.get(n.name, (1, 1, 1))
bpy.data.objects.remove(bpy.data.objects["sign"])
bpy.ops.wm.save""",
    )
    subprocess.run([sys.executable, "-c", toy, str(scene)], capture_output=True, check=True)
    finish("textures", tex, "--px", 128)
    done = finish("apply", scene, out, "--tex", tex, "--bevel", 0.004)
    assert "1 objects without chamfer" in done.stdout, done.stderr
    seen = subprocess.run(
        [sys.executable, "-c", LOOK, str(out), str(tmp_path / "b.glb")],
        capture_output=True,
        text=True,
    ).stdout
    assert "SIZE paint 8.0 []" in seen  # a cube scaled into a wall
    assert "SIZE steel 2.0 [0.002]" in seen  # 4 mm in the world
    assert "SIZE matt 1.0 [0.004]" in seen
    rough = dict(re.findall(r"ROUGH (\w+) ([\d.]+)", seen))
    assert set(rough) == {"paint", "steel", "matt"}
    assert all(float(v) <= 1 for v in rough.values()), rough  # glTF does not accept more
