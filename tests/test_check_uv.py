"""Tests of check_uv.py, of the skill game-asset-conventions."""

import importlib.util
import re
import sys
import time
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / ".claude/skills/game-asset-conventions/scripts/check_uv.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


cu = load("check_uv", SCRIPT)
glb = load("glb_for_uv", HERE / "test_check_glb.py")

SQUARE = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
TWO = [(0, 1, 2), (0, 2, 3)]


def cube(shared=False, mirror=0, stretch=1.0, skew=0.0):
    """UV and 3D triangles of a cube of 1 m. Its six faces are squares of 0.25 in a grid of 3 x 2."""
    uv, tri = [], []
    for face in range(6):
        axis, side = face % 3, face // 3
        points = np.zeros((4, 3))
        points[:, axis] = side
        points[:, (axis + 1) % 3], points[:, (axis + 2) % 3] = SQUARE.T
        flat = SQUARE.copy()
        if not side:  # seen from the other side
            flat[:, 0] = 1 - flat[:, 0]
        if face < mirror:
            flat[:, 0] = 1 - flat[:, 0]
        flat = flat * (stretch, 1) + flat[:, 1:] * (skew, 0)
        cell = 0 if shared and face == 1 else face
        flat = flat * 0.25 + (0.33 * (cell % 3) + 0.03, 0.4 * (cell // 3) + 0.03)
        for t in TWO:
            corners = list(t) if side else list(t)[::-1]
            tri.append(points[corners])
            uv.append(flat[corners])
    return np.array(uv), np.array(tri)


def test_a_cube_with_six_islands():
    m = cu.measure(*cube())
    assert m["overlap"] == 0
    assert m["mirrored"] == 0
    assert m["stretch_mean"] == pytest.approx(1) and m["stretch_worst"] == pytest.approx(1)
    assert m["spread"] == pytest.approx(0, abs=1e-9)


def test_two_faces_on_the_same_place():
    assert cu.measure(*cube(shared=True))["overlap"] == pytest.approx(0.2, abs=0.01)


def test_mirrored_triangles_are_counted():
    assert cu.measure(*cube(mirror=1))["mirrored"] == 2


@pytest.mark.parametrize("change", [{"stretch": 0.5}, {"skew": 0.2, "stretch": 0.8}])
def test_a_stretched_or_skewed_map(change):
    assert cu.measure(*cube(**change))["stretch_mean"] > 1.3


def test_one_face_with_more_pixels_than_the_rest():
    uv, tri = cube()
    uv[:2] = 0.03 + (uv[:2] - 0.03) * 0.25
    assert cu.measure(uv, tri)["spread"] > 0.2


def test_neighbours_in_one_island_do_not_overlap():
    # a fan of thin triangles: every edge is shared, and none is straight on the grid
    a = np.linspace(0, 2 * np.pi, 98)
    ring = 0.5 + 0.41 * np.stack([np.cos(a), np.sin(a)], 1)
    uv = np.array([((0.5, 0.5), ring[i], ring[i + 1]) for i in range(97)])
    assert cu.measure(uv, np.dstack([uv, np.zeros((97, 3))]))["overlap"] == 0


def test_small_faces_beside_a_long_one_are_not_collapsed():
    uv, tri = cube()
    long = np.array([[(0, 0), (200, 0), (200, 1)]], float)
    m = cu.measure(np.concatenate([uv * 0.005 + (0, 5), long]), np.concatenate([tri, tri[:1] + 9]))
    assert m["collapsed"] == 0


@pytest.mark.parametrize("far", [0, 7, 200])
def test_one_island_far_away_does_not_change_the_overlap(far):
    uv, tri = cube(shared=True)
    uv[-2:] += far
    assert cu.measure(uv, tri)["overlap"] == pytest.approx(0.2, abs=0.01)


def test_many_faces_over_the_whole_picture_are_quick():
    uv = np.tile(SQUARE[np.array(TWO)], (1500, 1, 1))
    start = time.monotonic()
    assert cu.measure(uv, np.dstack([uv, np.zeros((3000, 3))]))["overlap"] == 1
    assert time.monotonic() - start < 15


def run(capsys, path, *args):
    code = cu.main([str(path), *args])
    return code, capsys.readouterr().out


def model(tmp_path, uv=None):
    m = glb.Model()
    if uv:
        m.uv = [uv(i // 4, p) for i, p in enumerate(m.uv)]
    return m.build().glb(tmp_path / "a.glb")


def grid(face, p):
    return [0.03 + 0.33 * (face % 3) + p[0] * 0.25, 0.03 + 0.4 * (face // 3) + p[1] * 0.25]


def test_a_file_with_islands_apart_passes(tmp_path, capsys):
    code, out = run(capsys, model(tmp_path, grid))
    assert code == 0 and "0 faults" in out


def test_a_file_with_six_faces_on_one_square(tmp_path, capsys):
    code, out = run(capsys, model(tmp_path))
    assert code == 1 and "OVERLAP" in out and "M_Box" in out
    assert run(capsys, model(tmp_path), "--allow-overlap")[0] == 0


def test_a_palette_passes_only_with_its_flag(tmp_path, capsys):
    path = model(tmp_path, lambda face, p: [0.1 + 0.1 * face, 0.5])
    code, out = run(capsys, path)
    assert code == 1 and "COLLAPSED" in out
    assert run(capsys, path, "--palette-uv")[0] == 0


def test_the_same_mesh_twice_in_the_scene_is_not_an_overlap(tmp_path, capsys):
    m = glb.Model()
    m.uv = [grid(i // 4, p) for i, p in enumerate(m.uv)]
    m.build()
    m.j["nodes"].append({"name": "SM_Box_02", "mesh": 0, "translation": [3, 0, 0]})
    m.j["scenes"][0]["nodes"].append(1)
    assert run(capsys, m.glb(tmp_path / "a.glb"))[0] == 0


def test_two_meshes_on_one_place_of_one_material(tmp_path, capsys):
    m = glb.Model()
    m.uv = [grid(i // 4, p) for i, p in enumerate(m.uv)]
    m.build()
    m.j["meshes"].append({"name": "SM_Lid", "primitives": [m.prim()]})
    m.j["nodes"].append({"name": "SM_Lid_01", "mesh": 1})
    m.j["scenes"][0]["nodes"].append(1)
    code, out = run(capsys, m.glb(tmp_path / "a.glb"))
    assert code == 1 and "SM_Lid" in out


def boxes():
    m = glb.Model()
    m.uv = [grid(i // 4, p) for i, p in enumerate(m.uv)]
    return m.build()


def number(out, word):
    return float(re.search(rf"{word} ([\d.]+)", out)[1])


def test_a_mirrored_object_reads_backwards(tmp_path, capsys):
    def one_way():
        m = glb.Model()
        flip = [False, True, False, False, False, False]
        m.uv = [grid(i // 4, (1 - p[0], p[1]) if flip[i // 4] else p) for i, p in enumerate(m.uv)]
        return m.build()

    plain = number(run(capsys, one_way().glb(tmp_path / "a.glb"))[1], "mirrored")
    assert plain != 6
    m = one_way()
    m.j["nodes"][0]["scale"] = [-1, 1, 1]
    assert number(run(capsys, m.glb(tmp_path / "b.glb"))[1], "mirrored") == 12 - plain


def test_the_transform_of_the_texture_counts(tmp_path, capsys):
    before = number(run(capsys, boxes().glb(tmp_path / "a.glb"))[1], "stretch")
    m = glb.Model()
    m.uv = [[u / 4, v] for u, v in (grid(i // 4, p) for i, p in enumerate(m.uv))]
    m.build()
    texture = m.j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]
    texture["extensions"] = {"KHR_texture_transform": {"scale": [4, 1]}}
    assert number(run(capsys, m.glb(tmp_path / "b.glb"))[1], "stretch") == before


def test_a_skinned_mesh_ignores_its_own_node(tmp_path, capsys):
    before = number(run(capsys, boxes().glb(tmp_path / "a.glb"))[1], "stretch")
    m = boxes()
    n = len(m.pos)
    m.prim()["attributes"] |= {
        "JOINTS_0": m.acc([[0, 0, 0, 0]] * n, glb.U8),
        "WEIGHTS_0": m.acc([[1.0, 0.0, 0.0, 0.0]] * n),
    }
    m.j["nodes"][0] |= {"skin": 0, "scale": [9, 1, 1]}
    m.j["nodes"].append({"name": "root"})
    m.j["scenes"][0]["nodes"].append(1)
    m.j["skins"] = [{"joints": [1]}]
    assert number(run(capsys, m.glb(tmp_path / "b.glb"))[1], "stretch") == before


def test_two_materials_with_one_name_are_two(tmp_path, capsys):
    m = boxes()
    m.j["materials"].append(dict(m.j["materials"][0]))
    m.j["meshes"].append({"name": "SM_Lid", "primitives": [m.prim() | {"material": 1}]})
    m.j["nodes"].append({"name": "SM_Lid_01", "mesh": 1})
    m.j["scenes"][0]["nodes"].append(1)
    assert run(capsys, m.glb(tmp_path / "a.glb"))[0] == 0


def test_no_uv_no_mesh_or_no_file_is_not_a_pass(tmp_path, capsys):
    m = glb.Model().build()
    del m.prim()["attributes"]["TEXCOORD_0"]
    code, out = run(capsys, m.glb(tmp_path / "a.glb"))
    assert code == 1 and "NO_UV" in out
    m = glb.Model().build()
    del m.j["nodes"][0]["mesh"]
    code, out = run(capsys, m.glb(tmp_path / "b.glb"))
    assert code == 2 and "no triangles" in out
    (tmp_path / "c.glb").write_bytes(b"no")
    assert run(capsys, tmp_path / "c.glb")[0] in (1, 2)
    assert run(capsys, tmp_path / "none.glb")[0] == 2


def test_a_uv_that_is_not_a_number(tmp_path, capsys):
    path = model(tmp_path, lambda face, p: [float("nan"), p[1]])
    code, out = run(capsys, path)
    assert code == 1 and "BROKEN" in out
