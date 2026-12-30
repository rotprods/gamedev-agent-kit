---
title: Measure how deep a hand goes in, and how much of it
programs: Blender 4.5
evidence: measured
date: 2026-12-25
status: active
---

# Measure how deep a hand goes in, and how much of it

## What happened

A hand on a weapon went 22 mm into it. The number was bad enough to make the whole pose again. But only 1
% of the vertices were inside: it was one finger.

When we looked only at the grip, the index finger ended up too low to reach the trigger.

## Why

The deepest point says how bad the worst finger is. It says nothing about the rest of the hand.

## How to avoid it

1. Close each finger until it touches the part, and save that pose. Do not place fingers by eye.
2. Measure the deepest point and the share of vertices inside, and read them together.
3. Try several heights of the hand, and add up the cost of the grip and of the trigger.

## How to notice it

You are about to make a whole pose again because of one number.
