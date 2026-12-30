---
title: Give LiDAR heights to whole buildings, not to their parts
programs: Blender 5.0, laspy
evidence: measured
date: 2026-12-30
status: active
---

# Give LiDAR heights to whole buildings, not to their parts

## What happened

A monument was drawn on OpenStreetMap in parts, with a height for each one. Our script put the LiDAR height on all
of them. A base of 3.65 m became 29.67 m, and a part that starts at 24 m got a height of 20.93 m. The tests with
made-up points had all passed.

The other way round, the map gave 39 m for the dome and the LiDAR measured 32.5 m.

## Why

LiDAR from a plane measures the highest surface. Everything that lies under a roof gets the height of that roof. And
a height on the map can count from another level, or be wrong.

## How to avoid it

1. Use LiDAR for the whole outline of a building: the eaves, the common roof height and the very top.
2. Keep the heights of the map for the parts, and take the missing ones from photos.
3. Compare the tallest part of the map with the top of the LiDAR. If they differ by more than 1 m, find out why.
4. Try the script with one real file. Made-up points only hold the cases that you thought of.

## How to notice it

Several parts of one building have almost the same height, or a part ends below the level where it starts.
