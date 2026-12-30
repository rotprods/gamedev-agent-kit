---
title: A small error in pixels does not prove the camera
programs: Python
evidence: measured
date: 2026-12-30
status: active
---

# A small error in pixels does not prove the camera

## What happened

We spoiled three simulated cameras and solved them again, six times for each case. The mean error in pixels was always
about 0.2 % of the width. The worst camera was another thing. The first guess of the focal was wrong by 0.05 image widths
in the first two rows, and by 0.01, as from a phone, in the last two:

| What we gave | Distance to its real place |
|---|---|
| 12 points on the rock | 1.38 m |
| the same, and two far points | 0.72 m |
| the same, and the focal of the phone | 0.55 m |
| both | 0.33 m |

## Why

Going back and zooming in give almost the same picture. If all the points are at a similar distance, nothing says
which of the two it was.

## How to avoid it

1. Take the focal from the EXIF of the photo, and let it move little.
2. Add two or more far points: a peak, a tower, the horizon.
3. Check the result with something that you did not use to solve it.

## How to notice it

The focal of the solution is far from that of the phone, with a very good score.
