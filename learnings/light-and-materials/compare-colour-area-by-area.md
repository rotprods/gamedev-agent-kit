---
title: Compare colours area by area, not in the whole picture
programs: Blender 5.3, Python
evidence: measured
date: 2026-12-30
status: active
---

# Compare colours area by area, not in the whole picture

## What happened

A render of a town did not have the colour of its photo. We measured the same areas in both pictures. The
houses were 8 % too light, the hill 15 % too dark, and the sky had twice the saturation.

## Why

One change to the whole picture would have made one of the three better and the other two worse.

## How to avoid it

1. Render from the same camera as the photo.
2. Mark the same areas in both: walls, ground, plants, sky.
3. Compare the mean and the percentiles of each area.
4. Correct the material or the light of the worst one, and measure again.

## How to notice it

You move exposure or contrast, and each time a different part looks wrong.
