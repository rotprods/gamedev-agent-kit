#!/usr/bin/env python3
"""Compare outlines drawn on the photos with the model, without rendering. Exit code 1 if one fails.

    blender -b scene.blend -P judge_outline.py -- outlines.json --limit 0.7
    python3 judge_outline.py outlines.json --scene scene.blend          # with bpy

outlines.json has, for each camera, the size of its photo and the outlines in pixels of that photo:

    {"CAM_photo1": {"size": [4000, 3000],
                    "sky": [[0, 0], [4000, 0], [4000, 900], [0, 1100]],
                    "water": [[900, 2100], [2600, 2050], [2900, 3000], [700, 3000]]}}

"sky" is where a ray hits nothing. Any other word is where the first thing that a ray hits has that
word in its name. The score is the area that both share, divided by the area that either covers.
"missing" is in the photo and not in the model, and "extra" is the other way round.
It sees what will be rendered: things hidden from the render do not count. Fog and cut-out leaves do
not exist for a ray.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def inside(outline, x: float, y: float) -> bool:
    odd = False
    for (ax, ay), (bx, by) in zip(outline, [*outline[1:], outline[0]], strict=True):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            odd = not odd
    return odd


def score(wanted: list[bool], found: list[bool]) -> tuple[float, float, float]:
    """Shared part, missing part and extra part. The last two against the area in the photo."""
    both = sum(a and b for a, b in zip(wanted, found, strict=True))
    either = sum(a or b for a, b in zip(wanted, found, strict=True))
    area = max(sum(wanted), 1)
    return both / max(either, 1), (sum(wanted) - both) / area, (sum(found) - both) / area


def show_only_what_renders() -> None:
    """Rays see the viewport, so what the render hides is hidden there too. Not saved."""
    import bpy

    for thing in [*bpy.data.collections, *bpy.data.objects]:
        thing.hide_viewport = thing.hide_render
    bpy.context.view_layer.update()


def look(camera, size, columns: int) -> tuple[list[str | None], int]:
    """Name of the first thing behind each square of the photo, or None for the sky."""
    import bpy

    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    graph = bpy.context.evaluated_depsgraph_get()
    corners = camera.data.view_frame(scene=scene)
    left, right = min(c.x for c in corners), max(c.x for c in corners)
    low, high, depth = min(c.y for c in corners), max(c.y for c in corners), corners[0].z
    place, turn = camera.matrix_world.translation, camera.matrix_world.to_quaternion()
    rows, names = round(columns * size[1] / size[0]), []
    for row in range(rows):
        for column in range(columns):
            way = turn @ type(place)(
                (
                    left + (right - left) * (column + 0.5) / columns,
                    high - (high - low) * (row + 0.5) / rows,
                    depth,
                )
            )
            hit, _, _, _, thing, _ = scene.ray_cast(graph, place, way.normalized())
            names.append(thing.name if hit else None)
    return names, rows


def judge(outlines: dict, limit: float, columns: int) -> int:
    import bpy

    show_only_what_renders()
    bad = 0
    for name, photo in outlines.items():
        camera = bpy.data.objects.get(name)
        if camera is None or camera.type != "CAMERA":
            print(f"FAIL  {name}: there is no camera with that name")
            bad += 1
            continue
        width, height = photo["size"]
        names, rows = look(camera, (width, height), columns)
        spots = [
            ((c + 0.5) * width / columns, (r + 0.5) * height / rows)
            for r in range(rows)
            for c in range(columns)
        ]
        for word, outline in photo.items():
            if word == "size":
                continue
            wanted = [inside(outline, x, y) for x, y in spots]
            found = [
                n is None if word == "sky" else word.lower() in (n or "").lower() for n in names
            ]
            shared, missing, extra = score(wanted, found)
            bad += shared < limit
            mark = "FAIL" if shared < limit else "PASS"
            line = f"{mark}  {name} {word}: {shared:.2f}"
            print(f"{line}, missing {missing:.0%}, extra {extra:.0%}")
    return bad


def main(args=None) -> int:
    if args is None:
        args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("outlines", type=Path)
    parser.add_argument("--scene", type=Path, help="when it is not open in Blender already")
    parser.add_argument("--limit", type=float, default=0.7, help="set it once, and do not lower it")
    parser.add_argument("--columns", type=int, default=160)
    args = parser.parse_args(args)
    if args.scene:
        import bpy

        bpy.ops.wm.open_mainfile(filepath=str(args.scene.resolve()))
    return 1 if judge(json.loads(args.outlines.read_text()), args.limit, args.columns) else 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
