"""Tests for check_grain.py. Every texture is made here from a seed."""

import json
import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL")
from PIL import Image, ImageFilter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/game-asset-conventions/scripts"))
import check_grain as cg  # noqa: E402

N = 512


def rng():
    return np.random.default_rng(7)


def smooth(sigma, r, n=N):
    """Noise of unit spread that varies over about sigma pixels, and repeats."""
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n))
    a = np.fft.irfft2(
        np.fft.rfft2(r.standard_normal((n, n))) * np.exp(-2 * (np.pi * sigma * f) ** 2), (n, n)
    )
    return a / a.std()


def pink(r, n=N, power=1.0):
    """Noise with the same contrast in every octave, as scans roughly have."""
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n))
    f[0, 0] = 1
    spec = np.fft.rfft2(r.standard_normal((n, n))) / f**power
    spec[0, 0] = 0
    a = np.fft.irfft2(spec, (n, n))
    return a / a.std()


def scan_like(r, n=N):
    """One hue, lightness with all octaves, fine marks that gather in places."""
    gather = np.exp(smooth(24, r, n) * 0.8)
    light = pink(r, n) * 14 + smooth(0.6, r, n) * gather * 5
    return np.clip(np.array([150, 110, 80]) * (1 + light[..., None] / 120), 0, 255)


def save(tmp_path, name, a):
    path = tmp_path / name
    Image.fromarray(np.uint8(np.clip(a, 0, 255) + 0.5)).save(path)
    return str(path)


def grey(a):
    return np.dstack([a] * 3)


def camouflage(r):
    field = smooth(20, r)
    colours = np.array([[60, 70, 40], [110, 100, 60], [150, 140, 100]], float)
    return colours[np.digitize(field, [-0.5, 0.5])]


def clouds_with_salt(r):
    salt = (r.random((N, N)) < 0.04) * 70
    return grey(120 + smooth(40, r) * 25 + salt)


BAD = {
    "flat": lambda r: np.full((N, N, 3), 128.0),
    "white_noise": lambda r: grey(128 + r.standard_normal((N, N)) * 14),
    "rainbow": lambda r: 128 + r.standard_normal((N, N, 3)) * 20,
    "camouflage": camouflage,
    "clouds_with_salt": clouds_with_salt,
    "soft_blobs": lambda r: grey(128 + smooth(24, r) * 25),
}


def run(capsys, *args):
    code = cg.main(list(args) + ["--json"])
    return code, json.loads(capsys.readouterr().out)


def codes(out, key="faults"):
    return {f["code"] for f in out[key]}


def test_band_of_a_sine_peaks_at_its_size():
    x = np.arange(N)
    fine = np.tile(np.sin(2 * np.pi * x / 4), (N, 1))
    coarse = np.tile(np.sin(2 * np.pi * x / 64), (N, 1))
    a = [b["std"] for b in cg.octaves(fine)]
    b = [b["std"] for b in cg.octaves(coarse)]
    assert int(np.argmax(a)) <= 1
    assert int(np.argmax(b)) >= 3


def test_flat_tiles_around_an_island_do_not_count():
    a = np.zeros((N, N))
    a[:256, :] = rng().standard_normal((256, N))
    full = cg.octaves(rng().standard_normal((N, N)))[0]["std"]
    assert cg.octaves(a)[0]["std"] == pytest.approx(full, rel=0.1)


def test_scan_like_has_no_fault(tmp_path, capsys):
    code, out = run(capsys, save(tmp_path, "a.png", scan_like(rng())))
    assert (code, out["faults"]) == (0, [])


@pytest.mark.parametrize(
    "name,code_wanted",
    [
        ("flat", "flat"),
        ("white_noise", "plain_noise"),
        ("rainbow", "rainbow"),
        ("camouflage", "blobs"),
        ("clouds_with_salt", "ends_only"),
        ("soft_blobs", "blobs"),
    ],
)
def test_bad_fill_is_named(tmp_path, capsys, name, code_wanted):
    code, out = run(capsys, save(tmp_path, "a.png", BAD[name](rng())))
    assert code == 1
    assert code_wanted in codes(out)


def test_reference_gives_a_ratio_per_band(tmp_path, capsys):
    a = scan_like(rng())
    ref = save(tmp_path, "ref.png", a)
    half = save(tmp_path, "half.png", (a - a.mean((0, 1))) * 0.3 + a.mean((0, 1)))
    code, out = run(capsys, half, "--reference", ref)
    ratios = [b["ratio"] for b in out["compare"]["lightness"]]
    assert all(0.2 < v < 0.4 for v in ratios)
    assert code == 1 and "against_reference" in codes(out)
    code, out = run(capsys, ref, "--reference", ref)
    assert code == 0 and all(b["ratio"] == 1 for b in out["compare"]["lightness"])


def test_roughness_from_a_channel_and_normal(tmp_path, capsys):
    r = rng()
    colour = save(tmp_path, "c.png", scan_like(r))
    orm = save(
        tmp_path,
        "orm.png",
        np.dstack([r.random((N, N)) * 0, 128 + pink(r) * 20, r.random((N, N)) * 0]),
    )
    normal = save(
        tmp_path,
        "n.png",
        np.dstack([128 + pink(r) * 10, 128 + pink(r) * 10, np.full((N, N), 250.0)]),
    )
    code, out = run(capsys, colour, "--rough", orm + ":G", "--normal", normal)
    assert code == 0
    assert len(out["roughness"]["octaves"]) == len(out["lightness"]["octaves"])
    assert "octaves" in out["normal"]


