"""The gate for an exported glTF file: each test plants one fault, or a good file that looks bad."""

import importlib.util
import json
import math
import os
import struct
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = Path(
    os.environ.get("KIT_DRAFT")
    or ROOT / ".claude/skills/game-asset-conventions/scripts/check_glb.py"
)
spec = importlib.util.spec_from_file_location("check_glb", SCRIPT)
cg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cg)

FLOAT, U8, U16 = 5126, 5121, 5123
KINDS = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}
PACK = {FLOAT: "f", U8: "B", U16: "H"}


def png(w=4, h=4):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    rows = b"".join(b"\0" + bytes(3 * w) for _ in range(h))
    head = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    end = chunk(b"IEND", b"")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + end


class Model:
    """A box of 1 x 2 x 0.5 m that stands on the origin, with one textured material."""

    def __init__(self):
        self.blob = bytearray()
        self.j = {
            "asset": {"version": "2.0"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "SM_Box_01", "mesh": 0}],
            "bufferViews": [],
            "accessors": [],
        }
        pos, nor, uv, idx = [], [], [], []
        for axis in range(3):
            for sign in (-1, 1):
                u, v = (axis + 1) % 3, (axis + 2) % 3
                base = len(pos)
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0.0] * 3
                    p[axis] = (sign + 1) / 2
                    p[u], p[v] = a, b
                    pos.append([(p[0] - 0.5) * 1, p[1] * 2, (p[2] - 0.5) * 0.5])
                    n = [0.0] * 3
                    n[axis] = float(sign)
                    nor.append(n)
                    uv.append([float(a), float(b)])
                order = (0, 1, 2, 0, 2, 3) if sign > 0 else (0, 2, 1, 0, 3, 2)
                idx += [base + i for i in order]
        self.pos, self.nor, self.uv, self.idx = pos, nor, uv, idx

    def view(self, data):
        self.blob += bytes(-len(self.blob) % 4)
        self.j["bufferViews"].append(
            {"buffer": 0, "byteOffset": len(self.blob), "byteLength": len(data)}
        )
        self.blob += data
        return len(self.j["bufferViews"]) - 1

    def acc(self, rows, comp=FLOAT, **extra):
        rows = [r if isinstance(r, list) else [r] for r in rows]
        flat = [x for r in rows for x in r]
        view = self.view(struct.pack(f"<{len(flat)}{PACK[comp]}", *flat))
        self.j["accessors"].append(
            {
                "bufferView": view,
                "componentType": comp,
                "count": len(rows),
                "type": KINDS[len(rows[0])],
                **extra,
            }
        )
        return len(self.j["accessors"]) - 1

    def build(self, image=None):
        prim = {
            "attributes": {
                "POSITION": self.acc(self.pos),
                "NORMAL": self.acc(self.nor),
                "TEXCOORD_0": self.acc(self.uv),
            },
            "indices": self.acc(self.idx, U16),
            "material": 0,
        }
        self.j["meshes"] = [{"name": "SM_Box_01", "primitives": [prim]}]
        self.j["materials"] = [
            {"name": "M_Box", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}
        ]
        self.j["textures"] = [{"source": 0}]
        self.j["images"] = [
            {
                "name": "T_Box_BC",
                "mimeType": "image/png",
                "bufferView": self.view(png() if image is None else image),
            }
        ]
        return self

    def prim(self):
        return self.j["meshes"][0]["primitives"][0]

    def glb(self, path):
        blob = bytes(self.blob) + bytes(-len(self.blob) % 4)
        self.j["buffers"] = [{"byteLength": len(blob)}]
        text = json.dumps(self.j).encode()
        text += b" " * (-len(text) % 4)
        total = 12 + 8 + len(text) + 8 + len(blob)
        path.write_bytes(
            struct.pack("<4sII", b"glTF", 2, total)
            + struct.pack("<I4s", len(text), b"JSON")
            + text
            + struct.pack("<I4s", len(blob), b"BIN\0")
            + blob
        )
        return str(path)


def run(capsys, path, *args):
    code = cg.main([path, *args])
    return code, capsys.readouterr().out.lower()


def test_a_good_box_passes(tmp_path, capsys):
    f = Model().build().glb(tmp_path / "a.glb")
    code, out = run(
        capsys,
        f,
        "--size",
        "1,2,0.5",
        "--origin",
        "base",
        "--max-tris",
        "12",
        "--textured",
        "--pot",
    )
    assert code == 0, out
    assert "12 triangles" in out and "4x4" in out


