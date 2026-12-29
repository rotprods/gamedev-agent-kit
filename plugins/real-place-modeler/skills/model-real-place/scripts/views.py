#!/usr/bin/env python3
"""Render the same cameras each round and put them on one sheet, with the sun where it really was.

    blender -b scene.blend -P views.py -- renders round-03 --sun 2026-06-21T19:30+02:00
    python3 views.py renders round-03 --scene scene.blend --cameras CAM_a CAM_b     # with bpy

It makes renders/round-03_<camera>.png and renders/round-03_sheet.png. It does not save the scene.
Without --cameras it takes all of them except CAM_overview.
"""

from __future__ import annotations

import argparse
import datetime
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def sun_position(lat: float, lon: float, when: datetime.datetime) -> tuple[float, float]:
    """Azimuth from north, clockwise, and height over the horizon, in degrees.

    Low precision formulas of the Astronomical Almanac, without refraction. Good to 0.1 degrees.
    """
    if when.tzinfo is None:
        raise ValueError("the date needs its time zone, such as 2026-06-21T19:30+02:00")
    epoch = datetime.datetime(2000, 1, 1, 12, tzinfo=datetime.UTC)
    days = (when - epoch).total_seconds() / 86400
    mean = math.radians((357.528 + 0.9856003 * days) % 360)
    along = 280.460 + 0.9856474 * days + 1.915 * math.sin(mean) + 0.020 * math.sin(2 * mean)
    along, tilt = math.radians(along % 360), math.radians(23.439 - 0.0000004 * days)
    right = math.atan2(math.cos(tilt) * math.sin(along), math.cos(along))
    decl = math.asin(math.sin(tilt) * math.sin(along))
    hour = math.radians((280.46062 + 360.98564737 * days + lon) % 360) - right
    phi = math.radians(lat)
    up = math.sin(phi) * math.sin(decl) + math.cos(phi) * math.cos(decl) * math.cos(hour)
    east = -math.cos(decl) * math.sin(hour)
    north = math.cos(phi) * math.sin(decl) - math.sin(phi) * math.cos(decl) * math.cos(hour)
    return math.degrees(math.atan2(east, north)) % 360, math.degrees(math.asin(up))


def set_sun(scene, when: datetime.datetime) -> None:
    azimuth, high = sun_position(scene["origin_lat"], scene["origin_lon"], when)
    print(f"sun      azimuth {azimuth:.1f}, {high:.1f} degrees over the horizon")
    if high <= 0:
        print("warning  the sun is below the horizon at that time")
    lamps = [o for o in scene.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    if not lamps:
        lamps = [bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN"))]
        scene.collection.objects.link(lamps[0])
    a, h = math.radians(azimuth), math.radians(high)
    to_sun = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))
    lamps[0].rotation_mode = "QUATERNION"
    lamps[0].rotation_quaternion = to_sun.to_track_quat("Z", "Y")


def sheet(files: list[Path], target: Path, columns: int = 2) -> None:
    pictures = []
    for file in files:
        image = bpy.data.images.load(str(file.resolve()))
        width, height = image.size
        pixels = np.empty(width * height * 4, dtype=np.float32)
        image.pixels.foreach_get(pixels)
        pictures.append(pixels.reshape(height, width, 4))
        bpy.data.images.remove(image)
    rows = -(-len(files) // columns)
    height, width = pictures[0].shape[:2]
    whole = np.zeros((rows * height, columns * width, 4), dtype=np.float32)
    whole[..., 3] = 1
    for i, picture in enumerate(pictures):  # rows start at the bottom
        y, x = (rows - 1 - i // columns) * height, (i % columns) * width
        whole[y : y + height, x : x + width] = picture
    image = bpy.data.images.new("sheet", columns * width, rows * height)
    image.pixels.foreach_set(whole.ravel())
    image.filepath_raw, image.file_format = str(target.resolve()), "PNG"
    image.save()
    bpy.data.images.remove(image)


def main() -> int:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("tag", help="name of the round, such as round-03")
    parser.add_argument("--scene", type=Path, help="when it is not open in Blender already")
    parser.add_argument("--cameras", nargs="+")
    parser.add_argument("--sun", type=datetime.datetime.fromisoformat, metavar="DATE")
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--width", type=int, default=960)
    args = parser.parse_args(args)
    if args.scene:
        bpy.ops.wm.open_mainfile(filepath=str(args.scene.resolve()))
    scene = bpy.context.scene
    names = [o.name for o in scene.objects if o.type == "CAMERA" and o.name != "CAM_overview"]
    missing = set(args.cameras or []) - set(names) - {"CAM_overview"}
    if missing or not (args.cameras or names):
        print(f"ERROR  no camera {sorted(missing) or 'to render'}. There are: {names}")
        return 1
    if args.sun:
        set_sun(scene, args.sun)
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = args.samples, True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = round(args.width * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    args.folder.mkdir(parents=True, exist_ok=True)
    files = []
    for name in args.cameras or sorted(names):
        file = args.folder / f"{args.tag}_{name}.png"
        scene.camera, scene.render.filepath = scene.objects[name], str(file.resolve())
        bpy.ops.render.render(write_still=True)
        files.append(file)
        print(f"made     {file}")
    target = args.folder / f"{args.tag}_sheet.png"
    sheet(files, target)
    print(f"made     {target}")
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
