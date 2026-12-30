#!/usr/bin/env python3
"""Sculpt by code: stone cloth, strands of hair and old walls. It works without Blender.

    python3 sculpt.py demo out/     a draped figure with strands, two towers and a wall, as PLY

Look at them in grey before you change anything.

A Field is a box of cells that hold the distance to a surface: below 0 is inside. Join with smin,
cut with smax, and mesh() gives the surface with its normals to the outside. Cells: the height of a
statue / 640, and half of that in the head; 12 to 20 cm for walls, or the joints are lost.
Needs numpy, scipy and scikit-image, and opencv for the layers of cloth.
"""

import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def curve(points, n=200):
    """smooth curve through the points"""
    p = np.asarray(points, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(p) - 1 - 1e-9, n)
    i = t.astype(int)
    u = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (
        2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3
    )


def noise(shape, size, seed, octaves=4):
    """soft noise; size of the biggest bumps, in cells"""
    r = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    for k in range(octaves):
        s = [max(2, int(np.ceil(n / size * 2**k)) + 3) for n in shape]
        z = zoom(
            r.normal(size=s).astype(np.float32),
            [(n + 2) / (m - 1) for n, m in zip(shape, s)],
            order=3 if len(shape) < 3 else 1,
        )
        out += 0.5**k * z[tuple(slice(0, n) for n in shape)]
    return out


def volume(v, f):
    """signed volume: positive when the normals look to the outside"""
    a, b, c = v[f[:, 0]].astype(float), v[f[:, 1]].astype(float), v[f[:, 2]].astype(float)
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