def test_the_same_box_as_gltf_with_files_beside_it(tmp_path, capsys):
    m = Model().build(b"x")
    m.j["images"] = [{"uri": "T%20a.png"}]
    m.j["buffers"] = [{"byteLength": len(m.blob), "uri": "a.bin"}]
    (tmp_path / "a.bin").write_bytes(bytes(m.blob))
    (tmp_path / "T a.png").write_bytes(png())
    f = tmp_path / "a.gltf"
    f.write_text(json.dumps(m.j))
    code, out = run(capsys, str(f), "--size", "1,2,0.5")
    assert code == 0, out
    (tmp_path / "T a.png").unlink()
    code, out = run(capsys, str(f))
    assert code == 1 and "image" in out


@pytest.mark.parametrize(
    ("args", "word"),
    [
        (("--size", "1,0.5,2"), "axes"),
        (("--size", "100,200,50"), "unit"),
        (("--size", "1,2,0.6"), "size"),
        (("--origin", "centre"), "origin"),
        (("--max-tris", "11"), "budget"),
        (("--max-texture", "2"), "larger"),
        (("--animation",), "no animation"),
        (("--skin",), "no skin"),
    ],
)
def test_what_was_asked_and_is_not_there(tmp_path, capsys, args, word):
    code, out = run(capsys, Model().build().glb(tmp_path / "a.glb"), *args)
    assert code == 1 and word in out, out


def plant(m, fault):
    if fault == "nan":
        m.pos[0][0] = math.nan
    elif fault == "flat":
        m.idx += [0, 0, 1]
    elif fault == "flipped":
        m.idx[0], m.idx[1] = m.idx[1], m.idx[0]
    elif fault == "no uv":
        m.build()
        del m.prim()["attributes"]["TEXCOORD_0"]
        return m
    elif fault == "collapsed uv":
        m.uv[:] = [[0.5, 0.5]] * len(m.uv)
    elif fault == "index":
        m.idx[0] = 999
    elif fault == "cut image":
        return m.build(png()[:20])
    m.build()
    node, prim = m.j["nodes"][0], m.prim()
    if fault == "moved":
        node["translation"] = [0, 0.02, 0]
    elif fault == "default name":
        node["name"] = "Cube.001"
    elif fault == "long view":
        m.j["bufferViews"][0]["byteLength"] = 10**6
    elif fault == "short view":
        m.j["accessors"][0]["count"] = 25
    elif fault == "huge":
        m.j["accessors"][0] = {"componentType": FLOAT, "count": 10**12, "type": "VEC3"}
    elif fault == "cycle":
        node["children"] = [0]
    elif fault == "no texture":
        m.j["materials"][0] = {"name": "M_Box"}
    elif fault == "bad source":
        m.j["textures"][0]["source"] = 4
    elif fault == "wrong type":
        prim["attributes"] = "POSITION"
    elif fault == "nan node":
        node["scale"] = [1, float("nan"), 1]
    elif fault == "zero scale":
        node["scale"] = [1, 0, 1]
    elif fault == "bad turn":
        node["rotation"] = [0, 0, 0, 50]
    elif fault == "empty":
        m.j["scenes"][0]["nodes"] = []
    return m


@pytest.mark.parametrize(
    ("fault", "word"),
    [
        ("nan", "nan"),
        ("flat", "no area"),
        ("flipped", "against"),
        ("no uv", "uv"),
        ("collapsed uv", "uv"),
        ("index", "index"),
        ("cut image", "image"),
        ("moved", "origin"),
        ("default name", "default name"),
        ("long view", "buffer"),
        ("short view", "accessor"),
        ("huge", "accessor"),
        ("cycle", "cycle"),
        ("no texture", "no texture"),
        ("bad source", "image"),
        ("wrong type", "broken"),
        ("nan node", "nan"),
        ("zero scale", "no area"),
        ("bad turn", "quaternion"),
        ("empty", "no triangles"),
    ],
)
def test_each_planted_fault_is_refused(tmp_path, capsys, fault, word):
    m = plant(Model(), fault)
    if "meshes" not in m.j:
        m.build()
    code, out = run(capsys, m.glb(tmp_path / "a.glb"), "--origin", "base", "--textured", "--names")
    assert code == 1 and word in out, out


