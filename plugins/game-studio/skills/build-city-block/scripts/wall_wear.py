#!/usr/bin/env python3
"""Draw the marks of time on a flat wall, each one from the piece of geometry that causes it.

  blender -b house.blend --python-exit-code 2 -P wall_wear.py -- WALL --out maps [--save worn.blend]
  python wall_wear.py house.blend -- WALL --out maps        with the Python module bpy

WALL is the name of a mesh object: one vertical, flat wall whose faces look outwards, with holes
where its windows are. The causes are the other meshes that the render draws in front of it, found
by their shape:

  soot     shelter from rain, under anything that stands out 6 cm or more
  runoff   below both ends of a ledge (a sill, a band): 0.3 m or longer and up to 0.3 m high
  rust     beside each bracket of a pipe
  leak     a wet patch that widens to the foot of the pipe
  splash, damp, flake   from the height over the ground: mud, a tide line near 0.5 m, fallen coat
  fade     where the sun of the scene reaches

Take a piece away and run it again: its mark goes, and nothing else changes. --only and --without
take names of marks. Writes wear_colour.png, wear_rough.png, wear_normal.png (the edges of the coat
that fell off; green points up) and one picture for each mask. --save adds the UV layer "wear" and a
material that uses the three maps. --base is the colour of the clean wall.

The sizes were set by eye on one lime-washed house. It does not know rain that wind drives, a wall
that is curved or leans, or a pipe inside the wall. Exit code: 0 done, 2 wrong use or no such wall.
"""

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np

STEP = 0.0125  # metres for each pixel
COAT = 0.01  # metres that the wall loses where its coat fell off
OUT = 0.06  # a piece that stands out less makes no shelter: every frame would get a dirty outline
MARKS = ("fade", "soot", "damp", "flake", "splash", "leak", "runoff", "rust")


def linear(*rgb):
    v = np.array(rgb, float) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def noise(x, y, size, seed, turn=0.54):
    """Value noise, 0 to 1, on a grid turned off the axes of the wall."""
    c, s = np.cos(turn), np.sin(turn)
    u, v = (c * x - s * y) / size, (s * x + c * y) / size
    table = np.random.RandomState(seed).rand(256, 256)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

    def at(di, dj):
        return table[(i + di) % 256, (j + dj) % 256]

    return (at(0, 0) * (1 - a) + at(1, 0) * a) * (1 - b) + (at(0, 1) * (1 - a) + at(1, 1) * a) * b


def blur(a, sigma):
    r = int(3 * sigma + 1)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    for _ in range(2):
        rows = [np.convolve(np.pad(row, r, mode="edge"), k, "valid") for row in a]
        a = np.array(rows).T
    return a


def pieces(tri):
    """The box of each connected piece: (low, high) rows, and the piece of each triangle."""
    _, corner = np.unique(np.round(tri.reshape(-1, 3), 4), axis=0, return_inverse=True)
    corner = corner.reshape(-1, 3)
    label = np.arange(corner.max() + 1)
    while True:
        least = label[corner].min(1)
        new = label.copy()
        for k in range(3):
            np.minimum.at(new, corner[:, k], least)
        new = new[new]
        if (new == label).all():
            break
        label = new
    _, piece = np.unique(label[corner[:, 0]], return_inverse=True)
    low, high = np.full((piece.max() + 1, 3), np.inf), np.full((piece.max() + 1, 3), -np.inf)
    np.minimum.at(low, piece, tri.min(1))
    np.maximum.at(high, piece, tri.max(1))
    return low, high, piece


def _own(*place):
    """A random source that depends only on where the cause is, so that no cause moves another."""
    text = ",".join(f"{v:.2f}" for v in place)
    return np.random.RandomState(int(hashlib.md5(text.encode()).hexdigest()[:8], 16))


