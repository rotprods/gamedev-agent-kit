---
title: An edge score that accepts any near edge can pass a wrong shape
programs: Python, Blender
evidence: measured
date: 2026-12-29
status: active
---

# An edge score that accepts any near edge can pass a wrong shape

## What happened

An automatic score compared the lines of a grey render with the lines of a photo. It passed a shape whose
overlap with the sky of the photo was 0.

## Why

For each line of the photo, the score looked for any edge of the render nearby. Shading and the outline of
other objects give edges almost everywhere, so there is nearly always one.

## How to avoid it

1. Use only edges from depth breaks and from the sky line.
2. Measure in both directions: photo to render and render to photo.
3. Give the score a shape that is plainly wrong. It must fail before you trust a pass.
4. Look at the photo and the grey render side by side.

## How to notice it

The score is good and you cannot find the object in the render.
