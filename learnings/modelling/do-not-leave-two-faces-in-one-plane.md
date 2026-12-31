---
title: Do not leave two faces in one plane
programs: Blender 5.3 (Cycles)
evidence: measured
date: 2026-12-31
status: active
---

# Do not leave two faces in one plane

## What happened

In a street made by a script, each door had a black slot at its foot. The door sill was a block whose top was level with the
pavement. A program that measures streets and another that looks for faults in the file had both passed it. The slot was seen in the
picture of the lowest camera.

We repeated it with two boxes, 200 x 200 pixels and 16 samples:

| Sill above the pavement | Pixels of the sill that are black |
|---|---|
| 0 mm | 95 % |
| 0.1 mm | 0 |
| 1 mm | 0 |
| 4 mm | 0 |

## Why

A ray that starts on one face hits the other at the same point, so the surface shades itself. In a game engine the same mistake usually
flickers when the camera moves.

## How to avoid it

1. Raise the upper piece on purpose: 4 mm for a door sill. A tenth of a millimetre is enough for the render, but not for a game seen from
   far, where depth has less precision.
2. Or cut the lower piece, so that only one face is there.
3. Keep one camera near the ground that looks along the doors and kerbs.

## How to notice it

A black or speckled patch with clean, straight edges, where two pieces meet.