def compute(wall, others, sun=None):
    """Masks of the wall. The triangles are in the frame of the wall: right, outwards, up; metres.

    Gives ({mark: mask}, (x, z) of each pixel, {what was found}). Row 0 is the lowest one.
    """
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    def tree(tri):
        return BVHTree.FromPolygons(
            tri.reshape(-1, 3).tolist(), np.arange(len(tri) * 3).reshape(-1, 3).tolist()
        )

    (x0, _, z0), (x1, _, z1) = wall.reshape(-1, 3).min(0), wall.reshape(-1, 3).max(0)
    nx, nz = (max(8, int(round(v / STEP))) for v in (x1 - x0, z1 - z0))
    xs = x0 + (np.arange(nx) + 0.5) * (x1 - x0) / nx
    zs = z0 + (np.arange(nz) + 0.5) * (z1 - z0) / nz
    x, z = np.meshgrid(xs, zs)

    near = (others[:, :, 1].max(1) > -0.05) & (others[:, :, 1].min(1) < 4)
    near &= (others[:, :, 0].max(1) > x0 - 2) & (others[:, :, 0].min(1) < x1 + 2)
    others = others[near]
    low = high = np.zeros((0, 3))
    wide = others
    if len(others):
        low, high, piece = pieces(others)
        wide = others[(high[piece, 1] >= OUT)]
    shelter = tree(wide) if len(wide) else None

    def hits(origin, way, far):
        return shelter is not None and shelter.ray_cast(origin, way, far)[0] is not None

    rain = [
        Vector((np.sin(t) * np.sin(a), np.sin(t) * np.cos(a), np.cos(t)))
        for t in np.radians((12, 28, 45))
        for a in (-0.45, 0, 0.45)
    ]
    suns = []
    if sun is not None:
        s = np.array(sun, float) / np.linalg.norm(sun)
        suns = [
            Vector((s + (dx, 0, dz)).tolist()).normalized()
            for dx, dz in ((-0.5, 0), (-0.2, 0.1), (0, 0), (0.35, 0.05), (0.75, -0.1))
        ]
    cx, cz = xs[::2], zs[::2]
    dry, lit, ground = np.zeros((len(cz), len(cx))), np.zeros((len(cz), len(cx))), []
    solid = tree(wall)
    hole = np.zeros((len(cz), len(cx)), bool)
    for i, a in enumerate(cx):
        start = Vector((a, 0.1, z0 + 0.65))
        first = shelter.ray_cast(start, Vector((0, 0, -1)))[0] if shelter else None
        ground.append(first.z if first else z0)
        for j, b in enumerate(cz):
            hole[j, i] = solid.ray_cast(Vector((a, 0.05, b)), Vector((0, -1, 0)), 0.1)[0] is None
            if hole[j, i]:
                continue
            p = Vector((a, 0.006, b))
            dry[j, i] = sum(hits(p, d, 2.5) for d in rain) / len(rain)
            if suns:
                lit[j, i] = sum(d.y > 0 and not hits(p, d, 30) for d in suns) / len(suns)

    def full(a):
        return np.repeat(np.repeat(a, 2, 0), 2, 1)[:nz, :nx]

    dry, lit = blur(full(dry), 2), blur(full(lit), 2)
    over = z - np.interp(xs, cx, ground)[None, :]
    n1, n2 = noise(x, z, 0.55, 1), noise(x, z, 0.17, 2, 1.1)
    n3, n4 = noise(x, z, 0.05, 3, 2.0), noise(x, z, 0.022, 4, 0.3)
    m = {}
    m["soot"] = np.clip(dry * 1.5 - 0.08, 0, 1) * (0.55 + 0.9 * n2 * n1 + 0.25 * n3)
    m["fade"] = lit * (1 - dry) * np.clip(0.35 + 1.1 * noise(x, z, 0.9, 9, 0.8), 0, 1)
    tide = 0.5 + 0.3 * (n1 - 0.5) + 0.16 * (n2 - 0.5) + 0.05 * (n3 - 0.5)
    line = np.exp(-(((over - tide) / 0.022) ** 2))
    m["damp"] = np.clip((tide - over) / 0.04, 0, 1) * (0.45 + 0.35 * np.clip(1 - over / 0.5, 0, 1))
    m["damp"] += 0.55 * line
    up = np.maximum(over, 0)
    m["splash"] = np.exp(-up / 0.16) * (0.55 + 0.6 * n2) + (n4 > 0.66) * np.exp(-up / 0.28) * 0.8
    loose = noise(x, z, 0.11, 7, 0.9) * 0.7 + n3 * 0.3 - 0.66
    loose += 0.18 * np.exp(-(((over - tide) / 0.14) ** 2)) - 0.18 * (over > tide + 0.2)
    m["flake"] = np.clip(loose / 0.012, 0, 1) * (over < tide + 0.2)

    found = {"ledges": [], "pipes": [], "brackets": []}
    run, rust, leak = np.zeros_like(x), np.zeros_like(x), np.zeros_like(x)
    foot = float(np.median(ground))
    size = high - low
    for lo, hi, (w, _, h) in zip(low, high, size, strict=True):
        ledge = hi[1] >= OUT and lo[1] <= 0.01 and w >= 0.3 and h <= 0.3
        if not ledge or lo[2] < foot + 0.6 or hi[2] > z1 - 0.4:
            continue
        found["ledges"].append([float(v) for v in (lo[0], hi[0], lo[2])])
        r = _own(lo[0], lo[2])
        drips = [(lo[0] + r.uniform(0.01, 0.07), 1.0), (hi[0] - r.uniform(0.01, 0.07), 1.0)]
        for _ in range(int(np.clip(w / 0.45, 1, 40))):
            drips.append((r.uniform(lo[0], hi[0]), r.uniform(0.3, 0.55)))
        for at, force in drips:
            long = (0.35 + 3.5 * min(hi[1], 0.16)) * r.uniform(0.7, 1.35) * (0.6 + 0.4 * force)
            s = lo[2] - z
            wander = 0.05 * (noise(z * 0 + at * 7, z, 0.23, 11) - 0.5)
            wander += 0.02 * (noise(z * 0 + at * 3, z, 0.06, 12) - 0.5)
            width = (0.016 + 0.035 * np.clip(s / long, 0, 1.5)) * r.uniform(0.8, 1.3)
            width *= 0.6 + 0.4 * force
            v = np.exp(-(((x - at - wander * np.clip(s * 4, 0, 1)) / width) ** 2))
            v *= force * np.exp(-((np.clip(s, 0, None) / long) ** 2) * 1.4) * (0.7 + 0.6 * n3)
            run = np.maximum(run, np.where((s > 0) & (s < 2 * long) & (abs(x - at) < 0.3), v, 0))
    pipe = (size[:, 2] > 1.5) & (size[:, 0] < 0.25) & (high[:, 1] > 0.03) & (high[:, 1] < 0.6)
    pipe &= (low[:, 0] > x0) & (high[:, 0] < x1)
    for lo, hi in zip(low[pipe], high[pipe], strict=True):
        px, half = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2
        found["pipes"].append(float(px))
        hold = (size[:, 2] < 0.08) & (abs((low[:, 0] + high[:, 0]) / 2 - px) < 0.03)
        hold &= (size[:, 0] >= 2 * half) & (size[:, 0] < 2 * half + 0.15)
        hold &= (low[:, 2] > lo[2]) & (high[:, 2] < hi[2]) & (low[:, 1] < 0.02)
        for bz in low[hold][:, 2]:
            found["brackets"].append([float(px), float(bz)])
            r = _own(px, bz)
            for side in (-1, 1):  # beside the pipe, which would hide the mark
                long, at = r.uniform(0.25, 0.65), px + side * (half + r.uniform(0.025, 0.05))
                s = bz + 0.01 - z
                width = 0.024 + 0.038 * np.clip(s / long, 0, 1.5)
                bend = side * 0.025 * np.clip(s / long, 0, 1) + 0.02 * (n2 - 0.5)
                v = np.exp(-(((x - at - bend) / width) ** 2)) * r.uniform(0.7, 1)
                v *= np.exp(-np.clip(s, 0, None) / long)
                rust = np.maximum(rust, np.where((s > -0.02) & (s < 2 * long), v, 0))
        rise = np.clip(z - lo[2], 0, None)
        width = 0.1 + 0.22 * np.exp(-rise / 0.45)
        v = np.exp(-(((x - px + 0.05 + 0.08 * (n2 - 0.5)) / width) ** 2))
        v *= np.clip(1.25 - rise / 1.7, 0, 1) * (0.55 + 0.7 * n1 * n2 + 0.3 * n3)
        leak = np.maximum(leak, v)
    m["runoff"], m["rust"], m["leak"] = run, rust, leak
    keep = ~full(hole)
    return {k: np.clip(m[k], 0, 1) * keep for k in MARKS}, (x, z), found


