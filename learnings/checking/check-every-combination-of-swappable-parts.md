---
title: Check every combination of swappable parts
programs: Blender 4.5
evidence: measured
date: 2026-12-25
status: active
---

# Check every combination of swappable parts

## What happened

A weapon had parts that the player can swap: 3,456 valid combinations. A script went through all of them,
and moved each moving part along its whole range. The model started with 14 errors and ended with none.

We did not measure how many of those errors a sample would have missed.

## Why

Two parts that are right on their own can collide when they are mounted together, and nobody looks at that
pair by eye.

## How to avoid it

1. For each option, write what it needs and what it excludes, in a data file.
2. Make the list of valid combinations from that file, and check all of it.
3. Move doors, slides and wheels from one end to the other against everything that can be mounted.
4. Add wrong parts on purpose. Our check found 12 of 12.

## How to notice it

The report says "tested" and does not say how many combinations exist.
