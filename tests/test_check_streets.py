"""The street check of a real place. It needs bpy and numpy: without them, it is skipped."""

import importlib.util
import os
from pathlib import Path

import pytest

pytest.importorskip("numpy")
bpy = pytest.importorskip("bpy")

ROOT = Path(__file__).resolve().parent.parent
TARGET = "plugins/real-place-modeler/skills/model-real-place/scripts/check_streets.py"
SCRIPT = (
    Path(__file__).resolve().parent / "check_streets.py"
    if os.environ.get("KIT_DRAFT")
    else ROOT / TARGET
)
spec = importlib.util.spec_from_file_location("check_streets", SCRIPT)
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


def slope(x, y):
    return 0.05 * x


def strip(x0, x1, y0, y1, z, nx=8, ny=2):
    """A sheet of quads that face up, at the height z(x, y)."""
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    verts = [(x, y, z(x, y)) for y in ys for x in xs]
    w = nx + 1
    faces = [
        (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
        for j in range(ny)
        for i in range(nx)
    ]
    return verts, faces


def box(x0, x1, y0, y1, z0, z1):
    verts = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)]
    faces += [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    return verts, faces


def add(group, name, shape):
    scene = bpy.context.scene
    collection = bpy.data.collections.get(group)
    if collection is None:
        collection = bpy.data.collections.new(group)
        scene.collection.children.link(collection)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(shape[0], [], shape[1])
    thing = bpy.data.objects.new(name, mesh)
    collection.objects.link(thing)
    return thing


def lifted(z=slope, by=0.05):
    return lambda x, y: z(x, y) + by


def start(ground=slope, nx=20, ny=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    add("GROUND", "terrain", strip(-20, 60, -20, 28, ground, nx, ny))


def run(tmp_path, capsys, *extra, groups=("roads",)):
    path = tmp_path / "place.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    args = [str(path), "--ground", "GROUND"]
    for group in groups:
        args += [f"--{group}", group.upper()]
    code = cs.main([*args, *extra])
    return code, capsys.readouterr().out


def test_a_good_street_passes(tmp_path, capsys):
    start()
    add("ROADS", "road_a", strip(0, 20, -4, 4, lifted()))
    add("ROADS", "road_b", strip(20, 40, -4, 4, lifted()))
    add("WALKS", "walk", strip(0, 40, 4, 6, lifted(by=0.2), 16, 1))
    add("BUILDINGS", "house", box(5, 15, 8, 14, 0.2, 7))
    code, out = run(tmp_path, capsys, groups=("roads", "walks", "buildings"))
    assert code == 0, out
    assert "PASS" in out


def test_floating_road_is_found(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted(by=0.6)))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "float" in out


def test_ground_that_pokes_through_between_road_vertices_is_found(tmp_path, capsys):
    def bump(x, y):
        return 0.5 if (round(x), round(y)) == (8, 0) else 0.0

    start(bump, 80, 48)
    add("ROADS", "road", strip(0, 40, -4, 4, lambda x, y: 0.05, 4, 1))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "sinks" in out
    assert "(8.0, 0.0" in out


def test_road_beyond_the_ground_is_not_passed(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(40, 90, -4, 4, lifted()))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "no ground" in out


@pytest.mark.parametrize(
    ("fault", "word"), [("t", "T-junction"), ("gap", "crack"), ("step", "step")]
)
def test_tiles_that_do_not_meet_are_found(tmp_path, capsys, fault, word):
    start()
    add("ROADS", "road_a", strip(0, 20, -4, 4, lifted(), 4, 2))
    x0 = 20.02 if fault == "gap" else 20.0
    add(
        "ROADS",
        "road_b",
        strip(
            x0, 40, -4, 4, lifted(by=0.1 if fault == "step" else 0.05), 4, 3 if fault == "t" else 2
        ),
    )
    code, out = run(tmp_path, capsys)
    assert code == 1, out
    assert word in out


@pytest.mark.parametrize(("side", "bad"), [(0.3, True), (1.2, False)])
def test_a_small_hole_is_a_fault_and_a_tree_pit_is_not(tmp_path, capsys, side, bad):
    start()
    xs, ys = [0, 10, 10 + side, 20], [-4, 0, side, 4]
    verts = [(x, y, slope(x, y) + 0.05) for y in ys for x in xs]
    faces = [
        (j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4)
        for j in range(3)
        for i in range(3)
        if (i, j) != (1, 1)
    ]
    add("ROADS", "road", (verts, faces))
    code, out = run(tmp_path, capsys)
    assert code == int(bad), out
    assert ("hole" in out) == bad


def test_a_kerb_between_road_and_walk_is_not_a_step(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    add("WALKS", "walk", strip(0, 40, 4, 6, lifted(by=0.2)))
    code, out = run(tmp_path, capsys, groups=("roads", "walks"))
    assert code == 0, out


def test_a_triangle_turned_down_is_found(tmp_path, capsys):
    start()
    verts, faces = strip(0, 40, -4, 4, lifted())
    faces[3] = faces[3][::-1]
    add("ROADS", "road", (verts, faces))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "turned down" in out


def test_a_solid_road_slab_is_not_turned_down(tmp_path, capsys):
    start(lambda x, y: 0.0)
    add("ROADS", "slab", box(0, 40, -4, 4, 0.0, 0.3))
    code, out = run(tmp_path, capsys)
    assert code == 0, out


@pytest.mark.parametrize(("grade", "code"), [(0.31, 0), (0.45, 1)])
def test_grade_limit_keeps_real_hills(tmp_path, capsys, grade, code):
    def hill(x, y):
        return grade * x

    start(hill)
    add("ROADS", "road", strip(0, 40, -4, 4, lifted(hill)))
    got, out = run(tmp_path, capsys)
    assert got == code, out
    assert ("grade" in out) == bool(code)


@pytest.mark.parametrize(("cross", "code"), [(0.02, 0), (0.08, 1)])
def test_cross_slope_is_not_confused_with_the_street_grade(tmp_path, capsys, cross, code):
    def tilted(x, y):
        return 0.1 * x + cross * y

    start(tilted)
    add("WALKS", "walk", strip(0, 30, 0, 2, lifted(tilted), 30, 2))
    got, out = run(tmp_path, capsys, groups=("walks",))
    assert got == code, out
    assert ("cross slope" in out) == bool(code)


@pytest.mark.parametrize(("base", "word"), [(1.0, "float"), (-3.9, "buries")])
def test_a_building_that_floats_or_is_buried_is_found(tmp_path, capsys, base, word):
    start()
    add("BUILDINGS", "house", box(5, 15, 8, 14, base, base + 7))
    code, out = run(tmp_path, capsys, groups=("buildings",))
    assert code == 1
    assert word in out


def test_two_surfaces_in_the_same_place_are_found(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    add("ROADS", "patch", strip(10, 14, -1, 1, lifted(), 2, 2))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "same place" in out


def test_road_drawn_on_the_ground_itself_flickers(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, slope))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "same place" in out


def test_wrong_names_and_files_are_not_a_pass(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    assert run(tmp_path, capsys, "--walks", "nothing")[0] == 2
    assert cs.main([str(tmp_path / "no.blend"), "--ground", "g", "--roads", "r"]) == 2
    (tmp_path / "junk.blend").write_bytes(b"not a blend")
    assert cs.main([str(tmp_path / "junk.blend"), "--ground", "g", "--roads", "r"]) == 2


def test_a_wall_is_not_a_road_surface(tmp_path, capsys):
    start()
    add("ROADS", "wall", ([(0, 0, 0), (5, 0, 0), (5, 0, 3), (0, 0, 3)], [(0, 1, 2, 3)]))
    assert run(tmp_path, capsys)[0] == 2


def test_nan_is_a_fault_not_a_crash(tmp_path, capsys):
    start()
    verts, faces = strip(0, 40, -4, 4, lifted())
    verts[0] = (float("nan"), 0, 0)
    add("ROADS", "road", (verts, faces))
    code, out = run(tmp_path, capsys)
    assert code == 1
    assert "not a number" in out


def test_a_mirrored_object_is_not_turned_down(tmp_path, capsys):
    start(lambda x, y: 0.0)
    road = add("ROADS", "road", strip(0, 40, -4, 4, lambda x, y: 0.05))
    road.scale.x, road.location.x = -1, 40
    code, out = run(tmp_path, capsys)
    assert code == 0, out


@pytest.mark.parametrize("extra", [["--walks", "ROADS"], ["--roads", "terrain"]])
def test_one_object_in_two_roles_is_wrong_use(tmp_path, capsys, extra):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    assert run(tmp_path, capsys, *extra)[0] == 2


def test_a_place_far_from_the_origin_is_not_judged(tmp_path, capsys):
    start()
    road = add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    road.location.x = 5e5
    code, out = run(tmp_path, capsys)
    assert code == 2
    assert "origin" in out


def test_a_spacing_that_skips_the_road_is_wrong_use(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted()))
    assert run(tmp_path, capsys, "--spacing", "1000000")[0] == 2


def test_a_kerb_walk_cut_finer_than_the_road_is_not_a_t_junction(tmp_path, capsys):
    start()
    add("ROADS", "road", strip(0, 40, -4, 4, lifted(), 5, 2))
    add("WALKS", "walk", strip(0, 40, 4, 6, lifted(by=0.2), 16, 1))
    code, out = run(tmp_path, capsys, groups=("roads", "walks"))
    assert code == 0, out


@pytest.mark.parametrize(("lift", "code"), [(0.245, 0), (0.255, 1)])
def test_a_limit_holds_to_the_millimetres_far_from_zero(tmp_path, capsys, lift, code):
    def plain(x, y):
        return 650.0

    start(plain)
    add("ROADS", "road", strip(0, 40, -4, 4, lifted(plain, lift), 23, 2))
    assert run(tmp_path, capsys)[0] == code


def test_a_deep_solid_slab_is_judged_by_its_top(tmp_path, capsys):
    start(lambda x, y: 0.0)
    add("ROADS", "slab", box(0, 40, -4, 4, -1.2, 0.05))
    code, out = run(tmp_path, capsys)
    assert code == 0, out


def test_a_collection_instance_is_not_passed_unseen(tmp_path, capsys):
    start(lambda x, y: 0.0)
    add("ROADS", "road", strip(0, 40, -4, 4, lambda x, y: 0.05))
    add("LIBRARY", "tile", strip(0, 10, 5, 9, lambda x, y: 3.0))
    copy = bpy.data.objects.new("tile_copy", None)
    copy.instance_type, copy.instance_collection = "COLLECTION", bpy.data.collections["LIBRARY"]
    bpy.data.collections["ROADS"].objects.link(copy)
    code, out = run(tmp_path, capsys)
    assert code == 2 and "tile_copy" in out, out


def test_a_long_street_at_an_angle_can_be_checked(tmp_path, capsys):
    start(lambda x, y: 0.0)
    ground = bpy.data.objects["terrain"]
    ground.scale = (10, 10, 1)
    road = add("ROADS", "road", strip(0, 300, -4, 4, lambda x, y: 0.05, 1, 1))
    road.rotation_euler.z = 0.7853981633974483
    code, out = run(tmp_path, capsys)
    assert code == 0, out


def test_a_crack_far_along_a_long_edge_is_still_found(tmp_path, capsys):
    start(lambda x, y: 0.0)
    bpy.data.objects["terrain"].scale = (10, 10, 1)
    for name, shape in (
        ("long", strip(0, 300, -4, 4, lambda x, y: 0.05, 1, 1)),
        ("side", strip(200, 210, 4.02, 9, lambda x, y: 0.05, 1, 1)),
    ):
        add("ROADS", name, shape).rotation_euler.z = 0.7853981633974483
    code, out = run(tmp_path, capsys)
    assert code == 1 and "crack" in out, out


def test_walks_that_are_only_a_wall_are_not_passed_beside_a_good_road(tmp_path, capsys):
    start(lambda x, y: 0.0)
    add("ROADS", "road", strip(0, 40, -4, 4, lambda x, y: 0.05))
    add("WALKS", "wall", ([(0, 9, 0), (5, 9, 0), (5, 9, 3), (0, 9, 3)], [(0, 1, 2, 3)]))
    code, out = run(tmp_path, capsys, groups=("roads", "walks"))
    assert code == 2 and "walk" in out, out


def test_an_exact_name_with_brackets_is_found(tmp_path, capsys):
    start(lambda x, y: 0.0)
    add("STUFF", "Main St [1]", strip(0, 40, -4, 4, lambda x, y: 0.05))
    code, out = run(tmp_path, capsys, "--roads", "Main St [1]", groups=())
    assert code == 0, out
