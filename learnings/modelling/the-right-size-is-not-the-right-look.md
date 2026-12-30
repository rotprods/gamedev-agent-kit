---
title: The right size is not the right look
programs: Blender 4.5
evidence: measured
date: 2026-12-25
status: active
---

# The right size is not the right look

## What happened

An agent modelled a car with code. Its length, width and height were within 2 mm of the target, and it used
398,403 of the 400,000 triangles that it was allowed. It still looked wrong: after six rounds, the
reflections on the doors and fenders had waves.

The same method worked for a mechanical object made of planes, cylinders and rails. It went from 14 errors
to none.

## Why

The checks measured boxes and distances. The eye judges a car by how light runs along its surfaces, and
code makes curved panels badly. More triangles do not repair a bad surface.

## How to avoid it

1. Use code for mechanical parts. For panels that curve in two directions, start from a scan, a licensed
   mesh or a generated one.
2. Judge curved surfaces by their reflections, under long lights.
3. If two rounds do not improve the worst defect, change the method and not the parameters.
4. When you change the method, keep the measures, the pivots and the tests.

## How to notice it

Every number is right and you still do not want to show the picture.
