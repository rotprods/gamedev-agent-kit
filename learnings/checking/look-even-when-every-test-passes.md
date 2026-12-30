---
title: Look at the scene even when every test passes
programs: Blender 5.3
evidence: observed
date: 2026-12-29
status: active
---

# Look at the scene even when every test passes

## What happened

A model of a real canyon passed its 28 tests: geometry, scene and outlines against photos. Two faults were
still there. One was a white tray at the top of the waterfall. The other was a camera on the wrong slope.

Close-ups had already shown more: frogs 3 to 6 cm above the ground, wings that did not render and a buried
medal. No test measured any of that. Two agents that had not built the scene found 22 defects in it.

## Why

A test measures only what somebody thought of measuring. One photo was not among the tested outlines, and
nothing checked that objects touch the ground.

## How to avoid it

1. Compare the render with **every** reference, not only with those that have a test.
2. Render each animal and object from close up.
3. Walk through the place from points that are in no photo.
4. Ask an agent that built nothing to look at it.
5. Turn each fault that you see into a test.

## How to notice it

You are about to write "all green" or "finished", and there is a reference that you have not compared.
