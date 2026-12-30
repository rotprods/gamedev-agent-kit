---
title: Divide a mesh by its edges, not by its faces
programs: Blender 5.3, NumPy
evidence: measured
date: 2026-12-30
status: active
---

# Divide a mesh by its edges, not by its faces

## What happened

Only the faces near the camera were divided, to give them more detail. White dots appeared on the rock. The mesh had
gone from 3,628 to 2,005,993 open edges, and light came in through the cracks. More samples would not have helped.

## Why

One face was divided and the next one was not. The new point in the middle belonged to one face only, and the relief
moved it.

## How to avoid it

1. Decide for each edge, not for each face: two faces share it, so both get the same new point.
2. Cut each triangle in one, two, three or four, by how many of its edges are divided.
3. Count the open edges before and after. In our test piece they went from 656,510 to 4,660, for 3 % more faces.

## How to notice it

Bright dots that stay in the same place when you add samples.
