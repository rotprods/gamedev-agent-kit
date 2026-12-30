---
title: Drive a road network before you trust it
programs: OpenStreetMap, JavaScript
evidence: measured
date: 2026-12-28
status: active
---

# Drive a road network before you trust it

## What happened

A map had 65 separate pieces of road, and nobody had noticed. The demo joined gaps of less than 15 m by
itself, so it hid the fault. We joined them, and the check said that everything was connected. It still
did not work: one city had no way on to the motorway, so the trip to a town nearby took 14.6 km, and
another had no bridge for cars.

## Why

The viewer was repairing the map. And "one network" only says that some way exists, not that it is a good
one.

## How to avoid it

Measure four things:

1. How many separate pieces there are, with every automatic repair turned off.
2. The distance by road divided by the straight line, between places that matter. We look at anything
   above 2.3.
3. Streets less than 30 m apart that need more than 500 m by road.
4. Real trips, driven from start to end. Also by boat, if there is water.

## How to notice it

A vehicle ends somewhere else, or takes a strange way that is "correct".
