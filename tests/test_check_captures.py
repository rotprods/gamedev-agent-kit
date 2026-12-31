"""The gate for captures and the noise floor. Without numpy and Pillow, it is skipped."""

import importlib.util
import json
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/game-visual-qa/scripts/check_captures.py"
spec = importlib.util.spec_from_file_location("check_captures", SCRIPT)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)


def scene(seed=1, noise=0.0, size=(96, 54)):
    """A picture with structure, plus the noise that a renderer leaves."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    base = np.stack([x * 2 % 256, y * 4 % 256, (x + y) % 256], axis=2).astype(float)
    return np.clip(base + np.random.default_rng(seed).normal(0, noise, base.shape), 0, 255)


def save(path, pixels):
    Image.fromarray(pixels.astype(np.uint8)).save(path)
    return str(path)


def test_a_good_set_passes(tmp_path):
    files = [save(tmp_path / f"{n}.png", scene(n, 2)) for n in range(3)]
    assert cc.main(["gate", *files, "--size", "96x54"]) == 0


@pytest.mark.parametrize(
    ("fault", "word"),
    [
        ("empty", "cannot be opened"),
        ("cut", "cannot be opened"),
        ("black", "one flat colour"),
        ("almost black", "one flat colour"),
        ("size", "size"),
        ("copy", "same picture"),
        ("copy saved again", "same picture"),
        ("missing", "no such file"),
        ("log", "device lost"),
    ],
)
def test_each_planted_fault_is_refused(tmp_path, capsys, fault, word):
    good = save(tmp_path / "a.png", scene(1, 2))
    bad, extra = tmp_path / "b.png", []
    if fault == "empty":
        bad.write_bytes(b"")
    elif fault == "cut":
        bad.write_bytes(Path(good).read_bytes()[:2000])
    elif fault == "black":
        save(bad, scene() * 0)
    elif fault == "almost black":
        save(bad, scene() * 0 + np.random.default_rng(1).integers(0, 2, (54, 96, 3)))
    elif fault == "size":
        save(bad, scene(size=(64, 54)))
    elif fault == "copy":
        bad.write_bytes(Path(good).read_bytes())
    elif fault == "copy saved again":
        Image.open(good).save(bad, compress_level=1)
    elif fault == "log":
        save(bad, scene(2, 2))
        (tmp_path / "run.log").write_text("frame 1\nGPU Device Lost\n")
        extra = ["--log", str(tmp_path / "run.log")]
    assert cc.main(["gate", good, str(bad), "--size", "96x54", *extra]) == 1
    assert word in capsys.readouterr().out.lower()


def floor(tmp_path, noise=2.0):
    same = [save(tmp_path / f"n{n}.png", scene(n, noise)) for n in (1, 2, 3)]
    out = tmp_path / "floor.json"
    assert cc.main(["floor", *same, "-o", str(out)]) == 0
    return out


def test_noise_is_not_an_improvement(tmp_path, capsys):
    out = floor(tmp_path)
    before, after = (
        save(tmp_path / "x.png", scene(8, 2)),
        save(tmp_path / "y.png", scene(9, 2)),
    )
    assert cc.main(["compare", before, after, "--floor", str(out)]) == 1
    assert "within the noise" in capsys.readouterr().out


def test_a_small_local_change_is_found_and_placed(tmp_path, capsys):
    out = floor(tmp_path)
    changed = scene(9, 2)
    changed[2:14, 70:90] += 40
    before = save(tmp_path / "x.png", scene(8, 2))
    after = save(tmp_path / "y.png", np.clip(changed, 0, 255))
    assert cc.main(["compare", before, after, "--floor", str(out)]) == 0
    text = capsys.readouterr().out
    assert "top right" in text and "bottom left" not in text


def test_a_floor_of_another_size_is_not_used(tmp_path, capsys):
    out = floor(tmp_path)
    before = save(tmp_path / "x.png", scene(8, 2, (64, 54)))
    after = save(tmp_path / "y.png", scene(9, 2, (64, 54)))
    assert cc.main(["compare", before, after, "--floor", str(out)]) == 2
    assert "another size" in capsys.readouterr().out


def test_a_floor_needs_three_different_captures(tmp_path, capsys):
    a = save(tmp_path / "a.png", scene(1, 2))
    assert cc.main(["floor", a, a, a, "-o", str(tmp_path / "f.json")]) == 2
    assert not (tmp_path / "f.json").exists()


def test_a_renderer_without_noise_has_a_floor_of_zero(tmp_path):
    for n in (1, 2, 3):
        save(tmp_path / f"{n}.png", scene())
    files = [str(tmp_path / f"{n}.png") for n in (1, 2, 3)]
    out = tmp_path / "f.json"
    assert cc.main(["floor", *files, "-o", str(out)]) == 0
    assert max(max(c.values()) for c in json.loads(out.read_text())["cells"].values()) == 0


@pytest.mark.parametrize("noise", [1, 2, 4])
def test_two_equal_scenes_rarely_look_changed(noise):
    """A percentile moves in whole levels, and that alone must not count as a change."""
    wrong = 0
    for seed in range(0, 200, 5):
        a, b, c, d, e = (np.round(scene(seed + n, noise)) for n in range(5))
        pairs = [cc.measure(a, b), cc.measure(a, c), cc.measure(b, c)]
        cells = {k: {m: max(p[k][m] for p in pairs) for m in pairs[0][k]} for k in cc.CELLS}
        wrong += bool(cc.changes(cc.measure(d, e), cells))
    assert wrong <= 2
