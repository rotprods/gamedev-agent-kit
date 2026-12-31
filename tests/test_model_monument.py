"""The scripts of the skill model-monument, without network. haze.py needs bpy."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "plugins/real-place-modeler/skills/model-monument/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def sculpt():
    for name in ("numpy", "scipy", "skimage"):
        pytest.importorskip(name)
    return load("sculpt")


def test_mesh_has_its_size_and_looks_to_the_outside(sculpt):
    import numpy as np

    ball = sculpt.Field((-1, -1, -1), (1, 1, 1), 0.05)
    x, y, z = np.meshgrid(*ball.axes(), indexing="ij")
    ball.d = np.sqrt(x**2 + y**2 + z**2) - 0.8
    v, f = ball.mesh()
    real = 4 / 3 * np.pi * 0.8**3
    assert sculpt.volume(v, f) == pytest.approx(real, rel=0.01)
    assert sculpt.volume(v, f[:, ::-1]) == pytest.approx(-real, rel=0.01)


def test_exact_wall_keeps_the_measured_plan(sculpt):
    field = sculpt.Field((-1, -2, -0.3), (11, 2, 6), 0.15)
    sculpt.old_wall(field, (0, 0), (10, 0), 1.6, 0, 5, wear=0)
    v, _ = field.mesh()
    size = v.max(0) - v.min(0)
    assert size[0] == pytest.approx(11.6, abs=0.3)
    assert size[1] == pytest.approx(1.6, abs=0.2)


def test_cloth_adds_relief_only_where_it_is_painted(sculpt):
    pytest.importorskip("cv2")
    cloth = sculpt.Cloth(1, 2, 0.02)
    cloth.layer([(-0.5, 0.5), (0.5, 0.5), (0.5, 1.5), (-0.5, 1.5)], 0.1)
    assert cloth.r[50, 50] == pytest.approx(0.1, abs=0.01)
    assert cloth.r[5, 5] == 0


@pytest.fixture
def hills(monkeypatch):
    """a made up land: a near ridge and a far one, each with several tops"""
    pytest.importorskip("scipy")
    import numpy as np

    horizon = load("horizon")
    tops = [(-14, 3000, 260), (12, 4000, 300), (-22, 15000, 700), (2, 18000, 900), (21, 16000, 640)]

    def ground(dems, x, y):
        z = np.zeros(x.shape)
        for azimuth, d, high in tops:
            cx, cy = d * np.sin(np.radians(azimuth)), d * np.cos(np.radians(azimuth))
            z = np.maximum(z, high * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (d * 0.03) ** 2))
        return z

    monkeypatch.setattr(horizon, "ground", ground)
    return horizon, tops


def picture(horizon, tops, yaw, tilt, fov, height, size):
    import numpy as np

    out = []
    for azimuth, _, _ in tops:
        e = np.radians(horizon.skyline([], 0, 0, [azimuth], height)[1].max())
        a, t = np.radians(azimuth - yaw), np.radians(tilt)
        x, y, z = np.cos(e) * np.sin(a), np.cos(e) * np.cos(a), np.sin(e)
        focal, depth = size[0] / 2 / np.tan(np.radians(fov / 2)), y * np.cos(t) + z * np.sin(t)
        row = size[1] / 2 - focal * (z * np.cos(t) - y * np.sin(t)) / depth
        out.append((size[0] / 2 + focal * x / depth, row, azimuth))
    return out


@pytest.mark.parametrize("view", [(0, 0, 60, 150), (3, -8, 65, 120), (-2, 5, 55, 180)])
def test_hills_give_the_camera_back(hills, view):
    horizon, tops = hills
    points = picture(horizon, tops, *view, (1600, 1000))
    found, error, _, _ = horizon.solve([], 0, 0, view[3] + 20, (1600, 1000), points)
    assert found[:3] == pytest.approx((view[0] % 360, *view[1:3]), abs=0.15)
    assert found[3] == pytest.approx(view[3], abs=8)


def test_far_hills_alone_leave_the_height_uncertain(hills):
    horizon, tops = hills
    view = (0, 0, 60, 150)
    near = horizon.solve([], 0, 0, 150, (1600, 1000), picture(horizon, tops, *view, (1600, 1000)))
    far = [t for t in tops if t[1] > 10000]
    only = horizon.solve([], 0, 0, 150, (1600, 1000), picture(horizon, far, *view, (1600, 1000)))
    assert only[1][3] > 2 * near[1][3]


def test_a_photo_to_the_north_is_not_turned_round(hills):
    """ "draw" writes 0 to 360, so the tops of one photo can be 346 and 12"""
    horizon, tops = hills
    points = picture(horizon, tops, -4, 2, 60, 150, (1600, 1000))
    points = [(c, r, a % 360) for c, r, a in points]
    found, _, miss, _ = horizon.solve([], 0, 0, 150, (1600, 1000), points)
    assert found[:3] == pytest.approx((356, 2, 60), abs=0.15)
    assert abs(miss).max() < 1


def test_one_top_given_many_times_is_not_a_measure(hills):
    horizon, tops = hills
    points = picture(horizon, tops, 0, 0, 60, 150, (1600, 1000))
    with pytest.raises(ValueError, match="different tops"):
        horizon.solve([], 0, 0, 150, (1600, 1000), [points[0]] * 4)


def test_height_maps_that_do_not_hold_the_place_are_an_error(tmp_path):
    pytest.importorskip("scipy")
    rasterio = pytest.importorskip("rasterio")
    import numpy as np

    horizon = load("horizon")
    file = str(tmp_path / "near.tif")
    shape = {"driver": "GTiff", "height": 50, "width": 50, "count": 1, "dtype": "float32"}
    land = np.ones((1, 50, 50), "float32")
    for crs, corner, cell in (("EPSG:25830", (600000, 4200000), 5), ("EPSG:4326", (-3, 40), 0.001)):
        place = rasterio.transform.from_origin(*corner, cell, cell)
        with rasterio.open(file, "w", crs=crs, transform=place, **shape) as out:
            out.write(land)
        if cell == 5:
            horizon.check([file], 600100, 4199900)
            with pytest.raises(ValueError, match="no height"):
                horizon.check([file], 4199900, 600100)  # E and N changed over
        else:
            with pytest.raises(ValueError, match="degrees"):
                horizon.check([file], -2.99, 39.99)


@pytest.fixture
def sheet(tmp_path):
    """writes a small height map"""
    pytest.importorskip("scipy")
    rasterio = pytest.importorskip("rasterio")
    import numpy as np

    def write(name, crs, land=None):
        land = np.ones((50, 50), "float32") if land is None else land
        file = str(tmp_path / name)
        shape = {"driver": "GTiff", "height": 50, "width": 50, "count": 1, "dtype": "float32"}
        place = rasterio.transform.from_origin(600000, 4200000, 5, 5)
        with rasterio.open(file, "w", crs=crs, transform=place, nodata=-9999, **shape) as out:
            out.write(land, 1)
        return file

    return write


def test_a_photo_from_a_boat_is_allowed(sheet, capsys):
    import numpy as np

    land = np.ones((50, 50), "float32")
    land[10:30, 10:30] = -9999  # the sea has no height
    load("horizon").check([sheet("sea.tif", "EPSG:25830", land)], 600100, 4199900)
    assert "WARNING" in capsys.readouterr().out


def test_a_system_with_heights_is_the_same_system(sheet):
    maps = [sheet("a.tif", "EPSG:25830"), sheet("b.tif", "EPSG:25830+5782")]
    load("horizon").check(maps, 600100, 4199900)
    with pytest.raises(ValueError, match="different systems"):
        load("horizon").check([maps[0], sheet("c.tif", "EPSG:25829")], 600100, 4199900)


def test_a_sculpture_far_from_the_origin_is_refused(sculpt):
    with pytest.raises(ValueError, match="near 0, 0"):
        sculpt.Field((664000, 4210000, 0), (664002, 4210002, 2), 0.5)


def test_haze_goes_on_each_material_once():
    bpy = pytest.importorskip("bpy")
    haze = load("haze")
    material = bpy.data.materials.new("haze test")
    material.use_nodes = True
    haze.add_to_all([material])
    haze.add_to_all([material])
    groups = [n for n in material.node_tree.nodes if n.type == "GROUP"]
    assert len(groups) == 1


def test_skill_is_wired():
    skill = SCRIPTS.parent
    assert (ROOT / ".claude/skills/model-monument").resolve() == skill
    text = (skill / "SKILL.md").read_text()
    for path in SCRIPTS.glob("*.py"):
        assert f"scripts/{path.name}" in text


@pytest.fixture(scope="module")
def stones():
    pytest.importorskip("scipy")
    return load("stones")


def test_stones_fit_and_leave_the_door_free(stones):
    import numpy as np

    place, size = stones.fit(stones.wall_with_door())
    centre = place[:, :3, 3]
    assert 300 < len(size) < 600
    away = np.linalg.norm(centre[:, None] - centre[None], axis=2) + np.eye(len(size)) * 9
    assert (away > 0.70 * (size[:, None] + size[None])).all()
    edge = np.minimum(abs(centre[:, 0] - 1.5), abs(centre[:, 0] - 2.5))
    beside = centre[:, 2] < 2
    assert not ((abs(centre[:, 0] - 2) < 0.5) & beside).any()
    assert (edge[beside] > 0.85 * size[beside]).all()


def test_stones_look_out_and_lie_level(stones):
    import numpy as np

    place, size = stones.fit(stones.wall_with_door())
    turn = place[:, :3, :3] / size[:, None, None]
    assert np.allclose(turn @ turn.transpose(0, 2, 1), np.eye(3))
    assert np.allclose(np.linalg.det(turn), 1)
    assert (turn[:, 1, 2] < -0.9).all()  # the wall looks to -Y
    assert np.median(abs(turn[:, 2, 0])) < 0.3
    again, _ = stones.fit(stones.wall_with_door())
    assert np.array_equal(place, again)


def test_a_stone_is_closed_with_a_flat_face(stones):
    import numpy as np

    v, f = stones.stone(4)
    a, b, c = v[f].transpose(1, 0, 2)
    assert (np.cross(a, b) * c).sum() / 6 > 0.5
    pairs = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    assert (np.unique(pairs, axis=0, return_counts=True)[1] == 2).all()
    assert v[:, 2].max() < 0.40 < -v[:, 2].min()
