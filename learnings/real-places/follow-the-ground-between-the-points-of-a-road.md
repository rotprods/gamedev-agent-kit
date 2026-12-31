---
title: A road that is right at its points still sinks into the ground between them
programs: Blender, any engine
evidence: measured
date: 2026-12-31
status: active
---

# A road that is right at its points still sinks into the ground between them

## What happened

We laid simple flat ribbons along the real streets of two towns, on a public height grid, and measured where the ground came
up through the road.

| Town | A point every 8 m | Every 1 m, five across |
|---|---|---|
| Steep | 4,612 places | 1,838 places |
| Nearly flat | 945 places | 94 places |

## Why

Between two points the road is a straight line and the ground is not. Across the road only the middle had been measured, so
on a side slope one edge goes under.

## How to avoid it

Take the height every metre or so along the street and at several points across it. This is not enough on steep streets: there
you also cut the ground to the road, or lift the road over the highest ground below it.

## How to notice it

Trace down along the finished surface, middle and edges, not only at the points that you placed. The kit has
`check_streets.py` in the skill `model-real-place`.
