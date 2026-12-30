---
title: With 8 GB of memory, render one view per process
programs: Blender 5.3, macOS
evidence: measured
date: 2026-12-29
status: active
---

# With 8 GB of memory, render one view per process

## What happened

A scene with 5 million triangles stopped on its second view: Blender used 0 % of the processor for two
minutes. While it rendered a video, free disk space fell from 2.8 GB to 601 MB, because macOS had made five
swap files of 1 GB each.

## Why

With `render.use_persistent_data` on, Blender keeps the scene in memory between views. When it does not
fit, macOS writes it to disk.

## How to avoid it

1. Start one Blender process for each view.
2. Render video in short parts that can continue after a stop. Ours had 20 frames.
3. Make a copy of the scene without what the camera never sees. Ours went from 5.1 to 2.7 million triangles.
4. Stop when little disk space is left. Wait before you measure it again: the space comes back, but not at
   once.
5. Measure three frames before you start 240.

## How to notice it

- Blender stays at 0 % of the processor for more than a minute.
- Free disk space falls in steps of 1 GB.
- `sysctl vm.swapusage` shows more than 4 GB in use.
