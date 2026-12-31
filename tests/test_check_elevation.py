"""The check of an elevation grid against footprints. Without numpy, it is skipped."""

import importlib.util
import json
import math
import os
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/real-place-modeler/skills/model-real-place/scripts/check_elevation.py"
if os.environ.get("KIT_DRAFT"):
    draft = Path(os.environ["KIT_DRAFT"])
    SCRIPT = draft / "check_elevation.py" if draft.is_dir() else draft
spec = importlib.util.spec_from_file_location("check_elevation", SCRIPT)
ce = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ce)

N, STEP, X0 = 101, 2.0, -100.0
AXIS = X0 + STEP * np.arange(N)
X, Y = np.meshgrid(AXIS, AXIS)  # row 0 is the south, as fetch_place.py writes it
BOXES = [(-60, -50, -30, -30), (10, 5, 46, 27), (-20, 40, 4, 76), (40, -60, 56, -20)]


def ground():
    return 0.04 * X + 0.02 * Y + 2 * np.sin(X / 60) * np.cos(Y / 70)


def inside(box):
    w, s, e, n = box
    return (X > w) & (X < e) & (Y > s) & (Y < n)


def write(tmp_path, z, boxes=BOXES, height=9.0):
    grid = tmp_path / "terrain.json"
    grid.write_text(json.dumps({"x0": X0, "y0": X0, "step": STEP, "n": N, "z": z.tolist()}))
    buildings = [
        {
            "osm_id": f"way/{i}",
            "part": False,
            "outline": [[w, s], [e, s], [e, n], [w, n]],
            "holes": [],
            "height": height,
            "min_height": 0,
        }
        for i, (w, s, e, n) in enumerate(boxes)
    ]
    place = tmp_path / "place.json"
    origin = {"lat": 40.0, "lon": -3.0, "elevation": 600}
    place.write_text(json.dumps({"origin": origin, "buildings": buildings}))
    return str(grid), str(place)


def run(capsys, *args):
    code = ce.main([str(a) for a in args])
    out = capsys.readouterr()
    return code, out.out + out.err


def fixed(path):
    return np.array(json.loads(Path(path).read_text())["z"], float)


def test_clean_ground_passes(tmp_path, capsys):
    code, text = run(capsys, *write(tmp_path, ground()))
    assert code == 0, text


def test_a_roof_kept_as_ground_is_found_and_filled_from_its_border(tmp_path, capsys):
    z = ground()
    z[inside(BOXES[1])] += 8
    grid, place = write(tmp_path, z)
    before = Path(grid).read_bytes()
    code, text = run(capsys, grid, place, "--fix", tmp_path / "out.json")
    assert code == 1 and "roof" in text and "way/1" in text and "way/0" not in text
    assert np.abs(fixed(tmp_path / "out.json") - ground()).max() < 0.6
    assert Path(grid).read_bytes() == before
    changed = fixed(tmp_path / "out.json") != np.array(json.loads(before)["z"])
    assert not (changed & ~inside((8, 3, 48, 29))).any()


def test_a_pit_in_a_footprint_is_found(tmp_path, capsys):
    z = ground()
    z[inside(BOXES[0])] -= 6
    code, text = run(capsys, *write(tmp_path, z))
    assert code == 1 and "pit" in text and "way/0" in text


def test_a_building_on_a_slope_or_a_hill_is_not_a_roof(tmp_path, capsys):
    for z in (0.3 * X, 15 * np.exp(-((X - 28) ** 2 + (Y - 16) ** 2) / 3000)):
        code, text = run(capsys, *write(tmp_path, z))
        assert code == 0, text


@pytest.mark.parametrize(("value", "word"), [(30.0, "spike"), (-25.0, "pit")])
def test_one_bad_cell_is_found_with_its_place(tmp_path, capsys, value, word):
    z = ground()
    z[20, 80] += value
    grid, place = write(tmp_path, z)
    code, text = run(capsys, grid, place, "--fix", tmp_path / "out.json")
    assert code == 1 and word in text and "x=60.0 y=-60.0" in text
    assert abs(fixed(tmp_path / "out.json")[20, 80] - ground()[20, 80]) < 0.3


def test_a_cliff_and_a_raised_terrace_are_not_spikes(tmp_path, capsys):
    z = np.where(Y > 80, 12.0, 0.0) + np.where((X > 70) & (Y < -70), 6.0, 0.0)
    code, text = run(capsys, *write(tmp_path, z, boxes=[]))
    assert code == 0, text


@pytest.mark.parametrize("bad", [math.nan, -9999.0, -32768.0, math.inf])
def test_missing_cells_are_found_and_filled(tmp_path, capsys, bad):
    z = ground()
    z[50:54, 20:23] = bad
    grid, _ = write(tmp_path, z)
    code, text = run(capsys, grid, "--fix", tmp_path / "out.json")
    assert code == 1 and "missing: 12 cells" in text
    assert np.abs(fixed(tmp_path / "out.json") - ground()).max() < 0.3