def compose(masks, place, base=(230, 196, 138), marks=MARKS):
    """Colour (linear) and roughness of the wall with the marks, in the order in which they come."""
    x, z = place
    n2, n4 = noise(x, z, 0.17, 2, 1.1), noise(x, z, 0.022, 4, 0.3)
    coat = 1 + 0.1 * (noise(x, z, 0.7, 21, 0.4) - 0.5) + 0.05 * (n4 - 0.5)
    coat += 0.07 * (noise(x * 2.5, z, 0.2, 22, 0.9) - 0.5)
    colour, rough = linear(*base) * coat[..., None], np.full(x.shape, 0.9)
    under = np.where(
        (n2 + n4 * 0.5 > 0.78)[..., None], linear(138, 128, 114), linear(196, 140, 104)
    )
    grey = (colour @ (0.2126, 0.7152, 0.0722))[..., None] * (1.16, 1.14, 1.1)
    layers = {  # colour, strength, roughness
        "fade": (grey, 0.55, 0.95),
        "soot": (linear(92, 84, 74), 0.72, 0.96),
        "damp": (None, 0.95, 0.55),
        "flake": (under, 1.0, 0.96),
        "splash": (linear(120, 100, 76), 0.8, 0.95),
        "leak": (linear(88, 96, 58), 0.78, 0.6),
        "runoff": (linear(94, 82, 66), 0.82, 0.75),
        "rust": (linear(150, 78, 30), 0.92, 0.7),
    }
    for name in MARKS:
        if name not in marks:
            continue
        paint, force, r = layers[name]
        a = np.clip(masks[name] * force, 0, 1)
        paint = colour * (0.52, 0.5, 0.47) if paint is None else paint
        colour = colour * (1 - a[..., None]) + paint * a[..., None]
        rough = rough * (1 - a) + r * a
    return np.clip(colour, 0, 1), np.clip(rough, 0, 1)


