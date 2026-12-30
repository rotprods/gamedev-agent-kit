---
title: Get the size of a town from its houses, not the other way round
programs: Python
evidence: observed
date: 2026-12-28
status: active
---

# Get the size of a town from its houses, not the other way round

## What happened

Three towns, one after another, looked like a camp: a few houses far from each other. Each time we had
drawn the edge of the town first, and then spread the houses inside.

## Why

In a real old town, houses share walls and make the street. If there are fewer houses, the town is
smaller. It is not emptier.

## How to avoid it

1. Count the houses that you will have, and the metres of front that they add up to.
2. Get the length of the streets and the size of the square from that.
3. Ask for houses along at least 70 % of each street that the player walks on, and measure it with a
   script. That number is our choice, not a rule.
4. If there is street left over, make the plan smaller. Do not make the houses wider.

## How to notice it

Behind a row of houses there is an empty block.
