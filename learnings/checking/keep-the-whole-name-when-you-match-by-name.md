---
title: Keep the whole name when you match by name
programs: Blender 5.0.1 (module bpy), Python
evidence: measured
date: 2026-12-31
status: active
---

# Keep the whole name when you match by name

## What happened

A program compared a scene with its export, copy by copy, to find plants that had changed kind. It took the ending `.001` off every
name, because Blender adds it when a name is taken. We gave it two shapes called `Plane` and `Plane.001`, and an export with one in
the place of the other. All 4 copies were wrong, and it said PASS, with "1 kinds". Its own self test passed too: 4 of 4.

Its eight tests used names such as `pine` and `reed`, which nobody has to shorten.

## Why

Blender gives the same ending to a second copy and to a second shape. Taking it off joins both, and then the difference that the program
looks for cannot be seen.

## How to avoid it

1. Shorten a name only if the scene has one shape with that short name. If there are two, keep the whole names.
2. Test with the names that the program gives by itself: `Plane`, `Plane.001`, `Material.002`.
3. Give your shapes real names before you export.
4. Print how many kinds were found, and read that number.

## How to notice it

The report has fewer kinds than the scene has shapes.
