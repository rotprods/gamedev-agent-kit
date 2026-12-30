---
title: Tell Blender that a property changed before you test it
programs: Blender 5.3
evidence: observed
date: 2026-12-29
status: active
---

# Tell Blender that a property changed before you test it

## What happened

A test said that 23 candles did not light up at night, and we wrote it down as a fault of the scene. The
scene was right. The test wrote a custom property of the scene from Python, and the drivers never noticed.

## Why

Writing a custom property from Python does not mark the scene as changed. When the frame is set again,
Blender uses the old values.

## How to avoid it

```python
scene["night"] = 1.0
scene.update_tag()
scene.frame_set(scene.frame_current)
```

When a test fails, read the value by hand in the smallest case before you blame the scene. Do not lower
the limit of the test to make it pass.

## How to notice it

A driver works when you move the slider and not from a script, or the night render is equal to the day
one.
