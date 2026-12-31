---
title: Round shared numbers once, not in two libraries
programs: Python, NumPy
evidence: observed
date: 2026-12-29
status: active
---

# Round shared numbers once, not in two libraries

## What happened

Road ends that had to meet came apart in a demo. The same number, ending in 5, had been rounded in two ways:
once with NumPy and once with Python. The roads no longer shared a point.

## Why

`numpy.round` scales the number, rounds and scales back. The Python `round` works from the exact binary
value. `round(2.675, 2)` gives 2.67 and `numpy.round(2.675, 2)` gives 2.68.

## How to avoid it

1. Round each shared point once, store it, and let both sides read it.
2. Join things by an index or by a distance with a tolerance, not by equal text or equal rounded numbers.
3. Check the network for ends that have no neighbour.

## How to notice it

A few loose ends out of thousands, at points that look identical when printed with fewer digits.
