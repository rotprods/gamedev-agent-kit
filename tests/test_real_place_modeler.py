"""The scripts of the plugin real-place-modeler, without network. Blender parts need bpy."""

import importlib.util
import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "real-place-modeler"
SKILL = PLUGIN / "skills" / "model-real-place"
SCRIPTS = SKILL / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fetch = load("fetch_place")
SQUARE = [[-5, -10], [5, -10], [5, 10], [-5, 10]]


def test_frame_is_in_metres():
    frame = fetch.Frame(40.0, -3.0)
    x, y = frame.xy(40.001, -2.999)
    # Lengths of a thousandth of a degree at 40 N on WGS84
    assert x == pytest.approx(85.39, abs=0.01)
    assert y == pytest.approx(111.03, abs=0.01)
    assert frame.ll(x, y) == pytest.approx((40.001, -2.999))


def test_asc_grid_reads_north_first_and_refuses_holes():
    text = "junk\nncols 2\nnrows 2\nxllcorner 0\nyllcorner 0\ncellsize 1\n 1 2\n 3 4\n--wcs--\n"
    raster = fetch.read_asc(text)
    assert raster.at(1.5, 0.5) == pytest.approx(1, abs=0.01)
    assert raster.at(0.5, 1.5) == pytest.approx(4, abs=0.01)
    with pytest.raises(ValueError):
        fetch.read_asc(text.replace(" 4", " -9999"))
    with pytest.raises(ValueError):
        fetch.read_asc(text.replace(" 3 4", " 3"))


