---
title: Find the sun of a photo with several conditions at once
programs: Blender 5.3
evidence: measured
date: 2026-12-29
status: active
---

# Find the sun of a photo with several conditions at once

## What happened

We wanted the same light as in a photo. We got three answers, one after another: late afternoon, early
morning and midday. All were wrong, and two had already been accepted as good.

Asking for a lit wall, shaded plants and shaded water **at the same time** gave a fourth one, the middle of
the morning: azimuth 122°, height 40°.

## Why

Many positions of the sun meet one condition. The first search also ran before the back wall was modelled,
so its shadow was missing.

## How to avoid it

1. Mark areas in the sun and areas in the shade on the photo.
2. Try every azimuth and height, and score all the areas together.
3. Search again each time that the geometry changes.
4. Do not state the time of day until every area agrees.

## How to notice it

The search gives several answers with almost the same score, or you are using a single area.
