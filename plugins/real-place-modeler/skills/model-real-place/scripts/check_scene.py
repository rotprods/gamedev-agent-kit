#!/usr/bin/env python3
"""Measure a finished scene. Exit code 1 when something breaks a rule.

    blender -b scene.blend -P check_scene.py -- my-project
    python3 check_scene.py my-project scene.blend                # with bpy installed

What it reads on your objects (custom properties):
  osm_id   on the walls of a modelled building: its footprint is compared with place.json
  on       name of the object that holds this one up: the two must touch
  source   name of the row in SOURCES.md, on anything that somebody else made
  not_a_person   set it to 1 on a statue or painting that the people check stops at
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

PEOPLE = (
    r"(npcs?|humans?|person|people|crowd|pedestrians?|characters?|personas?|gente|peat[oó]n(es)?)"
)
PEOPLE = re.compile(rf"(?<![a-z]){PEOPLE}(?![a-z])", re.IGNORECASE)
DEFAULT = re.compile(r"^(Cube|Plane|Cylinder|Sphere|Icosphere|Cone|Torus|Suzanne)(\.\d+)?$")
FOOTPRINT = 0.5  # metres that a wall may be away from the mapped outline
HEIGHT = 1.0  # metres, against a measured height
CONTACT = 0.005  # metres between two things that touch


def tree(thing, graph):
    """World space surface of an object, as it is rendered."""
    shape = thing.evaluated_get(graph)
    mesh = shape.to_mesh()
    points = [shape.matrix_world @ v.co for v in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    shape.to_mesh_clear()
    return points, BVHTree.FromPolygons(points, faces) if faces else None


def gap(a, b) -> float:
    (points_a, tree_a), (points_b, tree_b) = a, b
    if tree_a is None or tree_b is None:
        return float("inf")
    if tree_a.overlap(tree_b):
        return 0.0
    best = float("inf")
    for points, other in ((points_a, tree_b), (points_b, tree_a)):
        for point in points[:: max(1, len(points) // 5000)]:
            distance = other.find_nearest(point)[3]
            best = min(best, float("inf") if distance is None else distance)
    return best


def footprint_error(points, outline) -> float:
    """Largest difference in reach between two shapes seen from above, in 72 directions."""
    worst = 0.0
    for step in range(72):
        x, y = math.cos(math.radians(5 * step)), math.sin(math.radians(5 * step))
        reach = [max(p[0] * x + p[1] * y for p in shape) for shape in (points, outline)]
        worst = max(worst, abs(reach[0] - reach[1]))
    return worst


def check(project: Path) -> tuple[list[str], list[str]]:
    errors, notes = [], []
    scene, graph = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    ref = {o.name for c in bpy.data.collections if c.name.startswith("REF_") for o in c.all_objects}
    things = [o for o in scene.objects if o.name not in ref]
    solid = [o for o in things if o.type in {"MESH", "CURVE", "SURFACE", "FONT"}]
    if not solid:
        errors.append("nothing is modelled yet outside the REF_ collections")

    units = scene.unit_settings
    if units.system != "METRIC" or abs(units.scale_length - 1) > 1e-6:
        errors.append(f"units: {units.system}, scale {units.scale_length}. Use metric and 1.0")
    shown = [o.name for o in scene.objects if o.name in ref and not o.hide_render]
    hidden = {c.name for c in bpy.data.collections if c.hide_render}
    shown = [
        n for n in shown if not hidden & {c.name for c in bpy.data.objects[n].users_collection}
    ]
    if shown:
        errors.append(f"{len(shown)} guide objects (REF_) would show in the render: {shown[:3]}")

    for thing in things:
        if PEOPLE.search(thing.name.replace("_", " ")) and not thing.get("not_a_person"):
            errors.append(f"{thing.name}: looks like a person, and the scene has none")
    names = [o.name for o in solid if DEFAULT.match(o.name)]
    if names:
        notes.append(f"{len(names)} objects keep a default name: {names[:5]}")
    odd = [o.name for o in solid if any(s <= 0 for s in o.scale)]
    if odd:
        errors.append(f"zero or negative scale: {odd[:5]}")

    # Real size
    shapes = {o.name: tree(o, graph) for o in solid if "osm_id" in o or "on" in o}
    file = project / "data" / "place.json"
    known = (
        {b["osm_id"]: b for b in json.loads(file.read_text())["buildings"]}
        if file.is_file()
        else {}
    )
    walls: dict[str, list] = {}
    for thing in solid:
        if "osm_id" in thing:
            walls.setdefault(thing["osm_id"], []).extend(shapes[thing.name][0])
    if known and not walls:
        errors.append("size not checked: put osm_id on the walls of the buildings you modelled")
    for key, points in walls.items():
        if key not in known:
            errors.append(f"{key}: not in place.json")
            continue
        if not points:
            errors.append(f"{key}: has no geometry")
            continue
        label = f"{known[key]['name'] or 'building'} ({key})"
        off = footprint_error(points, known[key]["outline"])
        line = f"{label}: footprint within {off:.2f} m"
        (errors if off > FOOTPRINT else notes).append(line)
        if known[key]["height_source"] in ("lidar", "osm height"):
            tall = max(p.z for p in points) - min(p.z for p in points)
            low = known[key]["height"] - known[key]["min_height"]
            high = max(low, (known[key].get("top") or 0) - known[key]["min_height"])
            wanted = f"{low:.2f}" + (f" to {high:.2f}" if high > low else "")
            line = f"{label}: {tall:.2f} m tall, measured {wanted} m"
            (notes if low - HEIGHT <= tall <= high + HEIGHT else errors).append(line)
        else:
            why = "only guessed from its levels" if known[key]["height"] else "not known"
            notes.append(f"{label}: height {why}. Measure it or say so")

    # Contact
    loose = 0
    for thing in solid:
        if "on" not in thing:
            loose += 1
            continue
        base = bpy.data.objects.get(thing["on"])
        if base is None:
            errors.append(f"{thing.name}: rests on {thing['on']}, which does not exist")
            continue
        if base.name not in shapes:
            shapes[base.name] = tree(base, graph)
        distance = gap(shapes[thing.name], shapes[base.name])
        if distance > CONTACT:
            errors.append(f"{thing.name}: {distance * 100:.1f} cm away from {base.name}")
    if loose:
        notes.append(f"{loose} of {len(solid)} objects do not say what they rest on ('on')")

    # Files and licences
    file = project / "SOURCES.md"
    listed = file.read_text() if file.is_file() else ""
    if not listed:
        errors.append("SOURCES.md is missing")
    for image in bpy.data.images:
        if image.source != "FILE" or not image.users:
            continue
        name = Path(bpy.path.abspath(image.filepath)).name
        if not image.packed_file and not Path(bpy.path.abspath(image.filepath)).is_file():
            errors.append(f"missing texture: {name}")
        if name != "ortho.jpg" and name not in listed:
            errors.append(f"texture without a row in SOURCES.md: {name}")
    for item in [*things, *bpy.data.materials]:
        if item.get("source") and item["source"] not in listed:
            errors.append(f"{item.name}: source '{item['source']}' is not in SOURCES.md")
        if item.library and Path(item.library.filepath).name not in listed:
            errors.append(f"{item.name}: linked file without a row in SOURCES.md")
    return errors, notes


def main() -> int:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    if len(args) > 1:
        bpy.ops.wm.open_mainfile(filepath=str(Path(args[1]).resolve()))
    errors, notes = check(Path(args[0]))
    for line in notes:
        print(f"note   {line}")
    for line in errors:
        print(f"ERROR  {line}")
    print("FAIL" if errors else "PASS", f"- {len(errors)} errors, {len(notes)} notes")
    return 1 if errors else 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    sys.exit(code)
