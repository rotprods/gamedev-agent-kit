#!/usr/bin/env python3
"""Check that an animation closes: the frame after the last one must be equal to the first.

    blender -b scene.blend -P check_loop.py -- --cameras CAM_a CAM_b
    python3 check_loop.py --scene scene.blend --start 1 --length 240          # with bpy

It renders three tiny frames for each camera, with the same noise in all of them: the first, the one
after the last, and one from inside the loop. The first two must be nearly equal. The third must be
different, or a scene where nothing moves would pass too. Exit code 1 if a camera fails.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

ALIVE = 0.3  # of 255: less change than this inside the loop, and nothing moves
CLOSED = 0.25  # of the change inside the loop


def verdict(gap: float, life: float) -> str:
    if life <= ALIVE:
        return "nothing moves"
    return "closes" if gap < CLOSED * life else "jumps"


def picture(scene, frame: int, folder: str):
    import bpy
    import numpy as np

    scene.frame_set(frame)
    scene.render.filepath = str(Path(folder) / f"{frame}.png")
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(scene.render.filepath)
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    return pixels.reshape(-1, 4)[:, :3] * 255


def main(args=None) -> int:
    if args is None:
        args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scene", type=Path, help="when it is not open in Blender already")
    parser.add_argument("--cameras", nargs="+", help="without it, the camera of the scene")
    parser.add_argument("--start", type=int)
    parser.add_argument("--length", type=int, help="frames of one turn of the loop")
    parser.add_argument("--width", type=int, default=240)
    parser.add_argument("--samples", type=int, default=6)
    args = parser.parse_args(args)

    import bpy

    if args.scene:
        bpy.ops.wm.open_mainfile(filepath=str(args.scene.resolve()))
    scene = bpy.context.scene
    names = args.cameras or ([scene.camera.name] if scene.camera else [])
    missing = [n for n in names if n not in scene.objects]
    if missing or not names:
        print(f"ERROR  no camera {missing or 'in the scene'}")
        return 1
    start = scene.frame_start if args.start is None else args.start
    length = args.length or scene.frame_end - scene.frame_start + 1

    render = scene.render
    render.engine, render.image_settings.file_format = "CYCLES", "PNG"
    render.resolution_y = max(1, round(args.width * render.resolution_y / render.resolution_x))
    render.resolution_x, render.resolution_percentage = args.width, 100
    scene.cycles.samples, scene.cycles.use_denoising = args.samples, False
    scene.cycles.seed, scene.cycles.use_animated_seed = 7, False

    bad = 0
    with tempfile.TemporaryDirectory() as folder:
        for name in names:
            scene.camera = scene.objects[name]
            # not the middle: what turns twice in a loop is back in its place there
            first, after, inner = (
                picture(scene, f, folder)
                for f in (start, start + length, start + round(0.37 * length))
            )
            gap, life = (float(abs(first - other).mean()) for other in (after, inner))
            result = verdict(gap, life)
            bad += result != "closes"
            mark = "PASS" if result == "closes" else "FAIL"
            print(f"{mark}  {name}: {result}. At the join {gap:.2f}, inside the loop {life:.2f}")
    return 1 if bad else 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
