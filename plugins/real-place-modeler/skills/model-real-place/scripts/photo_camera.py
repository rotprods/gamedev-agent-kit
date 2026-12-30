#!/usr/bin/env python3
"""Find where a photo was taken from, and measure with it.

    python3 photo_camera.py solve front.json cameras.json CAM_front
    python3 photo_camera.py pixel cameras.json CAM_front 1520 980 --z 0
    blender -b scene.blend -P photo_camera.py -- pixel cameras.json CAM_front 1520 980
    blender -b scene.blend -P photo_camera.py -- add cameras.json

front.json has the size of the photo and six or more things that you can see in it and whose place
you know. The world is in metres (x east, y north, z up). Pixels start at the top left:

    {"photo": "refs/front.jpg", "size": [4000, 3000],
     "points": [{"name": "door, top left", "world": [3.2, 0.5, 2.1], "pixel": [812, 1440]},
                {"name": "edge of the tower", "world": [9, 2, 14], "pixel": [2950, null]},
                {"name": "chimney", "world": [8, 4, 9.5], "pixel": [2210, 388], "check": true}],
     "heights": [{"name": "ridge", "xy": [5, 3], "row": 402}]}

Use null for the number that you cannot read, as on the edge of a round thing. A point with "check"
does not help to find the camera: it is an honest test of the result. "heights" gives the height of
a thing when you know what it stands over.

"solve" needs no first guess. It leaves out a point that spoils the others, and does not save a
camera that does not fit. The +- is one standard deviation: the true number is often outside it, and
seldom outside its double. It takes one pixel as the least error of a reading, and does not count
errors in the metres that you give, nor the distortion of a wide lens. If the photo was cut, use
--cropped.
"pixel" gives the place on a flat height with --z, or on the first thing it hits inside Blender.
"add" puts the cameras into the scene and saves it. A build script can call add_to_blender().
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

LIMIT = 0.02  # of the width of the photo: more than this and the camera is not solved


def dot(a, b) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


def axes(azimuth: float, pitch: float, roll: float):
    """Right, up and forward of a camera. Azimuth from north, clockwise. All in degrees."""
    a, p, r = (math.radians(v) for v in (azimuth, pitch, roll))
    forward = (math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p))
    side = (math.cos(a), -math.sin(a), 0.0)
    top = (-math.sin(a) * math.sin(p), -math.cos(a) * math.sin(p), math.cos(p))
    right = tuple(math.cos(r) * s + math.sin(r) * t for s, t in zip(side, top, strict=True))
    up = tuple(math.cos(r) * t - math.sin(r) * s for s, t in zip(side, top, strict=True))
    return right, up, forward


def project_all(values, places) -> list[tuple[float, float]]:
    right, up, forward = axes(*values[3:6])
    x, y, z = values[:3]
    zoom, across, down = values[6:]
    seen = []
    for a, b, c in places:
        way = (a - x, b - y, c - z)
        depth = max(dot(way, forward), 1e-6)  # behind the camera: far away, so that it is punished
        seen.append((across + zoom * dot(way, right) / depth, down - zoom * dot(way, up) / depth))
    return seen


def project(values, place) -> tuple[float, float]:
    """Pixel of a place. values: x, y, z, azimuth, pitch, roll, focal length and centre."""
    return project_all(values, [place])[0]


def values_of(camera: dict) -> list[float]:
    width, height = camera["size"]
    zoom = width / 2 / math.tan(math.radians(camera["hfov"]) / 2)
    angles = [camera[k] for k in ("azimuth", "pitch", "roll")]
    return [*camera["position"], *angles, zoom, *camera.get("centre", (width / 2, height / 2))]


def ray(camera: dict, x: float, y: float):
    """Position of the camera and direction, of length 1, through a pixel."""
    values = values_of(camera)
    right, up, forward = axes(*values[3:6])
    zoom, across, down = values[6:]
    a, b = (x - across) / zoom, (down - y) / zoom
    way = [f + a * r + b * u for f, r, u in zip(forward, right, up, strict=True)]
    size = math.sqrt(dot(way, way))
    return camera["position"], [v / size for v in way]


def equations(matrix, side):
    """Solve a small system of linear equations."""
    rows = [[*row, value] for row, value in zip(matrix, side, strict=True)]
    n = len(rows)
    for i in range(n):
        best = max(range(i, n), key=lambda k: abs(rows[k][i]))
        rows[i], rows[best] = rows[best], rows[i]
        rows[i] = [v / rows[i][i] for v in rows[i]]
        for k in range(n):
            if k != i and rows[k][i]:
                rows[k] = [a - rows[k][i] * b for a, b in zip(rows[k], rows[i], strict=True)]
    return [row[n] for row in rows]


def slopes(function, values, free: int) -> list[list[float]]:
    """How each error changes with each of the first `free` values."""
    found = []
    for i in range(free):
        step = max(abs(values[i]), 1) * 1e-6
        more, less = (
            function([v + sign * step * (k == i) for k, v in enumerate(values)]) for sign in (1, -1)
        )
        found.append([(a - b) / (2 * step) for a, b in zip(more, less, strict=True)])
    return found


def refine(function, values, free: int, rounds: int) -> tuple[list[float], float]:
    """Least squares (Levenberg-Marquardt) on the first `free` values."""
    errors = function(values)
    cost, damp = dot(errors, errors), 1e-2
    for _ in range(rounds):
        lines = slopes(function, values, free)
        square = [[dot(a, b) for b in lines] for a in lines]
        side = [-dot(line, errors) for line in lines]
        before = cost
        for _ in range(8):
            pushed = [
                [v * (1 + damp * (i == k)) + 1e-12 * (i == k) for k, v in enumerate(row)]
                for i, row in enumerate(square)
            ]
            try:
                step = equations(pushed, side)
            except ZeroDivisionError:
                damp *= 10
                continue
            tried = [v + d for v, d in zip(values, step, strict=False)] + values[free:]
            new = function(tried) if tried[6] > 1 else [math.inf]
            if dot(new, new) < cost:
                values, errors, cost, damp = tried, new, dot(new, new), max(damp / 10, 1e-12)
                break
            damp *= 10
        if before - cost <= 1e-10 * before + 1e-12:
            break
    return values, cost


def in_one_plane(places) -> bool:
    n = len(places)
    middle = [sum(p[i] for p in places) / n for i in range(3)]
    away = [[v - m for v, m in zip(p, middle, strict=True)] for p in places]
    (a, b, c), (_, d, e), (_, _, f) = (
        [sum(p[i] * p[k] for p in away) for k in range(3)] for i in range(3)
    )
    volume = a * (d * f - e * e) - b * (b * f - c * e) + c * (b * e - c * d)
    faces = a * d - b * b + a * f - c * c + d * f - e * e
    return faces <= 0 or volume / faces < 4e-4 * (a + d + f)


def solve(size, points: list[dict], cropped: bool = False, trust: bool = False) -> dict:
    """The camera that puts each point on its pixel, and how sure each number is.

    With `trust` it does not leave out any point.
    """
    free, width, height_px = 9 if cropped else 7, size[0], size[1]
    least = free // 2 + 3
    places = [p["world"] for p in points]
    read = [(i, k, v) for i, p in enumerate(points) for k, v in enumerate(p["pixel"])]
    read = [r for r in read if r[2] is not None]
    if len(points) < least or len(read) < free + 3:
        raise ValueError(f"needs at least {least} points, and {free + 3} numbers in pixels")
    out = [points[i]["name"] for i, k, v in read if not -1 <= v <= size[k] + 1]
    if out:
        raise ValueError(f"'{out[0]}' is outside the photo: check its pixel, and the order of size")
    if in_one_plane(places):
        raise ValueError("all the points are in one plane: add some in front of it or behind it")

    def errors(without=None):
        used = [r for r in read if r[0] != without]

        def function(values):
            seen = project_all(values, places)
            return [seen[i][k] - v for i, k, v in used]

        return function, len(used)

    # Start all around the place, from three distances, looking at its middle
    middle = [sum(p[i] for p in places) / len(places) for i in range(3)]
    wide = max(math.dist(p, middle) for p in places)
    sides = [[v for _, k, v in read if k == side] for side in (0, 1)]
    if not all(sides):
        raise ValueError("some points need their column and some their row")
    span = max(max(s) - min(s) for s in sides)
    target = [sum(s) / len(s) for s in sides]
    starts = []
    for turn in range(16):
        for far in (2.0, 5.0, 15.0):
            azimuth, away, zoom = turn * 22.5, far * wide, span * far / 1.7
            a = math.radians(azimuth)
            z = min(p[2] for p in places) + 1.6
            pitch = math.degrees(math.atan2(middle[2] - z, away))
            azimuth -= math.degrees(math.atan2(target[0] - width / 2, zoom))
            pitch += math.degrees(math.atan2(target[1] - height_px / 2, zoom))
            place = [middle[0] - away * math.sin(a), middle[1] - away * math.cos(a), z]
            starts.append([*place, azimuth, pitch, 0.0, zoom, width / 2, height_px / 2])
    function, count = errors()
    tried = sorted((refine(function, s, 7, 25) for s in starts), key=lambda pair: pair[1])

    def ahead(values) -> bool:
        forward = axes(*values[3:6])[2]
        return all(
            dot([a - b for a, b in zip(p, values, strict=False)], forward) > 0 for p in places
        )

    good = [pair[0] for pair in tried if ahead(pair[0])][:4]
    if not good:
        raise ValueError("no camera sees all the points: check their order and their signs")
    values, cost = min((refine(function, v, free, 300) for v in good), key=lambda pair: pair[1])

    # Again without each point: does the camera stay, and does one of them spoil the others?
    error = math.sqrt(cost / count)
    moves, spoils = [], []
    for i, point in enumerate(points):
        fewer, number = errors(without=i)
        if number < free + 2:
            continue
        again, rest = refine(fewer, values, free, 100)
        moves.append((round(math.dist(again[:3], values[:3]), 2), point["name"]))
        if number >= free + 4:
            spoils.append((math.sqrt(rest / number), i))
    if spoils and not trust and error > width / 1000 and min(spoils)[0] < error / 3:
        i = min(spoils)[1]
        found = solve(size, points[:i] + points[i + 1 :], cropped, trust=True)
        return found | {"left_out": points[i]["name"]}

    lines = slopes(function, values, free)
    square = [[dot(a, b) for b in lines] for a in lines]
    noise = max(1.0, cost / max(count - free, 1))
    lost = "the points do not fix one camera: check their pixels, their order and their signs"
    try:
        spread = [equations(square, [noise * (i == k) for k in range(free)]) for i in range(free)]
    except ZeroDivisionError:
        raise ValueError(lost) from None
    if min(spread[i][i] for i in range(3)) < 0:
        raise ValueError(lost)
    zoom = values[6]
    view = 2 * math.degrees(math.atan(width / 2 / zoom))
    found = {
        "size": list(size),
        "position": [round(v, 3) for v in values[:3]],
        "azimuth": round(values[3] % 360, 4),
        "pitch": round((values[4] + 180) % 360 - 180, 4),
        "roll": round((values[5] + 180) % 360 - 180, 4),
        "hfov": round(view, 5),
        "centre": [round(v, 2) for v in values[7:]],
        "error": round(error, 3),
        "plus_minus": [round(math.sqrt(spread[i][i]), 3) for i in range(3)],
        "left_out": None,
        "spread": spread,
    }
    if moves:
        found["needs"] = max(moves)[::-1]
    return found


def height(camera: dict, xy, row: float) -> dict:
    """The height z of a thing that stands over a known place, from its row in the photo."""

    def z(values, line: float) -> float:
        _, up, forward = axes(*values[3:6])
        foot = [xy[0] - values[0], xy[1] - values[1], -values[2]]
        k = (values[8] - line) / values[6]
        return (k * dot(forward, foot) - dot(up, foot)) / (up[2] - k * forward[2])

    values, spread = values_of(camera), camera["spread"]
    value = z(values, row)
    slope = [line[0] for line in slopes(lambda v: [z(v, row)], values, len(spread))]
    camera_part = dot(slope, [dot(line, slope) for line in spread])
    wide = math.sqrt(max(camera_part, 0) + (z(values, row + 1) - value) ** 2)
    column = project(values, [*xy, value])[0]
    return {"z": round(value, 3), "plus_minus": round(wide, 3), "column": round(column, 1)}


def add_to_blender(name: str, camera: dict):
    """Make or move that camera. views.py reads "width", "height" and "photo" from it."""
    import bpy
    from mathutils import Matrix

    thing = bpy.data.objects.get(name)
    if thing is None:
        thing = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(thing)
    values, (width, tall) = values_of(camera), camera["size"]
    lens = thing.data
    lens.sensor_fit, lens.angle = "HORIZONTAL", math.radians(camera["hfov"])
    lens.shift_x, lens.shift_y = (width / 2 - values[7]) / width, (values[8] - tall / 2) / width
    lens.clip_end = max(lens.clip_end, 100000)
    right, up, forward = axes(*values[3:6])
    turn = Matrix((right, up, [-v for v in forward])).transposed()
    thing.matrix_world = Matrix.Translation(camera["position"]) @ turn.to_4x4()
    thing["width"], thing["height"] = width, tall
    if camera.get("photo"):
        thing["photo"] = camera["photo"]
    return thing


def run_solve(args) -> int:
    data = json.loads(args.points.read_text())
    used = [p for p in data["points"] if not p.get("check")]
    try:
        camera = solve(data["size"], used, args.cropped)
    except ValueError as error:
        print(f"ERROR  {error}. {args.name} was not saved")
        return 1
    width, bad, fits = data["size"][0], 0, True
    for p in data["points"]:
        seen = project(values_of(camera), p["world"])
        off = math.hypot(*(a - b for a, b in zip(seen, p["pixel"], strict=True) if b is not None))
        wrong = off > LIMIT * width or p["name"] == camera["left_out"]
        bad += wrong
        fits &= not wrong or bool(p.get("check")) or p["name"] == camera["left_out"]
        kind = "check" if p.get("check") else "point"
        mark = "  <- look again at this one" if wrong else ""
        print(f"{kind}  {off:7.1f} px  {100 * off / width:5.2f} %  {p['name']}{mark}")
    if camera["left_out"]:
        print(f"'{camera['left_out']}' was left out: without it the others fit")
    if "needs" in camera:
        print("without '{}' the camera moves {:.2f} m, the most of all".format(*camera["needs"]))
    place = ", ".join(
        f"{v:.2f} +- {w:.2f}" for v, w in zip(camera["position"], camera["plus_minus"], strict=True)
    )
    angles = ", ".join(f"{k} {camera[k]:.1f}" for k in ("azimuth", "pitch", "roll", "hfov"))
    print(f"camera at ({place}), {angles}, error {camera['error']:.2f} px")
    camera["heights"] = {}
    for item in data.get("heights", []):
        found = camera["heights"][item["name"]] = height(camera, item["xy"], item["row"])
        print(
            f"{item['name']}: z = {found['z']:.2f} +- {found['plus_minus']:.2f} m,"
            f" if it is in column {found['column']:.0f}"
        )
    del camera["spread"]
    camera["photo"] = data.get("photo", "")
    if fits:
        cameras = json.loads(args.cameras.read_text()) if args.cameras.is_file() else {}
        args.cameras.write_text(json.dumps(cameras | {args.name: camera}, indent=1) + "\n")
    else:
        print(f"{args.name} was not saved: the points do not agree on one camera")
    print("FAIL" if bad else "PASS", f"- {bad} of {len(data['points'])} do not fit")
    return 1 if bad else 0


def run_pixel(args) -> int:
    start, way = ray(json.loads(args.cameras.read_text())[args.name], args.x, args.y)
    if args.z is not None:
        far = (args.z - start[2]) / way[2] if way[2] else -1
        if far <= 0:
            print(f"ERROR  that pixel never reaches the height {args.z}")
            return 1
        what, place = f"height {args.z}", [s + far * w for s, w in zip(start, way, strict=True)]
    else:
        import bpy

        graph = bpy.context.evaluated_depsgraph_get()
        hit, place, _, _, thing, _ = bpy.context.scene.ray_cast(graph, start, way)
        if not hit:
            print("nothing there: that pixel is sky")
            return 1
        what = thing.name
    print(f"{what}: " + ", ".join(f"{v:.3f}" for v in place))
    print(f"{math.dist(start, place):.2f} m from the camera")
    return 0


def run_add(args) -> int:
    import bpy

    for name, camera in json.loads(args.cameras.read_text()).items():
        add_to_blender(name, camera)
        print(f"added  {name}")
    if bpy.data.filepath:
        bpy.ops.wm.save_mainfile()
        print(f"saved  {bpy.data.filepath}")
    return 0


def main(args=None) -> int:
    if args is None:
        args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    todo = parser.add_subparsers(required=True)
    one = todo.add_parser("solve", help="find the camera of a photo")
    one.add_argument("points", type=Path)
    one.add_argument("cameras", type=Path)
    one.add_argument("name")
    one.add_argument("--cropped", action="store_true", help="the photo was cut: 7 points or more")
    one.set_defaults(run=run_solve)
    two = todo.add_parser("pixel", help="what a pixel points at")
    two.add_argument("cameras", type=Path)
    two.add_argument("name")
    two.add_argument("x", type=float)
    two.add_argument("y", type=float)
    two.add_argument("--z", type=float, help="cut with a flat height, such as water")
    two.set_defaults(run=run_pixel)
    three = todo.add_parser("add", help="put the cameras into the scene")
    three.add_argument("cameras", type=Path)
    three.set_defaults(run=run_add)
    args = parser.parse_args(args)
    return args.run(args)


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