class Field:
    def __init__(self, lo, hi, cell):
        if np.abs([lo, hi]).max() > 10000:
            raise ValueError(
                "work near 0, 0 and move the finished mesh: big coordinates lose detail"
            )
        self.lo, self.cell = np.array(lo, float), float(cell)
        self.d = np.full(np.ceil((np.array(hi) - self.lo) / cell).astype(int) + 1, 9.0, np.float32)

    def axes(self):
        return [self.lo[i] + self.cell * np.arange(self.d.shape[i]) for i in range(3)]

    def tube(self, path, radius, blend):
        """One strand. Join its pieces first and blend once, or it looks like beads."""
        p = np.asarray(path, float)
        r = np.broadcast_to(np.asarray(radius, float), len(p))
        m = r.max() + blend + 2 * self.cell
        i0 = np.maximum(0, ((p.min(0) - m - self.lo) / self.cell).astype(int))
        i1 = np.minimum(self.d.shape, ((p.max(0) + m - self.lo) / self.cell).astype(int) + 2)
        if (i1 <= i0).any():
            return
        g = np.stack(
            np.meshgrid(
                *[self.lo[c] + self.cell * np.arange(i0[c], i1[c]) for c in range(3)], indexing="ij"
            ),
            -1,
        )
        t = np.full(g.shape[:3], 9.0)
        for a, b, ra, rb in zip(p[:-1], p[1:], r[:-1], r[1:]):
            w = np.clip(((g - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-12), 0, 1)
            t = np.minimum(
                t, np.linalg.norm(g - a - w[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * w)
            )
        box = tuple(slice(a, b) for a, b in zip(i0, i1))
        self.d[box] = smin(self.d[box], t, blend)

    def mesh(self):
        v, f, _, _ = marching_cubes(
            np.pad(self.d, 1, constant_values=9.0), 0.0, spacing=(self.cell,) * 3
        )
        v = v + self.lo - self.cell
        if volume(v, f) < 0:
            f = f[:, ::-1]  # dirt in hollows goes to the edges if this is wrong
        return v.astype(np.float32), f.astype(np.int32)


class Cloth:
    """Stone cloth is not modelled: it is painted as relief on the body unrolled flat.
    u = metres along the outline (0 in the front), z = height. Paint from the inner cloth out."""

    def __init__(self, half, height, cell=0.0125):
        self.cell, self.half = cell, half
        self.u, self.z = np.meshgrid(
            np.arange(-half, half, cell), np.arange(0, height, cell), indexing="ij"
        )
        self.r = np.zeros(self.u.shape, np.float32)
        self.p = np.stack([self.u.ravel(), self.z.ravel()], 1)

    def layer(self, outline, thick, edge=0.04, hem=0.03):
        """a cloth on top of the last one, with round edge and hem. thick: a number or a relief"""
        import cv2

        m = np.zeros(self.u.shape, np.uint8)
        q = np.array(outline, float)
        cv2.fillPoly(
            m,
            [
                np.stack([q[:, 1] / self.cell, (q[:, 0] + self.half) / self.cell], 1)
                .round()
                .astype(np.int32)
            ],
            1,
        )
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5) * self.cell
        a = np.sqrt(np.clip(1 - (1 - np.clip(d / edge, 0, 1)) ** 2, 0, 1))
        self.r = self.r * (1 - a) + (thick + hem * np.exp(-(((d - 0.06) / 0.045) ** 2))) * a

    def fold(self, path, width, high, ends=(0.15, 0.25), lean=0.25):
        """a fold is a cord along a curve, steeper on one side (lean) and fading at its ends"""
        c = curve(path)
        t = np.linspace(0, 1, len(c))
        d, i = cKDTree(c).query(self.p, distance_upper_bound=width * 1.01)
        k = np.where(np.isfinite(d))[0]
        d, i = d[k], i[k]
        g = np.gradient(c, axis=0)[i]
        q = self.p[k] - c[i]
        x = d / width * np.where(q[:, 0] * g[:, 1] > q[:, 1] * g[:, 0], 1 + lean, 1 - lean)
        out = np.zeros(len(self.p), np.float32)
        out[k] = (
            high
            * step(0, ends[0], t[i])
            * (1 - step(1 - ends[1], 1, t[i]))
            * np.sqrt(np.clip(1 - x * x, 0, 1))
        )
        return out.reshape(self.u.shape)

    def pleats(self, a, b, n, high, seed=0):
        """hanging pleats of unequal width between u = a and u = b"""
        r = np.random.default_rng(seed)
        w = np.cumsum(np.r_[0, 1 + 0.5 * r.uniform(-1, 1, n)])
        e = a + (b - a) * w / w[-1]
        out = np.zeros(self.u.shape)
        for lo, hi in zip(e[:-1], e[1:]):
            x = (self.u + 0.05 * np.sin(self.z * 0.9 + self.u * 1.3) - lo) / (hi - lo) * 2 - 1
            out = np.maximum(out, high * r.uniform(0.6, 1.2) * np.clip(1 - x * x, 0, 1) ** 0.4)
        return out

    def wrap(self, field, wide, deep, z0, z1, square=2.5):
        """puts the cloth on a tube with half width wide(z) and half depth deep(z)"""
        ex, ey, ez = field.axes()
        x, y = np.meshgrid(ex, ey, indexing="ij")
        th = np.arctan2(x, -y)
        tt = np.linspace(-np.pi, np.pi, 2001)
        rel = gaussian_filter(self.r, 1.15)
        for k, z in enumerate(ez):
            if not z0 - 0.3 < z < z1 + 0.3:
                continue
            a, b = wide(z), deep(z)
            rt = (np.abs(np.sin(tt) / a) ** square + np.abs(np.cos(tt) / b) ** square) ** (
                -1 / square
            )
            le = np.r_[0, np.cumsum(np.hypot(np.diff(rt * np.sin(tt)), np.diff(rt * np.cos(tt))))]
            u = np.interp(th, tt, le - le[1000])
            rr = (np.abs(x / a) ** square + np.abs(y / b) ** square) ** (1 / square) + 1e-6
            ro = np.hypot(x, y)
            d = (ro - ro / rr) * 0.93 - map_coordinates(
                rel,
                [(u + self.half) / self.cell, np.full_like(u, z / self.cell)],
                order=1,
                mode="nearest",
            )
            field.d[:, :, k] = smin(
                field.d[:, :, k], np.maximum(np.maximum(d, z - z1), z0 - z), 0.03
            )


def old_tower(field, centre, size, z0, z1, course=0.82, wear=1.0, seed=0, turn=0.0, exact=False):
    """A tower of rammed earth or courses, with its corners eaten and its walls still standing.

    No two alike: change the seed.
    exact=True keeps the size and turn that you measured. Without it they change a little.
    turn is in radians.
    """
    r = np.random.default_rng(seed)
    h = field.cell
    ex, ey, ez = field.axes()
    x, y = np.meshgrid(ex, ey, indexing="ij")
    g = noise(x.shape, 3.2 / h, seed + 1, 5)
    q = r.uniform(-1, 1, 3) * (not exact)
    w, d, a = size[0] * (1 + 0.08 * q[0]), size[1] * (1 + 0.06 * q[1]), turn + 0.05 * q[2]
    u = (x - centre[0]) * np.cos(a) + (y - centre[1]) * np.sin(a)
    v = -(x - centre[0]) * np.sin(a) + (y - centre[1]) * np.cos(a)
    rc = min(r.uniform(0.28, 0.55), 0.3 * min(w, d))
    qx, qy = np.abs(u) - w / 2 + rc, np.abs(v) - d / 2 + rc
    e = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rc
    top = z1 - wear * (
        0.6 * np.abs(g) + step(-1.6, 0, e) * (0.4 + 1.3 * np.clip(g, 0, 2) ** 1.3)
    )  # the crown is eaten most at its edge
    lumps = noise(field.d.shape, 2.4 / h, seed + 3) * 0.095 * wear
    lumps += (
        np.clip(noise(field.d.shape, 1.1 / h, seed + 7) - 0.75, 0, 1.4) * 0.34 * wear
    )  # fallen pieces: only above a threshold
    for k, z in enumerate(ez):
        f = (z / course) % 1
        joint = 0.035 * np.exp(-((min(f, 1 - f) / 0.09) ** 2))
        t = np.maximum(np.maximum(e, (z - top) * 0.8), z0 - z) + joint
        field.d[:, :, k] = smin(field.d[:, :, k], t + lumps[:, :, k], 0.18)


def old_wall(field, a, b, thick, z0, z1, **k):
    """a piece of wall from a to b, with the same wear"""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    old_tower(
        field,
        (a + b) / 2,
        (np.hypot(*d) + thick, thick),
        z0,
        z1,
        turn=np.arctan2(d[1], d[0]),
        exact=True,
        **k,
    )


def save(path, v, f):
    """binary PLY: Blender opens it with bpy.ops.wm.ply_import"""
    with open(path, "wb") as o:
        o.write(
            f"ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\n"
            "property float x\nproperty float y\nproperty float z\n"
            f"element face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n".encode()
        )
        o.write(v.astype("<f4").tobytes())
        q = np.empty(len(f), dtype=[("n", "u1"), ("i", "<i4", 3)])
        q["n"] = 3
        q["i"] = f
        o.write(q.tobytes())


def demo(out):
    os.makedirs(out, exist_ok=True)
    c = Cloth(3.2, 6.2, 0.015)
    c.r = c.pleats(-3.2, 3.2, 17, 0.11, 2).astype(np.float32)  # tunic
    folds = sum(
        c.fold(p, 0.22, 0.07)
        for p in (
            [(-1, 5.2), (-0.4, 4.2), (0.3, 3.3)],
            [(-1.1, 4.4), (-0.5, 3.5), (0.1, 2.8)],
            [(-1.1, 3.6), (-0.6, 2.9), (-0.1, 2.4)],
        )
    )
    c.layer(
        [(-3.19, 6.1), (-3.19, 2.2), (-1.2, 1.9), (-0.2, 2.1), (0.9, 2.9), (1.1, 6.1)], 0.13 + folds
    )  # mantle
    c.layer(
        [(0.35, 6.1), (0.3, 2.4), (0.75, 2.1), (0.85, 6.1)],
        0.24 + 0.5 * c.pleats(0.3, 0.85, 2, 0.08, 4),
    )  # band
    figure = Field((-1.6, -1.4, -0.1), (1.6, 1.4, 7.4), 0.025)
    c.wrap(
        figure,
        lambda z: np.interp(z, [0, 2, 4.6, 5.6, 6.1], [0.98, 0.86, 0.82, 0.95, 0.45]),
        lambda z: np.interp(z, [0, 2, 5, 6.1], [0.85, 0.72, 0.66, 0.35]),
        0,
        6.1,
    )
    figure.tube([(0, 0, 6.35), (0, 0, 6.8)], [0.33, 0.36], 0.1)
    r = np.random.default_rng(1)
    for a in np.linspace(-2.1, 2.1, 22):  # hair: locks from a parting, each of 3 strands
        a += r.normal(0, 0.05)
        s, k = np.sin(a), np.cos(a)
        base = curve(
            [
                (0.03 * s, 0.08 * k, 7.2),
                (0.36 * s, 0.36 * k, 6.95),
                (0.42 * s, 0.42 * k, 6.5),
                (0.50 * s, 0.46 * k, 5.9),
                (0.54 * s, 0.5 * k, 5.3 + 0.2 * r.random()),
            ],
            22,
        )
        for q in range(3):
            t = np.linspace(0, 1, 22)
            w = 2.1 * q + 7 * t
            figure.tube(
                base + 0.035 * np.stack([np.cos(w), np.sin(w), 0 * t], 1),
                0.045 * (1 - 0.75 * t),
                0.02,
            )
    walls = Field((-4, -4, -0.3), (13, 4, 13), 0.12)
    for i, x in enumerate((0, 9)):
        old_tower(walls, (x, 0), (5.4, 5), 0, 11 + i, seed=5 + 9 * i)
    old_wall(walls, (2, 0.6), (7, 0.6), 1.6, 0, 6.5, seed=3)
    for name, field in (("figure", figure), ("walls", walls)):
        v, f = field.mesh()
        assert volume(v, f) > 0
        save(f"{out}/{name}.ply", v, f)
        print(name, len(f), "faces, volume", round(volume(v, f), 1), "m3")


if __name__ == "__main__":
    demo(sys.argv[2]) if sys.argv[1:2] == ["demo"] and len(sys.argv) > 2 else print(__doc__)
