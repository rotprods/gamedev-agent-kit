#!/usr/bin/env python3
"""Find sliding feet, broken loops and machine-like camera shake in motion data. Needs numpy.

  check_motion.py clip walk.json [--loop] [--in-place [--ground-speed 1.2]]
  check_motion.py camera handheld.json

clip reads {"fps": 30, "up": "z", "unit": "m", "joints": {name: [[x, y, z], ...]},
"bones": [[a, b]], "feet": [names], "root": name}, world positions, one per frame. Optional:
"foot_height" (height of the foot joint over the ground when the sole is flat, one number or one
per foot), "ground" (default 0), "contact" ({foot: [true, false, ...]}), "loop": true.
camera reads {"fps": 30, "position": [[x, y, z], ...], "rotation": [[rx, ry, rz], ...]}; one of
the two lists is enough. It wants a path that should look held by hand.

Name the toe joints as "feet". In a right walk the heel rises while the toe stands, so an ankle
drifts 3 to 5 cm. --in-place takes the speed of the ground from the feet, so it cannot see a
ground that is drawn too fast: give --ground-speed too.

Not checked: rotations of bones, knee direction, feet on stairs or slopes (the ground is flat),
contact with objects, turning loops (only travel is removed at the seam). Without "contact", a
foot is planted when it is low, hardly moves up or down and is not much faster than the root: a
foot that slides faster than that, or hovers more than 2.5 cm, is seen only if no contact is left.
camera cannot say that a shake is good, only that it is not one of the known machine kinds.

Exit code 0: nothing found. 1: faults found. 2: wrong use, or the data cannot be judged.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

UNITS = {"m": 1.0, "cm": 0.01, "mm": 0.001}
PLANT = 0.025  # m over the lowest level of a foot that still counts as contact
STILL = 0.25  # m/s of vertical speed, the same
SAME = 2e-6  # m: baked repeats are exact, slow breathing moves more than this
# camera limits, measured on made noise, sines and loops
PEAK, ECHO, EVEN = 0.9, 0.75, 0.12  # any one of these alone
BOTH = 0.35, 0.3  # two frequencies over the first while the strength is under the second
ROUGH = 0.3  # correlation of one frame with the next under which it is jitter


class UnusableError(Exception):
    pass


def need(ok, message):
    if not ok:
        raise UnusableError(message)


def table(value, what, frames=None):
    try:
        a = np.array(value)
    except ValueError:
        a = np.array(None)
    need(a.ndim == 2 and a.dtype.kind in "if" and a.shape[1] == 3, f"{what}: not a list of [x,y,z]")
    need(np.isfinite(a).all(), f"{what}: holds NaN or infinity")
    need(frames is None or len(a) == frames, f"{what}: not the same number of frames")
    return a.astype(float)


def read(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        raise UnusableError(f"{path}: cannot be read ({type(error).__name__})") from None
    need(isinstance(data, dict), f"{path}: not a JSON object")
    fps = data.get("fps")
    need(type(fps) in (int, float) and 1 <= fps <= 1000, "fps: a number from 1 to 1000 is needed")
    return data


def number(value, what):
    need(type(value) in (int, float) and -1e9 < value < 1e9, f"{what}: not a usable number")
    return value


def load_clip(path):
    d = read(path)
    need(d.get("up") in ("x", "y", "z"), 'up: "x", "y" or "z" is needed')
    need(d.get("unit") in list(UNITS), 'unit: "m", "cm" or "mm" is needed')
    raw, scale = d.get("joints"), UNITS[d["unit"]]
    need(isinstance(raw, dict) and raw, "joints: none given")
    frames = len(table(next(iter(raw.values())), "joints"))
    need(frames >= 4, "fewer than 4 frames: nothing can be judged")
    up = "xyz".index(d["up"])
    order = [i for i in range(3) if i != up] + [up]
    joints = {n: table(v, n, frames)[:, order] * scale for n, v in raw.items()}
    bones, feet, root = d.get("bones", []), d.get("feet", []), d.get("root")
    need(isinstance(feet, list) and all(isinstance(f, str) for f in feet), "feet: a list of names")
    need(
        isinstance(bones, list) and all(isinstance(b, list) and len(b) == 2 for b in bones),
        "bones: a list of pairs",
    )
    for name in [*feet, *sum(bones, []), root]:
        need(isinstance(name, str) and name in joints, f"no joint named {name!r}")
    pose = np.stack(list(joints.values()), 1)
    extent = float(np.ptp(pose[0], axis=0).max())
    need(len(joints) < 2 or 0.02 < extent < 20, f"the figure is {extent:.3g} m: wrong unit?")
    for f in feet:
        need(
            np.median(joints[f][:, 2] - joints[root][:, 2]) < 0,
            f"{f} is not below {root}: wrong up axis?",
        )
    height = d.get("foot_height")
    if height is not None:
        height = height if isinstance(height, dict) else dict.fromkeys(feet, height)
        height = {f: number(height.get(f), f"foot_height of {f}") * scale for f in feet}
    contact = d.get("contact")
    if contact is not None:
        need(isinstance(contact, dict), "contact: one list for each foot")
        for f in feet:
            flags = contact.get(f)
            need(
                isinstance(flags, list)
                and len(flags) == frames
                and all(x in (True, False, 0, 1) for x in flags),
                f"contact of {f}: one true or false for each frame",
            )
        contact = {f: np.array(contact[f], bool) for f in feet}
    ground = number(d.get("ground", 0), "ground") * scale
    return d, joints, bones, feet, root, height, contact, ground


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    return list(zip(edges[::2], edges[1::2], strict=True))


def over_the_seam(mask, p, travel):
    """Mask and path of a loop played twice, so that a contact that crosses the seam is whole."""
    return np.r_[mask, mask], np.concatenate([p, p + travel])


def check_feet(o, fps, joints, feet, root, height, contact, ground, bad, notes):
    frames = len(joints[root])
    speed = np.linalg.norm(np.gradient(joints[root][:, :2], 1 / fps, axis=0), axis=1)
    masks = {}
    for f in feet:
        p = joints[f]
        floor = ground + height[f] if height else np.percentile(p[:, 2], 5)
        if height:
            under = floor - p[:, 2].min()
            over = p[:, 2].min() - floor
            if under > o.ground:
                at = int(p[:, 2].argmin())
                bad.append(f"{f} goes {under * 100:.1f} cm under the ground (frame {at})")
            if over > o.ground:
                bad.append(f"{f} stays {over * 100:.1f} cm or more over the ground")
        if contact:
            mask = contact[f]
        else:
            v = np.gradient(p, 1 / fps, axis=0)
            mask = (p[:, 2] < floor + PLANT) & (np.abs(v[:, 2]) < STILL)
            if not o.in_place:  # a swinging foot is about twice as fast as the body
                mask &= np.linalg.norm(v[:, :2], axis=1) < 1.25 * speed + 0.3
        masks[f] = mask
    if not height:
        notes.append("height over the ground: NOT CHECKED (no foot_height given)")

    step = {f: np.gradient(joints[f][:, :2], 1 / fps, axis=0) for f in feet}
    planted = np.concatenate([step[f][masks[f]] for f in feet])
    if not len(planted):
        spot = not o.in_place and np.median(speed) < 0.1
        hint = "; if the clip runs on the spot, use --in-place" if spot else ""
        bad.append("no foot is ever planted: they all move, hover or sink" + hint)
        return
    common = np.median(planted, axis=0)
    belt = common if o.in_place else np.zeros(2)
    if o.ground_speed is not None:
        need(np.linalg.norm(common) > 0.05, "the feet do not move, so the ground has no direction")
        belt = common / np.linalg.norm(common) * o.ground_speed
    loop = o.loop or o.said_loop
    ends = pose_ends(joints, root)
    cycle = frames - 1 if ends else frames
    body = np.linalg.norm(belt) if o.in_place else np.median(speed)
    if o.in_place:
        notes.append(f"in place: the ground moves at {body:.2f} m/s")
        for f in feet:  # against the belt is a swing, not a contact
            if not contact:
                masks[f] &= step[f] @ belt > 0
    for f in feet:
        spans = [(a, b) for a, b in runs(masks[f]) if b - a >= max(3, round(0.1 * fps))]
        drift, path, judged = [0.0], joints[f][:, :2], spans
        if loop and not masks[f].all():
            p = joints[root][:, :2]
            travel = p[-1] - p[0] if ends else (p[-1] - p[0]) * frames / (frames - 1)
            twice, path = over_the_seam(masks[f][:cycle], path[:cycle], travel)
            judged = [(a, b) for a, b in runs(twice) if b - a >= max(3, round(0.1 * fps))]
        for a, b in judged:
            rest = path[a:b] - np.outer(np.arange(a, b) / fps, belt)
            drift.append(float(np.linalg.norm(np.ptp(rest, axis=0))))
        inside = np.zeros(frames, bool)
        for a, b in spans:
            inside[a:b] = True
        if not inside.any():
            if len(feet) > 1:
                bad.append(f"{f} is never planted: it slides, hovers or sinks")
            continue
        slip = np.median(np.linalg.norm(step[f][inside] - belt, axis=1))
        share = slip / body if body > 0.3 else 0.0
        notes.append(
            f"{f}: {len(spans)} contacts, drift up to {max(drift) * 100:.1f} cm, "
            f"{share:.0%} of the body speed"
        )
        if max(drift) > o.slide or share > 0.3:
            hint = ""
            if not o.in_place and np.median(speed) < 0.1 and np.linalg.norm(common) > 0.3:
                hint = "; if the clip runs on the spot, use --in-place"
            if not contact and height and height[f] < 0.04:
                hint += '; this joint is low in the swing too: give "contact"'
            if contact:
                hint += "; if this is an ankle, name the toe joint: the heel rises first"
            bad.append(
                f"{f} slides {max(drift) * 100:.1f} cm while planted "
                f"({share:.0%} of the body speed){hint}"
            )


def pose_ends(joints, root):
    """Whether the last frame repeats the first, apart from the travel."""
    flat = joints[root] * [1, 1, 0]
    return max(np.linalg.norm((p - flat)[-1] - (p - flat)[0]) for p in joints.values()) < 0.005


def check_seam(o, fps, joints, root, bad):
    travel = joints[root][:, :2]
    names = list(joints)
    q = np.stack([joints[n] - np.c_[travel, np.zeros(len(travel))] for n in names], 1)
    if np.linalg.norm(q[-1] - q[0], axis=1).max() < 0.005:  # the last frame repeats the first
        q, travel = q[:-1], travel[:-1]
    # the root itself: its travel goes on over the seam, so only its speed can be compared
    v = np.diff(q, axis=0) * fps
    r = np.diff(travel, axis=0) * fps
    jump = (q[0] - q[-1]) * fps
    into = np.linalg.norm(jump - v[-1], axis=1)
    out = np.linalg.norm(v[0] - jump, axis=1)
    inner = np.linalg.norm(np.diff(v, axis=0), axis=2).max(axis=0)
    change = np.maximum(into, out)
    excess = change - (1.5 * inner + 0.15)
    worst = int(excess.argmax())
    step = np.linalg.norm(jump, axis=1) / fps
    far = step - (1.5 * np.linalg.norm(v, axis=2).max(axis=0) / fps + 0.005)
    if far.max() > 0:
        i = int(far.argmax())
        bad.append(f"loop seam: {names[i]} is {step[i] * 100:.1f} cm from where it starts again")
    elif excess[worst] > 0:
        bad.append(
            f"loop seam: the speed of {names[worst]} changes by {change[worst]:.2f} m/s "
            f"at once, inside the clip by at most {inner[worst]:.2f}"
        )
    r_change = np.linalg.norm(r[0] - r[-1])
    if r_change > 1.5 * np.linalg.norm(np.diff(r, axis=0), axis=1).max() + 0.15:
        bad.append(f"loop seam: the speed of {root} changes by {r_change:.2f} m/s at once")


def check_clip(o):
    d, joints, bones, feet, root, height, contact, ground = load_clip(o.file)
    fps, bad, notes = d["fps"], [], []
    o.said_loop = d.get("loop") is True
    need(o.ground_speed is None or o.in_place, "--ground-speed needs --in-place")
    names = list(joints)
    pose = np.stack([joints[n] for n in names], 1)
    flat = np.c_[joints[root][:, :2], np.zeros(len(pose))][:, None]
    rel = pose - flat
    if np.ptp(rel, axis=0).max() < 0.002 and np.ptp(flat, axis=0).max() < 0.002:
        return ["the clip does not move at all"], notes
    still = np.abs(np.diff(rel, axis=0)).max(axis=(1, 2)) < SAME
    if still.sum() > o.held:
        first = int(np.flatnonzero(still)[0])
        bad.append(
            f"the pose repeats on {still.sum()} of {len(still)} frame steps (from frame {first}): "
            "frozen, or baked at a lower frame rate"
        )
    for a, b in bones:
        length = np.linalg.norm(joints[a] - joints[b], axis=1)
        if np.ptp(length) > o.bone:
            bad.append(f"bone {a}-{b} changes its length by {np.ptp(length) * 100:.1f} cm")
    for i, name in enumerate(names):
        path = pose[:, i] if name == root else rel[:, i]
        size = np.linalg.norm(np.diff(path, axis=0), axis=1)
        if size.max() * fps > o.max_speed:
            at = int(size.argmax())
            bad.append(f"{name} moves at {size.max() * fps:.1f} m/s (frame {at}): too fast")
            continue
        for at in np.flatnonzero(size > 0.05):
            near = np.r_[size[max(at - 4, 0) : at], size[at + 1 : at + 5]]
            if size[at] > 4 * np.median(near) + 0.02:
                bad.append(f"{name} jumps {size[at] * 100:.0f} cm in one frame (frame {at})")
                break
    if feet:
        check_feet(o, fps, joints, feet, root, height, contact, ground, bad, notes)
    else:
        notes.append("feet: NOT CHECKED (none named)")
    if o.loop or o.said_loop:
        check_seam(o, fps, joints, root, bad)
    return bad, notes


def regularity(x, fps):
    """Share of one frequency, largest echo, unevenness of the strength; x is frames x axes."""
    half = max(1, round(fps / 2))
    # odd mirroring at both ends keeps a straight dolly straight
    head, tail = 2 * x[0] - x[half:0:-1], 2 * x[-1] - x[-2 : -half - 2 : -1]
    padded = np.concatenate((head, x, tail))
    kernel = np.ones(2 * half + 1) / (2 * half + 1)
    slow = np.stack([np.convolve(c, kernel, "valid") for c in padded.T], 1)
    fast = x - slow
    fast -= fast.mean(axis=0)
    power = np.abs(np.fft.rfft(fast * np.hanning(len(x))[:, None], n=4 * len(x), axis=0)) ** 2
    power = power.sum(axis=1)
    freq = np.fft.rfftfreq(4 * len(x), 1 / fps)
    total = power.sum()
    if total == 0 or np.sqrt((fast**2).mean()) < 1e-5:
        return None
    main_two = 0.0
    rest = np.where(freq >= 1.5, power, 0.0)
    for _ in range(2):  # a sum of two sines is as much a machine as one
        i = int(rest.argmax())
        near = np.abs(freq - freq[i]) <= 2 * fps / len(x)
        main_two += rest[near].sum()
        rest[near] = 0
    n = len(x)
    echo = np.array(
        [
            (fast[k:] * fast[:-k]).sum()
            / (np.sqrt((fast[k:] ** 2).sum() * (fast[:-k] ** 2).sum()) or 1)
            for k in range(1, n // 2 + 1)
        ]
    )
    turned = np.flatnonzero(echo < 0)
    echo_max = float(echo[turned[0] :].max()) if len(turned) else 0.0
    window = max(2, round(fps / 4))
    rms = [np.sqrt((fast[i : i + window] ** 2).mean()) for i in range(0, n - window + 1, window)]
    return main_two / total, echo_max, float(np.std(rms) / np.mean(rms))


def jitter(x):
    """How alike two neighbouring frame-to-frame steps are, from -1 to 1."""
    step = np.diff(x, axis=0)
    step -= step.mean(axis=0)
    size = (step**2).sum()
    # the steps of a new random value each frame turn back on each other (about -0.5)
    return float((step[1:] * step[:-1]).sum() / size) if size else 1.0


def check_camera(o):
    d = read(o.file)
    fps = d["fps"]
    need(fps >= 10, "fps below 10 cannot show a shake")
    given = [k for k in ("position", "rotation") if k in d]
    need(given, "neither position nor rotation given")
    bad, notes, moved = [], [], False
    for key in given:
        x = table(d[key], key)
        need(len(x) >= 5 * fps, f"{key}: under 5 seconds is too short to judge")
        need(np.abs(x).max() < 1e7, f"{key}: values too large to judge")
        result = regularity(x, fps)
        if result is None:
            continue
        moved = True
        peak, echo, even = result
        notes.append(
            f"{key}: two strongest frequencies {peak:.0%}, echo {echo:.2f}, unevenness {even:.2f}"
        )
        if peak > PEAK or (peak > BOTH[0] and even < BOTH[1]):
            bad.append(
                f"{key}: one frequency or two hold {peak:.0%} of the shake "
                f"(unevenness {even:.2f}): a machine"
            )
        if fps >= 24 and jitter(x) < -ROUGH:
            bad.append(f"{key}: a new random value every frame, not a movement")
        if echo > ECHO:
            bad.append(f"{key}: the shake repeats itself (echo {echo:.2f})")
        if even < EVEN:
            bad.append(f"{key}: the strength never changes (unevenness {even:.2f})")
    if not moved:
        bad.append("the path does not shake at all")
    return bad, notes


def limit(text):
    value = float(text)
    if not 0 <= value < float("inf"):
        raise argparse.ArgumentTypeError("a number of 0 or more is needed")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("clip")
    p.add_argument("file")
    p.add_argument("--loop", action="store_true", help="the clip is played again and again")
    p.add_argument("--in-place", action="store_true", help="the root stays and the ground moves")
    p.add_argument("--ground-speed", type=limit, help="m/s of the ground as it is drawn")
    p.add_argument("--slide", type=limit, default=0.02, help="m of drift per contact")
    p.add_argument("--ground", type=limit, default=0.02, help="m under or over the ground")
    p.add_argument("--bone", type=limit, default=0.002, help="m of change in bone length")
    p.add_argument("--max-speed", type=limit, default=12.0, help="m/s of a joint around the root")
    p.add_argument("--held", type=limit, default=0, help="repeated frames that are meant")
    p = sub.add_parser("camera")
    p.add_argument("file")
    o = parser.parse_args(argv)
    try:
        bad, notes = (check_clip if o.command == "clip" else check_camera)(o)
    except UnusableError as error:
        print(f"Cannot judge: {error}")
        return 2
    print("\n".join([*notes, *(f"FAULT: {b}" for b in bad)] if bad else [*notes, "No fault found"]))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
