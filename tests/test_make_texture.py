"""The texture maker, judged by check_texture.py. Without numpy and Pillow, it is skipped."""

import importlib.util
import os
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ".claude/skills/game-asset-conventions/scripts"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


draft = os.environ.get("KIT_DRAFT")
mt = module("make_texture", Path(draft) if draft else ROOT / SCRIPTS / "make_texture.py")
kit = ROOT if (ROOT / SCRIPTS).is_dir() else Path.cwd()
ct = module("check_texture", kit / SCRIPTS / "check_texture.py")


def run(*args):
    return mt.main([str(a) for a in args])


def check(*args):
    return ct.main([str(a) for a in args])


def grey(path):
    with Image.open(path) as image:
        top = 65535 if image.mode.startswith("I") else 255
        return np.asarray(image).astype(float) / top


def save(path, a):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(path)
    return path


def height(tmp_path, seed=3, size=128):
    out = tmp_path / f"h{seed}.png"
    assert run("noise", out, "--size", size, "--cells", 4, "--octaves", 4, "--seed", seed) == 0
    return out


@pytest.mark.parametrize("kind", ["value", "gradient"])
def test_noise_tiles_and_follows_the_seed(tmp_path, kind):
    a, b, c = (tmp_path / n for n in ("a.png", "b.png", "c.png"))
    for out, seed in ((a, 1), (b, 1), (c, 2)):
        assert run("noise", out, "--kind", kind, "--size", 128, "--seed", seed) == 0
    assert a.read_bytes() == b.read_bytes() and a.read_bytes() != c.read_bytes()
    assert check(a, "--kind", "data", "--size", 128, "--tile") == 0
    assert grey(a).min() < 0.01 and grey(a).max() > 0.99


def test_a_ramp_is_the_near_miss_that_check_texture_refuses(tmp_path):
    """The tile check used above is not one that passes everything."""
    ramp = save(tmp_path / "r.png", np.tile(np.linspace(0, 1, 128), (128, 1)))
    assert check(ramp, "--kind", "data", "--tile") == 1


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_cells_and_scratches_tile(tmp_path, seed):
    d, b, s = (tmp_path / n for n in ("d.png", "b.png", "s.png"))
    assert run("cells", d, "--borders", b, "--size", 128, "--cells", 5, "--seed", seed) == 0
    assert run("scratches", s, "--size", 128, "--count", 60, "--seed", seed) == 0
    for out in (d, b, s):
        assert check(out, "--kind", "data", "--tile") == 0, out.name
    assert 0.02 < (grey(b) > 0.5).mean() < 0.5
    assert grey(d)[grey(b) > 0.9].mean() > grey(d).mean()  # borders lie far from the centres


@pytest.mark.parametrize("share", [0.001, 0.02, 0.5])
def test_wear_covers_exactly_the_share(tmp_path, share):
    out = tmp_path / "w.png"
    assert run("wear", out, "--size", 128, "--share", share, "--seed", 5) == 0
    assert np.count_nonzero(grey(out) > 0.5) == round(share * 128 * 128)


def test_wear_counts_only_the_covered_surface_and_follows_the_mask(tmp_path):
    cover = np.zeros((128, 128))
    cover[:, :64] = 1
    follow = np.zeros((128, 128))
    follow[30:34] = 1
    out = tmp_path / "w.png"
    args = ["--coverage", save(tmp_path / "c.png", cover)]
    args += ["--follow", save(tmp_path / "f.png", follow)]
    assert run("wear", out, "--size", 128, "--share", 0.02, *args) == 0
    worn = grey(out) > 0.5
    assert np.count_nonzero(worn) == round(0.02 * 128 * 64)
    assert not worn[:, 64:].any()
    assert worn[30:34].sum() > 0.9 * worn.sum()


def test_wear_follows_the_ridges_of_a_height_map(tmp_path):
    x = np.arange(128)
    ridge = 0.2 + 0.6 * np.tile(np.exp(-(((x - 64) / 3.0) ** 2)), (128, 1))
    out = tmp_path / "w.png"
    args = ["--edges", save(tmp_path / "h.png", ridge)]
    assert run("wear", out, "--size", 128, "--share", 0.02, *args) == 0
    assert (grey(out) > 0.5)[:, 58:71].sum() > 0.9 * 0.02 * 128 * 128


@pytest.mark.parametrize("green", ["up", "down"])
def test_normals_pass_the_check_with_the_asked_green(tmp_path, green):
    h, out = height(tmp_path), tmp_path / "n.png"
    assert run("normal", h, out, "--width-m", 1, "--depth-m", 0.02, "--green", green) == 0
    ask = ["--kind", "normal", "--tile", "--height", h, "--green"]
    assert check(out, *ask, green) == 0
    assert check(out, *ask, "down" if green == "up" else "up") == 1


def test_normal_strength_comes_from_metres(tmp_path):
    """A ramp of 0.1 m over 1 m leans atan(0.1): 5.71 degrees."""
    h = save(tmp_path / "h.png", np.tile(np.arange(256) / 255, (32, 1)))
    out = tmp_path / "n.png"
    args = ["--width-m", 1, "--depth-m", 0.1 * 255 / 256, "--green", "up", "--no-wrap"]
    assert run("normal", h, out, *args) == 0
    v = np.asarray(Image.open(out))[16, 128] / 255 * 2 - 1
    assert np.degrees(np.arctan2(-v[0], v[2])) == pytest.approx(5.71, abs=0.3)


