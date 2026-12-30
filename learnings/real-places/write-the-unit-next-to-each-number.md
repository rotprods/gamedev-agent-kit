---
title: Write the unit and the coordinate system next to each number
programs: OpenStreetMap, Python
evidence: measured
date: 2026-12-28
status: active
---

# Write the unit and the coordinate system next to each number

## What happened

Three faults in the same map:

- The radius of the bends was measured in degrees, so the numbers meant nothing.
- A landmark was going to be 280 m from its place. The point in the data was that of the village, not that
  of the building.
- Some layers looked like longitude and latitude. They were metres divided by a constant, so that a map
  viewer would open them.

## Why

A number without a unit can be read in several ways, and none of them gives an error.

## How to avoid it

1. Convert to metres of the game when you read the file, and use nothing else after that.
2. Write the unit in the name: `radius_m = 30`, not `radius = 30`.
3. Check each important place with a second source.
4. Before you trust a layer, look for a building that you know in it.

## How to notice it

A radius or a distance has a value that makes no sense, or a landmark has only one source.
