---
title: Solve the camera of every photo before you model
programs: Blender 5.3, Python
evidence: measured
date: 2026-12-30
status: active
---

# Solve the camera of every photo before you model

## What happened

We placed the camera of a photo by eye, and it looked right. A cave fell 12° away from its place. Seven
points that we knew were 107 to 163 pixels off, in a photo 600 pixels wide. After solving the camera, they
were 4 to 31 pixels off, and the shore of the model fell on the shore of the photo.

It was still not good. The points were rough, and without one of them the camera moves 27 metres. What held
it in the end was the outline of the sky and of the water.

Another photo had no outline to compare, so nobody checked its camera. At the end of the work the model "did
not look like it". The model was right: the camera was on the wrong side of the valley.

## Why

A wrong camera makes a right model look wrong, and a wrong model look right. Everything that you measure on
the photo afterwards has the same error.

## How to avoid it

1. Solve the camera of **all** the photos at the start, also of those that you will not render.
2. Use six or more points at different distances, and measure each one with care. Keep one out as a test.
3. Solve it again without each point. If the camera moves a lot, get better points.
4. Then compare the outlines of the sky and of the water, and adjust the camera a little with them.
5. When a view does not look like its photo, try other cameras with small pictures before you touch the model.

With the camera solved, each pixel is a line in the world. Where it meets the model you have a place in
metres: that is how you put each plant and each stone where the photo has it. The plugin
[real-place-modeler](https://github.com/rotprods/gamedev-agent-kit/tree/main/plugins/real-place-modeler)
has a script for it, `photo_camera.py`.

## How to notice it

You move a rock so that it fits one photo, and it stops fitting another.
