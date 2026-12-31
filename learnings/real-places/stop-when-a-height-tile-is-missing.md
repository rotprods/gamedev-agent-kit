---
title: Stop when a height tile is missing
programs: Python, elevation rasters
evidence: measured
date: 2026-12-30
status: active
---

# Stop when a height tile is missing

## What happened

Scripts built terrain from a set of height sheets. Without some sheets, three towns ended with no error and
a false ground, up to 217 m from the real one. The scripts also wrote it over the good file. In another place
only one tile was read, and a village that lies where two tiles meet lost a hill: 0 m where the ground
reaches 206 m.

## Why

The loop skipped a file that was not there and left its cells empty or at zero. An empty height looks like
a valid height to the next step.

## How to avoid it

1. List the tiles that the area needs, from its box. Stop if one is missing.
2. After reading, stop if a whole edge of the grid is zero or has no data.
3. Write to a new file, and replace the old one only after the checks pass.
4. Keep a checksum of each downloaded tile.

## How to notice it

A flat strip or a straight step in the ground, or a mountain in a photo that the model does not have.