@pytest.mark.parametrize("kind", range(5))
def test_png_filters(kind):
    pixels = [[(10 * x + y, 200 - x, 7 * y) for x in range(4)] for y in range(3)]
    flat = [[v for p in row for v in p] for row in pixels]
    raw = b""
    for y, row in enumerate(flat):
        above = flat[y - 1] if y else [0] * 12
        raw += bytes([kind])
        for i, value in enumerate(row):
            a, b, c = (
                row[i - 3] if i > 2 else 0,
                above[i],
                above[i - 3] if i > 2 else 0,
            )
            p = a + b - c
            paeth = min((a, b, c), key=lambda v: abs(p - v))
            raw += bytes([(value - [0, a, b, (a + b) // 2, paeth][kind]) % 256])

    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + b"\0\0\0\0"

    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 3, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    assert fetch.read_png(data) == (4, 3, 3, bytearray(v for row in flat for v in row))


def test_numbers_and_heights():
    assert fetch.number("12,5 m") == 12.5
    assert fetch.number("10 ft") == pytest.approx(3.048)
    assert fetch.number("tall") is None
    assert fetch.height_of({"height": "9", "building:levels": "2"}) == (9, "osm height")
    assert fetch.height_of({"building:levels": "2"}) == (6.4, "osm levels")
    assert fetch.height_of({}) == (None, "unknown")


def test_relation_in_pieces_with_a_courtyard():
    frame = fetch.Frame(40, -3)
    corners = {1: (0, 0), 2: (20, 0), 3: (20, 20), 4: (0, 20), 5: (5, 5), 6: (9, 5), 7: (9, 9)}
    nodes = [
        {"type": "node", "id": i, "lat": frame.ll(*p)[0], "lon": frame.ll(*p)[1]}
        for i, p in corners.items()
    ]
    ways = [
        {"type": "way", "id": 1, "nodes": [1, 2, 3]},
        {"type": "way", "id": 2, "nodes": [1, 4, 3]},
        {"type": "way", "id": 3, "nodes": [5, 6, 7, 5]},
    ]
    members = [
        {"type": "way", "ref": i, "role": r} for i, r in ((1, "outer"), (2, "outer"), (3, "inner"))
    ]
    relation = {"type": "relation", "id": 9, "members": members, "tags": {"building": "yes"}}
    (building,) = fetch.read_osm([*nodes, *ways, relation], frame)["buildings"]
    assert sorted(map(tuple, building["outline"])) == [(0, 0), (0, 20), (20, 0), (20, 20)]
    assert len(building["holes"][0]) == 3
    assert building["height"] is None


def test_water_squares_and_walls():
    frame = fetch.Frame(40, -3)
    corners = {1: (0, 0), 2: (20, 0), 3: (20, 20), 4: (0, 20)}
    elements = [
        {"type": "node", "id": i, "lat": frame.ll(*p)[0], "lon": frame.ll(*p)[1]}
        for i, p in corners.items()
    ]
    ring = [1, 2, 3, 4, 1]
    for number, tags in enumerate(
        (
            {"natural": "water"},
            {"highway": "pedestrian", "area": "yes"},
            {"highway": "footway"},
            {"barrier": "wall", "height": "1.2"},
        )
    ):
        elements.append({"type": "way", "id": number, "nodes": ring, "tags": tags})
    found = fetch.read_osm(elements, frame)
    assert [a["kind"] for a in found["areas"]] == ["water", "paved"]
    assert [r["kind"] for r in found["roads"]] == ["footway"]
    assert [(b["kind"], b["height"]) for b in found["barriers"]] == [("wall", 1.2)]


def test_lidar_height(tmp_path):
    laspy = pytest.importorskip("laspy")
    pyproj = pytest.importorskip("pyproj")
    np = pytest.importorskip("numpy")
    frame = fetch.Frame(40.0, -3.5)
    x, y = (v.ravel() for v in np.meshgrid(np.arange(-12, 12, 0.5), np.arange(-15, 15, 0.5)))
    roof = (abs(x) < 5) & (abs(y) < 10)
    to_utm = pyproj.Transformer.from_crs(4326, 25830, always_xy=True)
    cloud = laspy.create(point_format=6, file_version="1.4")
    cloud.header.scales, cloud.header.offsets = [0.001] * 3, [450000, 4427000, 0]
    cloud.x, cloud.y = to_utm.transform(frame.lon + x / frame.mx, frame.lat + y / frame.my)
    cloud.z = np.where(roof, 607.0, 600.0)
    cloud.classification = np.where(roof, 6, 2)
    cloud.write(tmp_path / "a.las")
    building = {"outline": SQUARE, "height": None}
    far = {"outline": [[p[0] + 500, p[1]] for p in SQUARE], "height": None}
    assert fetch.lidar_heights([tmp_path / "a.las"], 25830, frame, [building, far]) == 1
    assert building["height"] == pytest.approx(7, abs=0.01)
    assert building["height_source"] == "lidar"
    assert far["height"] is None


def test_new_project_keeps_what_exists(tmp_path):
    folder = tmp_path / "place"
    folder.mkdir()
    (folder / "PROGRESS.md").write_text("mine")
    command = [sys.executable, SCRIPTS / "new_project.py", folder, "--place", "Old Mill"]
    subprocess.run([*command, "--kinds", "building", "city"], check=True, capture_output=True)
    assert (folder / "PROGRESS.md").read_text() == "mine"
    taste = (folder / "TASTE.md").read_text()
    assert "# Taste: Old Mill" in taste and "## Buildings" in taste and "## Streets" in taste
    assert "## Props" not in taste
    assert not [p for p in folder.glob("*.md") if "{{" in p.read_text()]


def test_find_assets_ranks_and_filters():
    find = load("find_assets")
    base = {
        "family": "",
        "use_cases": "",
        "type": "model",
        "license": "royalty_free",
        "face_count": "",
    }
    rows = [
        base | {"name": "Old bench", "face_count": "900"},
        base | {"name": "Park bench old wood", "license": "cc_zero"},
        base | {"name": "Lamp"},
    ]

    def names(*a):
        return [r["name"] for r in find.search(rows, *a)]

    assert names(["bench", "wood"], None, None, False)[0] == "Park bench old wood"
    assert names(["bench"], None, 500, False) == ["Park bench old wood"]
    assert names(["bench"], None, None, True) == ["Park bench old wood"]
    assert names(["bench"], "material", None, False) == []


camera = load("photo_camera")
outline = load("judge_outline")
loop = load("check_loop")
TRUE = [1.6, 11.5, 13.8, 219.0, -16.4, 1.5, 51.1]  # x, y, z, azimuth, pitch, roll, hfov
SEEN = [(-20, -9, 0), (-27, -7, 10), (-31, -19, 3), (-16, -14, 1), (-9, -3, 6), (-22, -20, 12)]
SEEN += [(-12, -8, 0), (-30, -2, 11)]


def photo_points(size=(4000, 3000)):
    points = []
    for i, world in enumerate(SEEN):
        x, y = camera.project(TRUE, size, world)
        points.append({"name": f"p{i}", "world": world, "pixel": [round(x), round(y)]})
    return points


def test_camera_of_a_photo_is_found_from_a_bad_guess():
    found = camera.solve((4000, 3000), photo_points(), near=(6, 7, 11))
    assert found["position"] == pytest.approx(TRUE[:3], abs=0.1)
    angles = [found[k] for k in camera.KEYS]
    assert angles == pytest.approx(TRUE[3:], abs=0.2)
    # and back: the pixel of a place on the water leads to that place
    start, way = camera.ray(found, *photo_points()[0]["pixel"])
    far = -start[2] / way[2]
    assert [s + far * w for s, w in zip(start, way)] == pytest.approx([-20, -9, 0], abs=0.1)


def test_wrong_point_is_named_and_does_not_move_the_camera(tmp_path, capsys):
    points = photo_points()
    points[3]["pixel"][0] += 700
    points[7]["check"] = True
    (tmp_path / "points.json").write_text(json.dumps({"size": [4000, 3000], "points": points}))
    args = ["solve", str(tmp_path / "points.json"), str(tmp_path / "cameras.json"), "CAM_1"]
    assert camera.main([*args, "--near", "6", "7", "11"]) == 1
    said = capsys.readouterr().out
    assert [x for x in said.splitlines() if "look again" in x][0].endswith(
        "p3  <- look again at this one"
    )
    assert said.count("look again") == 1 and "check" in said and "FAIL - 1 of 8" in said
    assert "without '" in said and "the camera moves" in said
    found = json.loads((tmp_path / "cameras.json").read_text())["CAM_1"]
    assert found["position"] == pytest.approx(TRUE[:3], abs=0.5)
    args = ["pixel", str(tmp_path / "cameras.json"), "CAM_1", "2000", "20", "--z", "500"]
    assert camera.main(args) in (0, 1)
    few = json.dumps({"size": [4000, 3000], "points": points[:5]})
    (tmp_path / "points.json").write_text(few)
    args = ["solve", str(tmp_path / "points.json"), str(tmp_path / "cameras.json"), "CAM_1"]
    assert camera.main([*args, "--near", "6", "7", "11"]) == 1


def test_outline_score():
    left = [[0, 0], [50, 0], [50, 100], [0, 100]]
    assert outline.inside(left, 25, 50) and not outline.inside(left, 75, 50)
    assert outline.score([True, True, False], [True, True, False]) == (1, 0, 0)
    assert outline.score([True, True, False], [False, True, True]) == (1 / 3, 0.5, 0.5)
    assert outline.score([True], [False]) == (0, 1, 0)


def test_loop_verdict():
    assert loop.verdict(0.6, 5.0) == "closes"
    assert loop.verdict(4.0, 5.0) == "jumps"
    assert loop.verdict(0.0, 0.0) == "nothing moves"


BLENDER_LOOK = """
import json, math, sys
from pathlib import Path
import bpy
tmp, scripts = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, scripts)
import check_loop, judge_outline, photo_camera
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def slab(name, size, at):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    thing = bpy.context.object
    thing.name, thing.scale = name, size
    return thing

water = slab("water_pool", (6, 6, 0.1), (0, 10, -0.05))
wall = slab("wall", (20, 1, 6), (0, 20, 3))
slab("ground", (400, 400, 0.1), (0, 100, -0.2))                    # without it, the sky is also below
bpy.context.view_layer.update()
shot = {"size": [800, 600], "position": [0, 0, 4], "azimuth": 0, "pitch": -10, "roll": 0, "hfov": 60}
(tmp / "cameras.json").write_text(json.dumps({"CAM_1": shot}))
assert photo_camera.main(["add", str(tmp / "cameras.json")]) == 0
scene.view_layers[0].update()

# Outlines drawn with the formula of photo_camera and seen by Blender: both must agree
values = photo_camera.values_of(shot)
at = lambda *p: photo_camera.project(values, shot["size"], p)
pool = [at(-3, 7, 0), at(3, 7, 0), at(3, 13, 0), at(-3, 13, 0)]
top = at(0, 19.5, 6)[1]
left, right = at(-10, 19.5, 6)[0], at(10, 19.5, 6)[0]
file = tmp / "outlines.json"
file.write_text(json.dumps({"CAM_1": {"size": [800, 600], "water": pool}}))
assert judge_outline.main([str(file), "--limit", "0.95"]) == 0
water.location.x = 2
bpy.context.view_layer.update()
assert judge_outline.main([str(file), "--limit", "0.95"]) == 1     # it can fail
water.location.x = 0
guide = slab("guide", (6, 6, 1), (0, 10, 1)); guide.hide_render = True
bpy.context.view_layer.update()
assert judge_outline.main([str(file), "--limit", "0.95"]) == 0     # what is not rendered is not seen
bpy.data.objects.remove(guide)
sky = [[0, 0], [800, 0], [800, top], [0, top]]
file.write_text(json.dumps({"CAM_1": {"size": [800, 600], "sky": sky}, "CAM_2": {"size": [8, 6]}}))
assert judge_outline.main([str(file), "--limit", "0.9"]) == 1      # CAM_2 does not exist
file.write_text(json.dumps({"CAM_1": {"size": [800, 600], "sky": sky}}))
wall.scale.x = 60
bpy.context.view_layer.update()
assert judge_outline.main([str(file), "--limit", "0.95"]) == 0

x, y = at(1, 9, 0)
assert photo_camera.main(["pixel", str(tmp / "cameras.json"), "CAM_1", str(x), str(y)]) == 0
assert photo_camera.main(["pixel", str(tmp / "cameras.json"), "CAM_1", "400", "2"]) == 1

scene.camera = bpy.data.objects["CAM_1"]
scene.frame_start, scene.frame_end = 1, 24
scene.render.resolution_x, scene.render.resolution_y = 80, 60
lamp = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); lamp.data.energy = 3
scene.collection.objects.link(lamp)
quick = ["--width", "48", "--samples", "2"]
assert check_loop.main(quick) == 1                                 # nothing moves
drive = wall.driver_add("location", 2).driver
drive.expression = "3 + 3 * sin(frame / 24 * 2 * pi)"
assert check_loop.main(quick) == 0
drive.expression = "frame / 4"
assert check_loop.main(quick) == 1                                 # it jumps
print("LOOK OK")
"""


def test_outlines_cameras_and_loop_in_blender(tmp_path):
    if importlib.util.find_spec("bpy") is None:
        pytest.skip("needs bpy")
    run = [sys.executable, "-c", BLENDER_LOOK, str(tmp_path), str(SCRIPTS)]
    done = subprocess.run(run, capture_output=True, text=True)
    assert "LOOK OK" in done.stdout, done.stdout[-2000:] + done.stderr[-3000:]


def test_plugin_is_wired():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    ours = next(p for p in market["plugins"] if p["name"] == "real-place-modeler")
    assert (ROOT / ours["source"]).resolve() == PLUGIN
    assert (ROOT / ".claude/skills/model-real-place").resolve() == SKILL
    text = (SKILL / "SKILL.md").read_text()
    loop = (SKILL / "references" / "loop.md").read_text()
    for path in [*(SKILL / "references").iterdir(), *SCRIPTS.glob("*.py")]:
        assert path.name in text, path.name
    for agent in (PLUGIN / "agents").glob("*.md"):
        assert f"`{agent.stem}`" in loop


BLENDER_TEST = """
import json, runpy, sys
from pathlib import Path
import bpy
tmp, scripts = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, scripts)
sys.argv = ["base_scene.py", str(tmp / "data"), str(tmp / "scene/base.blend")]
import base_scene, check_scene
assert base_scene.main() == 0
ref = bpy.data.objects["REF_Mill_way/1"]
assert [round(v, 2) for v in ref.dimensions] == [10, 20, 7]
volume = 0
for f in ref.data.polygons:
    volume += f.center.dot(f.normal) * f.area / 3
assert abs(volume - (200 - 4) * 7) < 0.01, volume      # closed, outward, with its courtyard
errors, _ = check_scene.check(tmp)
assert any("nothing is modelled" in e for e in errors) and not any("guide" in e for e in errors)
bpy.data.collections["REF_place"].hide_render = False
assert any("guide" in e for e in check_scene.check(tmp)[0])
bpy.data.collections["REF_place"].hide_render = True
pool = bpy.data.objects["REF_water_way/3"]
assert [round(v, 2) for v in pool.dimensions] == [4, 2, 0.3]
assert round(bpy.data.objects["REF_wall_way/4"].dimensions.z, 2) == 1.2

import datetime, math
from mathutils import Vector
import views
at = lambda *t: views.sun_position(40.4168, -3.7038, datetime.datetime(*t, tzinfo=datetime.UTC))
azimuth, high = at(2026, 6, 21, 12, 17)          # solar noon of the solstice in Madrid
assert abs(azimuth - 180) < 1 and abs(high - (90 - 40.4168 + 23.436)) < 0.1, (azimuth, high)
assert 80 < at(2026, 3, 20, 7, 0)[0] < 100        # it rises in the east at the equinox
views.set_sun(bpy.context.scene, datetime.datetime(2026, 6, 21, 12, 17, tzinfo=datetime.UTC))
bpy.context.view_layer.update()
ray = bpy.data.objects["SUN"].matrix_world.to_quaternion() @ Vector((0, 0, -1))
assert ray.y > 0.2 and ray.z < -0.9, ray          # at noon the light goes north and down

# A building turned 45 degrees: a bounding box would not see that it is too small
turned = [[0, -10], [10, 0], [0, 10], [-10, 0]]
box45 = [[10, 10], [-10, 10], [-10, -10], [10, -10]]
assert check_scene.footprint_error(turned, turned) == 0
assert check_scene.footprint_error(box45, turned) > 6

def box(name, size, at, **props):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    thing = bpy.context.object
    thing.name, thing.scale = name, size
    for key, value in props.items():
        thing[key] = value
    bpy.context.view_layer.update()
    return thing

wall = box("walls", (10, 20, 7), (0, 0, 3.5), osm_id="way/1")
lamp = box("lamp", (1, 1, 1), (0, 0, 7.5), on="walls")
assert check_scene.check(tmp)[0] == [], check_scene.check(tmp)
def fails(word):
    bpy.context.view_layer.update()
    found = check_scene.check(tmp)[0]
    assert any(word in e for e in found), (word, found)
lamp.location.z = 7.52; fails("2.0 cm away"); lamp.location.z = 7.5
wall.scale.x = 11.4; fails("footprint within 0.70"); wall.scale.x = 10
wall.scale.z = 9; fails("measured 7.00"); wall.scale.z = 7
lamp.name = "crowd_01"; fails("looks like a person"); lamp.name = "lamp"
lamp["source"] = "nobody"; fails("not in SOURCES"); del lamp["source"]
bpy.context.scene.unit_settings.scale_length = 0.01; fails("units"); bpy.context.scene.unit_settings.scale_length = 1
picture = bpy.data.images.new("t", 4, 4); picture.filepath_raw = str(tmp / "assets/wood.png"); picture.save()
picture.source = "FILE"; picture.use_fake_user = True; fails("wood.png")
(tmp / "SOURCES.md").write_text("| wood.png | CC0 |")
assert check_scene.check(tmp)[0] == [], check_scene.check(tmp)
print("BLENDER OK")
"""


def test_scene_and_check_in_blender(tmp_path):
    if importlib.util.find_spec("bpy") is None:
        pytest.skip("needs bpy")
    (tmp_path / "data").mkdir()
    (tmp_path / "assets").mkdir()
    (tmp_path / "SOURCES.md").write_text("# Sources")
    hole = [[-1, -1], [1, -1], [1, 1], [-1, 1]]
    mill = {"osm_id": "way/1", "name": "Mill", "part": False, "outline": SQUARE, "holes": [hole]}
    mill |= {"height": 7, "height_source": "lidar", "min_height": 0, "tags": {}}
    road = {
        "osm_id": "way/2",
        "kind": "path",
        "name": None,
        "width": None,
        "line": [[0, 0], [9, 9]],
    }
    tree = {"at": [15, 3], "height": None, "species": None}
    place = {"origin": {"lat": 40, "lon": -3, "elevation": 600}, "radius": 20}
    pool = {"osm_id": "way/3", "kind": "water", "name": None, "holes": []}
    pool["outline"] = [[8, 8], [12, 8], [12, 10], [8, 10]]
    wall = {"osm_id": "way/4", "kind": "wall", "height": 1.2, "line": [[-9, -9], [-9, 9]]}
    place |= {"buildings": [mill], "roads": [road], "trees": [tree]}
    place |= {"areas": [pool], "barriers": [wall]}
    (tmp_path / "data/place.json").write_text(json.dumps(place))
    ground = {"x0": -20, "y0": -20, "step": 10, "n": 5, "z": [[0] * 5] * 5}
    (tmp_path / "data/terrain.json").write_text(json.dumps(ground))
    run = [sys.executable, "-c", BLENDER_TEST, str(tmp_path), str(SCRIPTS)]
    done = subprocess.run(run, capture_output=True, text=True)
    assert "BLENDER OK" in done.stdout, done.stdout[-2000:] + done.stderr[-3000:]
