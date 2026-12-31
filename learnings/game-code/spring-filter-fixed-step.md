---
title: A spring that follows a value explodes at a low frame rate
programs: any engine
evidence: measured
date: 2026-12-31
status: active
---

# A spring that follows a value explodes at a low frame rate

## What happened

A filter moved a value towards its target with one step for each drawn frame:
`v += h * (w * w * (target - x) - 2 * w * v)`, then `x += h * v`. In our calculation it grew without limit at 30 frames per
second with w = 32, and at 60 with w = 60. At 144 both were fine. We ran the numbers, not a game.

## Why

The step is too long for the speed of the spring.

## How to avoid it

Step it at a fixed 1/120 s, as many times as the frame needs. Or use the exact solution of the spring.

## How to notice it

Run the game at 30 frames per second and look for a value that jumps from side to side and grows.
