"""photo_camera.py: points in metres and pixels give back the camera that took the photo."""

import importlib.util
import json
import math
import random
from pathlib import Path

import pytest

FILE = (
    Path(__file__).resolve().parent.parent
    / "plugins/real-place-modeler/skills/model-real-place/scripts/photo_camera.py"
)
spec = importlib.util.spec_from_file_location("photo_camera", FILE)
photo_camera = importlib.util.module_from_spec(spec)
spec.loader.exec_module(photo_camera)

SIZE = (1920, 1280)
CORNERS = [
    *([x, y, z] for x in (-10, 10) for y in (-5, 5) for z in (0, 12)),
    [0, -5, 15],
    [4, -5, 3],
]


def shot(position, azimuth, pitch, roll, focal, centre=(960, 640)):
    camera = {"size": SIZE, "position": position, "azimuth": azimuth, "pitch": pitch}
    hfov = 2 * math.degrees(math.atan(SIZE[0] / 2 / focal))
    return camera | {"roll": roll, "hfov": hfov, "centre": centre}


FAR = shot([35, -190, 2], 350, 3, 0.5, 4600)  # a long lens
NEAR = shot([-22, -30, 1.6], 38, 12, -1, 1500)
CUT = shot([-22, -30, 1.6], 38, 12, -1, 1500, (700, 800))


def picture(camera, noise=0.0, seed=1):
    chance = random.Random(seed)
    points = []
    for i, place in enumerate(CORNERS):
        x, y = photo_camera.project(photo_camera.values_of(camera), place)
        pixel = [x + chance.gauss(0, noise), y + chance.gauss(0, noise)]
        points.append({"name": f"corner {i}", "world": place, "pixel": pixel})
    return points


def off(found, camera):
    return math.dist(found["position"], camera["position"])


@pytest.mark.parametrize("camera", [FAR, NEAR])
def test_finds_the_camera_without_a_first_guess(camera):
    found = photo_camera.solve(SIZE, picture(camera))
    assert found["error"] < 0.01 and off(found, camera) < 0.05
    for key in ("azimuth", "pitch", "roll", "hfov"):
        assert found[key] == pytest.approx(camera[key], abs=0.01), key


def test_the_uncertainty_holds_the_real_place():
    for seed in range(5):
        found = photo_camera.solve(SIZE, picture(FAR, noise=1, seed=seed))
        for i in range(3):
            away = abs(found["position"][i] - FAR["position"][i])
            assert away < 4 * found["plus_minus"][i], (seed, i)
    assert found["plus_minus"][1] > 1  # a long lens does not fix the distance


def test_leaves_out_the_point_that_does_not_fit():
    points = picture(NEAR, noise=0.5)
    points[3]["pixel"][0] += 60
    found = photo_camera.solve(SIZE, points)
    assert found["left_out"] == "corner 3" and off(found, NEAR) < 1
    assert photo_camera.solve(SIZE, picture(NEAR, noise=0.5))["left_out"] is None


def test_an_edge_can_give_only_one_number():
    points = picture(NEAR)
    points[0]["pixel"][1] = None
    points[5]["pixel"][0] = None
    assert off(photo_camera.solve(SIZE, points), NEAR) < 0.05


def test_cropped_photo():
    straight = photo_camera.solve(SIZE, picture(CUT))
    cropped = photo_camera.solve(SIZE, picture(CUT), cropped=True)
    assert cropped["error"] < 0.01 < straight["error"]
    assert off(cropped, CUT) < 0.05 and cropped["centre"] == pytest.approx([700, 800], abs=1)


def test_height_over_a_known_place():
    found = photo_camera.solve(SIZE, picture(NEAR, noise=0.3))
    column, row = photo_camera.project(photo_camera.values_of(NEAR), [3, -5, 9.5])
    ridge = photo_camera.height(found, [3, -5], row)
    assert abs(ridge["z"] - 9.5) < 4 * ridge["plus_minus"] < 0.6
    assert abs(ridge["column"] - column) < 3