def test_flat_roughness_is_a_note_not_a_fault(tmp_path, capsys):
    colour = save(tmp_path, "c.png", scan_like(rng()))
    flat = save(tmp_path, "r.png", np.full((N, N), 90.0))
    code, out = run(capsys, colour, "--rough", flat)
    assert code == 0 and "flat_roughness" in codes(out, "notes")


def test_flat_is_a_note_for_a_material_that_is_smooth_on_purpose(tmp_path, capsys):
    paint = save(tmp_path, "c.png", np.full((N, N, 3), (30.0, 70.0, 120.0)))
    code, out = run(capsys, paint)
    assert code == 1 and codes(out) == {"flat"}
    code, out = run(capsys, paint, "--smooth")
    assert code == 0 and not codes(out) and "flat" in codes(out, "notes")


def test_grey_map_is_judged_without_colour(tmp_path, capsys):
    code, out = run(capsys, save(tmp_path, "g.png", scan_like(rng())[..., 0]))
    assert code == 0 and "colour" not in out


@pytest.mark.parametrize("args", [["nothing.png"], ["small"], ["text"], ["sizes"]])
def test_what_cannot_be_checked_gives_2(tmp_path, capsys, args):
    small = save(tmp_path, "s.png", scan_like(rng(), 64))
    text = tmp_path / "t.png"
    text.write_text("no")
    big = save(tmp_path, "b.png", scan_like(rng()))
    argv = {
        "nothing.png": ["nothing.png"],
        "small": [small],
        "text": [str(text)],
        "sizes": [big, "--rough", small],
    }[args[0]]
    assert cg.main(argv) == 2


def test_plain_text_says_the_kind(tmp_path, capsys):
    assert cg.main([save(tmp_path, "a.png", BAD["rainbow"](rng()))]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out and "rainbow" in out.lower()


def test_a_blurred_or_enlarged_picture_is_named(tmp_path, capsys):
    """Rounding to 8 bits leaves a trace of fine contrast, so a share of the whole is not enough."""
    a = Image.fromarray(np.uint8(scan_like(rng())))
    a.filter(ImageFilter.GaussianBlur(4)).save(tmp_path / "blur.png")
    a.resize((64, 64)).resize((N, N), Image.BICUBIC).save(tmp_path / "big.png")
    for name in ("blur.png", "big.png"):
        code, out = run(capsys, str(tmp_path / name))
        assert code == 1 and "soft" in codes(out)


def test_a_clean_surface_with_weak_grain_is_not_soft(tmp_path, capsys):
    """Scanned snow has 0.16 at the finest octave, and 0.4 at the largest."""
    r = rng()
    a = 200 + r.standard_normal((N, N)) * 0.7 + smooth(3, r) * 0.6 + smooth(30, r) * 1.2
    code, out = run(capsys, save(tmp_path, "a.png", grey(a)))
    assert "soft" not in codes(out)


@pytest.mark.parametrize("kind", ["uniform", "two values"])
def test_noise_that_is_not_gaussian_is_still_plain_noise(tmp_path, capsys, kind):
    a = rng().random((N, N))
    a = 100 + a * 50 if kind == "uniform" else np.where(a < 0.5, 110, 140)
    code, out = run(capsys, save(tmp_path, "a.png", grey(a)))
    assert code == 1 and "plain_noise" in codes(out)


def test_a_blurred_picture_with_strong_contrast_is_soft(tmp_path, capsys):
    cells = np.kron(rng().random((43, 43)) < 0.5, np.ones((12, 12)))[:N, :N] * 255
    a = Image.fromarray(np.uint8(grey(cells))).filter(ImageFilter.GaussianBlur(4))
    a.save(tmp_path / "a.png")
    code, out = run(capsys, str(tmp_path / "a.png"))
    assert code == 1 and "soft" in codes(out)


def test_a_picture_enlarged_four_times_is_soft(tmp_path, capsys):
    small = Image.fromarray(np.uint8(scan_like(rng()))).crop((0, 0, 128, 128))
    small.resize((N, N), Image.BICUBIC).save(tmp_path / "a.png")
    code, out = run(capsys, str(tmp_path / "a.png"))
    assert code == 1 and "soft" in codes(out)


def test_grain_against_a_flat_reference_is_a_fault(tmp_path, capsys):
    a = save(tmp_path, "a.png", scan_like(rng()))
    flat = save(tmp_path, "flat.png", np.full((N, N, 3), 128.0))
    code, out = run(capsys, a, "--reference", flat)
    assert code == 1 and "against_reference" in codes(out)


@pytest.mark.parametrize("kind", ["rough", "normal"])
def test_a_reference_map_without_its_own_map_is_wrong_use(tmp_path, capsys, kind):
    a = save(tmp_path, "a.png", scan_like(rng()))
    assert run(capsys, a, "--reference", a, f"--reference-{kind}", a)[0] == 2


def test_a_picture_that_is_mostly_one_colour_says_so(tmp_path, capsys):
    a = np.full((N, N, 3), 128.0)
    a[:192, :192] = scan_like(rng())[:192, :192]
    _, out = run(capsys, save(tmp_path, "a.png", a))
    assert "mostly_one_colour" in codes(out, "notes")


def test_a_float_picture_is_refused_because_its_range_is_unknown(tmp_path, capsys):
    Image.fromarray(rng().random((N, N)).astype(np.float32)).save(tmp_path / "f.tif")
    code, out = run(capsys, str(tmp_path / "f.tif"))
    assert code == 2 and "float" in out["error"]