@pytest.mark.parametrize("command", ["normal", "ao"])
def test_a_height_map_with_a_seam_is_refused(tmp_path, capsys, command):
    h = save(tmp_path / "h.png", np.tile(np.linspace(0, 1, 128), (128, 1)))
    args = [command, h, tmp_path / "o.png", "--width-m", 1, "--depth-m", 0.02]
    args += ["--green", "up"] if command == "normal" else []
    assert run(*args) == 1
    assert "does not tile" in capsys.readouterr().out
    assert not (tmp_path / "o.png").exists()
    assert run(*args, "--no-wrap") == 0


def test_cavity_darkens_the_groove_and_not_the_ridge(tmp_path):
    h = np.full((128, 128), 0.5)
    h[:, 30:34] = 0
    h[:, 90:94] = 1
    out = tmp_path / "ao.png"
    args = [save(tmp_path / "h.png", h), out, "--width-m", 1, "--depth-m", 0.05]
    assert run("ao", *args, "--radius-m", 0.03) == 0
    ao = grey(out)
    assert ao[:, 31].mean() < 0.7 and ao[:, 91].mean() == 1 and ao[:, 60].mean() == 1
    assert check(out, "--kind", "data", "--tile") == 0


def test_slope_blur_leaves_flat_ground_and_smears_on_slopes(tmp_path):
    y, x = np.mgrid[0:128, 0:128]
    block = save(tmp_path / "m.png", ((abs(x - 64) < 20) & (abs(y - 64) < 20)) * 1.0)
    flat, out = save(tmp_path / "f.png", np.full((128, 128), 0.5)), tmp_path / "o.png"
    assert run("slopeblur", block, flat, out, "--length-px", 8) == 0
    assert np.abs(grey(out) - grey(block)).max() < 0.01
    assert run("slopeblur", block, height(tmp_path), out, "--length-px", 8) == 0
    assert np.abs(grey(out) - grey(block)).max() > 0.3
    assert check(out, "--kind", "data", "--tile") == 0


def test_orm_holds_the_sources(tmp_path, capsys):
    a, r, o = height(tmp_path, 1), height(tmp_path, 2), tmp_path / "T_x_ORM.png"
    assert run("orm", o, "--ao", a, "--rough", r, "--metal", 0) == 0
    assert "--flat B" in capsys.readouterr().out
    ask = [o, "--kind", "orm", "--tile", "--flat", "B", "--from", f"R={a}", "--from", f"G={r}"]
    assert check(*ask) == 0
    assert check(o, "--kind", "orm", "--flat", "B", "--from", f"R={r}") == 1


@pytest.mark.parametrize(
    "line",
    [
        "cells o.png --borders b.png --border-px nan",
        "scratches o.png --angle inf",
        "scratches o.png --spread -5",
        "wear o.png --share 0.02 --follow g.png --strength nan",
        "wear o.png --share 0.02 --follow flat.png",
        "wear o.png --share 0.02 --edges flat.png",
        "normal flat.png o.png --width-m 1 --depth-m 0.1 --green up",
        "ao flat.png o.png --width-m 1 --depth-m 0.1",
        "normal deep.tif o.png --width-m 1 --depth-m 0.1 --green up",
        "noise o.png --size 0",
        "noise o.png --size 128x-4",
        "noise o.png --size 100000",
        "noise o.png --cells 1",
        "noise o.png --size 64 --cells 8 --octaves 9",
        "noise o.jpg",
        "noise o.png --seed -1",
        "wear o.png --share 0",
        "wear o.png --share 1.5",
        "wear o.png --share nan",
        "wear o.png --size 64 --share 0.00001",
        "scratches o.png --count 0",
        "normal missing.png o.png --width-m 1 --depth-m 0.1 --green up",
        "normal rgb.png o.png --width-m 1 --depth-m 0.1 --green up",
        "normal text.png o.png --width-m 1 --depth-m 0.1 --green up",
        "normal dot.png o.png --width-m 1 --depth-m 0.1 --green up",
        "normal g.png o.png --width-m 0 --depth-m 0.1 --green up",
        "normal g.png o.png --width-m 1 --depth-m inf --green up",
        "normal g.png g.png --width-m 1 --depth-m 0.1 --green up",
        "orm o.png --ao g.png --rough small.png --metal 0",
        "orm o.png --ao 2 --rough 0.5 --metal 0",
        "orm o.png --ao 1 --rough 0.5 --metal 0",
    ],
)
def test_odd_input_gets_a_message_and_no_file(tmp_path, monkeypatch, capsys, line):
    monkeypatch.chdir(tmp_path)
    ramp = np.tile(np.linspace(0, 1, 64), (64, 1))
    save("g.png", ramp)
    save("small.png", ramp[:32, :32])
    save("rgb.png", np.dstack([ramp, ramp.T, ramp]))
    save("dot.png", ramp[:1, :1])
    save("flat.png", ramp * 0 + 0.5)
    Image.fromarray(np.int32(ramp * 1_000_000)).save("deep.tif")
    Path("text.png").write_text("not a picture")
    before = Path("g.png").read_bytes()
    try:
        code = mt.main(line.split())
    except SystemExit as stop:  # argparse
        code = stop.code
    assert code == 2
    assert not Path("o.png").exists() and Path("g.png").read_bytes() == before
    said = capsys.readouterr()
    assert said.out + said.err
