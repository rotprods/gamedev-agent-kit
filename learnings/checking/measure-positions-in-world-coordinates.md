---
title: Measure positions in world coordinates, not inside the object
programs: Blender
evidence: measured
date: 2026-12-30
status: active
---

# Measure positions in world coordinates, not inside the object

## What happened

The object that held a street and its plants was rotated. 40 plants lost their support and hung up to 25 m
in the air. The checker for floating things reported 0 errors.

## Why

The checker read the positions without the rotation of the object. It tested a scene that nobody sees. The
export script had the same mistake.

## How to avoid it

1. Multiply each position by the world matrix of its object before you measure.
2. Give the checker a scene with a moved, rotated and scaled parent and one part lifted on purpose. It must fail.
3. Print the largest gap found, not only the number of errors.
4. Fix the exporter too: it has to apply the same matrix.

## How to notice it

The checker stays at zero after you move or rotate a whole group. A measure of the largest gap disagrees with it.