def test_rounding_to_whole_metres_is_found_and_a_flat_place_is_not(tmp_path, capsys):
    code, text = run(capsys, write(tmp_path, np.round(ground()))[0])
    assert code == 1 and "terraces" in text
    code, text = run(capsys, write(tmp_path, np.zeros((N, N)))[0])
    assert code == 0, text


@pytest.mark.parametrize("turn", [np.flipud, np.rot90, lambda z: np.roll(z, 8, axis=1)])
def test_a_grid_turned_or_shifted_against_its_roofs_is_found(tmp_path, capsys, turn):
    z = ground()
    for box in BOXES:
        z[inside(box)] += 9
    grid, place = write(tmp_path, turn(z))
    code, text = run(capsys, grid, place, "--fix", tmp_path / "out.json")
    assert code == 1 and "turned or shifted" in text
    assert "roof:" not in text and not (tmp_path / "out.json").exists()


def test_feet_show_against_the_heights_of_the_buildings(tmp_path, capsys):
    z = ground()
    for box in BOXES:
        z[inside(box)] += 9
    code, text = run(capsys, *write(tmp_path, z / 0.3048))
    assert code == 1 and "feet" in text


def test_centimetres_are_too_steep_to_be_metres(tmp_path, capsys):
    code, text = run(capsys, write(tmp_path, ground() * 100)[0])
    assert code == 1 and "unit" in text


def test_fixed_metres_per_degree_are_found_from_known_points(tmp_path, capsys):
    grid, place = write(tmp_path, ground())
    lat, lon = 40.004, -2.994
    good = ce.local(lat, lon, 40.0, -3.0)
    flat = (0.006 * 111320 * math.cos(math.radians(40)), 0.004 * 110574)
    code, text = run(capsys, grid, place, f"--pair={lat},{lon},{good[0]},{good[1]}")
    assert code == 0, text
    code, text = run(capsys, grid, place, f"--pair={lat},{lon},{flat[0]},{flat[1]}")
    assert code == 1 and "scale" in text and "110574" in text


def test_footprints_outside_the_grid_are_a_fault(tmp_path, capsys):
    code, text = run(capsys, *write(tmp_path, ground(), boxes=[(900, 900, 940, 930)]))
    assert code == 1 and "outside the grid" in text


def test_npy_asc_xyz_and_tiff_read_the_same_ground(tmp_path, capsys):
    z = ground()
    z[20, 80] += 30
    north_up = np.flipud(z)
    np.save(tmp_path / "g.npy", north_up)
    head = f"ncols {N}\nnrows {N}\nxllcenter {X0}\nyllcenter {X0}\ncellsize {STEP}\n"
    rows = "\n".join(" ".join(f"{v:.4f}" for v in row) for row in north_up)
    (tmp_path / "g.asc").write_text(head + "NODATA_value -9999\n" + rows)
    (tmp_path / "g.xyz").write_text(
        "".join(f"{x} {y} {v:.4f}\n" for x, y, v in zip(X.flat, Y.flat, z.flat, strict=True))
    )
    files = [("g.npy", ["--step", STEP]), ("g.asc", []), ("g.xyz", [])]
    if importlib.util.find_spec("PIL"):
        from PIL import Image, TiffImagePlugin

        tags = TiffImagePlugin.ImageFileDirectory_v2()
        tags[33550] = (STEP, STEP, 0.0)
        tags[33922] = (0.0, 0.0, 0.0, X0 - STEP / 2, -X0 + STEP / 2, 0.0)
        tags.tagtype[33550] = tags.tagtype[33922] = 12
        Image.fromarray(north_up.astype(np.float32)).save(tmp_path / "g.tif", tiffinfo=tags)
        files.append(("g.tif", []))
    for name, extra in files:
        code, text = run(capsys, tmp_path / name, *extra, "--fix", tmp_path / "out.npy")
        assert code == 1 and "spike" in text and "x=60.0 y=-60.0" in text, (name, text)
        assert np.abs(np.load(tmp_path / "out.npy") - np.flipud(ground())).max() < 0.3, name


