#!/usr/bin/env python3
"""Say which kind of grain a texture has, alone or against a real one. Needs numpy and Pillow.

  check_grain.py T_Wall_BC.png
  check_grain.py T_Wall_BC.png --rough T_Wall_ORM.png:G --normal T_Wall_N.png
  check_grain.py T_Wall_BC.png --reference scan.jpg --json

It measures contrast per octave (differences of Gaussian blurs from 0.6 to 77 texels, up to eight
sizes and fewer under 922 pixels; the median over tiles, without tiles of one value) of CIE L*,
and of roughness and normal x, y (both x100); kurtosis of each band; the share of 5x5 squares that
are one value; and, for colour, the change across the hue and the correlation of R, G and B.

It fails (colour or grey picture only): flat (no grain); plain noise (every octave half the one
before); ends only (fine and large contrast with a gap between, "clouds with salt"); blobs (large
tone with no fine grain, or flat patches); soft (blurred by 2 pixels or more, or
enlarged 3 times or more; twice is mostly missed); rainbow noise; with --reference, a band with
less than half or more than twice the contrast. Roughness and normal fail only against a reference.

It does NOT check: that the texture looks right; that large blotches have a cause (camouflage with
grain on it passes); tiling, size or channels (check_texture.py does); masks, painted atlases or
flat stylised art, which can fail here rightly and still be what you want. Clean car paint and gloss
plastic are flat on purpose: give --smooth. An atlas with padding can pass on the edges of its
islands alone: crop one island and check that. Sizes are in texels, so a reference must have about the same texels per metre. The limits come from 20 real colour
textures and from fills made by formula. Of 15 scanned materials and 8 photographs that
it had not seen, none failed. A picture that is mostly one colour gets a note:
that colour is taken for padding. The set is small, so look at the picture before you act.

Exit code 0: no fault. 1: a fault. 2: cannot check (unreadable, under 128 px, sizes differ).
"""

import argparse
import json
import sys

import numpy as np
from PIL import Image

SIGMAS = [0.6 * 2**k for k in range(8)]  # 0.6 to 77 texels


def gauss(a, sigma):
    r = max(1, int(3 * sigma + 0.5))
    x = np.arange(-r, r + 1)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k = (k / k.sum()).astype(np.float32)
    for axis in (0, 1):
        pad = [(r, r) if i == axis else (0, 0) for i in (0, 1)]
        p = np.moveaxis(np.pad(a, pad, "symmetric"), axis, 0)
        n = a.shape[axis]
        out = p[r : r + n] * k[r]
        for i in range(1, r + 1):
            out += (p[r - i : r - i + n] + p[r + i : r + i + n]) * k[r + i]
        a = np.moveaxis(out, 0, axis)
    return a


def pyramid(a):
    """Yield (band, texels per pixel, sigma): differences of blurs one octave apart."""
    cur = np.ascontiguousarray(a, np.float32)
    step, have = 1, 0.0
    for s in SIGMAS:
        if s > min(a.shape) / 12:
            return
        if have / step >= 2:
            cur, step = cur[::2, ::2], step * 2
        nxt = gauss(cur, np.sqrt(s * s - have * have) / step)
        yield cur - nxt, step, s
        cur, have = nxt, s


