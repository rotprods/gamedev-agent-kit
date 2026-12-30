#!/usr/bin/env python3
"""Find where a photo was taken from, with points that you know in metres and in pixels.

    python3 solve_camera.py my-place/data/front.json           # needs numpy, Blender has it
    blender -b -P solve_camera.py -- my-place/data/front.json

front.json:

    {"photo": "refs/front.jpg", "size": [1920, 1280],
     "points": [{"name": "west corner, foot", "at": [-10, 5, 0], "pixel": [412, 903]},
                {"name": "edge of the drum", "at": [-14, 0, 19], "pixel": [530, null]}],
     "heights": [{"name": "ridge", "xy": [0, 5], "row": 374}]}

Metres are those of the scene: x east, y north, z up. Pixels count from the upper left corner.
Use null for the number that you cannot read. It writes front_solved.json with the camera, its
uncertainty, the error of each point and the height of each thing in "heights". The uncertainty
takes one pixel as the least error of a reading. It does not count errors in the metres that you
give, nor the distortion of a wide lens.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

NAMES = ("x", "y", "z", "yaw", "pitch", "roll", "focal", "centre_x", "centre_y")


def axes(yaw: float, pitch: float, roll: float) -> np.ndarray:
    """Right, up and forward of the camera as rows. Yaw goes clockwise from north, in degrees."""
    y, p, r = np.radians([yaw, pitch, roll])
    forward = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
    level = np.array([math.cos(y), -math.sin(y), 0])
    above = np.cross(level, forward)
    return np.array(
        [
            math.cos(r) * level + math.sin(r) * above,
            math.cos(r) * above - math.sin(r) * level,
            forward,
        ]
    )


def project(camera: np.ndarray, points: np.ndarray) -> np.ndarray:
    seen = (points - camera[:3]) @ axes(*camera[3:6]).T
    depth = np.maximum(seen[:, 2], 1e-6)
    return np.stack(
        [
            camera[7] + camera[6] * seen[:, 0] / depth,
            camera[8] - camera[6] * seen[:, 1] / depth,
        ],
        axis=1,
    )


def slopes(function, x: np.ndarray, free: int) -> np.ndarray:
    columns = []
    for i in range(free):
        step = np.zeros_like(x)
        step[i] = max(abs(x[i]), 1) * 1e-6
        columns.append((function(x + step) - function(x - step)) / (2 * step[i]))
    return np.stack(columns, axis=1)


def refine(function, x: np.ndarray, free: int, rounds: int) -> tuple[np.ndarray, float]:
    """Levenberg-Marquardt on the first `free` numbers of x."""
    error = function(x)
    cost, damping = float(error @ error), 1e-2
    for _ in range(rounds):
        slope = slopes(function, x, free)
        square, down = slope.T @ slope, slope.T @ error
        before = cost
        for _ in range(8):
            try:
                step = np.linalg.solve(square + damping * np.diag(np.diag(square) + 1e-12), -down)
            except np.linalg.LinAlgError:
                damping *= 10
                continue
            tried = x.copy()
            tried[:free] += step
            new = function(tried)
            if tried[6] > 1 and np.isfinite(new).all() and new @ new < cost:
                x, error, cost, damping = tried, new, float(new @ new), max(damping / 10, 1e-12)
                break
            damping *= 10
        if before - cost <= 1e-10 * before + 1e-12:
            break
    return x, cost


def solve(size, points: list[dict], cropped: bool = False) -> dict:
    """The camera of a photo. `cropped` also looks for the centre of the lens."""
    free = 9 if cropped else 7
    width, height_px = size
    world = np.array([p["at"] for p in points], float).reshape(-1, 3)
    pixels = np.array(
        [[math.nan if v is None else v for v in p["pixel"]] for p in points], float
    ).reshape(-1, 2)
    known = np.isfinite(pixels)
    least = free // 2 + 3
    if len(points) < least or known.sum() < free + 3:
        raise ValueError(f"needs at least {least} points, and {free + 3} numbers in pixels")
    middle = world.mean(axis=0)
    spread = np.linalg.svd(world - middle, compute_uv=False)
    if spread[2] < 0.02 * spread[0]:
        raise ValueError("all the points are in one plane: add some in front of it or behind it")

    def errors(used: np.ndarray):
        return lambda camera: (project(camera, world) - pixels)[used]

    # Start all around the place, from three distances, looking at its middle
    target = np.nanmean(pixels, axis=0)
    wide = np.linalg.norm(world - middle, axis=1).max()
    tall = max(np.nanmax(pixels[:, i]) - np.nanmin(pixels[:, i]) for i in (0, 1))
    starts = []
    for turn in range(16):
        for far in (2.0, 5.0, 15.0):
            yaw, away = turn * 22.5, far * wide
            focal = tall * far / 1.7
            a = math.radians(yaw)
            at = middle - away * np.array([math.sin(a), math.cos(a), 0])
            at[2] = world[:, 2].min() + 1.6
            pitch = math.degrees(math.atan2(middle[2] - at[2], away))
            yaw -= math.degrees(math.atan2(target[0] - width / 2, focal))
            pitch += math.degrees(math.atan2(target[1] - height_px / 2, focal))
            starts.append(np.array([*at, yaw, pitch, 0, focal, width / 2, height_px / 2], float))
    function = errors(known)
    tried = sorted((refine(function, s, 7, 25) for s in starts), key=lambda pair: pair[1])

    def ahead(camera):
        return (((world - camera[:3]) @ axes(*camera[3:6])[2]) > 0).all()

    good = [pair[0] for pair in tried if ahead(pair[0])][:4]
    if not good:
        raise ValueError("no camera sees all the points: check their order and their signs")
    camera, cost = min((refine(function, c, free, 300) for c in good), key=lambda pair: pair[1])

    count = int(known.sum())
    slope = slopes(function, camera, free)
    noise = max(1.0, cost / (count - free))
    spread_of = noise * np.linalg.pinv(slope.T @ slope)
    rms = math.sqrt(cost / count)
    away = project(camera, world) - pixels
    each = {
        p["name"]: [None if math.isnan(v) else round(float(v), 2) for v in row]
        for p, row in zip(points, away, strict=True)
    }

    # A point that spoils the rest: without it the error falls to a third
    suspect = None
    if rms > 2:
        found = []
        for i, point in enumerate(points):
            used = known.copy()
            used[i] = False
            if used.sum() >= free + 3:
                left = refine(errors(used), camera, free, 60)[1]
                found.append((math.sqrt(left / used.sum()), point["name"]))
        if found and min(found)[0] < rms / 3:
            suspect = min(found)[1]
    camera[3] %= 360
    if camera[3] > 180:
        camera[3] -= 360
    return {
        "camera": [float(v) for v in camera],
        "plus_minus": [float(v) for v in np.sqrt(np.diag(spread_of))] + [0.0] * (9 - free),
        "rms": rms,
        "largest": float(np.nanmax(np.abs(away))),
        "points": each,
        "suspect": suspect,
        "spread": spread_of,
    }


def height(found: dict, xy, row: float) -> dict:
    """The height z of a thing that stands over a known place, from its row in the picture."""

    def z(camera: np.ndarray, line: float) -> float:
        _, up, forward = axes(*camera[3:6])
        foot = np.array([*xy, 0]) - camera[:3]
        k = (camera[8] - line) / camera[6]
        return float((k * forward @ foot - up @ foot) / (up[2] - k * forward[2]))

    camera = np.array(found["camera"])
    value = z(camera, row)
    free = len(found["spread"])
    slope = slopes(lambda c: np.array([z(c, row)]), camera, free)[0]
    pixel = z(camera, row + 1) - value
    wide = math.sqrt(float(slope @ found["spread"] @ slope) + pixel**2)
    column = float(project(camera, np.array([[*xy, value]]))[0, 0])
    return {"z": value, "plus_minus": wide, "column": column}


def blender(found: dict, size) -> dict:
    """The same camera with the numbers of Blender."""
    x, y, z, *turn, focal, centre_x, centre_y = found["camera"]
    right, up, forward = axes(*turn)
    m = np.stack([right, up, -forward], axis=1)
    euler = [
        math.atan2(m[2, 1], m[2, 2]),
        math.atan2(-m[2, 0], math.hypot(m[2, 1], m[2, 2])),
        math.atan2(m[1, 0], m[0, 0]),
    ]
    width, tall = size
    return {
        "location": [x, y, z],
        "rotation_euler": euler,
        "lens": focal * 36 / width,
        "shift_x": (width / 2 - centre_x) / width,
        "shift_y": (centre_y - tall / 2) / width,
        "width": width,
        "height": tall,
    }


def add_to_blender(name: str, values: dict):
    """Use it in your build script. views.py reads width, height and photo from the camera."""
    import bpy

    lens = bpy.data.cameras.new(name)
    lens.sensor_fit, lens.sensor_width = "HORIZONTAL", 36
    lens.clip_end = 100000
    lens.lens, lens.shift_x, lens.shift_y = values["lens"], values["shift_x"], values["shift_y"]
    thing = bpy.data.objects.new(name, lens)
    thing.location, thing.rotation_euler = values["location"], values["rotation_euler"]
    for key in ("width", "height", "photo"):
        if key in values:
            thing[key] = values[key]
    bpy.context.scene.collection.objects.link(thing)
    return thing


def main(args: list[str] | None = None) -> int:
    if args is None:
        args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument(
        "--cropped", action="store_true", help="the photo was cut: 7 points or more"
    )
    options = parser.parse_args(args)
    bad = 0
    for file in options.files:
        data = json.loads(file.read_text())
        try:
            found = solve(data["size"], data["points"], options.cropped)
        except ValueError as error:
            print(f"ERROR  {file.name}: {error}")
            bad += 1
            continue
        print(f"{file.name}: error {found['rms']:.2f} px, largest {found['largest']:.1f} px")
        for name, value, wide in zip(NAMES, found["camera"], found["plus_minus"], strict=True):
            print(f"  {name:9s}{value:10.2f} +- {wide:.2f}")
        if found["suspect"]:
            print(f'  look again at "{found["suspect"]}": without it the others fit')
        elif found["rms"] > 3:
            print("  the points do not fit: check the metres, or try --cropped")
        found["heights"] = {}
        for item in data.get("heights", []):
            result = height(found, item["xy"], item["row"])
            found["heights"][item["name"]] = result
            print(
                f"  {item['name']}: z = {result['z']:.2f} +- {result['plus_minus']:.2f} m,"
                f" if it is in column {result['column']:.0f}"
            )
        del found["spread"]
        found["blender"] = blender(found, data["size"]) | {"photo": data.get("photo", "")}
        target = file.with_name(f"{file.stem}_solved.json")
        target.write_text(json.dumps(found, indent=1))
        print(f"  made {target}")
    return 1 if bad else 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
