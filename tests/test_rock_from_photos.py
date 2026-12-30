"""rock_from_photos.py: shapes that we know, their simulated photos, and wrong shapes that must not pass."""

import importlib.util
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
pytest.importorskip("skimage")

SCRIPTS = (
    Path(__file__).resolve().parent.parent
    / "plugins/real-place-modeler/skills/model-real-place/scripts"
)


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rock = load("rock_from_photos")
photo_camera = load("photo_camera")


def camera(x, y, z, heading, pitch, roll, focal):
    return {"q": (x, y, z, heading, pitch, roll, focal), "w": 1200, "h": 900}


FRONT = camera(1.0, -22.0, 1.6, -0.03, 0.10, 0.02, 0.9)
LEFT = camera(-9.0, -19.0, 1.7, 0.44, 0.11, 0.0, 0.9)
RIGHT = camera(8.0, -18.0, 1.6, -0.40, 0.12, -0.01, 0.85)
VIEWS = [FRONT, LEFT, RIGHT]


def sky(shape, view):
    return rock.grey(shape, view, far=80)[1]


def score(shape, view):
    _, hole, outer = rock._outlines(sky(rock._truth, view), view)
    return rock.likeness(sky(shape, view), view, {"sky": [outer], "hole": [hole]})


@pytest.mark.parametrize("view", VIEWS)
def test_likeness_sees_a_leg_that_is_missing(view):
    def one_leg(x, y, z):
        return np.minimum(np.maximum(rock._truth(x, y, z, False), x - 3), z)

    good, bad = score(rock._truth, view), score(one_leg, view)
    assert good["sky"] > 0.95 and good["hole"] > 0.9
    assert bad["sky"] < 0.8 or bad["hole"] < 0.75


def test_likeness_sees_a_window_twice_too_wide():
    def wall(half):
        def shape(x, y, z):
            body = np.maximum.reduce([np.abs(x) - 9, np.abs(y) - 1.5, z - 9])
            window = np.maximum(np.abs(x - 1) - half, np.abs(z - 4.2) - 2.6)
            return np.minimum(np.maximum(body, -window), z)

        return shape

    _, hole, outer = rock._outlines(sky(wall(3), FRONT), FRONT)
    areas = {"sky": [outer], "hole": [hole]}
    assert rock.likeness(sky(wall(3), FRONT), FRONT, areas)["hole"] > 0.9
    assert rock.likeness(sky(wall(6), FRONT), FRONT, areas)["hole"] < 0.75


def pixel(view, place):
    return tuple(float(v) for v in rock.project(view, *place)[:2])


def test_triangulate_needs_two_photos_from_different_places():
    place = (1.0, 0.5, 3.0)
    found, gap = rock.triangulate([(v, pixel(v, place)) for v in VIEWS])
    assert found == pytest.approx(place, abs=1e-6) and gap < 1e-6
    with pytest.raises(ValueError, match="two photos"):
        rock.triangulate([(FRONT, pixel(FRONT, place))])
    beside = camera(1.1, *FRONT["q"][1:])
    with pytest.raises(ValueError, match="same place"):
        rock.triangulate([(FRONT, pixel(FRONT, place)), (beside, pixel(beside, place))])


def test_solve_refuses_too_few_points():
    places = {f"p{i}": (i - 2.0, float(i % 2), i * 1.5, 0.05) for i in range(3)}
    seen = {n: pixel(FRONT, p[:3]) for n, p in places.items()}
    with pytest.raises(ValueError, match="four points"):
        rock.solve({"front": FRONT}, places, {"front": seen})


def test_triangulate_refuses_photos_that_face_each_other():
    place = (0.0, 0.0, 2.0)
    south, north = camera(0, -20, 2, 0, 0, 0, 0.9), camera(0, 20, 2, np.pi, 0, 0, 0.9)
    with pytest.raises(ValueError, match="same line"):
        rock.triangulate([(v, pixel(v, place)) for v in (south, north)])


