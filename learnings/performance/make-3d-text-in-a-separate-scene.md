---
title: Make many 3D texts in a separate, empty scene
programs: Blender
evidence: measured
date: 2026-12-30
status: active
---

# Make many 3D texts in a separate, empty scene

## What happened

A script built the shop signs of a shopping centre as 3D texts. The build never ended. When the texts were
made in a scene of their own, each shop took half a second.

We measured it later in Blender 5.3.1, with 20 texts added and converted by operators: 0.04 s in an empty
scene and 52.8 s in a scene of 20,000 objects.

## Why

Our explanation, not proven: each operator makes Blender update the whole scene, which was already large. The price of one sign
depended on everything that was already there.

## How to avoid it

1. Create and convert text in an empty scene.
2. Move or link the finished meshes to the main scene.
3. Print the time of each item, and stop a step that passes its limit.

## How to notice it

A build of many small, alike items does not end, although each one is cheap when you make it alone.
