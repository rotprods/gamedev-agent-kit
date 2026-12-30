"""Finish pass for any Blender scene: find what makes a model look like a mock-up, and give grain
to flat colours.

  python finish.py textures DIR [--px 1024]
  python finish.py audit SCENE.blend [--top 15]
  python finish.py apply SCENE.blend OUT.blend --tex DIR [--bevel 0.003] [--only NAME_PART]

audit   changes nothing. Lists, by area: opaque materials that are one flat colour, coloured lights
        that will wash out, and pure metals.
apply   writes a new file. Each flat opaque material gets a tinted grain (paint, plastic or metal:
        image textures, so they export to glTF) on a UV layer measured in metres. It does not touch
        glass, lights or materials that have an image. --bevel adds a small real chamfer to low-poly
        meshes, but not to objects with a different scale on each axis: apply their scale first.
        Look at one image before and after: it is a start, not a finish.
Needs numpy, scipy, pillow and bpy (pip install bpy, or run inside Blender:
blender -b -P finish.py -- audit ...). The grain is 0.8 m per repeat: the scene must be in metres.
"""

import argparse
import math
import os
import sys

import numpy as np

REPEAT = 0.8
KINDS = ("paint", "plastic", "metal")
GLOSS = {"orm.jpg": 0.5, "orm_matt.jpg": 0.9}  # file, and the roughness it has on average


# ---------- textures
def make_textures(out, n=1024, seed=7):
    from PIL import Image
    from scipy.ndimage import gaussian_filter

    os.makedirs(out, exist_ok=True)
    r = np.random.default_rng(seed)
    k = n / 1024

    def noise(s):
        s = (s * k, s * k) if np.isscalar(s) else tuple(q * k for q in s)
        q = gaussian_filter(r.normal(0, 1, (n, n)), s, mode="wrap")
        return (q - q.mean()) / q.std()

    def scratches(count, lo, hi, angle=None):
        m = np.zeros((n, n))
        for _ in range(count):
            x, y = r.uniform(0, n, 2)
            a = r.uniform(0, math.pi) if angle is None else angle + r.normal(0, 0.05)
            length, turn, f = r.uniform(lo, hi) * k, r.normal(0, 0.0012), r.uniform(0.3, 1)
            for t in np.arange(0, length, 0.7):
                i, j = int(y) % n, int(x) % n
                m[i, j] = max(m[i, j], f * math.sin(math.pi * t / length))
                x += 0.7 * math.cos(a)
                y += 0.7 * math.sin(a)
                a += turn
        return gaussian_filter(m, 0.55, mode="wrap")

    def save(name, value, rough, height, strength):
        p = np.pad(height, 2, mode="wrap")
        gy, gx = np.gradient(p)
        gx, gy = gx[2:-2, 2:-2] * strength, gy[2:-2, 2:-2] * strength
        nz = 1 / np.sqrt(1 + gx**2 + gy**2)

        def im(a):
            return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype("uint8"))

        im(np.repeat(value[..., None], 3, 2)).save(f"{out}/{name}_base.jpg", quality=92)
        # one for each half of the range: glTF does not accept a factor over 1
        for suffix, middle in GLOSS.items():
            im(np.stack([np.ones((n, n)), rough * 2 * middle, np.zeros((n, n))], -1)).save(
                f"{out}/{name}_{suffix}", quality=92
            )
        im(np.stack([-gx * nz * 0.5 + 0.5, gy * nz * 0.5 + 0.5, nz * 0.5 + 0.5], -1)).save(
            f"{out}/{name}_normal.png"
        )

    hands = noise(60) * 0.6 + noise(22) * 0.4
    dust = np.clip(noise(1.1) - 2.9, 0, 1)
    scr = scratches(46, 40, 260)
    # roughness is centred on 0.5 here, and on the values of GLOSS in the files
    save(
        "paint",
        0.955 + hands * 0.010 - dust * 0.10 + scr * 0.02,
        np.clip(0.5 + hands * 0.035 + dust * 0.25 + scr * 0.22, 0.1, 1),
        noise(3.2) * 0.10 + noise(1.2) * 0.02 - scr * 0.35,
        0.55,
    )
    cell, worn = noise(1.7), np.clip(noise(45), -1.5, 1.5)
    save(
        "plastic",
        0.95 + hands * 0.012 + cell * 0.012,
        np.clip(0.5 - worn * 0.07 + cell * 0.03 + scr * 0.15, 0.1, 1),
        np.minimum(cell, 0.6) * 0.22,
        0.6,
    )
    brush = noise((0.6, 38))
    prints = np.clip(noise(9) * np.clip(noise(70), 0, 2) - 1.3, 0, 0.8)
    save(
        "metal",
        0.93 + brush * 0.020 + hands * 0.006 - prints * 0.01,
        np.clip(
            0.5 + brush * 0.05 + hands * 0.02 + prints * 0.08 + scratches(30, 60, 300, 0) * 0.2,
            0.1,
            1,
        ),
        brush * 0.055,
        0.6,
    )
    print("textures:", ", ".join(KINDS), "->", out)


