"""solve_camera.py: points in metres and pixels give back the camera that took the photo."""

import importlib.util
import json
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
FILE = (
    Path(__file__).resolve().parent.parent
    / "plugins/real-place-modeler/skills/model-real-place/scripts/solve_camera.py"
)
spec = importlib.util.spec_from_file_location("solve_camera", FILE)
solve_camera = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solve_camera)

SIZE = (1920, 1280)
CORNERS = [
    *([x, y, z] for x in (-10, 10) for y in (-5, 5) for z in (0, 12)),
    [0, -5, 15],
    [4, -5, 3],
]
# x, y, z, yaw clockwise from north, pitch, roll, focal length in pixels, centre of the lens in pixels
FAR = [35, -190, 2, -10, 3, 0.5, 4600, 960, 640]
NEAR = [-22, -30, 1.6, 38, 12, -1, 1500, 960, 640]


def picture(camera, noise=0.0, seed=1):
    pixels = solve_camera.project(np.array(camera, float), np.array(CORNERS, float))
    pixels = pixels + np.random.default_rng(seed).normal(0, noise or 1e-9, pixels.shape)
    names = [f"corner {i}" for i in range(len(CORNERS))]
    return [
        {"name": n, "at": p, "pixel": list(q)}
        for n, p, q in zip(names, CORNERS, pixels, strict=True)
    ]


@pytest.mark.parametrize("camera", [FAR, NEAR])
def test_finds_the_camera_without_a_first_guess(camera):
    found = solve_camera.solve(SIZE, picture(camera))
    assert found["rms"] < 0.01
    assert np.allclose(found["camera"][:7], camera[:7], rtol=1e-3, atol=0.02)


def test_the_uncertainty_holds_the_real_place():
    for seed in range(5):
        found = solve_camera.solve(SIZE, picture(FAR, noise=1, seed=seed))
        away = np.abs(np.array(found["camera"][:3]) - FAR[:3])
        assert (away < 4 * np.array(found["plus_minus"][:3])).all(), seed


def test_names_the_point_that_does_not_fit():
    points = picture(NEAR, noise=0.5)
    points[3]["pixel"][0] += 60
    found = solve_camera.solve(SIZE, points)
    assert found["suspect"] == "corner 3"
    assert solve_camera.solve(SIZE, picture(NEAR, noise=0.5))["suspect"] is None


def test_an_edge_can_give_only_one_number():
    points = picture(NEAR)
    points[0]["pixel"][1] = None
    points[5]["pixel"][0] = None
    assert np.allclose(solve_camera.solve(SIZE, points)["camera"][:3], NEAR[:3], atol=0.05)


def test_cropped_photo():
    camera = [*NEAR[:7], 700, 900]
    straight = solve_camera.solve(SIZE, picture(camera))
    cropped = solve_camera.solve(SIZE, picture(camera), cropped=True)
    assert cropped["rms"] < 0.01 < straight["rms"]
    assert np.allclose(cropped["camera"], camera, rtol=1e-3, atol=0.05)


def test_height_over_a_known_place():
    found = solve_camera.solve(SIZE, picture(NEAR, noise=0.3))
    column, row = solve_camera.project(np.array(NEAR, float), np.array([[3.0, -5, 9.5]]))[0]
    ridge = solve_camera.height(found, [3, -5], row)
    assert abs(ridge["z"] - 9.5) < 4 * ridge["plus_minus"] < 0.5
    assert abs(ridge["column"] - column) < 3


def test_refuses_what_it_cannot_solve():
    with pytest.raises(ValueError, match="at least 6"):
        solve_camera.solve(SIZE, picture(NEAR)[:5])
    flat = [p for p in picture(NEAR) if p["at"][1] == -5]
    with pytest.raises(ValueError, match="one plane"):
        solve_camera.solve(SIZE, flat)


def test_command(tmp_path, capsys):
    data = {"photo": "refs/front.jpg", "size": SIZE, "points": picture(NEAR)}
    data["heights"] = [{"name": "ridge", "xy": [0, -5], "row": 500}]
    (tmp_path / "front.json").write_text(json.dumps(data))
    assert solve_camera.main([str(tmp_path / "front.json")]) == 0
    assert "ridge" in capsys.readouterr().out
    saved = json.loads((tmp_path / "front_solved.json").read_text())
    assert saved["blender"]["photo"] == "refs/front.jpg"
    assert abs(saved["blender"]["lens"] - 1500 * 36 / 1920) < 0.1


def test_blender_sees_the_same(tmp_path):
    if importlib.util.find_spec("bpy") is None:
        pytest.skip("needs bpy")
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    camera = [*NEAR[:7], 700, 900]
    found = solve_camera.solve(SIZE, picture(camera), cropped=True)
    thing = solve_camera.add_to_blender("CAM_front", solve_camera.blender(found, SIZE))
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    bpy.context.view_layer.update()
    for point in picture(camera):
        x, y, _ = world_to_camera_view(scene, thing, Vector(point["at"]))
        assert abs(x * SIZE[0] - point["pixel"][0]) < 0.5
        assert abs((1 - y) * SIZE[1] - point["pixel"][1]) < 0.5
