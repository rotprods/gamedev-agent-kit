---
title: A pose shorter than a frame may never be drawn
programs: any real-time engine
evidence: measured
date: 2026-12-31
status: active
---

# A pose shorter than a frame may never be drawn

## What happened

A blink curve closes in 134 ms and stays closed for 4 ms. We ran its formula 20,000 times with random starts. We did not draw
it. The worst blink reached 88 % closed at 30 frames per second and 95 % at 60. About half of the blinks never
reached 98 % at 60. A logic step of 120 Hz did not change it.

## Why

The drawn frames fall before and after the closed moment.

## How to avoid it

Keep the extreme: when the curve has passed it, draw at least one frame at the full value. The same holds for the flash
of a shot, a foot that touches the ground and lips that close on p, b or m.

## How to notice it

Log the value that each drawn frame used, at 30, 60 and 144 frames per second. A capture at a chosen time does not show it.