def test_geojson_and_osm_footprints_in_degrees(tmp_path, capsys):
    z = ground()
    z[inside(BOXES[1])] += 8
    grid, _ = write(tmp_path, z)
    w, s, e, n = BOXES[1]
    mx, my = ce.local(41.0, -2.0, 40.0, -3.0)
    ring = [[-3 + x / mx, 40 + y / my] for x, y in ((w, s), (e, s), (e, n), (w, n), (w, s))]
    feature = {"type": "Feature", "properties": {"building": "yes"}, "id": "way/7"}
    feature["geometry"] = {"type": "Polygon", "coordinates": [ring]}
    nodes = [{"type": "node", "id": i, "lon": p[0], "lat": p[1]} for i, p in enumerate(ring[:4])]
    way = {"type": "way", "id": 7, "nodes": [0, 1, 2, 3, 0], "tags": {"building": "yes"}}
    for data in (
        {"type": "FeatureCollection", "features": [feature]},
        {"elements": [*nodes, way]},
    ):
        (tmp_path / "f.json").write_text(json.dumps(data))
        code, text = run(capsys, grid, tmp_path / "f.json", "--origin=40,-3")
        assert code == 1 and "roof" in text and "way/7" in text, text


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("a.json", ""),
        ("a.json", "[1, 2]"),
        ("a.json", '{"x0": 0, "y0": 0, "step": 0, "n": 2, "z": [[0, 1], [1, 0]]}'),
        ("a.json", '{"x0": 0, "y0": 0, "step": 2, "n": 1, "z": [[0]]}'),
        ("a.json", '{"x0": 0, "y0": 0, "step": 2, "n": 3, "z": [[0, 1], [1]]}'),
        ("a.json", '{"x0":0,"y0":0,"step":1e-9,"z":[[0,1],[1,0]]}'),
        ("a.json", '{"x0":0,"y0":0,"step":Infinity,"z":[[0,1],[1,0]]}'),
        ("a.asc", "ncols 9\nnrows 9\ncellsize 1\nxllcorner 0\nyllcorner 0\n1 2 3"),
        ("a.xyz", "a b c"),
        ("a.tif", "not a picture"),
        ("a.npy", "no"),
        ("a.doc", "1"),
    ],
)
def test_a_broken_input_gives_a_message_and_code_2(tmp_path, capsys, name, content):
    (tmp_path / name).write_text(content)
    code, text = run(capsys, tmp_path / name, "--step", 2)
    assert code == 2 and name in text


def test_a_grid_with_no_value_never_passes(tmp_path, capsys):
    code, text = run(capsys, write(tmp_path, ground() * math.nan)[0], "--fix", tmp_path / "o.json")
    assert code == 1 and "no cell" in text and not (tmp_path / "o.json").exists()


def test_heights_no_land_has_are_a_unit_fault(tmp_path, capsys):
    code, text = run(capsys, write(tmp_path, np.full((N, N), 1e300))[0])
    assert code == 1 and "unit" in text


def test_broken_footprints_and_the_original_as_output_are_refused(tmp_path, capsys):
    grid, place = write(tmp_path, ground())
    before = Path(grid).read_bytes()
    assert run(capsys, grid, place, "--fix", grid)[0] == 2
    assert Path(grid).read_bytes() == before
    Path(place).write_text('{"buildings": [{"outline": [[1, "a"]]}]}')
    assert run(capsys, grid, place)[0] == 2
    Path(place).write_text("{}")
    assert run(capsys, grid, place)[0] == 2
    assert run(capsys, grid, "--roof", "nan")[0] == 2


def test_the_list_holds_coordinates(tmp_path, capsys):
    z = ground()
    z[20, 80] += 30
    run(capsys, write(tmp_path, z)[0], "--list", tmp_path / "faults.json")
    fault = json.loads((tmp_path / "faults.json").read_text())[0]
    assert (fault["kind"], fault["x"], fault["y"], fault["cells"]) == ("spike", 60.0, -60.0, 1)


def test_a_real_mound_that_somebody_looked_at_is_kept(tmp_path, capsys):
    z = ground()
    z[inside(BOXES[0])] += 6
    z[inside(BOXES[1])] += 8
    grid, place = write(tmp_path, z)
    out = tmp_path / "f.json"
    code, text = run(capsys, grid, place, "--keep", "way/0", "--fix", out)
    assert code == 1 and "way/1" in text and "way/0" not in text
    assert np.allclose(fixed(out)[inside(BOXES[0])], z[inside(BOXES[0])], atol=0.001)
    assert run(capsys, grid, place, "--keep", "way/99")[0] == 2


def test_broken_ground_round_a_building_is_a_note_and_not_a_fault(tmp_path, capsys):
    """Seen on the real grid of a town over a gorge: terraces and cliffs read as roofs."""
    rng = np.random.default_rng(1)
    z = ground()
    w, s, e, n = BOXES[1]
    around = inside((w - 20, s - 20, e + 20, n + 20))
    z[around] += rng.choice([0.0, 6.0], around.sum())
    z[inside(BOXES[1])] = ground()[inside(BOXES[1])] + 8
    code, text = run(capsys, *write(tmp_path, z), "--spike", "20")
    assert code == 0 and "too broken" in text and "way/1" in text, text