# ---------- reading materials
def principled(m):
    """The Principled node that reaches the output directly, or None (glass made with mixes)."""
    if not m or not m.node_tree:
        return None
    for o in m.node_tree.nodes:
        if o.type == "OUTPUT_MATERIAL" and o.is_active_output and o.inputs[0].links:
            n = o.inputs[0].links[0].from_node
            return n if n.type == "BSDF_PRINCIPLED" else None
    return None


def light_of(b):
    return (
        b.inputs["Emission Strength"].default_value
        if any(b.inputs["Emission Color"].default_value[:3]) or b.inputs["Emission Color"].links
        else 0.0
    )


def is_flat(m):
    b = principled(m)
    if not b or light_of(b) > 0:
        return False
    inputs = b.inputs
    if (
        inputs["Transmission Weight"].default_value > 0
        or inputs["Alpha"].default_value < 1
        or inputs["Alpha"].links
    ):
        return False
    if (
        inputs["Metallic"].default_value > 0.9
        and inputs["Roughness"].default_value < 0.1
        and not inputs["Roughness"].links
    ):
        return False  # a mirror must stay clean
    return (
        not inputs["Base Color"].links
        and not inputs["Roughness"].links
        and not inputs["Normal"].links
    )


def areas(bpy):
    """Area of each material, with every copy counted."""
    per_mesh, total = {}, {}
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data.polygons:
            continue
        me = o.data
        if me.name not in per_mesh:
            a = np.empty(len(me.polygons))
            me.polygons.foreach_get("area", a)
            i = np.empty(len(me.polygons), int)
            me.polygons.foreach_get("material_index", i)
            per_mesh[me.name] = np.bincount(i, a, max(len(me.materials), 1))
        s = abs(np.linalg.det(np.array(o.matrix_world)[:3, :3])) ** (2 / 3)
        for k, a in enumerate(per_mesh[me.name]):
            slot = o.material_slots[k].material if k < len(o.material_slots) else None
            total[slot] = total.get(slot, 0) + a * s
    return total


# ---------- commands
def audit(bpy, top):
    total = areas(bpy)
    rows = sorted(((a, m) for m, a in total.items()), key=lambda q: -q[0])
    flat = [(a, m) for a, m in rows if is_flat(m)]
    print(f"FLAT COLOUR: {len(flat)} of {len(rows)} materials, {sum(a for a, _ in flat):.0f} m2")
    for a, m in flat[:top]:
        c = principled(m).inputs["Base Color"].default_value
        print(f"  {a:10.1f} m2  {m.name}  ({c[0]:.2f} {c[1]:.2f} {c[2]:.2f})")
    none = total.get(None, 0)
    if none:
        print(f"NO MATERIAL: {none:.1f} m2")
    hot, metal = [], []
    for a, m in rows:
        b = principled(m)
        if not b:
            continue
        c, e = b.inputs["Emission Color"].default_value[:3], light_of(b)
        if (
            not b.inputs["Emission Color"].links
            and e > 0.5
            and max(c) > 0
            and (max(c) - min(c)) / max(c) > 0.7
        ):
            hot.append((m.name, e))
        if b.inputs["Metallic"].default_value > 0.9 and not b.inputs["Metallic"].links and a > 0.5:
            metal.append((m.name, a))
    print(f"COLOURED LIGHT OVER 0.5 (AgX turns it pastel; fine for hidden lamps): {len(hot)}")
    for n, e in hot[:top]:
        print(f"  strength {e:.1f}  {n}")
    print(f"PURE METAL OVER 0.5 M2 (black if it has nothing to reflect): {len(metal)}")
    for n, a in metal[:top]:
        print(f"  {a:10.1f} m2  {n}")
    return flat


def metre_uv(me, scale):
    """Box projection in metres, in its own UV layer. Does not touch the layers that exist.

    Copies share the mesh, so they all get the scale of the first one.
    """
    if "finish_m" in me.uv_layers:
        return
    active = me.uv_layers.active_index if me.uv_layers else None
    n = len(me.loops)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) * scale
    vi = np.empty(n, int)
    me.loops.foreach_get("vertex_index", vi)
    no = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", no)
    no = np.abs(no.reshape(-1, 3)) / scale
    ct = np.empty(len(me.polygons), int)
    me.polygons.foreach_get("loop_total", ct)
    axis = np.repeat(no.argmax(1), ct)
    p = co[vi]
    uv = np.empty((n, 2))
    for ax, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        k = axis == ax
        uv[k] = p[k][:, (u, v)]
    layer = me.uv_layers.new(name="finish_m", do_init=False)
    if layer is None:
        return print("  no room for another UV layer:", me.name)
    layer.data.foreach_set("uv", (uv / REPEAT).ravel())
    if active is not None and active >= 0:
        me.uv_layers.active_index = active


