---
title: Judge the shape before you make the mesh
programs: Blender 5.3, Python
evidence: measured
date: 2026-12-29
status: active
---

# Judge the shape before you make the mesh

## What happened

A canyon was described by a formula: this point is rock, or it is air. Making the mesh took 4 to 6
minutes, and we threw several away because the outline did not match the photo. One stopped halfway
because the formula had an error.

Then we shot rays at the formula from the camera of the photo, and compared the outline. Each try took
seconds. Nine tries at the same time, 70 seconds in all, found the change that closed the last outline.

## Why

We were checking the end of a slow chain. The shape is decided at its start.

## How to avoid it

1. Trace the outline of the sky and of the water on the photo.
2. Shoot rays from the same camera at the formula, and measure how much both outlines share.
3. Set the limit first, and do not lower it.
4. Evaluate the formula at 20,000 points before the mesh. It takes a second, and finds the errors that
   would stop it.
5. Make the mesh when all of this passes.

## How to notice it

You start a mesh "to see how it looks".