def test_refuses_what_it_cannot_solve():
    with pytest.raises(ValueError, match="at least 6"):
        photo_camera.solve(SIZE, picture(NEAR)[:5])
    flat = [p for p in picture(NEAR) if p["world"][1] == -5]
    with pytest.raises(ValueError, match="one plane"):
        photo_camera.solve(SIZE, flat)


def test_a_pixel_out_of_the_photo_is_an_error():
    with pytest.raises(ValueError, match="outside the photo"):
        photo_camera.solve((1280, 1920), picture(NEAR))  # width and height changed over


@pytest.mark.parametrize("fault", ["rows counted from the bottom", "two wrong points"])
def test_a_camera_that_does_not_fit_is_not_saved(tmp_path, capsys, fault):
    points = picture(NEAR)
    for i, point in enumerate(points):
        if fault != "two wrong points":
            point["pixel"][1] = SIZE[1] - point["pixel"][1]
        elif i in (2, 5):
            point["pixel"][0] += 300
    file, cameras = tmp_path / "front.json", tmp_path / "cameras.json"
    file.write_text(json.dumps({"size": SIZE, "points": points}))
    cameras.write_text(json.dumps({"CAM_other": {}}))
    assert photo_camera.main(["solve", str(file), str(cameras), "CAM_front"]) == 1
    said = capsys.readouterr().out
    assert "not saved" in said and "math" not in said
    assert list(json.loads(cameras.read_text())) == ["CAM_other"]


def test_command(tmp_path, capsys):
    data = {"photo": "refs/front.jpg", "size": SIZE, "points": picture(NEAR)}
    data["heights"] = [{"name": "ridge", "xy": [0, -5], "row": 500}]
    points, cameras = tmp_path / "front.json", tmp_path / "cameras.json"
    points.write_text(json.dumps(data))
    assert photo_camera.main(["solve", str(points), str(cameras), "CAM_front"]) == 0
    said = capsys.readouterr().out
    assert "ridge" in said and "PASS" in said
    saved = json.loads(cameras.read_text())["CAM_front"]
    assert saved["photo"] == "refs/front.jpg" and "ridge" in saved["heights"]


def test_a_test_point_does_not_move_the_camera(tmp_path, capsys):
    points = picture(NEAR)
    points[9] |= {"check": True, "pixel": [points[9]["pixel"][0] + 100, points[9]["pixel"][1]]}
    file, cameras = tmp_path / "front.json", tmp_path / "cameras.json"
    file.write_text(json.dumps({"size": SIZE, "points": points}))
    assert photo_camera.main(["solve", str(file), str(cameras), "CAM_front"]) == 1
    assert "FAIL" in capsys.readouterr().out
    assert off(json.loads(cameras.read_text())["CAM_front"], NEAR) < 0.05


def test_blender_sees_the_same(tmp_path):
    if importlib.util.find_spec("bpy") is None:
        pytest.skip("needs bpy")
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    found = photo_camera.solve(SIZE, picture(CUT), cropped=True)
    thing = photo_camera.add_to_blender("CAM_front", found | {"photo": "refs/front.jpg"})
    assert (thing["width"], thing["height"], thing["photo"]) == (*SIZE, "refs/front.jpg")
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = SIZE
    bpy.context.view_layer.update()
    for point in picture(CUT):
        x, y, _ = world_to_camera_view(scene, thing, Vector(point["world"]))
        assert abs(x * SIZE[0] - point["pixel"][0]) < 0.5
        assert abs((1 - y) * SIZE[1] - point["pixel"][1]) < 0.5
        # and back: the line through that pixel goes through the place
        start, way = photo_camera.ray(found, *point["pixel"])
        far = math.dist(start, point["world"])
        assert math.dist([s + far * w for s, w in zip(start, way)], point["world"]) < 0.05
