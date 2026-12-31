#!/usr/bin/env python3
"""Refuse an exported .glb or .gltf that an engine would show wrong, without opening an engine.

  check_glb.py crate.glb --size 1,2,0.5 --origin base --max-tris 5000
  check_glb.py guard.glb --skin --animation --textured --pot --max-texture 2048

--size is width,height,depth in metres in the axes of the file (Y up): Blender's X,Z,Y.
It reads the default scene with its node transforms and skins in the rest pose, and prints size,
triangles and texture memory (uncompressed RGBA8 with mipmaps; KTX2 is taken as 1 byte per pixel).

A few triangles with no area or facing against their normals (up to 0.5 %) are only a note, since
published models have them, and so are default names such as Cube.001. --names refuses those names.

It does NOT check: how it looks, holes, overlapping UVs or faces, a mesh that is inside out with
its normals, morph targets, tangents, colour space, or the pixels of a picture (only its header and
end). Collinear points far from the origin can escape "no area". A skin that only rests wrong in an
animation passes. Draco, meshopt, GPU instancing and AVIF cannot be read.

Exit code 0: the file passes. 1: faults found. 2: wrong use, or it cannot be read by this program.
"""

import argparse
import base64
import hashlib
import json
import math
import re
import struct
import sys
import urllib.parse
from pathlib import Path

FORMATS = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
PARTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
READABLE = re.compile(
    r"KHR_(materials_\w+|mesh_quantization|texture_transform|texture_basisu|lights_punctual"
    r"|xmp_json_ld|animation_pointer)|EXT_texture_webp"
)
DEFAULT_NAME = re.compile(
    r"(cube|sphere|icosphere|cylinder|cone|plane|torus|circle|suzanne|material|mesh|object|node"
    r"|image|texture|armature|bone|action|armatureaction|untitled|pcube|psphere|default)"
    r"([._ ]?\d+)*",
    re.I,
)
MOST = 20_000_000  # elements in one accessor; more is a broken count, not a game model
THIN = 1e-6  # a triangle whose height is this part of its longest side has no area
AGAINST = -0.3  # cosine under which a face looks away from its normals; creases reach -0.2


class Fault(Exception):  # noqa: N818
    pass


class Cannot(Exception):  # noqa: N818
    pass


def at(items, index):
    if not isinstance(index, int) or not 0 <= index < len(items):
        raise Fault(f"index {index!r} is out of range (broken reference)")
    return items[index]


def constant(word):
    raise Fault(f"{word} in the JSON")


def fetch(uri, folder):
    if uri.startswith("data:"):
        return base64.b64decode(uri.partition(",")[2], validate=True)
    name = urllib.parse.unquote(uri)
    if re.match(r"[a-zA-Z][\w+.-]*:|[/\\]", name):
        raise Fault(f"{name}: an absolute path or a web address will not travel with the model")
    if not (folder / name).is_file():
        raise Fault(f"missing file (buffer or image): {name}")
    return (folder / name).read_bytes()


