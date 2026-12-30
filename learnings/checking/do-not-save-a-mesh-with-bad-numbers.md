---
title: Do not save a mesh with bad numbers
programs: Python, NumPy, Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Do not save a mesh with bad numbers

## What happened

Two vertices of 2.4 million were not numbers. The mesh was saved and looked good. A later step, which put plants
on it, stopped with an error that did not speak of the mesh.

## Why

Two normals had length zero, and we divided by it. NumPy gives a warning and goes on. The error appeared far from
its cause.

## How to avoid it

1. Before you save, check all of it: `assert np.isfinite(vertices).all()`. It takes less than a second.
2. When you divide by a length, use `np.maximum(length, 1e-9)`.
3. Do the same with colours, weights and any other list that goes with the mesh.
4. Let each step refuse bad data. The step that makes it is the only one that can explain it.

## How to notice it

Something fails for a few points only, or a ray that should hit gives nothing.
