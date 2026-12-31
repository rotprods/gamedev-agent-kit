---
title: Sort names the way Blender does before you match by position
programs: Blender, Python
evidence: measured
date: 2026-12-30
status: active
---

# Sort names the way Blender does before you match by position

## What happened

An export script matched plant copies in a scene with a list that it had sorted in Python. It swapped some
species for others. A part of a planting that asked for 4 shrubs of one species came out with 191. The counts
of the checker showed 0 failures.

## Why

Blender orders data-block names without looking at capital letters. The Python `sorted()` function puts all
capitals first. Two lists with the same names then have a different order, and a match by position pairs the
wrong items. In Blender 5.3.1, eight test names came back as `1b, _x, aloe, Pino1, pino10, pino2, Zarza, Álamo`;
`sorted()` put `Pino1` and `Zarza` before `aloe`, and `sorted(key=str.lower)` gave the order of Blender. The total stays right, so a check that only counts sees nothing.

## How to avoid it

1. Match by name, never by position in a sorted list.
2. If you must use the order, sort with `key=str.lower` and compare a sample with what Blender shows. Names with accents or numbers need their own test.
3. After an export, compare it with the scene copy by copy: position **and** kind.

## How to notice it

A kind of object is far more common in the export than you planned, while every total is correct.