def test_solve_gives_a_heading_that_the_rest_accepts():
    true = camera(0.0, -20.0, 1.7, 0.05, 0.1, 0.0, 0.9)
    chance = np.random.default_rng(3)
    places = {f"p{i}": (*chance.uniform((-6, -2, 0), (6, 6, 8)), 0.05) for i in range(8)}
    seen = {n: pixel(true, p[:3]) for n, p in places.items()}
    guess = camera(0.0, -20.0, 1.7, 6.25, 0.1, 0.0, 0.9)
    found = rock.solve({"front": guess}, places, {"front": seen})[0]["front"]
    assert found["q"][3] == pytest.approx(0.05, abs=0.01)
    rock.to_photo_camera(found)


def test_a_pixel_of_the_sky_is_not_on_the_ground():
    assert rock.on_ground(FRONT, *pixel(FRONT, (2, -3, 0)))[:2] == pytest.approx((2, -3))
    with pytest.raises(ValueError, match="does not meet"):
        rock.on_ground(FRONT, 600, 10)


def test_cameras_go_to_photo_camera_and_back():
    theirs = rock.to_photo_camera(LEFT)
    for place in ((0, 0, 0), (3, 2, 7), (-4, -1, 5)):
        assert photo_camera.project(photo_camera.values_of(theirs), place) == pytest.approx(
            pixel(LEFT, place), abs=0.01
        )
    assert rock.from_photo_camera(theirs)["q"] == pytest.approx(LEFT["q"], abs=1e-6)
    with pytest.raises(ValueError, match="cut"):
        rock.from_photo_camera(theirs | {"centre": [400, 450]})


def test_degrees_are_refused():
    wrong = camera(1.0, -22.0, 1.6, 355.0, 6.0, 1.0, 0.9)
    outline = [(400, 300), (700, 300), (700, 700)]
    with pytest.raises(ValueError, match="radians"):
        rock.lathe(*np.zeros((3, 4)), (0, 0), [(wrong, outline)])
    with pytest.raises(ValueError, match="radians"):
        rock.cushion(*np.zeros((3, 4)), (0, 0), 2.0, [(FRONT, outline)], heading=34.0)


def shared(a, b):
    return ((a < 0) & (b < 0)).sum() / ((a < 0) | (b < 0)).sum()


def test_lathe_gives_a_mushroom_back():
    def mushroom(x, y, z):
        r = np.interp(z, [0, 1, 4, 5, 6.5, 7], [1.8, 1.3, 1.0, 2.6, 2.2, 0.3])
        return np.maximum(np.maximum(np.hypot(x, y * 1.15) - r, z - 7), -z) * 0.6

    line, a = np.arange(-4, 4, 0.2), np.arange(0.02, 8, 0.2)
    grid = np.meshgrid(line, line, a, indexing="ij")
    views = [(v, rock.outlines(~sky(mushroom, v), v)[0]) for v in VIEWS]
    assert shared(mushroom(*grid), rock.lathe(*grid, (0, 0), views)) > 0.75


def test_cave_and_mouth():
    ball = np.random.default_rng(1).normal(size=(60, 3))
    wall = ball / np.linalg.norm(ball, axis=1, keepdims=True) * (4, 3, 2) + (0, 0, 2)
    line = np.arange(-5, 5, 0.25)
    x, y, z = np.meshgrid(line, line, line + 2, indexing="ij")
    truth = np.sqrt((x / 4) ** 2 + (y / 3) ** 2 + ((z - 2) / 2) ** 2) - 1
    assert shared(truth, rock.cave((0, 0, 2), wall)(x, y, z)) > 0.9

    level = camera(0.0, -20.0, 2.0, 0.0, 0.0, 0.0, 1.0)
    outline = [pixel(level, p) for p in ((-1, 0, 1), (1, 0, 1), (1, 0, 3), (-1, 0, 3))]

    def air(px, py):
        where = (np.array([float(px)]), np.array([float(py)]), np.array([2.0]))
        return rock.mouth(*where, level, outline, (0, 0))[0] < 0

    assert air(0, 0) and not air(1.3, 0)  # at the throat it is the outline
    assert air(1.3, -2)  # towards the camera it opens