def relief(flake, step):
    """Normals: right, up, outwards. Only fallen coat has depth; the other marks are films."""
    up, right = np.gradient(-COAT * flake, step)
    n = np.dstack([-right, -up, np.ones_like(up)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def _triangles(bpy, name):
    """Triangles in the world: of the wall, and of all the rest that the render draws."""
    wall, others = [], []
    for item in bpy.context.evaluated_depsgraph_get().object_instances:
        ob, mesh = item.object, item.object.data
        if ob.type != "MESH" or not item.show_self or ob.hide_render:
            continue
        if not len(mesh.polygons):
            continue
        mesh.calc_loop_triangles()
        points = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", points)
        index = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get("vertices", index)
        m = np.array(item.matrix_world)
        tri = (points.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])[index.reshape(-1, 3)]
        (wall if ob.name == name else others).append(tri)
    return wall, others


def frame(tri):
    """(origin, matrix) that takes world points to right, outwards and up of a flat wall."""
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]).sum(0)
    if not np.linalg.norm(normal) or abs(normal[2]) > 0.02 * np.linalg.norm(normal):
        raise ValueError("the wall is not vertical, or its faces look both ways")
    out = np.array([normal[0], normal[1], 0]) / np.hypot(*normal[:2])
    axes = np.array([np.cross((0, 0, 1), out), out, (0, 0, 1)])
    origin = tri.reshape(-1, 3).mean(0) * (1, 1, 0)
    if abs((tri.reshape(-1, 3) - origin) @ out).max() > 0.02:
        raise ValueError("the wall is not flat: give one flat piece")
    return origin, axes


def _picture(bpy, name, a, path, colour=False):
    rgba = np.ones((*a.shape[:2], 4), np.float32)
    if colour:
        a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)
    rgba[..., :3] = a if a.ndim == 3 else a[..., None]
    image = bpy.data.images.new(name, rgba.shape[1], rgba.shape[0])
    if not colour:
        image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw, image.file_format = str(path), "PNG"
    image.save()
    return image


