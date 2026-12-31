---
title: Try a map reader on a second place
programs: OpenStreetMap, Python
evidence: observed
date: 2026-12-31
status: active
---

# Try a map reader on a second place

## What happened

A program that read buildings from OpenStreetMap worked in the first place. In the second, a town hall and a palace next to the
main square were missing, with no warning. Both have a courtyard, so the map draws them as a relation with an inner ring, and the
program read only simple outlines. The first place had none that mattered.

## Why

A program is correct for the cases that its first place has. Large old buildings are those with courtyards, and also those that
people recognise.

## How to avoid it

1. Run it on a second place that is different: an old centre after a suburb.
2. Print what was left out, by kind. Zero has to be printed too.
3. Check by name that the five best known buildings are there.
4. Read relations, join their pieces and stop when a ring does not close.

## How to notice it

There is an empty plot where the aerial photo shows a large roof.
