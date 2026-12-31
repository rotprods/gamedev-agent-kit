"""The motion check: planted faults are found, good clips pass. Without numpy, it is skipped."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/make-a-game-person/scripts/check_motion.py"
if os.environ.get("KIT_DRAFT"):
    draft = Path(os.environ["KIT_DRAFT"])
    SCRIPT = draft / "check_motion.py" if draft.is_dir() else draft
spec = importlib.util.spec_from_file_location("check_motion", SCRIPT)
cm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cm)

FPS = 30


def walk(frames=90, speed=1.2, treadmill=False):
    """A walk with feet that stand still: one cycle a second, stance 60 %."""
    t = np.arange(frames) / FPS
    zero = np.zeros(frames)
    joints = {
        "hips": np.stack([speed * t, zero, 0.95 + 0.02 * np.sin(4 * np.pi * t)], 1),
    }
    joints["head"] = joints["hips"] + [0, 0, 0.7]
    for name, off, side in (("foot_l", 0.0, 0.1), ("foot_r", 0.5, -0.1)):
        k = np.floor(t + off + 1e-9)
        u = t + off - k
        s = np.clip((u - 0.6) / 0.4, 0, 1)
        x = speed * (k - off + 0.36 + s * s * (3 - 2 * s))
        joints[name] = np.stack([x, zero + side, 0.08 + 0.1 * np.sin(np.pi * s)], 1)
    if treadmill:
        for p in joints.values():
            p[:, 0] -= speed * t
    return joints


def write(path, joints):
    data = {
        "fps": FPS,
        "up": "z",
        "unit": "m",
        "joints": {k: np.asarray(v).tolist() for k, v in joints.items()},
        "bones": [["hips", "head"]],
        "feet": ["foot_l", "foot_r"],
        "root": "hips",
        "foot_height": 0.08,
    }
    path.write_text(json.dumps(data))
    return str(path)


def run(tmp_path, capsys, clip, *args, **more):
    path = tmp_path / "c.json"
    write(path, clip)
    path.write_text(json.dumps(json.loads(path.read_text()) | more))
    code = cm.main(["clip", str(path), *args])
    return code, capsys.readouterr().out.lower()


@pytest.mark.parametrize("speed", [0.6, 1.2, 2.0])
def test_a_good_walk_passes(tmp_path, capsys, speed):
    code, out = run(tmp_path, capsys, walk(speed=speed))
    assert code == 0, out


@pytest.mark.parametrize("frames", [30, 31, 60, 91])
def test_a_good_loop_passes_with_or_without_the_repeated_end(tmp_path, capsys, frames):
    code, out = run(tmp_path, capsys, walk(frames), "--loop")
    assert code == 0, out


@pytest.mark.parametrize("fps", [30, 60])
def test_slow_breathing_is_not_a_frozen_clip(tmp_path, capsys, fps):
    t = np.arange(4 * fps) / fps
    zero = np.zeros(len(t))
    joints = {"hips": np.stack([0.01 * np.sin(2 * t), zero, 0.95 + 0.005 * np.sin(1.5 * t)], 1)}
    joints["head"] = joints["hips"] + [0, 0, 0.7]
    for name, side in (("foot_l", 0.1), ("foot_r", -0.1)):
        joints[name] = np.stack([zero, zero + side, zero + 0.08], 1)
    code, out = run(tmp_path, capsys, joints, fps=fps)
    assert code == 0, out


def test_a_toe_joint_fault_asks_for_contact(tmp_path, capsys):
    j = walk()
    for foot in ("foot_l", "foot_r"):
        j[foot][:, 2] = 0.01 + (j[foot][:, 2] - 0.08) * 0.15
    code, out = run(tmp_path, capsys, j, foot_height=0.01)
    assert code == 1 and 'give "contact"' in out


def test_other_axes_and_units_pass(tmp_path, capsys):
    turned = {k: v[:, [1, 2, 0]] * 100 for k, v in walk().items()}
    code, out = run(tmp_path, capsys, turned, up="y", unit="cm", foot_height=8)
    assert code == 0, out


def fault(name):
    j = walk()
    left = j["foot_l"]
    if name == "slide":
        left[:, 0] += 0.3 * 1.2 * np.arange(90) / FPS
    elif name == "rides":
        for foot in ("foot_l", "foot_r"):
            j[foot][:, 0] = j["hips"][:, 0]
            j[foot][:, 2] = 0.08
    elif name == "sunk":
        left[:, 2] -= 0.05
    elif name == "float":
        left[:, 2] += 0.06
    elif name == "bone":
        j["head"][40:, 2] += 0.01
    elif name == "pop":
        j["head"][40] += [0, 0.3, 0]
    elif name == "frozen":
        for p in j.values():
            p[41:44] = p[40]
    elif name == "doubled":
        for p in j.values():
            p[1::2] = p[::2]
    elif name == "statue":
        for p in j.values():
            p[:] = p[0]
    return j


@pytest.mark.parametrize(
    ("name", "word"),
    [
        ("slide", "slides"),
        ("rides", "slides"),
        ("sunk", "under the ground"),
        ("float", "over the ground"),
        ("bone", "bone hips-head"),
        ("pop", "jumps"),
        ("frozen", "repeats"),
        ("doubled", "repeats"),
        ("statue", "does not move"),
    ],
)
def test_each_planted_fault_is_found(tmp_path, capsys, name, word):
    code, out = run(tmp_path, capsys, fault(name))
    assert code == 1
    assert word in out


def test_a_treadmill_clip_passes_only_when_it_is_said(tmp_path, capsys):
    code, out = run(tmp_path, capsys, walk(treadmill=True))
    assert code == 1 and "--in-place" in out
    code, out = run(tmp_path, capsys, walk(treadmill=True), "--in-place")
    assert code == 0, out


def test_a_slide_on_a_treadmill_is_found(tmp_path, capsys):
    j = walk(treadmill=True)
    j["foot_l"][:, 0] += 0.06 * np.sin(2 * np.pi * np.arange(90) / FPS * 2)
    code, out = run(tmp_path, capsys, j, "--in-place")
    assert code == 1 and "slides" in out


def test_given_contacts_are_used(tmp_path, capsys):
    j = walk()
    contact = {f: [True] * 90 for f in ("foot_l", "foot_r")}
    code, out = run(tmp_path, capsys, j, contact=contact)
    assert code == 1 and "slides" in out and "toe joint" in out


@pytest.mark.parametrize("foot", ["foot_l", "foot_r"])
@pytest.mark.parametrize("start", [0, 9, 24])
def test_a_slide_over_the_seam_of_a_loop_is_found(tmp_path, capsys, foot, start):
    """A contact that is under way when the clip starts must not be cut in two."""
    j = walk(60)
    age = (np.arange(60) / FPS + (0.5 if foot == "foot_r" else 0)) % 1
    j[foot][:, 1] += 0.03 * np.clip(age / 0.6, 0, 1) * (age < 0.61)
    j = {k: p[start : start + 30] for k, p in j.items()}
    code, out = run(tmp_path, capsys, j, "--loop", "--max-speed", "50")
    assert code == 1 and f"{foot} slides" in out, out


def test_a_ground_that_moves_at_another_speed_is_found(tmp_path, capsys):
    j = walk(treadmill=True)
    code, out = run(tmp_path, capsys, j, "--in-place", "--ground-speed", "1.2")
    assert code == 0, out
    code, out = run(tmp_path, capsys, j, "--in-place", "--ground-speed", "1.5")
    assert code == 1 and "slides" in out, out
    assert run(tmp_path, capsys, walk(), "--ground-speed", "1.2")[0] == 2


@pytest.mark.parametrize("fault_name", ["position", "speed"])
def test_a_bad_loop_seam_is_found(tmp_path, capsys, fault_name):
    j = walk(30)
    u = np.arange(30) / 29
    if fault_name == "position":
        j["head"][:, 1] += 0.2 * u
    else:
        j["head"][:, 1] += 0.5 * (u * u - u)  # ends meet, speed does not
    code, out = run(tmp_path, capsys, j, "--loop", "--bone", "1")
    assert code == 1 and "seam" in out


def test_without_a_foot_height_it_says_what_was_not_checked(tmp_path, capsys):
    code, out = run(tmp_path, capsys, walk(), foot_height=None)
    assert code == 0 and "not checked" in out


@pytest.mark.parametrize(
    "change",
    [
        {"joints": {}},
        {"fps": 0},
        {"fps": "30"},
        {"up": "w"},
        {"unit": "inch"},
        {"unit": [1]},
        {"ground": 10**400},
        {"foot_height": 10**400},
        {"up": "x"},
        {"unit": "mm"},
        {"feet": ["foot_x"]},
        {"root": "pelvis"},
        {"bones": [["hips"]]},
        {"joints": {"hips": [[0, 0, float("nan")]] * 9}},
        {"joints": {"hips": [[0, 0, 1]]}},
        {"joints": {"hips": [[0, 0]] * 9}},
        {"joints": {"hips": [[0, 0, "a"]] * 9}},
    ],
)
def test_broken_input_is_refused_with_code_2(tmp_path, capsys, change):
    code, out = run(tmp_path, capsys, walk(), **change)
    assert code == 2 and out


@pytest.mark.parametrize("text", ["", "[1]", "{", "null"])
def test_a_file_that_is_no_clip_is_refused(tmp_path, capsys, text):
    (tmp_path / "c.json").write_text(text)
    assert cm.main(["clip", str(tmp_path / "c.json")]) == 2
    assert cm.main(["camera", str(tmp_path / "none.json")]) == 2


def noise(seed, n, low, high):
    """Gaussian noise in one band of frequencies."""
    spec_ = np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n * 2))
    f = np.fft.rfftfreq(n * 2, 1 / FPS)
    spec_[(f < low) | (f > high)] = 0
    y = np.fft.irfft(spec_)[:n]
    return y / y.std()


def hand(seed, n=240):
    """Slow wander, a fast part that comes in gusts."""
    gusts = 0.25 + np.abs(noise(seed + 100, n, 0, 0.8))
    return 0.01 * noise(seed, n, 0, 0.8) + 0.003 * gusts * noise(seed + 50, n, 2, 8)


def camera(tmp_path, capsys, columns):
    path = tmp_path / "cam.json"
    path.write_text(json.dumps({"fps": FPS, "position": np.stack(columns, 1).tolist()}))
    return cm.main(["camera", str(path)]), capsys.readouterr().out.lower()


T = np.arange(240) / FPS


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_a_hand_like_path_passes(tmp_path, capsys, seed):
    code, out = camera(tmp_path, capsys, [hand(seed + k * 7) for k in range(3)])
    assert code == 0, out


def test_a_hand_like_path_on_a_dolly_passes(tmp_path, capsys):
    code, out = camera(tmp_path, capsys, [hand(1) + 1.5 * T, hand(2), hand(3)])
    assert code == 0, out


@pytest.mark.parametrize(
    ("columns", "word"),
    [
        ([0.01 * np.sin(2 * np.pi * 3 * T), 0 * T, 0 * T], "one frequency"),
        (
            [
                0.01 * (np.sin(2 * np.pi * 2.3 * T) + 0.6 * np.sin(2 * np.pi * 3.7 * T)),
                0 * T,
                0 * T,
            ],
            "one frequency",
        ),
        ([np.tile(hand(4, 60), 4), 0 * T, 0 * T], "repeats"),
        ([np.random.default_rng(1).normal(0, 0.01, 240), 0 * T, 0 * T], "every frame"),
        ([0 * T, 0 * T, 0 * T], "does not shake"),
        ([1.5 * T, 0 * T, 0 * T], "does not shake"),
    ],
)
def test_a_machine_path_is_refused(tmp_path, capsys, columns, word):
    code, out = camera(tmp_path, capsys, columns)
    assert code == 1
    assert word in out


def test_a_short_path_cannot_be_judged(tmp_path, capsys):
    code, _ = camera(tmp_path, capsys, [hand(1, 30)] * 3)
    assert code == 2
