---
title: Give a visual judge a good copy and five pixels of fault
programs: Blender 5.3.1, AI judges
evidence: measured
date: 2026-12-30
status: active
---

# Give a visual judge a good copy and five pixels of fault

## What happened

Four AI judges compared a good box with a faulty one (a latch, handle or box lifted by 2 to 20 mm, or a part removed).
They were right on 55 of 56 faulty pairs, with no false alarm on 24 equal pairs. They started to doubt at about 2 pixels.

## Why

With a good copy beside it, a difference is easy to see. A gap of 1 or 2 pixels is at the limit of the render.

## How to avoid it

1. Put a good version beside, and let the judge answer "none".
2. Move the camera closer until the fault is 5 pixels or more.
3. For contacts under 2 mm, measure the mesh.

This was one box, and the judges knew what kind of fault to look for. It says nothing about taste or realism.

## How to notice it

A judge looking at a single render misses a part that floats. We did not test judges without a reference.