def grain(bpy, m, tex):
    b = principled(m)
    nt = m.node_tree
    inputs = b.inputs
    metal, rough = inputs["Metallic"].default_value, inputs["Roughness"].default_value
    col = tuple(inputs["Base Color"].default_value)
    kind = (
        "metal"
        if metal >= 0.3
        else "plastic"
        if any(w in m.name.lower() for w in ("plast", "pvc", "rubber", "caucho", "vinyl", "vinilo"))
        else "paint"
    )
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "finish_m"

    def image(suffix, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(
            os.path.abspath(f"{tex}/{kind}_{suffix}"), check_existing=True
        )
        n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        nt.links.new(uv.outputs[0], n.inputs[0])
        return n

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    nt.links.new(image("base.jpg", False).outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = col
    nt.links.new(mix.outputs[2], inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    gloss = "orm.jpg" if rough <= GLOSS["orm.jpg"] else "orm_matt.jpg"
    nt.links.new(image(gloss, True).outputs[0], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = min(rough / GLOSS[gloss], 1)
    nt.links.new(sep.outputs[1], mul.inputs[0])
    nt.links.new(mul.outputs[0], inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "finish_m"
    nm.inputs[0].default_value = 0.5 if kind == "metal" else 1
    nt.links.new(image("normal.png", True).outputs[0], nm.inputs[1])
    nt.links.new(nm.outputs[0], inputs["Normal"])
    return kind


def apply(bpy, out, tex, bevel, only):
    missing = [
        f
        for k in KINDS
        for f in (f"{k}_{end}" for end in ("base.jpg", "normal.png", *GLOSS))
        if not os.path.exists(f"{tex}/{f}")
    ]
    if missing:
        sys.exit(f"textures missing in {tex}: {missing}. Run: finish.py textures {tex}")
    done, count = set(), dict.fromkeys(KINDS, 0)
    used = {
        s.material
        for o in bpy.data.objects
        if o.type == "MESH"
        for s in o.material_slots
        if s.material
    }
    for m in sorted(used, key=lambda q: q.name):
        if is_flat(m) and (not only or only in m.name):
            count[grain(bpy, m, tex)] += 1
            done.add(m)
    meshes, chamfers, uneven = set(), 0, 0
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(s.material in done for s in o.material_slots):
            continue
        scale = np.maximum(np.abs(o.matrix_world.to_scale()), 1e-9)
        if o.data.name not in meshes:
            meshes.add(o.data.name)
            metre_uv(o.data, scale)
        if (
            bevel
            and 6 <= len(o.data.polygons) <= 2000
            and min(o.dimensions) > bevel * 3
            and not any(q.type == "BEVEL" for q in o.modifiers)
        ):
            if scale.max() > scale.min() * 1.01:  # the chamfer would be uneven too
                uneven += 1
                continue
            q = o.modifiers.new("finish_bevel", "BEVEL")
            q.width, q.segments, q.limit_method, q.angle_limit, q.use_clamp_overlap = (
                bevel / scale.max(),
                1,
                "ANGLE",
                math.radians(40),
                True,
            )
            chamfers += 1
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
    print(f"APPLIED: {count}, {len(meshes)} meshes, {chamfers} chamfers -> {out}")
    if uneven:
        print(f"{uneven} objects without chamfer: their scale is not the same on each axis")


def main(argv):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("textures")
    a.add_argument("dir")
    a.add_argument("--px", type=int, default=1024)
    a = s.add_parser("audit")
    a.add_argument("blend")
    a.add_argument("--top", type=int, default=15)
    a = s.add_parser("apply")
    a.add_argument("blend")
    a.add_argument("out")
    a.add_argument("--tex", required=True)
    a.add_argument("--bevel", type=float, default=0.0)
    a.add_argument("--only")
    q = p.parse_args(argv)
    if q.cmd == "textures":
        return make_textures(q.dir, q.px)
    import bpy

    if not os.path.exists(q.blend):
        sys.exit(f"no such file: {q.blend}")
    if q.cmd == "apply" and os.path.abspath(q.out) == os.path.abspath(q.blend):
        sys.exit("OUT must be another file: the original is not overwritten")
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(q.blend))
    if q.cmd == "audit":
        audit(bpy, q.top)
    else:
        apply(bpy, q.out, q.tex, q.bevel, q.only)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
