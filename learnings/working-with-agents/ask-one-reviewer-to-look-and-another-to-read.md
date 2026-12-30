---
title: Ask one reviewer to look and another to read
programs: Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Ask one reviewer to look and another to read

## What happened

We gave a scene to two agents that had not built it. One compared the renders with the photos. The other read
the code and measured the data. They found 22 defects. The waterfall and the shoal were in both lists, each time
for a different reason. The other 18 were in one list only.

The one that looked found 12: a waterfall like a ribbon, black fish, moss like paint, bare hills. The one that
read found 10: a loop that jumped, a shoal in formation, birds at 20 m/s, a sound that lasted ten times too
long.

## Why

A picture does not show time, sound or speed. The code does not show that something looks ugly.

## How to avoid it

1. Use two reviewers with different material, and not two with the same.
2. Give the first one pictures from the same cameras as the photos. Ask what gives the render away.
3. Give the second one the code and the numbers. Ask what is impossible in the real world.
4. Ask both also for what works and must not be touched.
5. Do not tell either of them what you think is wrong.

## How to notice it

Your reviewer only speaks of what you can see in a still picture.