def _apply(bpy, wall, origin, axes, box, colour, rough, normal):
    """Give the wall a UV layer "wear" and a material with the three maps."""
    mesh, world = wall.data, np.array(wall.matrix_world)
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    local = (points.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3] - origin) @ axes.T
    uv = (local[:, [0, 2]] - box[0]) / (box[1] - box[0])
    index = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", index)
    layer = mesh.uv_layers.get("wear") or mesh.uv_layers.new(name="wear")
    layer.data.foreach_set("uv", uv[index].ravel())
    material = bpy.data.materials.new("wall_wear")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    where = nodes.new("ShaderNodeUVMap")
    where.uv_map = "wear"
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    slots = ((colour, "Base Color"), (rough, "Roughness"), (normal, "Normal"))
    for image, slot in slots:
        node = nodes.new("ShaderNodeTexImage")
        node.image, node.extension = image, "EXTEND"
        links.new(where.outputs[0], node.inputs[0])
        if slot == "Normal":
            bend = nodes.new("ShaderNodeNormalMap")
            bend.uv_map = "wear"
            links.new(node.outputs[0], bend.inputs["Color"])
            node = bend
        links.new(node.outputs[0], shader.inputs[slot])
        image.pack()
    mesh.materials.clear()
    mesh.materials.append(material)


def main(argv):
    import bpy

    ask = argparse.ArgumentParser(prog="wall_wear.py", description=__doc__.split("\n")[0])
    ask.add_argument("wall")
    ask.add_argument("--out", type=Path, required=True)
    ask.add_argument("--save", type=Path)
    ask.add_argument("--base", default="230,196,138", help="sRGB, 0 to 255")
    ask.add_argument("--only", nargs="+", choices=MARKS, default=MARKS)
    ask.add_argument("--without", nargs="+", choices=MARKS, default=())
    args = ask.parse_args(argv)
    base = [float(v) for v in args.base.split(",")]
    wall, others = _triangles(bpy, args.wall)
    if not wall or len(base) != 3:
        raise ValueError(f"no mesh {args.wall} in the render" if not wall else "wrong --base")
    wall = np.concatenate(wall)
    origin, axes = frame(wall)
    wall = (wall - origin) @ axes.T
    others = (np.concatenate(others) - origin) @ axes.T if others else np.zeros((0, 3, 3))
    lamps = [o for o in bpy.context.scene.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    sun = axes @ np.array(lamps[0].matrix_world)[:3, 2] if lamps else None
    masks, place, found = compute(wall, others, sun)
    marks = [k for k in MARKS if k in args.only and k not in args.without]
    colour, rough = compose(masks, place, base, marks)
    normal = relief(masks["flake"] * ("flake" in marks), place[0][0, 1] - place[0][0, 0])
    args.out.mkdir(parents=True, exist_ok=True)
    for k in marks:
        _picture(bpy, f"mask_{k}", masks[k], args.out / f"mask_{k}.png")
    maps = [
        _picture(bpy, "wear_colour", colour, args.out / "wear_colour.png", True),
        _picture(bpy, "wear_rough", rough, args.out / "wear_rough.png"),
        _picture(bpy, "wear_normal", normal * 0.5 + 0.5, args.out / "wear_normal.png"),
    ]
    if args.save:
        flat = wall.reshape(-1, 3)[:, [0, 2]]
        _apply(bpy, bpy.data.objects[args.wall], origin, axes, (flat.min(0), flat.max(0)), *maps)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()))
    print(", ".join(f"{k} {masks[k].mean():.1%}" for k in marks))
    print(", ".join(f"{len(v)} {k}" for k, v in found.items()))
    if sun is None:
        print("no sun lamp in the scene: no fading")
    return 0


if __name__ == "__main__":
    given = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    try:
        if Path(sys.argv[0]).suffix == ".py" and sys.argv[1:2] and sys.argv[1].endswith(".blend"):
            import bpy

            bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
        sys.exit(main(given))
    except (ValueError, RuntimeError, OSError) as error:
        print(f"wall_wear.py: {error}", file=sys.stderr)
        sys.exit(2)
