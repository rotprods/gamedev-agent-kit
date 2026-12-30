---
title: Decide where things go, do not scatter them
programs: Python
evidence: observed
date: 2026-12-28
status: active
---

# Decide where things go, do not scatter them

## What happened

Farm land around a town was made with random numbers. From far away it was fine, but it had nothing of the
real place, and it was thrown away. The first villages of the same map came out as three equal copies of
one plan.

## Why

Filling with code is fast. But a place is known by its reasons: the field is there because of the canal,
and the bend because of the rock.

## How to avoid it

1. Put each thing that has a position there on purpose, and be able to say why.
2. Take fields, plots and roads from the aerial photo.
3. Let the code repeat parts that somebody has approved, measure and draw.
4. Keep random numbers for what has no meaning: the turn of a stone, the tone of a leaf. Fix the seed.

## How to notice it

There is a call to `random` in the code that decides where buildings go.