def tiles(a, side):
    h, w = (max(1, n // side) for n in a.shape)
    th, tw = min(side, a.shape[0]), min(side, a.shape[1])
    return a[: h * th, : w * tw].reshape(h, th, w, tw).swapaxes(1, 2).reshape(h * w, th * tw)


def alive(a, side):
    """Which tiles of the picture are not one value: padding round an island is left out."""
    t = tiles(a, side)
    return (t.max(1) - t.min(1)) > 0


def octaves(a):
    """Per band: sigma, contrast and kurtosis, each the median over the live tiles."""
    out = []
    a = np.asarray(a, np.float32)
    for band, step, sigma in pyramid(a):
        side = int(max(64, 4 * sigma))
        keep = alive(a, side)
        t = tiles(band, max(1, side // step))
        n = min(len(t), len(keep))
        t = t[:n][keep[:n]].astype(np.float64)
        if not len(t):
            out.append({"sigma": sigma, "std": 0.0, "kurtosis": 0.0})
            continue
        m2 = (t**2).mean(1)
        k = (t**4).mean(1) / np.maximum(m2**2, 1e-30)
        out.append(
            {
                "sigma": sigma,
                "std": float(np.median(np.sqrt(m2))),
                "kurtosis": float(np.median(k[m2 > 1e-10])) if (m2 > 1e-10).any() else 0.0,
            }
        )
    return out


# Limits. Each lies between the real textures and the bad fills that the comment names.
# L*: a flat fill has 0.00; the weakest real texture has 0.85 in one of its four fine bands.
NO_GRAIN = 0.1
NOISE_STEP = (0.4, 0.6)  # each octave over the one before: white noise 0.46 to 0.50
NOISE_FIRST = (0.45, 0.7)  # second band over first: white noise 0.58, nearest real one 0.86
NOISE_KURTOSIS = 3.6  # Gaussian marks are 3, uniform ones 2.1, two values 1.5
# Finest band, L*: 15 scanned materials 0.11 to 4.5; the same blurred by 4 pixels 0.02 to 0.10.
SOFT = 0.1
SOFT_TONE = 5  # and the strongest band is this many times larger: a clean, even surface is not soft
# Second band over third, lowest: 15 scanned materials 0.76, a sharp photograph of smooth bricks
# with wide joints 0.55. Blurred by 2 or 4 pixels: 0.29 to 0.46 in most. White noise has 0.48 too,
# but its first band is over its second.
FALLS = 0.5
GAP = 0.28  # a band between two stronger ones: clouds with salt 0.14, lowest real 0.42
NO_FINE = 0.025  # second band over strongest: soft blobs 0.012, lowest real (smooth rock) 0.072
PATCHES = 0.7  # share of one-value squares: camouflage 0.84, highest real (painted block) 0.50
ACROSS = 2.0  # change across the hue over change of L*: rainbow 2.75, highest real 1.44
TOGETHER = 0.2  # correlation of R, G, B: independent noise 0.00
REFERENCE = (0.5, 2.0)  # left and right half of 20 real textures gave 0.75 to 1.25


def load(spec):
    """Floats 0 to 255, (h, w) or (h, w, 3). FILE:G takes one channel."""
    path, channel = spec, None
    if len(spec) > 2 and spec[-2] == ":" and spec[-1].upper() in "RGB":
        path, channel = spec[:-2], "RGB".index(spec[-1].upper())
    with Image.open(path) as im:
        if im.mode == "F":
            raise ValueError(f"{path}: a float picture has no fixed range; save it as 8 or 16 bits")
        if im.mode.startswith("I"):
            a = np.asarray(im, np.float32) / 257
        elif im.mode in ("L", "1", "LA"):
            a = np.asarray(im.convert("L"), np.float32)
        else:
            a = np.asarray(im.convert("RGB"), np.float32)
    if channel is not None and a.ndim == 3:
        a = a[:, :, channel]
    if min(a.shape[:2]) < 128:
        raise ValueError(f"{path}: under 128 pixels, too small for the octaves")
    return a


def lab(rgb):
    """CIE L*, a*, b* (D65) of sRGB 0 to 255."""
    table = (np.arange(4096) / 4095).astype(np.float32)
    table = np.where(table <= 0.04045, table / 12.92, ((table + 0.055) / 1.055) ** 2.4)
    r, g, b = (table[(rgb[..., i] * (4095 / 255) + 0.5).astype(np.int16)] for i in range(3))
    xyz = (
        (0.4339 * r + 0.3762 * g + 0.1899 * b),
        (0.2126 * r + 0.7152 * g + 0.0722 * b),
        (0.0177 * r + 0.1095 * g + 0.8729 * b),
    )
    fx, fy, fz = (np.where(v > 0.008856, np.cbrt(v), 7.787 * v + 16 / 116) for v in xyz)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def patches(light):
    """Share of 5x5 squares of one value without the commonest value (padding), and its share."""
    low, high = light, light
    for axis in (0, 1):
        lows = [np.roll(low, s, axis) for s in range(-2, 3)]
        highs = [np.roll(high, s, axis) for s in range(-2, 3)]
        low, high = np.minimum.reduce(lows), np.maximum.reduce(highs)
    one = (high - low) < 0.05
    if not one.any():
        return 0.0, 0.0
    values = np.round(light * 10).astype(np.int32)
    padding = one & (values == np.bincount(values[one] + 1).argmax() - 1)
    rest = light.size - padding.sum()
    share = float((one & ~padding).sum() / rest) if rest > 0.05 * light.size else 1.0
    return share, float(padding.sum() / light.size)


def colour_grain(rgb, light, a, b):
    """Change across the hue over change of L*, and correlation of R, G, B; bands 1.2 to 9.6."""
    stacks = [list(pyramid(c)) for c in (light, a, b, rgb[..., 0], rgb[..., 1], rgb[..., 2])]
    across, together = [], []
    keep_all = alive(light, 64)
    for i in range(1, min(4, len(stacks[0]))):
        step = stacks[0][i][1]
        side = 64 // step
        dl, da, db, *channels = (tiles(s[i][0], side).astype(np.float64) for s in stacks)
        n = min(len(dl), len(keep_all))
        keep = keep_all[:n]
        dl, da, db = dl[:n][keep], da[:n][keep], db[:n][keep]
        ma = tiles(a[::step, ::step], side)[:n][keep].mean(1)
        mb = tiles(b[::step, ::step], side)[:n][keep].mean(1)
        chroma = np.maximum(np.hypot(ma, mb), 1e-9)
        cross = ((db * ma[:, None] - da * mb[:, None]) / chroma[:, None]) ** 2
        light2 = (dl**2).mean(1)
        ok = light2 + cross.mean(1) > 1e-3
        if ok.any():
            across.append(np.median(np.sqrt(cross.mean(1)[ok] / (light2[ok] + 1e-3))))
        channels = [c[:n][keep] for c in channels]
        pairs = []
        for x, y in ((0, 1), (1, 2), (0, 2)):
            p, q = channels[x], channels[y]
            size = np.sqrt((p * p).mean(1) * (q * q).mean(1))
            if (size > 0.25).any():
                pairs.append(np.median((p * q).mean(1)[size > 0.25] / size[size > 0.25]))
        if pairs:
            together.append(np.mean(pairs))
    return {
        "across_hue": round(float(np.mean(across)), 3) if across else 0.0,
        "channel_correlation": round(float(np.mean(together)), 3) if together else 1.0,
    }


def rounded(bands):
    return [{k: round(v, 4) for k, v in band.items()} for band in bands]


def measure(colour, rough=None, normal=None):
    pictures = [load(colour)] + [load(p) if p else None for p in (rough, normal)]
    a, r, n = pictures
    for other in (r, n):
        if other is not None and other.shape[:2] != a.shape[:2]:
            raise ValueError("colour, roughness and normal have different sizes")
    is_colour = a.ndim == 3 and float(np.ptp(a, axis=2).max()) > 4
    if a.ndim == 3 and not is_colour:
        a = a.mean(axis=2)
    if is_colour:
        light, ca, cb = lab(a)
    else:
        light = lab(np.dstack([a] * 3))[0]
    share, padding = (round(v, 3) for v in patches(light))
    out = {"lightness": {"octaves": rounded(octaves(light)), "patches": share, "padding": padding}}
    if is_colour:
        out["colour"] = colour_grain(a, light, ca, cb)
    if r is not None:
        r = r if r.ndim == 2 else r.mean(axis=2)
        out["roughness"] = {"octaves": rounded(octaves(r * (100 / 255)))}
    if n is not None:
        if n.ndim != 3:
            raise ValueError(f"{normal}: a normal map needs three channels")
        x, y = (octaves(n[..., i] * (200 / 255)) for i in (0, 1))
        both = [
            {
                "sigma": p["sigma"],
                "std": float(np.hypot(p["std"], q["std"]) / np.sqrt(2)),
                "kurtosis": (p["kurtosis"] + q["kurtosis"]) / 2,
            }
            for p, q in zip(x, y)
        ]
        out["normal"] = {"octaves": rounded(both)}
    return out


def judge(m, smooth=False):
    """Faults and notes, each {"code", "text"}."""
    faults, notes = [], []

    def add(to, code, text):
        to.append({"code": code, "text": text})

    s = [b["std"] for b in m["lightness"]["octaves"]]
    k = m["lightness"]["octaves"][0]["kurtosis"]
    top = max(s)
    if top < NO_GRAIN:
        add(notes if smooth else faults, "flat", "flat: no grain at any size")
    else:
        steps = [s[i + 1] / max(s[i], 1e-9) for i in range(4)]
        if (
            NOISE_FIRST[0] <= steps[0] <= NOISE_FIRST[1]
            and all(NOISE_STEP[0] <= v <= NOISE_STEP[1] for v in steps[1:])
            and k <= NOISE_KURTOSIS
        ):
            add(faults, "plain_noise", "plain noise: each octave is half the one before")
        gaps = [s[i] / max(min(max(s[:i]), max(s[i + 1 :])), 1e-9) for i in range(1, len(s) - 1)]
        if min(gaps) < GAP and min(s[0], max(s[-3:])) > 5 * NO_GRAIN:
            add(
                faults,
                "ends_only",
                "energy only at both ends (clouds with salt): the middle octaves "
                f"have {min(gaps):.2f} of the contrast on either side",
            )
        if s[1] < NO_FINE * top:
            add(faults, "blobs", "large soft blotches with no fine grain")
        elif (s[0] < SOFT and top > SOFT_TONE * s[0]) or (s[0] < s[1] < FALLS * s[2]):
            add(
                faults,
                "soft",
                "soft: tone, but no detail at the size of a pixel (blurred or enlarged)",
            )
        elif m["lightness"]["patches"] > PATCHES:
            add(
                faults,
                "blobs",
                "patches of one value with hard edges (camouflage, or a flat painted "
                f"picture): {100 * m['lightness']['patches']:.0f} % of it has no grain",
            )
        if m["lightness"]["padding"] > 0.5:
            add(
                notes,
                "mostly_one_colour",
                f"{100 * m['lightness']['padding']:.0f} % of the picture is one colour, read as "
                "padding and not judged",
            )
        middle = float(np.median(s[:-2]))
        if max(s[-2:]) > 3 * middle:
            add(
                notes,
                "large_tone",
                "large tone is far stronger than the grain: make sure a shape causes it "
                "(rock and tiles do this too)",
            )
        if k < 3.6:
            add(
                notes,
                "even_marks",
                f"the finest marks are even (kurtosis {k:.1f}, noise is 3); real sand "
                "and grass are too",
            )
    colour = m.get("colour")
    if colour and top >= NO_GRAIN:
        if colour["across_hue"] > ACROSS and colour["channel_correlation"] < TOGETHER:
            add(
                faults, "rainbow", "rainbow noise: the channels change on their own, across the hue"
            )
        elif colour["across_hue"] > 1 or colour["channel_correlation"] < 0.5:
            add(
                notes, "hue", "the colour changes much across its own hue: look for coloured specks"
            )
    for name in ("roughness", "normal"):
        if name in m and max(b["std"] for b in m[name]["octaves"]) < 0.1:
            add(notes, "flat_" + name, f"{name} has no grain (a new, clean surface can be so)")
    return faults, notes


def compare(m, ref):
    """Per map and octave: this, the reference, and this over the reference."""
    out, faults = {}, []
    for name, floor in (("lightness", 0.3), ("roughness", 0.3), ("normal", 0.3)):
        if name not in m or name not in ref:
            continue
        rows = [
            {
                "sigma": p["sigma"],
                "std": p["std"],
                "reference": q["std"],
                "ratio": round(p["std"] / max(q["std"], 1e-3), 3)
                if max(p["std"], q["std"]) > 1e-3
                else None,
            }
            for p, q in zip(m[name]["octaves"], ref[name]["octaves"])
        ]
        out[name] = rows
        low, high = REFERENCE
        for word, far in (
            ("less", lambda r: r["ratio"] < low),
            ("more", lambda r: r["ratio"] > high),
        ):
            sizes = [
                f"{r['sigma']:g}"
                for r in rows
                if r["ratio"] is not None and max(r["std"], r["reference"]) > floor and far(r)
            ]
            if sizes:
                faults.append(
                    {
                        "code": "against_reference",
                        "text": f"{name}: much {word} contrast than the "
                        f"reference at {', '.join(sizes)} texels",
                    }
                )
    return out, faults


def table(out):
    for name in ("lightness", "roughness", "normal"):
        if name not in out:
            continue
        rows = out[name]["octaves"]
        print(f"{name} (texels: contrast, kurtosis)")
        print(
            "  " + "  ".join(f"{r['sigma']:g}: {r['std']:.2f}, {r['kurtosis']:.1f}" for r in rows)
        )
    for name, rows in out.get("compare", {}).items():
        print(f"{name} over reference (texels: ratio)")
        print("  " + "  ".join(f"{r['sigma']:g}: {r['ratio']}" for r in rows))


def main(argv=None):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("file", help="colour or grey picture")
    p.add_argument("--rough", help="grey file, or FILE:G for one channel")
    p.add_argument("--normal")
    p.add_argument("--reference", help="a real texture of the same material")
    p.add_argument("--reference-rough")
    p.add_argument("--reference-normal")
    p.add_argument("--smooth", action="store_true", help="flat is a note, not a fault")
    p.add_argument("--json", action="store_true")
    o = p.parse_args(argv)
    try:
        if (o.reference_rough or o.reference_normal) and not o.reference:
            raise ValueError("--reference-rough and --reference-normal need --reference")
        if (o.reference_rough and not o.rough) or (o.reference_normal and not o.normal):
            raise ValueError("--reference-rough needs --rough, and --reference-normal --normal")
        out = measure(o.file, o.rough, o.normal)
        ref = o.reference and measure(o.reference, o.reference_rough, o.reference_normal)
    except (OSError, ValueError, SyntaxError, MemoryError, Image.DecompressionBombError) as e:
        print(json.dumps({"error": str(e)}) if o.json else f"error: {e}")
        return 2
    faults, notes = judge(out, o.smooth)
    if ref:
        out["compare"], more = compare(out, ref)
        faults += more
    out["faults"], out["notes"] = faults, notes
    if o.json:
        print(json.dumps(out))
    else:
        table(out)
        for n in notes:
            print("note " + n["text"])
        for f in faults:
            print("FAIL " + f["text"])
        print("{} {}".format("FAILED" if faults else "PASS", o.file))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