@pytest.mark.parametrize("cut", [0, 3, 11, 30, -1, -40])
def test_a_cut_file_is_refused(tmp_path, capsys, cut):
    f = Path(Model().build().glb(tmp_path / "a.glb"))
    f.write_bytes(f.read_bytes()[:cut])
    assert run(capsys, str(f))[0] == 1


@pytest.mark.parametrize("text", ["", "[]", "{}", '{"asset": 3}', "[" * 100000, "\xff"])
def test_noise_is_not_a_model(tmp_path, capsys, text):
    f = tmp_path / "a.gltf"
    f.write_text(text, encoding="latin-1")
    assert run(capsys, str(f))[0] == 1


@pytest.mark.parametrize("name", ["KHR_draco_mesh_compression", "EXT_meshopt_compression"])
def test_compressed_data_cannot_be_read(tmp_path, capsys, name):
    m = Model().build()
    m.j["extensionsRequired"] = m.j["extensionsUsed"] = [name]
    code, out = run(capsys, m.glb(tmp_path / "a.glb"))
    assert code == 2 and name.lower() in out and "cannot" in out


def test_wrong_use(tmp_path, capsys):
    assert run(capsys, str(tmp_path / "none.glb"))[0] == 2
    f = Model().build().glb(tmp_path / "a.glb")
    for bad in ("1,2", "a,b,c", "nan,1,1", "-1,1,1"):
        with pytest.raises(SystemExit) as stop:
            cg.main([f, "--size", bad])
        assert stop.value.code == 2


def test_a_mirrored_and_turned_node_is_not_flipped(tmp_path, capsys):
    """A negative scale turns the winding in the engine too, so it is no fault."""
    m = Model().build()
    s = math.sin(math.pi / 4)
    m.j["nodes"][0].update(scale=[-1, 1, 1], rotation=[0, s, 0, s])
    code, out = run(capsys, m.glb(tmp_path / "a.glb"), "--size", "0.5,2,1", "--origin", "base")
    assert code == 0, out


def test_parent_matrix_and_instances_are_applied(tmp_path, capsys):
    m = Model().build()
    m.j["nodes"] = [
        {
            "name": "root",
            "matrix": [2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 1],
            "children": [1, 2],
        },
        {"name": "a", "mesh": 0, "translation": [-1, 0, 0]},
        {"name": "b", "mesh": 0, "translation": [1, 0, 0]},
    ]
    f = m.glb(tmp_path / "a.glb")
    code, out = run(capsys, f, "--size", "6,4,1", "--origin", "base", "--max-tris", "24")
    assert code == 0, out
    assert run(capsys, f, "--max-tris", "23")[0] == 1


def test_stride_sparse_and_normalized_accessors(tmp_path, capsys):
    """Positions interleaved with junk, a corner set by a sparse block, UVs as normalized shorts."""
    m = Model().build()
    true = m.pos[0][:]
    data = b"".join(
        struct.pack("<6f", *([9, 9, 9] if i == 0 else p), 7, 7, 7) for i, p in enumerate(m.pos)
    )
    view = m.view(data)
    m.j["bufferViews"][view]["byteStride"] = 24
    m.j["accessors"][0].update(
        bufferView=view,
        sparse={
            "count": 1,
            "indices": {"bufferView": m.view(struct.pack("<H", 0)), "componentType": U16},
            "values": {"bufferView": m.view(struct.pack("<3f", *true))},
        },
    )
    m.prim()["attributes"]["TEXCOORD_0"] = m.acc(
        [[int(a * 65535), int(b * 65535)] for a, b in m.uv], U16, normalized=True
    )
    code, out = run(capsys, m.glb(tmp_path / "a.glb"), "--size", "1,2,0.5", "--origin", "base")
    assert code == 0, out


def test_a_solid_colour_material_without_uv_is_fine_unless_asked(tmp_path, capsys):
    m = Model().build()
    m.j["materials"] = [{"name": "M_Red"}]
    del m.prim()["attributes"]["TEXCOORD_0"]
    f = m.glb(tmp_path / "a.glb")
    assert run(capsys, f)[0] == 0
    assert run(capsys, f, "--textured")[0] == 1
    assert run(capsys, f, "--need-uv")[0] == 1


def test_palette_uvs_pass_only_when_allowed(tmp_path, capsys):
    m = Model()
    m.uv[:] = [[0.5, 0.5]] * len(m.uv)
    f = m.build().glb(tmp_path / "a.glb")
    assert run(capsys, f)[0] == 1
    assert run(capsys, f, "--palette-uv")[0] == 0