class Model:
    def __init__(self, path):
        data, binary = path.read_bytes(), None
        if data[:4] == b"glTF" or path.suffix.lower() == ".glb":
            if len(data) < 20 or data[:4] != b"glTF" or struct.unpack_from("<I", data, 4)[0] != 2:
                raise Fault("broken: not a glTF 2 binary, or cut short")
            total = struct.unpack_from("<I", data, 8)[0]
            if total != len(data):
                raise Fault(f"broken: header says {total} bytes, the file has {len(data)}")
            chunks, place = [], 12
            while place + 8 <= total:
                length, kind = struct.unpack_from("<I4s", data, place)
                if place + 8 + length > total:
                    raise Fault("broken: a chunk is longer than the file")
                chunks.append((kind, data[place + 8 : place + 8 + length]))
                place += 8 + length
            if place != total or not chunks or chunks[0][0] != b"JSON":
                raise Fault("broken: the chunks do not add up, or the first is not JSON")
            data = chunks[0][1]
            binary = next((body for kind, body in chunks[1:] if kind == b"BIN\0"), None)
        j = self.j = json.loads(data.decode("utf-8"), parse_constant=constant)
        if not str(j["asset"]["version"]).startswith("2"):
            raise Fault("broken: not glTF 2")
        unread = [e for e in j.get("extensionsRequired", []) if not READABLE.fullmatch(e)]
        unread += [e for e in j.get("extensionsUsed", []) if e == "EXT_mesh_gpu_instancing"]
        if unread:
            raise Cannot(f"cannot read the data behind {', '.join(unread)}: export without it")
        self.folder, self.buffers = path.parent, []
        for i, buffer in enumerate(j.get("buffers", [])):
            body = binary if not i else None
            if "uri" in buffer:
                body = fetch(buffer["uri"], self.folder)
            if body is None or len(body) < buffer["byteLength"]:
                raise Fault(f"buffer {i} is shorter than it says, or has no data")
            self.buffers.append(body[: buffer["byteLength"]])
        self.cache = {}

    def view(self, index, offset=0):
        v = at(self.j["bufferViews"], index)
        start, length = v.get("byteOffset", 0), v["byteLength"]
        body = at(self.buffers, v["buffer"])
        if min(start, length, offset) < 0 or start + length > len(body) or offset > length:
            raise Fault(f"bufferView {index} does not fit in its buffer")
        return body[start + offset : start + length], v.get("byteStride")

    def unpack(self, view, offset, count, fmt):
        raw, stride = self.view(view, offset)
        size = struct.calcsize(fmt)
        stride = stride or size
        if count and (stride < size or stride * (count - 1) + size > len(raw)):
            raise Fault(f"an accessor does not fit in bufferView {view}")
        return [struct.unpack_from(fmt, raw, n * stride) for n in range(count)]

    def read(self, index):
        """The elements of an accessor as tuples, with sparse and normalized values applied."""
        if index in self.cache:
            return self.cache[index]
        a = at(self.j["accessors"], index)
        kind, count, n = a["componentType"], a["count"], PARTS[a["type"]]
        if not 0 < count <= MOST:
            raise Fault(f"accessor {index} has an impossible count {count}")
        fmt = f"<{n}{FORMATS[kind]}"
        if "bufferView" in a:
            rows = self.unpack(a["bufferView"], a.get("byteOffset", 0), count, fmt)
        else:
            rows = [(0,) * n] * count
        if "sparse" in a:
            s, i, v = a["sparse"], a["sparse"]["indices"], a["sparse"]["values"]
            where = self.unpack(
                i["bufferView"],
                i.get("byteOffset", 0),
                s["count"],
                "<" + FORMATS[i["componentType"]],
            )
            values = self.unpack(v["bufferView"], v.get("byteOffset", 0), s["count"], fmt)
            for (place,), value in zip(where, values, strict=True):
                at(rows, place)
                rows[place] = value
        if kind == 5126 and not all(math.isfinite(x) for row in rows for x in row):
            raise Fault(f"NaN or infinity in accessor {index}")
        if a.get("normalized") and kind != 5126:
            top = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[kind]
            rows = [tuple(max(x / top, -1.0) for x in row) for row in rows]
        self.cache[index] = rows
        return rows


def times(a, b):
    """Product of two affine matrices given as three rows of four."""
    return [
        [sum(a[r][k] * b[k][c] for k in range(3)) + (a[r][3] if c == 3 else 0) for c in range(4)]
        for r in range(3)
    ]


