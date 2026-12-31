---
title: Leave a wide margin when you skip blocks of a distance field
programs: Python, NumPy, scikit-image
evidence: measured
date: 2026-12-30
status: active
---

# Leave a wide margin when you skip blocks of a distance field

## What happened

A rock was meshed from a function by marching cubes, block by block. To save time, a block was skipped when
the value at its centre was large. The mesh had square holes. The holes went away when the margin went from
1.6 to 3.2 times the block radius.

## Why

The skip is only safe with a true distance. A function made of noise, stretched shapes and smooth unions
can report a value that is larger than the distance to the surface. A block that the surface crosses then
looks empty.

## How to avoid it

1. Keep a block if the value at its centre is below the block radius times a safety factor.
2. Raise the factor until the face count stops changing.
3. Compare once with a full mesh without skipping, on a small case.

## How to notice it

Holes with straight sides, the size of one block.
