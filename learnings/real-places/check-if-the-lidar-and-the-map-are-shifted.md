---
title: Check if the LiDAR and the map are shifted
programs: Blender 5.0, laspy, OpenStreetMap
evidence: measured
date: 2026-12-30
status: active
---

# Check if the LiDAR and the map are shifted

## What happened

We compared a finished model with 7,300 LiDAR points of its roof. In the middle of each surface the error was a few
centimetres, and at the edges it was metres. When we moved the points 0.7 m to the west and 0.8 m to the north,
the part within half a metre went from 62 % to 83 %.

## Why

The LiDAR used the official system of the country (NAD83), and the map follows GPS (WGS84). In Washington the two are 1.1 m
apart, in the same direction that we found. In Spain, ETRS89 and GPS are also about 1 m apart. Programs often
convert between them as if they were equal, and do not say so.

It depends on who drew the map. If it was traced over an official aerial photo, it may agree with the LiDAR.

## How to avoid it

1. Do not trust a height that you read at less than 1.5 m from an edge.
2. Compare the edge of a big roof on all its sides. If the error has opposite signs on opposite sides, it is a shift.
3. Try small moves of the points and keep the one with most points close to the surface.
4. Move one of the two once, for the whole place, and write by how much. Do not change the building.

## How to notice it

The heights agree in the middle of the roofs and fail along the edges, always on the same side.