def local(node):
    if "matrix" in node:
        m = node["matrix"]
        out = [[m[c * 4 + r] for c in range(4)] for r in range(3)]
    else:
        x, y, z, w = node.get("rotation", (0, 0, 0, 1))
        if abs(math.hypot(x, y, z, w) - 1) > 0.01:
            raise Fault("a node rotation is not a unit quaternion")
        s, t = node.get("scale", (1, 1, 1)), node.get("translation", (0, 0, 0))
        r = [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
        out = [[r[i][k] * s[k] for k in range(3)] + [t[i]] for i in range(3)]
    if not all(math.isfinite(v) for row in out for v in row):
        raise Fault("NaN or infinity in a node transform")
    return out


def move(m, p):
    return tuple(r[0] * p[0] + r[1] * p[1] + r[2] * p[2] + r[3] for r in m)


def walk(j):
    """World matrix of every node of the default scene."""
    nodes = j.get("nodes", [])
    if j.get("scenes"):
        roots = at(j["scenes"], j.get("scene", 0)).get("nodes", [])
    else:
        children = {c for n in nodes for c in n.get("children", [])}
        roots = [i for i in range(len(nodes)) if i not in children]
    world, todo = {}, [(i, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]) for i in roots]
    while todo:
        i, parent = todo.pop()
        node = at(nodes, i)
        if i in world:
            raise Fault(f"node {i} is reached twice: a cycle or two parents")
        world[i] = times(parent, local(node))
        todo += [(c, world[i]) for c in node.get("children", [])]
    return world


def cross(a, b, c):
    u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    longest = max(math.dist(a, b), math.dist(b, c), math.dist(c, a))
    return n, math.hypot(*n) <= THIN * longest * longest


def triangles(indices, mode):
    if mode == 4:
        if len(indices) % 3:
            raise Fault("the index count of a triangle list is not a multiple of 3")
        return zip(indices[::3], indices[1::3], indices[2::3], strict=True)
    if mode == 6:
        return ((indices[0], indices[i], indices[i + 1]) for i in range(1, len(indices) - 1))
    return (
        (indices[i], indices[i + 1 + i % 2], indices[i + 2 - i % 2])
        for i in range(len(indices) - 2)
    )


def skinned(m, world, skin, attributes, points, say):
    """Rest pose of a skinned primitive; the node's own transform is not used, as glTF says."""
    skin = at(m.j["skins"], skin)
    if "inverseBindMatrices" in skin:
        binds = [
            [[b[c * 4 + r] for c in range(4)] for r in range(3)]
            for b in m.read(skin["inverseBindMatrices"])
        ]
    else:
        binds = [[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]] * len(skin["joints"])
    mats = []
    for n, joint in enumerate(skin["joints"]):
        if joint not in world:
            raise Fault(f"joint node {joint} is not in the scene")
        mats.append(times(world[joint], at(binds, n)))
    sets = []
    while f"JOINTS_{len(sets)}" in attributes:
        n = len(sets)
        sets.append((m.read(attributes[f"JOINTS_{n}"]), m.read(attributes[f"WEIGHTS_{n}"])))
    if not sets:
        say("a skinned mesh has no JOINTS_0 and WEIGHTS_0")
        return points
    out = []
    for v, p in enumerate(points):
        pairs = [(j, w) for js, ws in sets for j, w in zip(at(js, v), at(ws, v), strict=True)]
        total, moved = sum(w for _, w in pairs), [0.0, 0.0, 0.0]
        if min(w for _, w in pairs) < 0:
            say("a skin weight is negative")
        if abs(total - 1) > 0.01:
            say("skin weights of a vertex do not add to 1")
        for joint, weight in pairs:
            if not 0 <= joint < len(mats):
                say(f"a joint index is out of range ({len(mats)} joints)")
            elif weight:
                q = move(mats[joint], p)
                moved = [moved[i] + weight * q[i] for i in range(3)]
        out.append(tuple(moved))
    return out


