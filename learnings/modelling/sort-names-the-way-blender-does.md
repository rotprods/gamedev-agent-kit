---
title: Sort names the way Blender does before you match by position
programs: Blender, Python
evidence: measured
date: 2026-12-31
status: active
---

# Sort names the way Blender does before you match by position

## What happened

A script scattered plants with Geometry Nodes: `Collection Info` with separate children, and an instance index
for each point. It worked out the index from a list sorted in Python. Some species came out as others. A part of a
planting that asked for 4 shrubs of one species got 191. The counts of the checker showed 0 failures.

## Why

Blender does not use one order everywhere, and none of its orders is the one of `sorted()`. We gave the same
eight names to Blender 5.3.1:

| Where | Order |
|---|---|
| `sorted()` in Python | `1b, Pino1, Zarza, _x, aloe, pino10, pino2, Álamo` |
| `bpy.data.objects` | `1b, _x, aloe, Pino1, pino10, pino2, Zarza, Álamo` |
| `collection.objects` | the order in which they were linked |
| Instance index of `Collection Info` | `1b, _x, aloe, Pino1, pino2, pino10, Zarza, Álamo` |

The last one ignores capital letters **and** reads digits as numbers: `pino2` comes before `pino10`. With
`key=str.lower` you get the order of `bpy.data`, which is still wrong for the instance index. The total stays
right, so a check that only counts sees nothing.

## How to avoid it

1. Match by name when you can, never by position in a sorted list.
2. For the instance index, split each name into text and numbers, in lower case, and sort by that. Or give the
   objects names with a fixed number of digits, such as `00_aloe`, so that every order agrees.
3. Compare the result with the scene copy by copy: position **and** kind. The program
   [`check_copies.py`](../../plugins/real-place-modeler/skills/model-real-place/scripts/check_copies.py) does it.

## How to notice it

A kind of object is far more common than you planned, while every total is correct.
