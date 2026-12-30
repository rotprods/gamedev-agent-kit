---
title: Rest objects on the final mesh, not on the formula that made it
programs: Blender 5.3
evidence: measured
date: 2026-12-29
status: active
---

# Rest objects on the final mesh, not on the formula that made it

## What happened

Small animals and objects were placed on the formula of the ground. Two frogs floated between 3 and 6 cm
in the air, and two were buried between 2 and 3 cm. In another scene, a pedestal hung in the air and the
drum of a column was sunk. Each one was right in its own file, and wrong in its place.

## Why

The fine relief is added later, when the mesh is made. The formula and the surface that you see are not
the same.

## How to avoid it

1. Shoot a ray down at the final mesh, and use the point and the normal that it gives.
2. For something wide, fit a plane under its whole base, not under its centre.
3. Do it again after each new mesh.
4. Check each object in the real scene, not only in its own file.

## How to notice it

There is a gap between an object and its shadow.
