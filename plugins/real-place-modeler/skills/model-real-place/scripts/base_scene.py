#!/usr/bin/env python3
"""Turn the data of fetch_place.py into a Blender scene at real size, ready to model on.

    blender -b -P base_scene.py -- my-project/data my-project/scene/base.blend [preview.png]
    python3 base_scene.py my-project/data my-project/scene/base.blend [preview.png]    # with bpy

Everything goes in the collection REF_place: terrain, building volumes, roads, water, walls and
trees. It is a measured guide, not the model, and the saved file hides it from renders. Volumes are
green when the height was measured, yellow when it comes from the number of levels and red when
nobody knows it (they get 6 m so that you see them).
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

warnings.filterwarnings("ignore", category=DeprecationWarning)  # use_nodes, needed before 6.0

COLOURS = {
    "lidar": (0.15, 0.6, 0.25, 1),
    "osm height": (0.15, 0.6, 0.25, 1),
    "osm levels": (0.85, 0.65, 0.1, 1),
    "unknown": (0.8, 0.12, 0.1, 1),
}
WALL_HEIGHT = {"wall": 2, "city_wall": 6, "retaining_wall": 1.5, "kerb": 0.15}  # else 1 m
ROAD_WIDTH = {"footway": 2, "path": 1.5, "steps": 2, "cycleway": 2, "service": 3.5, "pedestrian": 5}


def material(name: str, colour, image: Path | None = None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = colour
    shader.inputs["Roughness"].default_value = 0.9
    if image:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(image.resolve()))
        node.extension = "EXTEND"
        mat.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    return mat


def add(collection, name: str, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.validate()
    thing = bpy.data.objects.new(name, mesh)
    collection.objects.link(thing)
    return thing


def volume(outline, holes, low: float, high: float):
    """A closed prism with the holes open from top to bottom."""

    def turned(ring, left: bool):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
        return ring if (area > 0) == left else ring[::-1]

    rings = [turned(outline, True)] + [turned(h, False) for h in holes]
    flat = [p for ring in rings for p in ring]
    n = len(flat)
    verts = [(x, y, low) for x, y in flat] + [(x, y, high) for x, y in flat]
    faces, start = [], 0
    for ring in rings:
        size = len(ring)
        for i in range(size):
            a, b = start + i, start + (i + 1) % size
            faces.append((a, b, b + n, a + n))
        start += size
    for tri in tessellate_polygon([[Vector((x, y, 0)) for x, y in ring] for ring in rings]):
        a, b, c = tri
        ab = (flat[b][0] - flat[a][0], flat[b][1] - flat[a][1])
        ac = (flat[c][0] - flat[a][0], flat[c][1] - flat[a][1])
        if ab[0] * ac[1] - ab[1] * ac[0] < 0:
            b, c = c, b
        faces += [(a + n, b + n, c + n), (c, b, a)]
    return verts, faces


def main() -> int:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    if len(args) not in (2, 3):
        print(__doc__)
        return 2
    data, target = Path(args[0]), Path(args[1])
    place = json.loads((data / "place.json").read_text())
    ground = json.loads((data / "terrain.json").read_text())
    n, step, x0, y0, z = (ground[k] for k in ("n", "step", "x0", "y0", "z"))

    def height(x: float, y: float) -> float:
        c = min(max((x - x0) / step, 0), n - 1.001)
        r = min(max((y - y0) / step, 0), n - 1.001)
        i, j = int(c), int(r)
        a = z[j][i] * (1 - c + i) + z[j][i + 1] * (c - i)
        b = z[j + 1][i] * (1 - c + i) + z[j + 1][i + 1] * (c - i)
        return a * (1 - r + j) + b * (r - j)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    for key, value in place["origin"].items():
        scene[f"origin_{key}"] = value
    scene["place_json"] = str((data / "place.json").resolve())
    ref = bpy.data.collections.new("REF_place")
    model = bpy.data.collections.new("MODEL")
    scene.collection.children.link(ref)
    scene.collection.children.link(model)

    verts = [(x0 + i * step, y0 + j * step, z[j][i]) for j in range(n) for i in range(n)]
    faces = [
        (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
        for j in range(n - 1)
        for i in range(n - 1)
    ]
    photo = data / place["ortho"] if place.get("ortho") else None
    land = add(
        ref, "REF_terrain", verts, faces, material("REF_terrain", (0.3, 0.3, 0.27, 1), photo)
    )
    size, uv = 2 * place["radius"], land.data.uv_layers.new(name="photo")
    for loop in land.data.loops:
        x, y, _ = land.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = ((x - x0) / size, (y - y0) / size)

    colours = {key: material(f"REF_{key.replace(' ', '_')}", rgb) for key, rgb in COLOURS.items()}
    outlines = {b["osm_id"]: b["outline"] for b in place["buildings"]}
    for item in place["buildings"]:
        # On a slope, all the parts of a building stand on the same level.
        under = outlines.get(item.get("of"), item["outline"])
        base = min(height(x, y) for x, y in under)
        high = base + (item["height"] or item["min_height"] + 6)
        low = base + item["min_height"]
        if item["part"]:  # parts share faces with their building: grow them 3 cm to see them
            high += 0.03
        shape = volume(item["outline"], item["holes"], low, max(high, low + 0.1))
        name = f"REF_{item['name'] or 'building'}_{item['osm_id']}"
        thing = add(ref, name, *shape, colours[item["height_source"]])
        thing["osm_id"] = item["osm_id"]
        thing["height_source"] = item["height_source"]
    grey = material("REF_road", (0.2, 0.2, 0.22, 1))
    for road in place["roads"]:
        if len(road["line"]) < 2:
            continue
        curve = bpy.data.curves.new(f"REF_{road['name'] or road['kind']}", "CURVE")
        curve.dimensions = "3D"
        curve.extrude = (road["width"] or ROAD_WIDTH.get(road["kind"], 6)) / 2
        curve.materials.append(grey)
        path = curve.splines.new("POLY")
        path.points.add(len(road["line"]) - 1)
        for point, (x, y) in zip(path.points, road["line"]):
            point.co = (x, y, height(x, y) + 0.15, 1)
            point.tilt = math.pi / 2
        thing = bpy.data.objects.new(curve.name, curve)
        thing["osm_id"] = road["osm_id"]
        ref.objects.link(thing)
    paints = {
        "water": material("REF_water", (0.05, 0.2, 0.35, 1)),
        "fountain": material("REF_fountain", (0.1, 0.35, 0.45, 1)),
        "paved": material("REF_paved", (0.45, 0.43, 0.4, 1)),
    }
    for area in place.get("areas", []):
        top = max(height(x, y) for x, y in area["outline"]) + 0.1  # over the photo, to see it
        shape = volume(area["outline"], area["holes"], top - 0.3, top)
        name = f"REF_{area['name'] or area['kind']}_{area['osm_id']}"
        add(ref, name, *shape, paints[area["kind"]])["osm_id"] = area["osm_id"]
    fence = material("REF_barrier", (0.5, 0.35, 0.2, 1))
    for wall in place.get("barriers", []):
        if len(wall["line"]) < 2:
            continue
        tall = wall["height"] or WALL_HEIGHT.get(wall["kind"], 1)
        verts = [(x, y, height(x, y)) for x, y in wall["line"]]
        verts += [(x, y, z + tall) for x, y, z in verts]
        n_line = len(wall["line"])
        faces = [(i, i + 1, i + 1 + n_line, i + n_line) for i in range(n_line - 1)]
        thing = add(ref, f"REF_{wall['kind']}_{wall['osm_id']}", verts, faces, fence)
        thing["osm_id"] = wall["osm_id"]
        thing["height_source"] = "osm height" if wall["height"] else "unknown"
    for i, tree in enumerate(place["trees"]):
        mark = bpy.data.objects.new(f"REF_tree_{i:03}_{tree['species'] or 'unknown'}", None)
        mark.empty_display_type, mark.empty_display_size = "CONE", (tree["height"] or 8) / 2
        mark.location = (*tree["at"], height(*tree["at"]))
        ref.objects.link(mark)

    sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN"))
    sun.data.energy, sun.rotation_euler = 3, (math.radians(50), 0, math.radians(150))
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.72, 0.9, 1)
    camera = bpy.data.objects.new("CAM_overview", bpy.data.cameras.new("CAM_overview"))
    camera.data.clip_end = 20 * size
    camera.location = (-0.55 * size, -0.75 * size, 0.6 * size)
    camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()
    block = [[-0.25, -0.15], [0.25, -0.15], [0.25, 0.15], [-0.25, 0.15]]
    person = add(ref, "REF_scale_1.75m", *volume(block, [], 0, 1.75), grey)
    person.hide_render = True
    for thing in (sun, camera):
        scene.collection.objects.link(thing)
    scene.camera = camera

    target.parent.mkdir(parents=True, exist_ok=True)
    if len(args) == 3:
        scene.render.engine = "CYCLES"
        scene.cycles.samples, scene.cycles.device = 16, "CPU"
        scene.render.resolution_x, scene.render.resolution_y = 1280, 720
        scene.render.filepath = str(Path(args[2]).resolve())
        bpy.ops.render.render(write_still=True)
    ref.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()), relative_remap=True)
    unknown = sum(b["height_source"] == "unknown" for b in place["buildings"])
    print(f"{len(place['buildings'])} volumes, {unknown} with an unknown height (red): {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
