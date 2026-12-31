"""Contrast of white text over a scrolling background: share of glyph pixels under 4.5:1."""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 640, 80


def lum(v):  # v: sRGB 0..1 grey
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def ratio(a, b):
    return (np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05)


def mask(size):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).text(
        (10, 20), "Objective: reach the harbour 0123", font=ImageFont.truetype(FONT, size), fill=255
    )
    return im


def grow(m, px):
    return m.filter(ImageFilter.MaxFilter(2 * px + 1)) if px else m


# background: smooth value noise in sRGB grey, 2048 wide, scrolls 7 px per frame
rng = np.random.default_rng(1)
small = Image.fromarray((rng.random((8, 128)) * 255).astype(np.uint8))
BG = np.asarray(small.resize((2048, H), Image.BICUBIC), float) / 255


def frames():
    for f in range(120):
        yield np.roll(BG, -7 * f, axis=1)[:, :W]


def measure(size=24, outline=0, ring=1, core=0.5, plate=0.0, linear=False):
    """share of core glyph pixels under 4.5:1 against the lightest pixel `ring` px around them."""
    m = mask(size)
    a = np.asarray(m, float) / 255
    o = np.asarray(grow(m, outline), float) / 255
    shares = []
    for bg in frames():
        img = bg
        if plate:
            img = img * (1 - plate) if not linear else None
            if linear:
                l = lum(bg) * (1 - plate)
                img = np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)
        if outline:
            img = img * (1 - o)  # black outline, blended in sRGB
        img = img * (1 - a) + a  # white text
        # lightest non-glyph pixel at Chebyshev distance <= ring ... taken on the ring only
        nonglyph = np.where(a < 0.02, img, np.nan)
        near = np.full_like(img, -1.0)
        for dy in range(-ring, ring + 1):
            for dx in range(-ring, ring + 1):
                if max(abs(dx), abs(dy)) != ring:
                    continue
                s = np.roll(nonglyph, (dy, dx), (0, 1))
                near = np.fmax(near, s)
        sel = (a >= core) & (near >= 0)
        r = ratio(lum(img[sel]), lum(near[sel]))
        shares.append((r < 4.5).mean() * 100)
    s = np.array(shares)
    return f"min {s.min():5.1f}  mean {s.mean():5.1f}  max {s.max():5.1f}"


print("% of glyph pixels under 4.5:1, over 120 frames")
for o in (0, 1, 2, 3):
    print(f"outline {o}px, ring 1: {measure(outline=o)}")
print("same 2px outline, other choices of the meter:")
for ring in (2, 3, 4):
    print(f"  ring {ring}: {measure(outline=2, ring=ring)}")
for core in (0.25, 0.9, 1.0):
    print(f"  ring 1, core >= {core}: {measure(outline=2, core=core)}")
print("no outline, core >= 1.0:", measure(core=1.0))
print("fully covered pixels only (core >= 1.0), no anti-aliased edge pixels:")
print("  outline 1px:", measure(outline=1, core=1.0))
for p, lin in ((0.55, False), (0.70, False), (0.55, True), (0.70, True), (0.83, True)):
    print(
        f"  alpha {p:.2f} {'linear' if lin else 'sRGB'} blend: {measure(plate=p, linear=lin, core=1.0)}"
    )
print("no outline, 48px font:  ", measure(size=48))
print("plate (black, no outline), ring 1:")
for p in (0.3, 0.55, 0.7, 0.83):
    print(f"  alpha {p:.2f} sRGB blend:   {measure(plate=p)}")
    print(f"  alpha {p:.2f} linear blend: {measure(plate=p, linear=True)}")

print("other random backgrounds (seeds 2,3,4), mean share:")
for seed in (2, 3, 4):
    g = np.random.default_rng(seed)
    BG = (
        np.asarray(
            Image.fromarray((g.random((8, 128)) * 255).astype(np.uint8)).resize(
                (2048, H), Image.BICUBIC
            ),
            float,
        )
        / 255
    )
    print(
        f"  seed {seed}: none {measure().split()[3]}  1px {measure(outline=1).split()[3]}  2px {measure(outline=2).split()[3]}"
    )


def min_alpha(linear):
    for a in np.arange(0, 1.0001, 0.001):
        l = 1 - a if linear else lum(np.array(1 - a))
        if ratio(1.0, l) >= 4.5:
            return a


print("smallest black plate alpha for white text on a WHITE background (formula, no pixels):")
print(f"  sRGB blend {min_alpha(False):.3f}   linear blend {min_alpha(True):.3f}")
