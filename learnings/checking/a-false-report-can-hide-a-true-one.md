---
title: Print every place that a check reports, not only the worst one
programs: Blender 5.0, Python 3.11
evidence: measured
date: 2026-12-31
status: active
---

# Print every place that a check reports, not only the worst one

## What happened

A program that looks for skin through clothes passed its tests on simple tubes. On a real body it reported about 230 points, all of them
false: it looked in through the eye sockets and into the open shoes. We then pushed the belly through the blouse on purpose. The program found
the 223 new points, but it printed a total that went from 247 to 241 and one place, still on the foot. Nobody could have seen the fault.

## Why

It printed the total and the deepest point. A false point was the deepest, so it stood in front of all the others.

## How to avoid it

1. Count the reports by part, and print every part with its number.
2. Try the program on the most complex real thing that you have, not only on simple shapes made for the test.
3. Plant a fault in a thing that already has false reports, and read what the program **prints**, not what it computes.
4. Remove the cause of the false reports. Here, one test more took the 230 points down to 19.

## How to notice it

You plant a fault and the message stays almost the same.
