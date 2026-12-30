---
title: Send time around a circle to close a loop
programs: Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Send time around a circle to close a loop

## What happened

A ten second loop had animals that closed well, and water and wind that jumped at the join. All the pictures
were good. A reviewer found it by reading the code.

Now the noise closes. In a view of a waterfall the frame after the last one differs from the first by 0.57
of 255, and a frame from inside the loop by 4.76. In a view with fish, 1.40 and 15.1.

## Why

Noise that moves forward in a straight line never comes back. The rest of the scene does, so only the noise
jumps.

## How to avoid it

1. Do not add time to one axis of the noise. Move along a circle: `cos` of the time on one axis and `sin` on
   another, with one turn for each loop. 4D noise gives a spare axis.
2. For a speed `v` and a loop of `T` seconds, the radius is `v * T / (2 * pi)`.
3. Waves, gusts and wings make a **whole number** of turns in each loop.
4. Render three small frames with the same seed: the first, the one after the last, and one from inside. The first
   two must be nearly equal, and the third must not. Without the third, a scene where nothing moves passes.

The script `check_loop.py` of the plugin
[real-place-modeler](https://github.com/rotprods/gamedev-agent-kit/tree/main/plugins/real-place-modeler) does the
last step.

## How to notice it

There is a small jump each time that the video starts again, or nobody has looked at the join.
