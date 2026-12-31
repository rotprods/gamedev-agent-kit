#!/usr/bin/env python3
"""Rubble masonry: flat stones that fit, from the big ones to the small ones. Needs numpy and scipy.

    from stones import fit, stone
    place, size = fit(triangles)          # (n, 3, 3) outer faces of the wall, in metres
    shapes = [stone(seed) for seed in range(6)]      # (points, triangles) of six stones to repeat

Each row of `place` is a 4x4 matrix, size included: put on it any of the six shapes. The wall behind
is the mortar and the small filling: give it a texture of stones with relief.
Give only the faces that get stones. No stone stands on an open edge, so openings stay clean.

    python3 stones.py                     # tries it on a wall with a door and prints numbers
"""

from __future__ import annotations

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

# radius in metres, tries for each square metre
ROUNDS = ((0.110, 210), (0.085, 420), (0.065, 800), (0.050, 1500))


def border(triangles, step):
    """Points along the edges that only one triangle uses."""
    corners = np.round(triangles.reshape(-1, 3), 4)
    _, name = np.unique(corners, axis=0, return_inverse=True)
    name = name.reshape(-1, 3)
    pairs = np.sort(np.concatenate([name[:, [0, 1]], name[:, [1, 2]], name[:, [2, 0]]]), axis=1)
    ends = np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
    _, back, uses = np.unique(pairs, axis=0, return_inverse=True, return_counts=True)
    ends = ends[uses[back.ravel()] == 1]
    lines = [
        a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / step) + 1))[:, None]
        for a, b in ends
    ]
    return np.concatenate(lines) if lines else np.zeros((0, 3))


def fit(triangles, scale=1.0, seed=0, rounds=ROUNDS, out=-0.22, lean=0.035, turn=0.30):
    """Matrices and radius of the stones. `out`: how far the centre stands out, in radii."""
    rng, tri = np.random.default_rng(seed), np.asarray(triangles, float)
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(cross, axis=1) / 2
    tri, cross, area = tri[area > 1e-9], cross[area > 1e-9], area[area > 1e-9]
    edge = border(tri, rounds[-1][0] * scale / 2)
    edge = cKDTree(edge) if len(edge) else None
    spots, faces, radii = np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)
    for radius, tries in rounds:
        radius = radius * scale
        which = rng.choice(len(area), int(area.sum() * tries / scale**2), p=area / area.sum())
        uv = rng.random((len(which), 2))
        uv = np.where(uv.sum(1, keepdims=True) > 1, 1 - uv, uv)
        a, b, c = tri[which].transpose(1, 0, 2)
        new = a + (b - a) * uv[:, :1] + (c - a) * uv[:, 1:]
        normal = cross[which] / (2 * area[which])[:, None]
        good = np.ones(len(new), bool)
        if edge is not None:
            good &= edge.query(new)[0] > 0.95 * radius
        if len(spots):  # room beside the bigger stones that are already there
            far, who = cKDTree(spots).query(new, k=min(6, len(spots)))
            far, who = far.reshape(len(new), -1), who.reshape(len(new), -1)
            good &= (far > 0.80 * (radii[who] + radius)).all(1)
        new, normal = new[good], normal[good]
        alive = np.ones(len(new), bool)
        near = cKDTree(new).query_ball_point(new, 1.60 * radius) if len(new) else []
        for i, others in enumerate(near):
            if alive[i]:
                alive[[j for j in others if j > i]] = False
        new, normal = new[alive], normal[alive]
        spots, faces = np.concatenate([spots, new]), np.concatenate([faces, normal])
        radii = np.concatenate([radii, radius * rng.uniform(0.92, 1.06, len(new))])

    # the long side of each stone lies nearly level
    n = len(spots)
    z = faces + rng.normal(0, lean, (n, 3))
    z /= np.linalg.norm(z, axis=1, keepdims=True)
    up = np.where(np.abs(z[:, 2:]) > 0.95, (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    x = np.cross(up, z)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    y, angle = np.cross(z, x), rng.normal(0, turn, n)[:, None]
    x, y = x * np.cos(angle) + y * np.sin(angle), y * np.cos(angle) - x * np.sin(angle)
    place = np.tile(np.eye(4), (n, 1, 1))
    place[:, :3, :3] = np.stack([x, y, z], axis=2) * radii[:, None, None]
    place[:, :3, 3] = spots + faces * (radii * out)[:, None]
    return place, radii


def stone(seed=0, size=None, points=500):
    """One stone of radius about 1: broken sides, and a flat face towards +Z."""
    rng = np.random.default_rng(seed)
    if size is None:
        size = (rng.uniform(0.95, 1.25), rng.uniform(0.70, 0.95), 0.62)
    k = np.arange(points) + 0.5
    high, around = 1 - 2 * k / points, k * np.pi * (1 + 5**0.5)
    flat = np.sqrt(1 - high**2)
    v = np.stack([flat * np.cos(around), flat * np.sin(around), high], axis=1)
    faces = ConvexHull(v).simplices
    a, b, c = v[faces].transpose(1, 0, 2)
    inward = (np.cross(b - a, c - a) * a).sum(1) < 0
    faces[inward] = faces[inward][:, ::-1]
    cuts = [
        ((np.cos(t), np.sin(t), rng.uniform(-0.05, 0.2)), rng.uniform(0.66, 0.84), 0.92)
        for t in np.arange(6) * np.pi / 3 + rng.uniform(-0.35, 0.35, 6)
    ]
    cuts.append(((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 1.0), 0.42, 0.93))
    for way, reach, much in cuts:
        way = np.array(way) / np.linalg.norm(way)
        v = v - np.maximum(v @ way - reach, 0)[:, None] * way * much
    return v * np.array(size), faces


def wall_with_door(cell=0.25):
    """A wall of 4 x 3 m that looks to -Y, with a door of 1 x 2 m."""
    made = []
    for i in range(round(4 / cell)):
        for j in range(round(3 / cell)):
            x, z = i * cell, j * cell
            if 1.5 <= x < 2.5 and z < 2:
                continue
            a, b, c, d = (x, 0, z), (x + cell, 0, z), (x + cell, 0, z + cell), (x, 0, z + cell)
            made += [(a, b, c), (a, c, d)]
    return np.array(made, float)


if __name__ == "__main__":
    place, size = fit(wall_with_door())
    centre = place[:, :3, 3]
    inside = (abs(centre[:, 0] - 2) < 0.5) & (centre[:, 2] < 2)
    print(f"{len(size)} stones on 10 m2, {inside.sum()} with the centre inside the door")
