---
title: Get a plan from a 360 photo
programs: Python
evidence: observed
date: 2026-12-30
status: active
---

# Get a plan from a 360 photo

## What happened

The map had the outline of a natural pool, drawn by hand by somebody. Its shape was wrong. The aerial photo
did not help, because trees and shadows covered the shore. There was no LiDAR yet.

There was a free 360 photo taken from above the water. We put each of its pixels on the flat surface of the
water, and got a picture from above with a grid in metres. The shore of the map and the real one could be
compared, and we corrected the pool.

## Why

A 360 photo knows the direction of every pixel. Water is flat, and its height is known. A direction and a
flat surface give one place.

## How to avoid it

1. Estimate where the photo was taken, in metres, and the direction of its centre.
2. For each square of the plan, take the direction from the camera to that place on the water.
3. Column of the photo: `(azimuth - centre) / 360 + 0.5`, by the width. Row: `0.5 - elevation / 180`, by the
   height.
4. Draw a grid in metres on top, and the outline of the map.
5. Move the camera until two things that you know fall on their place. Then correct the outline.

It is only true for what is at the height of the water. A rock or a wall looks stretched away from the camera.
Look at the licence before you use the photo for more than measuring.

## How to notice it

You have no good view from above, and there is a 360 photo that you use only to look at.