def test_odd_texture_size_is_reported_and_fails_only_when_asked(tmp_path, capsys):
    f = Model().build(png(6, 4)).glb(tmp_path / "a.glb")
    code, out = run(capsys, f)
    assert code == 0 and "power of two" in out
    assert run(capsys, f, "--pot")[0] == 1


def skinned(weights, joint=0, mesh_shift=0.0):
    m = Model()
    m.build()
    attributes = m.prim()["attributes"]
    attributes["JOINTS_0"] = m.acc([[joint, 0, 0, 0]] * 24, U8)
    attributes["WEIGHTS_0"] = m.acc([weights] * 24)
    m.j["nodes"] = [
        {"name": "SK_Guard", "mesh": 0, "skin": 0, "translation": [0, mesh_shift, 0]},
        {"name": "hips"},
    ]
    m.j["scenes"][0]["nodes"] = [0, 1]
    m.j["skins"] = [{"joints": [1]}]
    return m


def test_skin(tmp_path, capsys):
    args = ("--skin", "--origin", "base", "--size", "1,2,0.5")
    good = skinned([1.0, 0, 0, 0], mesh_shift=5.0).glb(tmp_path / "a.glb")
    code, out = run(capsys, good, *args)
    assert code == 0, out  # the node of a skinned mesh is ignored, as glTF says
    for bad, word in (
        (skinned([0.5, 0, 0, 0]), "add to"),
        (skinned([1.0, 0, 0, 0], 3), "joint"),
        (skinned([2.0, -1.0, 0, 0]), "negative"),
    ):
        code, out = run(capsys, bad.glb(tmp_path / "b.glb"), "--skin")
        assert code == 1 and word in out, out


def animated(times, values):
    m = Model().build()
    m.j["animations"] = [
        {
            "name": "Walk",
            "channels": [{"sampler": 0, "target": {"node": 0, "path": "translation"}}],
            "samplers": [{"input": m.acc(times), "output": m.acc(values)}],
        }
    ]
    return m


def test_animation(tmp_path, capsys):
    moving = [[0.0, 0, 0], [1.0, 0, 0]]
    good = animated([0.0, 1.0], moving).glb(tmp_path / "a.glb")
    assert run(capsys, good, "--animation")[0] == 0
    for times, values, word in (
        ([0.0, 1.0], [[0.0, 0, 0]] * 2, "nothing moves"),
        ([1.0, 0.0], moving, "times"),
        ([0.0, 1.0], moving[:1], "values"),
        ([0.0, 1.0], [[math.inf, 0, 0]] * 2, "nan"),
    ):
        f = animated(times, values).glb(tmp_path / "b.glb")
        code, out = run(capsys, f, "--animation")
        assert code == 1 and word in out, out


def test_normals_of_a_deep_crease_are_not_a_flipped_face(tmp_path, capsys):
    """Smooth shading in a fold turns a face a bit from its normals, as on Suzanne."""
    m = Model()
    lean = math.radians(105)
    m.nor[0:4] = [[-math.cos(lean), math.sin(lean), 0.0]] * 4  # face 0 looks to -X
    code, out = run(capsys, m.build().glb(tmp_path / "a.glb"))
    assert code == 0, out


def test_without_normals_the_report_says_that_winding_was_not_checked(tmp_path, capsys):
    m = Model().build()
    del m.prim()["attributes"]["NORMAL"]
    code, out = run(capsys, m.glb(tmp_path / "a.glb"))
    assert code == 0 and "winding" in out, out


def test_a_default_name_alone_is_only_a_note(tmp_path, capsys):
    f = plant(Model(), "default name").glb(tmp_path / "a.glb")
    code, out = run(capsys, f)
    assert code == 0 and "note: default name in nodes: cube.001" in out
    assert run(capsys, f, "--names")[0] == 1


@pytest.mark.parametrize(("fault", "word"), [("flat", "no area"), ("flipped", "against")])
def test_one_bad_triangle_in_many_is_only_a_note(tmp_path, capsys, fault, word):
    """82 published controller models: 14 good ones have a few such triangles, under 0.4 %."""
    m = Model()
    m.idx *= 50
    plant(m, fault)
    f = (m.build() if "meshes" not in m.j else m).glb(tmp_path / "a.glb")
    code, out = run(capsys, f)
    assert code == 0 and "note: 1 triangles" in out and word in out
    assert run(capsys, f, "--bad-share", "0")[0] == 1