def picture(data):
    """(width, height, kind) from the header; None when it is cut off or unknown."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and b"IEND" in data[-64:]:
        return (*struct.unpack_from(">II", data, 16), "png")
    if data[:2] == b"\xff\xd8" and b"\xff\xd9" in data[-4096:]:
        place = 2
        while place + 9 < len(data) and data[place] == 0xFF:
            mark = data[place + 1]
            if 0xC0 <= mark <= 0xCF and mark not in (0xC4, 0xC8, 0xCC):
                return (*struct.unpack_from(">HH", data, place + 5)[::-1], "jpeg")
            if mark == 0xFF:
                place += 1
            else:
                place += 2 + struct.unpack_from(">H", data, place + 2)[0]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        if struct.unpack_from("<I", data, 4)[0] + 8 > len(data):
            return None
        if data[12:16] == b"VP8X":
            return (*(int.from_bytes(data[i : i + 3], "little") + 1 for i in (24, 27)), "webp")
        if data[12:16] == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1, "webp"
        return (*(v & 0x3FFF for v in struct.unpack_from("<HH", data, 26)), "webp")
    if data[:12] == b"\xabKTX 20\xbb\r\n\x1a\n" and len(data) >= 80:
        return (*struct.unpack_from("<II", data, 20), "ktx2")
    if data[4:12] == b"ftypavif":
        raise Cannot("cannot read the size of an AVIF picture: export PNG, JPEG, WebP or KTX2")
    return None


def texture_uses(material):
    for key, value in material.items():
        if isinstance(value, dict):
            if key.endswith("Texture"):
                moved = value.get("extensions", {}).get("KHR_texture_transform", {})
                yield value["index"], moved.get("texCoord", value.get("texCoord", 0))
            else:
                yield from texture_uses(value)


def check_pictures(m, o, say, note):
    j, sizes, seen, total = m.j, [], set(), 0.0
    for t in j.get("textures", []):
        sources = [t] + [e for e in t.get("extensions", {}).values() if "source" in e]
        if not any("source" in s for s in sources):
            say("a texture has no image")
        for s in sources:
            if "source" in s and not 0 <= s["source"] < len(j.get("images", [])):
                say(f"a texture names image {s['source']}, which is missing")
    for i, image in enumerate(j.get("images", [])):
        name = image.get("name") or f"image {i}"
        try:
            data = (
                m.view(image["bufferView"])[0]
                if "bufferView" in image
                else fetch(image["uri"], m.folder)
            )
        except Fault as error:
            say(f"{name}: {error}")
            continue
        found = picture(data)
        if not found or min(found[:2]) < 1:
            say(f"{name}: the image is cut off, empty or of an unknown format")
            continue
        w, h, kind = found
        sizes.append(f"{w}x{h} {kind}")
        if w & (w - 1) or h & (h - 1):
            (say if o.pot else note)(f"{name}: {w}x{h} is not a power of two")
        if o.max_texture and max(w, h) > o.max_texture:
            say(f"{name}: {w}x{h} is larger than {o.max_texture}")
        key = hashlib.sha256(data).digest()
        if key not in seen:
            seen.add(key)
            while True:
                total += w * h * (1 if kind == "ktx2" else 4)
                if w == h == 1:
                    break
                w, h = max(w // 2, 1), max(h // 2, 1)
    return sizes, total / 2**20


def check_animations(m, say):
    moves = False
    for a in m.j.get("animations", []):
        for channel in a["channels"]:
            sampler = at(a["samplers"], channel["sampler"])
            keys = [row[0] for row in m.read(sampler["input"])]
            values = m.read(sampler["output"])
            target, path = channel["target"], channel["target"].get("path")
            per = 1
            if path == "weights":
                mesh = at(m.j["meshes"], at(m.j["nodes"], target["node"])["mesh"])
                per = len(mesh["primitives"][0]["targets"])
            cubic = sampler.get("interpolation") == "CUBICSPLINE"
            if any(b <= a for a, b in zip(keys, keys[1:], strict=False)) or keys[0] < 0:
                say("animation key times do not rise from 0 or more")
            if len(values) != len(keys) * per * (3 if cubic else 1):
                say("an animation has a different number of times and values")
                continue
            if cubic:
                values = [v for n in range(len(keys)) for v in values[(3 * n + 1) * per :][:per]]
            moves |= any(
                max(abs(x - y) for x, y in zip(values[n], values[n % per], strict=True)) > 1e-5
                for n in range(len(values))
            )
    return moves


def check(path, o):
    m = Model(path)
    j, faults, notes, counts = m.j, {}, {}, {}

    def say(text):
        faults[text] = faults.get(text, 0) + 1

    def note(text):
        notes[text] = None

    world = walk(j)
    low, high = [math.inf] * 3, [-math.inf] * 3
    total = flat = against = collapsed = textured = 0
    for i, matrix in world.items():
        node = j["nodes"][i]
        if "mesh" not in node:
            continue
        for prim in at(j["meshes"], node["mesh"])["primitives"]:
            mode, attributes = prim.get("mode", 4), prim["attributes"]
            if mode not in (4, 5, 6):
                note("points and lines are not checked")
                continue
            points = m.read(attributes["POSITION"])
            normals = m.read(attributes["NORMAL"]) if "NORMAL" in attributes else None
            indices = (
                [r[0] for r in m.read(prim["indices"])]
                if "indices" in prim
                else list(range(len(points)))
            )
            few = normals is not None and len(normals) != len(points)
            if min(indices) < 0 or max(indices) >= len(points) or few:
                raise Fault("an index points past the last vertex, or normals are too few")
            if not normals:
                note("a surface has no normals: its winding is not checked")
            if "skin" in node:
                placed = skinned(m, world, node["skin"], attributes, points, say)
            else:
                placed = [move(matrix, p) for p in points]
            uses = []
            if "material" in prim:
                uses = list(texture_uses(at(j["materials"], prim["material"])))
            for index, _ in uses:
                at(j.get("textures", []), index)
            if not uses:
                (say if o.textured else note)("a surface has a material with no texture, or none")
            sets = {c for _, c in uses} | ({0} if o.need_uv else set())
            uvs = []
            for c in sets:
                if f"TEXCOORD_{c}" not in attributes:
                    say(f"a surface that needs UVs has no TEXCOORD_{c}")
                else:
                    uvs.append(m.read(attributes[f"TEXCOORD_{c}"]))
                    if len(uvs[-1]) != len(points):
                        raise Fault("UVs and positions differ in number")
            textured += bool(uvs)
            for tri in triangles(indices, mode):
                total += 1
                if cross(*(placed[v] for v in tri))[1]:
                    flat += 1
                    continue
                if normals:
                    face = cross(*(points[v] for v in tri))[0]
                    mean = [sum(normals[v][k] for v in tri) for k in range(3)]
                    size = math.hypot(*face) * math.hypot(*mean)
                    dot = sum(face[k] * mean[k] for k in range(3))
                    against += size > 0 and dot < AGAINST * size
                collapsed += any(cross(*((*uv[v], 0) for v in tri))[1] for uv in uvs)
            for v in set(indices):
                for k in range(3):
                    low[k], high[k] = min(low[k], placed[v][k]), max(high[k], placed[v][k])

    if not total:
        say("no triangles in the default scene")
    for number, text in ((flat, "with no area"), (against, "facing against their normals")):
        if number:
            (say if number > o.bad_share * total else note)(f"{number} triangles {text}")
    if collapsed and not o.palette_uv and collapsed > 0.01 * total:
        say(f"{collapsed} triangles have collapsed UVs (meant? use --palette-uv)")
    if o.max_tris is not None and total > o.max_tris:
        say(f"{total} triangles, over the budget of {o.max_tris}")

    size = [h - a for a, h in zip(low, high, strict=True)] if total else [0, 0, 0]
    if total and not all(math.isfinite(v) for v in size):
        raise Fault("the size is infinite")
    if total and o.size:

        def near(got):
            pairs = zip(got, o.size, strict=True)
            return all(abs(g - w) <= max(0.002, o.tol * w) for g, w in pairs)

        if not near(size):
            hint = ""
            if all(w > 0 for w in o.size):
                ratio = [g / w for g, w in zip(size, o.size, strict=True)]
                for f in (100, 0.01, 1000, 0.001, 39.37, 0.0254, 3.281, 0.3048):
                    if all(abs(r / f - 1) < 0.02 for r in ratio):
                        hint = f": {f} times, a wrong unit"
            if not hint and any(
                near([size[i] for i in p])
                for p in ((0, 2, 1), (1, 0, 2), (2, 1, 0), (1, 2, 0), (2, 0, 1))
            ):
                hint = ": the right numbers on the wrong axes (Y is up)"
            say(f"size {size[0]:.4g},{size[1]:.4g},{size[2]:.4g} m is not the one asked{hint}")
    if total and o.origin:
        want = [(a + h) / 2 for a, h in zip(low, high, strict=True)]
        if o.origin == "base":
            want[1] = low[1]
        if max(map(abs, want)) > o.origin_tol:
            say(
                f"the origin is not at the {o.origin}: that point is at "
                f"{want[0]:.4g},{want[1]:.4g},{want[2]:.4g}"
            )

    sizes, memory = check_pictures(m, o, say, note)
    if o.max_texture_mb is not None and memory > o.max_texture_mb:
        say(f"textures take {memory:.1f} MB, over {o.max_texture_mb}")
    moves = check_animations(m, say)
    if o.animation and not j.get("animations"):
        say("no animation")
    elif o.animation and not moves:
        say("there is an animation but nothing moves in it")
    if o.skin and not any("skin" in j["nodes"][i] and "mesh" in j["nodes"][i] for i in world):
        say("no skin on any mesh")
    for group in ("nodes", "meshes", "materials", "images", "animations"):
        found = [n for i in j.get(group, []) if DEFAULT_NAME.fullmatch(n := i.get("name", ""))]
        if found:
            more = f" and {len(found) - 1} more" if len(found) > 1 else ""
            (say if o.names else note)(f"default name in {group}: {found[0]}{more}")

    counts["size m (x, y up, z)"] = ", ".join(f"{v:.4g}" for v in size)
    counts["geometry"] = f"{total} triangles"
    counts["textures"] = f"{', '.join(sizes) or 'none'}; {memory:.2f} MB on the GPU uncompressed"
    return faults, notes, counts


def metres(text):
    values = [float(v) for v in re.split("[,x]", text)]
    if len(values) != 3 or not all(math.isfinite(v) and v >= 0 for v in values):
        raise ValueError(text)
    return values


def main(argv=None):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("file")
    p.add_argument("--size", type=metres, help="width,height,depth in metres, Y up")
    p.add_argument("--tol", type=float, default=0.01, help="part of the size that may differ")
    p.add_argument("--origin", choices=("base", "centre"))
    p.add_argument("--origin-tol", type=float, default=0.005, help="metres")
    p.add_argument(
        "--bad-share",
        type=float,
        default=0.005,
        help="part of the triangles that may have no area or face against their normals",
    )
    p.add_argument("--max-tris", type=int)
    p.add_argument("--max-texture", type=int, help="pixels of the longer side")
    p.add_argument("--max-texture-mb", type=float)
    for flag in ("pot", "textured", "need-uv", "palette-uv", "animation", "skin", "names"):
        p.add_argument(f"--{flag}", action="store_true")
    o = p.parse_args(argv)
    if not all(0 <= v < math.inf for v in (o.tol, o.origin_tol, o.bad_share)):
        p.error("a tolerance must be 0 or more")
    path = Path(o.file)
    if not path.is_file():
        print(f"{path}: no such file")
        return 2
    try:
        faults, notes, counts = check(path, o)
    except Cannot as error:
        print(f"{path}: {error}")
        return 2
    except OSError as error:
        print(f"{path}: cannot be read ({error.strerror})")
        return 2
    except Fault as error:
        print(f"FAULT {error}")
        return 1
    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        AttributeError,
        OverflowError,
        RecursionError,
        ZeroDivisionError,
        struct.error,
    ) as error:
        print(f"FAULT broken file ({type(error).__name__}: {str(error)[:100]})")
        return 1
    for key, value in counts.items():
        print(f"{key}: {value}")
    for text in notes:
        print(f"note: {text}")
    for text, number in faults.items():
        print(f"FAULT {text}" + (f" ({number} times)" if number > 1 else ""))
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
