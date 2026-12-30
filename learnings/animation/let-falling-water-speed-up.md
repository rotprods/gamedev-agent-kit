---
title: Let falling water speed up
programs: Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Let falling water speed up

## What happened

A waterfall looked like a ribbon. Its pattern went down at 1.47 m/s from top to bottom. After a fall of 3.7 m,
water goes at 8.5 m/s.

## Why

The texture was laid in metres, and moved at one speed. Falling water does not: `v = sqrt(2 * g * h)`. The
pattern must also get longer on its way down.

## How to avoid it

1. Lay the texture along the fall in **seconds since the edge**, and not in metres: `t = sqrt(2 * h / g)`. If
   the texture moves at a constant speed in seconds, the water speeds up and stretches by itself.
2. Use several sheets of different width that open towards the bottom, with eaten edges. One sheet is a
   ribbon.
3. Let the river bend over the edge. The first sheet starts at the level of the river, or a white tray
   appears.
4. Add drops that follow their own curve, and foam with height at the foot.

## How to notice it

The waterfall has the same width and the same pattern at the top and at the bottom.
