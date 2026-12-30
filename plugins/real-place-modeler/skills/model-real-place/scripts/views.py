#!/usr/bin/env python3
"""Render the same cameras each round and put them on one sheet, with the sun where it really was.

    blender -b scene.blend -P views.py -- renders round-03 --sun 2026-06-21T19:30+02:00
    python3 views.py renders round-03 --scene scene.blend --cameras CAM_a CAM_b     # with bpy

It makes renders/round-03_<camera>.png and renders/round-03_sheet.png. It does not save the scene.
Without --cameras it takes all of them except CAM_overview.

The sun is a date with its time zone, or two angles, such as 231.5,41.8: azimuth from north,
clockwise, and height. A camera with the property "sun", a list with the two angles, uses its own:
that is for a photo of another hour.

A camera with the properties "width" and "height" keeps the shape of that photo. With "photo", a
path from the folder of the project, it also makes round-03_<camera>_pair.png: the photo on the left
and the render on the right. photo_camera.py writes the three of them.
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


def sun_from(text: str) -> datetime.datetime | tuple[float, float]:
    """A date with its time zone, or "azimuth,height" in degrees."""
    if "," in text:
        azimuth, high = text.split(",")
        return float(azimuth), float(high)
    return datetime.datetime.fromisoformat(text)


def suns(scene) -> list:
    return [o for o in scene.objects if o.type == "LIGHT" and o.data.type == "SUN"]


def set_sun(scene, sun: datetime.datetime | tuple[float, float]) -> None:
    if isinstance(sun, datetime.datetime):
        sun = sun_position(scene["origin_lat"], scene["origin_lon"], sun)
    azimuth, high = sun
    print(f"sun      azimuth {azimuth:.1f}, {high:.1f} degrees over the horizon")
    if high <= 0:
        print("warning  the sun is below the horizon at that time")
    lamps = suns(scene)
    if not lamps:
        lamps = [bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN"))]
        scene.collection.objects.link(lamps[0])
    a, h = math.radians(azimuth), math.radians(high)
    to_sun = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))
    lamps[0].rotation_mode = "QUATERNION"
    lamps[0].rotation_quaternion = to_sun.to_track_quat("Z", "Y")


def read(file: Path, size: tuple[int, int] | None = None) -> np.ndarray:
    image = bpy.data.images.load(str(file.resolve()))
    if size:
        image.scale(*size)
    width, height = image.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(height, width, 4)


def sheet(pictures: list[np.ndarray], target: Path, columns: int = 2) -> None:
    rows = -(-len(pictures) // columns)
    height, width = (max(p.shape[i] for p in pictures) for i in (0, 1))
    whole = np.zeros((rows * height, columns * width, 4), dtype=np.float32)
    whole[..., 3] = 1
    for i, picture in enumerate(pictures):  # rows start at the bottom
        y, x = (rows - 1 - i // columns) * height, (i % columns) * width
        whole[y : y + picture.shape[0], x : x + picture.shape[1]] = picture
    image = bpy.data.images.new("sheet", columns * width, rows * height)
    image.pixels.foreach_set(whole.ravel())
    image.filepath_raw, image.file_format = str(target.resolve()), "PNG"
    image.save()
    bpy.data.images.remove(image)
    print(f"made     {target}")


def shoot(scene, camera, file: Path) -> None:
    scene.camera, scene.render.filepath = camera, str(file.resolve())
    bpy.ops.render.render(write_still=True)


def main() -> int:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("tag", help="name of the round, such as round-03")
    parser.add_argument("--scene", type=Path, help="when it is not open in Blender already")
    parser.add_argument("--cameras", nargs="+")
    parser.add_argument("--sun", type=sun_from, metavar="DATE or AZIMUTH,HEIGHT")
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
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = args.samples, True
    scene.render.resolution_x = args.width
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    args.folder.mkdir(parents=True, exist_ok=True)
    pictures = []
    before = [(lamp, lamp.matrix_basis.copy()) for lamp in suns(scene)]
    for name in args.cameras or sorted(names):
        file = args.folder / f"{args.tag}_{name}.png"
        camera = scene.objects[name]
        shape = camera.get("height", 9) / camera.get("width", 16)
        scene.render.resolution_y = round(args.width * shape)
        sun = camera.get("sun") or args.sun
        if sun:
            set_sun(scene, sun)
        else:  # not the sun of the camera before it
            for lamp in set(suns(scene)) - {lamp for lamp, _ in before}:
                bpy.data.objects.remove(lamp)
            for lamp, turn in before:
                lamp.matrix_basis = turn
        shoot(scene, camera, file)
        pictures.append(read(file))
        print(f"made     {file}")
        if camera.get("photo"):
            photo = args.folder.resolve().parent / camera["photo"]
            if photo.is_file():
                size = (args.width, scene.render.resolution_y)
                pair = [read(photo, size), pictures[-1]]
                sheet(pair, args.folder / f"{args.tag}_{name}_pair.png")
            else:
                print(f"warning  no photo {photo}")
    sheet(pictures, args.folder / f"{args.tag}_sheet.png")
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
