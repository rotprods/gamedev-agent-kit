#!/usr/bin/env python3
"""Check one exported texture. Needs numpy and Pillow. PNG, TGA or JPG; not EXR.

  check_texture.py T_Wall_ORM.png --kind orm --size 2048 --tile --from G=rough.png
  check_texture.py T_Wall_N.png --kind normal --height height.png --green up
  check_texture.py hero_sheet.png --kind colour --cells 8x4 --margin 2
  check_texture.py --self-test

Exit code 0: every check passed. 1: a check failed. 2: wrong usage or unreadable file.
"""

import argparse
import os
import struct
import sys
import tempfile

import numpy as np
from PIL import Image

NAMES = "RGBA"
STEP = 1.5 / 255  # differences up to one 8 bit level count as equal


def load(path):
    """Pixels as floats from 0 to 1, shape (height, width, channels)."""
    im = Image.open(path)
    if im.mode == "P":
        im = im.convert("RGBA")
    a = np.asarray(im)
    top = 65535.0 if im.mode.startswith("I") else 1.0 if im.mode == "1" else 255.0
    a = a.astype(np.float64) / top
    return a[:, :, None] if a.ndim == 2 else a


def declared_space(path):
    """What the file says about its colour space: 'sRGB', 'gamma 1.00000', 'ICC' or None."""
    with open(path, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            with Image.open(path) as im:
                return "ICC" if im.info.get("icc_profile") else None
        found = None
        while True:
            head = f.read(8)
            if len(head) < 8:
                return found
            length, kind = struct.unpack(">I4s", head)
            data = f.read(length)
            f.read(4)
            if kind == b"sRGB":
                return "sRGB"
            if kind == b"iCCP":
                return "ICC"
            if kind == b"gAMA":
                found = "gamma %.5f" % (struct.unpack(">I", data)[0] / 100000)
            if kind == b"IDAT":
                return found


def seam(a, axis):
    """Step across the wrapped border; inside, the largest step and the 90th percentile."""
    b = np.moveaxis(a, axis, 0)
    inside = np.abs(np.diff(b, axis=0)).mean(axis=(1, 2))
    return np.abs(b[0] - b[-1]).mean(), inside.max(), np.percentile(inside, 90)


def check(o):
    a = load(o.file)
    h, w, n = a.shape
    bad, notes = [], [f"{w} x {h}, {n} channel(s)"]

    if o.size:
        want = [int(v) for v in o.size.lower().split("x")]
        if [w, h] != (want * 2)[:2]:
            bad.append(f"size is {w}x{h}, wanted {o.size}")
    if o.pot and (w & (w - 1) or h & (h - 1)):
        bad.append("a side is not a power of two")

    need = (
        o.channels
        or {
            "colour": (3, 4),
            "normal": (3, 4),
            "orm": (3, 4),
            "unity-mask": (4,),
            "data": (1, 2, 3, 4),
        }[o.kind]
    )
    if n not in ((need,) if isinstance(need, int) else need):
        bad.append(f"has {n} channels, wanted {need}")
        return bad, notes

    space = declared_space(o.file)
    notes.append("colour space declared in the file: %s" % (space or "none"))
    data = o.kind != "colour"
    if data and space in ("sRGB", "ICC", "gamma 0.45455"):
        bad.append(f"data map is tagged {space}; an importer may decode it as colour")
    meta = o.file + ".meta"
    if os.path.exists(meta):
        text = open(meta, encoding="utf-8", errors="replace").read()
        want = f"sRGBTexture: {0 if data else 1}"
        if "sRGBTexture:" in text and want not in text:
            bad.append(f"the Unity .meta file does not say '{want}'")

    flat = [NAMES[i] for i in range(n) if np.ptp(a[:, :, i]) <= STEP]
    notes += [f"{NAMES[i]} min {a[:, :, i].min():.3f} max {a[:, :, i].max():.3f}" for i in range(n)]
    allowed = set(o.flat.upper()) | ({"A"} if n == 4 and o.kind != "unity-mask" else set())
    if o.kind == "colour":
        if n >= 3 and {"R", "G", "B"} <= set(flat):
            bad.append("the picture is one flat colour")
        elif n < 3 and "R" in flat:
            bad.append("the picture is one flat value")
        if n == 4 and a[:, :, 3].max() == 0:
            bad.append("every pixel is transparent")
    else:
        for c in flat:
            if c not in allowed and not (o.kind == "normal" and c == "B"):
                bad.append(f"channel {c} is flat (pass --flat {c} if that is meant)")

    if o.tile:
        for axis, name in ((1, "left/right"), (0, "top/bottom")):
            for c in range(n):
                edge, inside, usual = seam(a[:, :, c : c + 1], axis)
                notes.append(
                    f"seam {name} {NAMES[c]}: {edge:.4f}, "
                    f"inside: largest {inside:.4f}, usual {usual:.4f}"
                )
                if edge > 1.2 * inside + STEP:
                    bad.append(f"visible seam {name} when tiled, channel {NAMES[c]}")
                elif edge > 3 * usual + STEP and not o.line_at_edge:
                    bad.append(
                        f"a seam or a drawn line at the {name} border, channel {NAMES[c]}: "
                        "look at it repeated, and pass --line-at-edge if the line is meant"
                    )

    if o.kind == "normal":
        v = a[:, :, :3] * 2 - 1
        length = np.linalg.norm(v, axis=2)
        off = np.mean(np.abs(length - 1) > 0.1)
        notes.append("vectors more than 0.1 away from length 1: %.2f %%" % (100 * off))
        if off > 0.01:
            bad.append("not a unit normal map (wrong file, or gamma applied)")
        if np.mean(v[:, :, 2] < 0) > 0.001:
            bad.append("normals point into the surface (blue below 0.5)")
    if o.height:
        z = load(o.height)[:, :, 0]
        if z.shape != (h, w):
            bad.append("the height map has another size")
        else:
            down = np.gradient(z, axis=0)  # change of height going down the image
            g = a[:, :, 1]
            if down.std() < 1e-6 or g.std() < 1e-6:
                bad.append("cannot tell the green direction: height or green is flat")
            else:
                r = np.corrcoef(down.ravel(), g.ravel())[0, 1]
                way = "up" if r > 0.3 else "down" if r < -0.3 else "unknown"
                notes.append(
                    f"green points {way} (correlation {r:.2f}; up is OpenGL, down is DirectX)"
                )
                if o.green and way != o.green:
                    bad.append(f"green points {way}, wanted {o.green}")

    for item in o.source or []:
        channel, _, path = item.partition("=")
        invert = path.startswith("1-")
        src = load(path[2:] if invert else path)[:, :, 0]
        i = NAMES.index(channel.upper())
        if i >= n or src.shape != (h, w):
            bad.append(f"cannot compare channel {channel} with {path}")
            continue
        apart = np.abs(a[:, :, i] - (1 - src if invert else src))
        diff, far = apart.mean(), np.mean(apart > 0.1)
        notes.append(
            f"channel {channel} against {path}: mean difference {diff:.4f}, "
            f"{100 * far:.2f} % of the pixels far off"
        )
        if diff > 2 / 255 or far > 0.001:
            bad.append(f"channel {channel} does not hold {path}")

    if o.cells:
        cols, rows = (int(v) for v in o.cells.lower().split("x"))
        if min(cols, rows) < 1:
            raise ValueError("--cells needs at least 1x1")
        if n != 4:
            bad.append("--cells needs an alpha channel")
        elif w % cols or h % rows:
            bad.append(f"the sheet does not divide into {o.cells} cells")
        else:
            cw, ch, m = w // cols, h // rows, o.margin
            x, y = np.arange(w) % cw, np.arange(h) % ch
            edge = ((x < m) | (x >= cw - m))[None, :] | ((y < m) | (y >= ch - m))[:, None]
            touching = int(np.count_nonzero(a[:, :, 3][edge] > 0))
            if touching:
                bad.append(f"{touching} pixels inside the {m} px margin of a cell are not empty")
    return bad, notes


def parser():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("file", nargs="?")
    p.add_argument(
        "--kind", choices=["colour", "normal", "orm", "unity-mask", "data"], default="colour"
    )
    p.add_argument("--size", help="N or WxH")
    p.add_argument("--pot", action="store_true", help="sides must be powers of two")
    p.add_argument("--channels", type=int)
    p.add_argument("--flat", default="", help="channels that may be flat, for example B or AB")
    p.add_argument("--tile", action="store_true", help="the texture must repeat without a seam")
    p.add_argument(
        "--line-at-edge",
        action="store_true",
        help="with --tile: a joint or a line is drawn on the border on purpose",
    )
    p.add_argument("--height", help="height map, white is high: find the green direction")
    p.add_argument("--green", choices=["up", "down"], help="needs --height")
    p.add_argument(
        "--from",
        dest="source",
        action="append",
        metavar="C=FILE",
        help="channel C must equal the grey file; C=1-FILE for its inverse",
    )
    p.add_argument("--cells", help="COLSxROWS of a grid sprite sheet")
    p.add_argument("--margin", type=int, default=2, help="empty pixels at each cell edge")
    p.add_argument("--self-test", action="store_true")
    return p


def self_test():
    n, failed = 128, []
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        y, x = np.mgrid[0:n, 0:n] / n * 2 * np.pi

        def save(name, a, **kw):
            Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5)).save(name, **kw)

        height = 0.5 + 0.25 * np.sin(2 * x) * np.cos(3 * y)
        rough, metal = 0.5 + 0.3 * np.sin(x), (np.cos(y) > 0) * 1.0
        ao = 0.8 + 0.2 * np.cos(x + y)
        orm = np.dstack([ao, rough, metal])
        save("height.png", height)
        save("rough.png", rough)
        save("metal.png", metal)
        save("orm.png", orm)
        save("swapped.png", orm[:, :, ::-1])
        save("flat.png", orm * 0 + 0.5)
        ramp = np.tile(np.linspace(0, 1, n), (n, 1))
        save("ramp.png", np.dstack([ramp] * 3))
        from PIL import PngImagePlugin

        info = PngImagePlugin.PngInfo()
        info.add(b"sRGB", b"\x00")
        save("tagged.png", orm, pnginfo=info)
        save("meta.png", orm)
        with open("meta.png.meta", "w") as f:
            f.write("  sRGBTexture: 1\n")

        z = height * 12
        dy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / 2  # round the border, so that it tiles
        dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2
        v = np.dstack([-dx, dy, np.ones_like(dx)])  # OpenGL: green up
        v /= np.linalg.norm(v, axis=2, keepdims=True)
        save("gl.png", v * 0.5 + 0.5)
        save("dx.png", v * [1, -1, 1] * 0.5 + 0.5)
        save("gamma.png", (v * 0.5 + 0.5) ** (1 / 2.2))

        sheet = np.zeros((64, 128, 4))
        for i in range(2):
            sheet[8:56, 64 * i + 8 : 64 * i + 56] = 1
        save("sheet.png", sheet)
        sheet[:, 63:65] = 1
        save("bleeding.png", sheet)
        save("clear.png", np.dstack([rough, metal, ao, ao * 0]))
        save("one_seam.png", np.dstack([ao, ramp, metal]))
        info = PngImagePlugin.PngInfo()
        info.add(b"gAMA", (45455).to_bytes(4, "big"))
        save("gamma_tag.png", orm, pnginfo=info)

        # Planks: strong grooves inside hide a seam from a test that looks at the largest step only.
        planks = np.tile(np.linspace(0.3, 0.7, n), (n, 1))
        planks[:, 40:43] = planks[:, 90:93] = 0
        save("planks.png", np.dstack([planks] * 3))
        joint = np.full((n, n), 0.6) + 0.05 * np.sin(4 * x)
        joint[:, 0:3] = joint[:, 64:67] = 0.1
        save("joint.png", np.dstack([joint] * 3))
        rivets = np.zeros((n, n))
        rivets[20:26, 20:26] = 1
        save("rivets.png", rivets)
        save("moved.png", np.dstack([ao, rough, np.roll(rivets, 40, 1)]))
        save("rivets_orm.png", np.dstack([ao, rough, rivets]))

        cases = [
            ("planks.png --tile", False),
            ("joint.png --tile", False),
            ("joint.png --tile --line-at-edge", True),
            ("moved.png --kind orm --from B=rivets.png", False),
            ("rivets_orm.png --kind orm --from B=rivets.png", True),
            (
                "orm.png --kind orm --size 128 --pot --tile --from G=rough.png --from B=metal.png",
                True,
            ),
            ("orm.png --kind orm --size 256", False),
            ("swapped.png --kind orm --from B=metal.png", False),
            ("orm.png --kind unity-mask", False),
            ("flat.png --kind orm", False),
            ("flat.png --kind colour", False),
            ("ramp.png --kind colour --tile", False),
            ("tagged.png --kind orm", False),
            ("meta.png --kind orm", False),
            ("gl.png --kind normal --tile --height height.png --green up", True),
            ("dx.png --kind normal --height height.png --green up", False),
            ("dx.png --kind normal --height height.png --green down", True),
            ("gamma.png --kind normal", False),
            ("sheet.png --cells 2x1 --margin 4", True),
            ("bleeding.png --cells 2x1 --margin 4", False),
            ("clear.png --kind colour", False),
            ("one_seam.png --kind orm --tile", False),
            ("gamma_tag.png --kind orm", False),
        ]
        for line, want in cases:
            bad, _ = check(parser().parse_args(line.split()))
            ok = (not bad) == want
            print("{}  {}  {}".format("ok " if ok else "BAD", line, "; ".join(bad)))
            if not ok:
                failed.append(line)
        os.chdir(os.path.dirname(tmp))
    print(f"{len(cases) - len(failed)} of {len(cases)} cases behaved as expected")
    return 1 if failed else 0


def main(argv=None):
    p = parser()
    o = p.parse_args(argv)
    if o.self_test:
        return self_test()
    if not o.file:
        p.error("give a file or --self-test")
    if o.green and not o.height:
        p.error("--green needs --height")
    try:
        bad, notes = check(o)
    except (OSError, ValueError, Image.DecompressionBombError) as e:
        print(f"error: {e}")
        return 2
    for line in notes:
        print("  " + line)
    for line in bad:
        print("FAIL " + line)
    print("{} {}".format("FAILED" if bad else "PASS", o.file))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
