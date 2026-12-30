---
title: Measure how aligned a group of animals is
programs: Python, Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Measure how aligned a group of animals is

## What happened

We simulated a shoal with the usual rules: stay near, do not touch, go the same way. In a still picture it looked
good. A reviewer took the mean direction of all the fish: 0.99, where 1 is perfect formation. They were
marching.

With less copying and more doubt in each fish it went down to 0.30 to 0.37, and they looked like fish in a
pool.

Birds had the same kind of error. Swallows flew at 20 m/s, with peaks of 45. Now they fly at about 7.

## Why

The rules of a flock pull towards order, and nothing pulls the other way. A still picture hides both the
order and the speed.

## How to avoid it

1. Take the direction of each animal as a vector of length 1. The length of the mean vector is the alignment.
2. Decide the number before you simulate. A travelling shoal is high. Fish that rest or feed are low.
3. Measure the speed in m/s and compare it with the real animal.
4. Turn each animal to where it moves, or some will swim backwards.
5. Check the depth under each one. A group with its home on dry land fails whatever the margin is.

## How to notice it

All of them turn at the same time.
