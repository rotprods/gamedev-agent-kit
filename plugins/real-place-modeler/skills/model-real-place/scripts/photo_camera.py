#!/usr/bin/env python3
"""Find where a photo was taken from, and what each of its pixels points at.

    python3 photo_camera.py solve points.json cameras.json CAM_photo1 --near 1.5 11 13
    python3 photo_camera.py pixel cameras.json CAM_photo1 1520 980 --z 0
    blender -b scene.blend -P photo_camera.py -- pixel cameras.json CAM_photo1 1520 980
    blender -b scene.blend -P photo_camera.py -- add cameras.json

points.json has the size of the photo and six or more things that you can see in it and whose
place you know. The world is in metres (x east, y north, z up). Pixels start at the top left:

    {"size": [4000, 3000],
     "points": [{"name": "door, top left", "world": [3.2, 0.5, 2.1], "pixel": [812, 1440]},
                {"name": "chimney", "world": [8, 4, 9.5], "pixel": [2210, 388], "check": true}]}

A point with "check" is not used to find the camera. It is an honest test of the result.
"solve" also finds the camera again without each point. If it moves a lot, the points do not fix it.
"pixel" gives the place on a flat height with --z, or on the first thing it hits inside Blender.
"add" puts the cameras into the scene and saves it. Lens distortion is not corrected.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

LIMIT = 0.02  # of the width of the photo: more than this and the camera is not solved
KEYS = ("azimuth", "pitch", "roll", "hfov")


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


def project(values, size, world):
    """Pixel where a place of the world falls. values: x, y, z, azimuth, pitch, roll, hfov."""
    right, up, forward = axes(*values[3:6])
    way = [w - c for w, c in zip(world, values[:3], strict=True)]
    depth = max(dot(way, forward), 0.05)  # behind the camera: far away, so that it is punished
    zoom = size[0] / 2 / math.tan(math.radians(values[6]) / 2)
    return size[0] / 2 + zoom * dot(way, right) / depth, size[1] / 2 - zoom * dot(way, up) / depth


def ray(camera: dict, x: float, y: float):
    """Position of the camera and direction, of length 1, through a pixel."""
    right, up, forward = axes(camera["azimuth"], camera["pitch"], camera["roll"])
    width, height = camera["size"]
    zoom = width / 2 / math.tan(math.radians(camera["hfov"]) / 2)
    across, along = (x - width / 2) / zoom, (height / 2 - y) / zoom
    way = [f + across * r + along * u for f, r, u in zip(forward, right, up, strict=True)]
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
            if k != i:
                rows[k] = [a - rows[k][i] * b for a, b in zip(rows[k], rows[i], strict=True)]
    return [row[n] for row in rows]


def misses(values, size, points) -> list[float]:
    return [math.dist(project(values, size, p["world"]), p["pixel"]) for p in points]


def solve(size, points, near, unsure: float = 10.0) -> dict:
    """Camera that puts each point on its pixel. near: a rough guess of its place."""
    unit = 0.003 * size[0]

    def rest(v):
        out = []
        for p in points:
            x, y = project(v, size, p["world"])
            out += [(x - p["pixel"][0]) / unit, (y - p["pixel"][1]) / unit]
        # weak hints: people hold the camera level, and lenses are neither very wide nor very long
        hints = [(v[i] - near[i]) / unsure for i in range(3)]
        return out + hints + [v[5] / 2, (v[6] - 60) / 30]

    def cost(r):
        return sum(math.sqrt(1 + e * e) - 1 for e in r)  # one bad point must not win

    middle = [sum(p["world"][i] for p in points) / len(points) - near[i] for i in range(3)]
    azimuth = math.degrees(math.atan2(middle[0], middle[1]))
    pitch = math.degrees(math.atan2(middle[2], math.hypot(middle[0], middle[1])))
    best, lowest = None, math.inf
    for hfov in (35, 55, 75, 95):
        v, damp = [*near, azimuth, pitch, 0.0, float(hfov)], 1e-2
        r = rest(v)
        for _ in range(200):
            steps = [1e-4] * 7
            slopes = []
            for i, step in enumerate(steps):
                moved = rest([a + step * (k == i) for k, a in enumerate(v)])
                slopes.append([(a - b) / step for a, b in zip(moved, r, strict=True)])
            weight = [1 / math.sqrt(1 + e * e) for e in r]
            weighted = [[w * e for w, e in zip(weight, s, strict=True)] for s in slopes]
            matrix = [[dot(a, b) for b in slopes] for a in weighted]
            side = [-dot(a, r) for a in weighted]
            for i in range(7):
                matrix[i][i] *= 1 + damp
            tried = [a + d for a, d in zip(v, equations(matrix, side), strict=True)]
            tried[6] = min(max(tried[6], 5.0), 150.0)
            new = rest(tried)
            if cost(new) < cost(r):
                done = cost(r) - cost(new) < 1e-9
                v, r, damp = tried, new, damp / 5
                if done:
                    break
            else:
                damp *= 4
                if damp > 1e9:
                    break
        if cost(r) < lowest:
            best, lowest = v, cost(r)
    best[3] %= 360
    found = {"size": list(size), "position": [round(v, 3) for v in best[:3]]}
    return found | {k: round(v, 3) for k, v in zip(KEYS, best[3:], strict=True)}


def values_of(camera: dict) -> list[float]:
    return [*camera["position"], *(camera[k] for k in KEYS)]


def run_solve(args) -> int:
    data = json.loads(args.points.read_text())
    used = [p for p in data["points"] if not p.get("check")]
    if len(used) < 6:
        print(f"ERROR  {len(used)} points, and it needs six or more, at different distances")
        return 1
    camera = solve(data["size"], used, args.near, args.unsure)
    width, bad = data["size"][0], 0
    for p in data["points"]:
        off = misses(values_of(camera), data["size"], [p])[0]
        bad += off > LIMIT * width
        kind = "check" if p.get("check") else "point"
        mark = "  <- look again at this one" if off > LIMIT * width else ""
        print(f"{kind}  {off:7.1f} px  {100 * off / width:5.2f} %  {p['name']}{mark}")
    moves = []
    for p in used:
        again = solve(data["size"], [q for q in used if q is not p], args.near, args.unsure)
        moves.append((math.dist(again["position"], camera["position"]), p["name"]))
    print("without '{1}' the camera moves {0:.2f} m, the most of all".format(*max(moves)))
    place = ", ".join(f"{v:.2f}" for v in camera["position"])
    print(f"camera at ({place}), " + ", ".join(f"{k} {camera[k]:.1f}" for k in KEYS))
    cameras = json.loads(args.cameras.read_text()) if args.cameras.is_file() else {}
    args.cameras.write_text(json.dumps(cameras | {args.name: camera}, indent=1) + "\n")
    print("FAIL" if bad else "PASS", f"- {bad} of {len(data['points'])} are over {LIMIT:.0%}")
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
    from mathutils import Matrix

    for name, camera in json.loads(args.cameras.read_text()).items():
        thing = bpy.data.objects.get(name)
        if thing is None:
            thing = bpy.data.objects.new(name, bpy.data.cameras.new(name))
            bpy.context.scene.collection.objects.link(thing)
        thing.data.sensor_fit, thing.data.angle = "HORIZONTAL", math.radians(camera["hfov"])
        right, up, forward = axes(camera["azimuth"], camera["pitch"], camera["roll"])
        turn = Matrix((right, up, [-v for v in forward])).transposed()
        thing.matrix_world = Matrix.Translation(camera["position"]) @ turn.to_4x4()
        thing["photo_size"] = camera["size"]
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
    one.add_argument("--near", type=float, nargs=3, required=True, metavar=("X", "Y", "Z"))
    one.add_argument("--unsure", type=float, default=10, help="metres that --near can be wrong")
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
