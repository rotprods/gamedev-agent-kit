#!/usr/bin/env python3
"""Make tileable grey textures from a seed, and the normal, cavity and ORM maps that go with them.

  make_texture.py noise h.png --kind gradient --size 1024 --cells 8 --octaves 5 --seed 1
  make_texture.py cells d.png --borders b.png --cells 6 --seed 1
  make_texture.py scratches s.png --count 80 --angle 20 --spread 15 --seed 1
  make_texture.py wear w.png --share 0.02 --edges h.png --coverage cover.png --seed 1
  make_texture.py slopeblur mask.png h.png out.png --length-px 12
  make_texture.py normal h.png T_x_N.png --width-m 2 --depth-m 0.02 --green up
  make_texture.py ao h.png ao.png --width-m 2 --depth-m 0.02 --radius-m 0.01
  make_texture.py orm T_x_ORM.png --ao ao.png --rough r.png --metal 0

Height and masks: grey pictures, white is high. --width-m is what one tile covers from left to
right (pixels are square), --depth-m the height from black to white. Green up is OpenGL, down is
DirectX. Needs numpy and Pillow. The same seed and numpy version give the same file.

It does NOT check: that the result looks right; ambient occlusion from rays (ao only darkens
places lower than their surroundings); detail finer than 2 pixels in a normal; that coverage,
follow and edge maps belong to your mesh. Wear has hard edges, and a later blur changes its share.
wear and slopeblur treat their inputs as repeating and do not test it. A few long scratches can
make check_texture.py --tile report a line at the border: look, then pass --line-at-edge.

Exit code 0: written. 1: the height map does not tile (no file written). 2: wrong use or cannot run.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BIGGEST = 8192


class SeamError(Exception):
    pass


def load(path, varied=False):
    """A grey picture as 0 to 1. varied: refuse a flat one, which would do nothing silently."""
    with Image.open(path) as image:
        deep = image.mode.startswith("I")
        if image.mode not in ("L", "RGB", "RGBA") and not deep:
            raise ValueError(f"{path}: mode {image.mode}, give an 8 or 16 bit grey picture")
        a = np.asarray(image).astype(np.float64) / (65535 if deep else 255)
    if a.ndim == 3:
        if np.ptp(a[:, :, :3], axis=2).max() > 2.5 / 255:
            raise ValueError(f"{path}: a colour picture, give a grey one")
        a = a[:, :, 0]
    if min(a.shape) < 4 or max(a.shape) > BIGGEST:
        raise ValueError(f"{path}: each side must be 4 to {BIGGEST} pixels")
    if a.min() < 0 or a.max() > 1:
        raise ValueError(f"{path}: values outside 16 bits")
    if varied and np.ptp(a) == 0:
        raise ValueError(f"{path}: one flat value, it cannot shape anything")
    return a


def same_size(a, b):
    if a.shape != b.shape:
        raise ValueError(f"the pictures have different sizes: {a.shape[::-1]} and {b.shape[::-1]}")
    return b


def save(path, a, bits=8):
    top = 65535 if bits == 16 else 255
    Image.fromarray(
        (np.clip(a, 0, 1) * top + 0.5).astype(np.uint16 if bits == 16 else np.uint8)
    ).save(path)


def stretch(a):
    return (a - a.min()) / max(np.ptp(a), 1e-12)


def noise(shape, cells, octaves, seed, kind="value"):
    """Lattice indices wrap at a whole number of cells, so every octave repeats with the tile."""
    h, w = shape
    if cells < 2 or (cells * h) % w or cells * h // w < 2:
        raise ValueError("--cells must be 2 or more, and give a whole number of 2 or more down")
    if octaves < 1 or cells * 2 ** (octaves - 1) > w / 2:
        raise ValueError("too many octaves: the finest cell would be under 2 pixels")
    rng, total = np.random.default_rng(seed), 0
    for o in range(octaves):
        nx, ny = cells * 2**o, cells * h // w * 2**o
        x, y = (np.arange(w) + 0.5) * nx / w, ((np.arange(h) + 0.5) * ny / h)[:, None]
        xi, yi = x.astype(int), y.astype(int)
        fx, fy = x - xi, y - yi
        lattice = rng.random((ny, nx))
        layer = 0
        for dy in (0, 1):
            for dx in (0, 1):
                value = lattice[(yi + dy) % ny, (xi + dx) % nx]
                if kind == "gradient":
                    angle = value * 2 * np.pi
                    value = np.cos(angle) * (fx - dx) + np.sin(angle) * (fy - dy)
                wx, wy = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy))
                layer = layer + value * (wx if dx else 1 - wx) * (wy if dy else 1 - wy)
        total = total + layer / 2**o
    return stretch(total)


def voronoi(shape, cells, seed, border_px):
    """Distance to the nearest point and a mask of the borders, one jittered point per cell."""
    h, w = shape
    ny = round(cells * h / w)
    if min(cells, ny) < 2 or cells > w / 4:
        raise ValueError("--cells must be 2 or more in both directions and 4 pixels or more wide")
    points = np.random.default_rng(seed).random((ny, cells, 2))
    x = (np.arange(w) + 0.5) * cells / w + np.zeros((h, 1))
    y = ((np.arange(h) + 0.5) * ny / h)[:, None] + np.zeros(w)
    around = [(i, j) for i in range(-2, 3) for j in range(-2, 3)]

    def toward(i, j):
        cx, cy = x.astype(int) + i, y.astype(int) + j
        p = points[cy % ny, cx % cells]
        return (cx + p[..., 0] - x) * w / cells, (cy + p[..., 1] - y) * h / ny

    near, bx, by = np.full(shape, np.inf), np.zeros(shape), np.zeros(shape)
    for i, j in around:
        dx, dy = toward(i, j)
        d = np.hypot(dx, dy)
        closer = d < near
        near, bx, by = np.where(closer, d, near), np.where(closer, dx, bx), np.where(closer, dy, by)
    edge = np.full(shape, np.inf)
    for i, j in around:
        dx, dy = toward(i, j)
        ex, ey = dx - bx, dy - by
        gap = np.hypot(ex, ey)
        d = ((bx + dx) * ex + (by + dy) * ey) / (2 * np.maximum(gap, 1e-9))
        edge = np.where(gap > 1e-6, np.minimum(edge, d), edge)
    return stretch(near), np.clip(border_px / 2 - edge + 0.5, 0, 1)


def scratches(shape, count, length, width, angle, spread, seed):
    h, w = shape
    if not (
        1 <= count <= 20000 and 0 < length <= 0.7 and 0.5 <= width <= 32 and 0 <= spread <= 180
    ):
        raise ValueError(
            "need --count 1..20000, --length 0..0.7, --width-px 0.5..32, --spread 0..180"
        )
    rng, out = np.random.default_rng(seed), np.zeros(shape)
    for _ in range(count):
        a = np.radians(angle + rng.uniform(-spread, spread))
        half = length * min(w, h) * rng.uniform(0.3, 1) / 2
        dx, dy, cx, cy = np.cos(a), np.sin(a), rng.uniform(0, w), rng.uniform(0, h)
        rx, ry = abs(dx) * half + width, abs(dy) * half + width
        xs = np.arange(int(cx - rx), int(cx + rx) + 1)
        ys = np.arange(int(cy - ry), int(cy + ry) + 1)[:, None]
        along = (xs - cx) * dx + (ys - cy) * dy
        across = np.abs((ys - cy) * dx - (xs - cx) * dy)
        taper = np.clip(1 - (along / half) ** 2, 0, 1)
        mark = np.clip(width / 2 * taper + 0.5 - across, 0, 1) * (taper > 0) * rng.uniform(0.4, 1)
        np.maximum.at(out, (ys % h, xs % w), mark)
    return out


def blur(a, sigma):
    """Gaussian blur that wraps round the border."""
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])
    keep = np.exp(-2 * (np.pi * sigma) ** 2 * (fx**2 + fy**2))
    return np.fft.irfft2(np.fft.rfft2(a) * keep, a.shape)


def wear(o, shape):
    """The share of the surface with the highest score: drivers first, noise breaks them up."""
    follow = load(o.follow, True) if o.follow else None
    edges = load(o.edges, True) if o.edges else None
    cover = load(o.coverage) if o.coverage else None
    maps = [m for m in (follow, edges, cover) if m is not None]
    shape = maps[0].shape if maps else shape
    for m in maps:
        same_size(maps[0], m)
    cells = max(2, shape[1] // 32)
    cells = min(cells, shape[1] // 8) if o.cells is None else o.cells
    score = noise(shape, cells, 3, o.seed)
    if follow is not None:
        score = score + o.strength * follow
    if edges is not None:
        ridge = np.maximum(edges - blur(edges, shape[1] / 100), 0)
        score = score + o.strength * ridge / max(ridge.max(), 1e-12)
    inside = np.flatnonzero(cover > 0.5 if cover is not None else np.ones(shape, bool))
    if not 0 < o.share < 1 or round(o.share * inside.size) < 1:
        raise ValueError("--share must be between 0 and 1 and come to at least one pixel")
    worn = round(o.share * inside.size)
    mask = np.zeros(shape)
    mask.flat[inside[np.argsort(-score.flat[inside], kind="stable")[:worn]]] = 1
    print(f"{worn} of {inside.size} surface pixels are worn ({100 * worn / inside.size:.3f} %)")
    return mask


def height(o):
    z = load(o.height, True)
    if not (0 < o.width_m < 1e6 and 0 < o.depth_m < 1e6):
        raise ValueError("--width-m and --depth-m must be positive numbers of metres")
    if not o.no_wrap:
        for axis, name in ((1, "left/right"), (0, "top/bottom")):
            b = np.moveaxis(z, axis, 0)
            inside = np.abs(np.diff(b, axis=0)).mean(axis=1).max()
            if np.abs(b[0] - b[-1]).mean() > 1.2 * inside + 1.5 / 255:
                raise SeamError(f"{o.height} does not tile {name}: fix it or pass --no-wrap")
    return z, o.width_m / z.shape[1]


def normal(o):
    z, pixel = height(o)
    z = z * o.depth_m / pixel
    if o.no_wrap:
        down, right = np.gradient(z)
    else:
        down, right = ((np.roll(z, -1, k) - np.roll(z, 1, k)) / 2 for k in (0, 1))
    v = np.dstack([-right, down if o.green == "up" else -down, np.ones_like(z)])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    steep = np.degrees(np.arccos(v[..., 2]))
    print(f"slope: half under {np.median(steep):.1f} degrees, steepest {steep.max():.1f}")
    return v / 2 + 0.5


def cavity(o):
    z, pixel = height(o)
    if not (0 < o.radius_m < 1e6 and 0 <= o.strength < 1e6):
        raise ValueError("--radius-m must be positive and --strength 0 or more")
    sigma = o.radius_m / pixel
    if o.no_wrap:
        pad = min(int(3 * sigma) + 1, max(z.shape))
        around = blur(np.pad(z, pad, "edge"), sigma)[pad:-pad, pad:-pad]
    else:
        around = blur(z, sigma)
    below = np.maximum(around - z, 0) * o.depth_m
    return 1 / (1 + o.strength * np.where(below > 1e-9, below, 0) / o.radius_m)


def slope_blur(picture, z, length, samples=24):
    """Average along the way uphill, so marks run down; flat places stay as they are."""
    if not 0 < length <= 512:
        raise ValueError("--length-px must be 1 to 512")
    h, w = z.shape
    gy, gx = ((np.roll(z, -1, k) - np.roll(z, 1, k)) / 2 for k in (0, 1))
    steep = np.hypot(gx, gy)
    scale = length / max(np.percentile(steep, 99), steep.max() / 10, 1e-12)
    shrink = np.minimum(1, length / np.maximum(steep * scale, 1e-12)) * scale
    y, x = np.mgrid[0:h, 0:w]
    total = 0
    for t in np.linspace(0, 1, max(samples, int(length) + 1)):
        px, py = x + gx * shrink * t, y + gy * shrink * t
        ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - ix, py - iy
        top = picture[iy % h, ix % w] * (1 - fx) + picture[iy % h, (ix + 1) % w] * fx
        low = picture[(iy + 1) % h, ix % w] * (1 - fx) + picture[(iy + 1) % h, (ix + 1) % w] * fx
        total = total + top * (1 - fy) + low * fy
    return total / max(samples, int(length) + 1)


def orm(o):
    given, shape = [], None
    for name in ("ao", "rough", "metal"):
        text = getattr(o, name)
        try:
            value = float(text)
        except ValueError:
            value = load(text)
            shape = shape or value.shape
            same_size(np.empty(shape), value)
        else:
            if not 0 <= value <= 1:
                raise ValueError(f"--{name} must be a file or a number from 0 to 1")
        given.append(value)
    if shape is None:
        raise ValueError("give at least one of --ao, --rough and --metal as a file")
    out = np.dstack([np.broadcast_to(v, shape) for v in given])
    flat = "".join(c for i, c in enumerate("RGB") if np.ptp(out[..., i]) <= 1.5 / 255)
    print("check with: check_texture.py FILE --kind orm" + (f" --flat {flat}" if flat else ""))
    return out


def size(text):
    parts = [int(v) for v in text.lower().split("x")]
    w, h = (parts * 2)[:2]
    if len(parts) > 2 or not (4 <= w <= BIGGEST and 4 <= h <= BIGGEST):
        raise argparse.ArgumentTypeError(f"N or WxH, each 4 to {BIGGEST}")
    return h, w


def finite(text):
    value = float(text)
    if not np.isfinite(value):
        raise argparse.ArgumentTypeError("not a finite number")
    return value


def parser():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, *files):
        c = sub.add_parser(name)
        for f in files:
            c.add_argument(f)
        return c

    made = [command(n, "out") for n in ("noise", "cells", "scratches", "wear")]
    for c in made:
        c.add_argument("--size", type=size, default=(512, 512), help="N or WxH")
        c.add_argument("--seed", type=int, default=0)
    n, c, s, w = made
    n.add_argument("--kind", choices=["value", "gradient"], default="gradient")
    n.add_argument("--cells", type=int, default=4)
    n.add_argument("--octaves", type=int, default=4)
    c.add_argument("--cells", type=int, default=8)
    c.add_argument("--borders", help="second file: white on the borders between cells")
    c.add_argument("--border-px", type=finite, default=3)
    s.add_argument("--count", type=int, default=80)
    s.add_argument("--length", type=finite, default=0.25, help="longest, as a share of the side")
    s.add_argument("--width-px", type=finite, default=1.5)
    s.add_argument("--angle", type=finite, default=0)
    s.add_argument("--spread", type=finite, default=90, help="degrees either side of --angle")
    w.add_argument("--share", type=finite, required=True, help="0.02 is 2 %% of the surface")
    w.add_argument("--edges", help="height map: wear its ridges")
    w.add_argument("--follow", help="mask: white wears first")
    w.add_argument("--coverage", help="mask: only white is surface (the used UV area)")
    w.add_argument("--strength", type=finite, default=2, help="pull of the maps over the noise")
    w.add_argument("--cells", type=int, help="size of the crumbs")
    b = command("slopeblur", "picture", "height", "out")
    b.add_argument("--length-px", type=finite, default=12)
    nm, ao = command("normal", "height", "out"), command("ao", "height", "out")
    for c in (nm, ao):
        c.add_argument("--width-m", type=finite, required=True)
        c.add_argument("--depth-m", type=finite, required=True)
        c.add_argument("--no-wrap", action="store_true", help="the height map does not repeat")
    nm.add_argument("--green", choices=["up", "down"], required=True)
    ao.add_argument("--radius-m", type=finite, default=0.01)
    ao.add_argument("--strength", type=finite, default=2)
    m = command("orm", "out")
    for name in ("--ao", "--rough", "--metal"):
        m.add_argument(name, required=True, help="grey file, or a number from 0 to 1")
    return p


def run(o):
    keys = ("height", "picture", "edges", "follow", "coverage", "ao", "rough", "metal")
    read = {Path(v).resolve() for k in keys if isinstance(v := getattr(o, k, None), str)}
    for out in filter(None, (o.out, getattr(o, "borders", None))):
        if Path(out).suffix.lower() != ".png":
            raise ValueError(f"{out}: write .png, other formats lose data")
        if Path(out).resolve() in read:
            raise ValueError(f"{out}: it is one of the inputs")
    if o.command == "noise":
        save(o.out, noise(o.size, o.cells, o.octaves, o.seed, o.kind), 16)
    elif o.command == "cells":
        distance, border = voronoi(o.size, o.cells, o.seed, o.border_px)
        save(o.out, distance, 16)
        if o.borders:
            save(o.borders, border)
    elif o.command == "scratches":
        save(o.out, scratches(o.size, o.count, o.length, o.width_px, o.angle, o.spread, o.seed))
    elif o.command == "wear":
        save(o.out, wear(o, o.size))
    elif o.command == "slopeblur":
        picture = load(o.picture)
        z = same_size(picture, load(o.height))
        save(o.out, slope_blur(picture, z, o.length_px), 16)
    else:
        save(o.out, {"normal": normal, "ao": cavity, "orm": orm}[o.command](o))


def main(argv=None):
    o = parser().parse_args(argv)
    try:
        run(o)
    except SeamError as error:
        print(f"FAIL {error}")
        return 1
    except (OSError, ValueError, MemoryError, SyntaxError, Image.DecompressionBombError) as error:
        print(f"error: {error}")
        return 2
    print(f"wrote {o.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
