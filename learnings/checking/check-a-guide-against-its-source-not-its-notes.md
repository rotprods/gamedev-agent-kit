---
title: Check a guide against its source, not against the notes about it
programs: any guide written by agents from other people's code
evidence: measured
date: 2026-12-31
status: active
---

# Check a guide against its source, not against the notes about it

## What happened

One group of agents read open source projects and wrote notes. Every quote in the notes was looked up again, and none was wrong. Other
agents wrote fifteen guides from those notes, and recomputed the formulas. We read the guides too, and they looked right.

Then five agents that had written nothing went back to the code. They checked 469 claims: 89 were wrong. In an earlier set of fourteen
guides, 15 of about 120 were wrong.

Typical faults: a distance on the ground read as a distance in space, a half angle read as the whole angle, a missing "at least one",
two steps in the opposite order, a factor left out of a formula, a "we do not know" that the code answered two lines further on.

## Why

A quote proves that a line exists, not that it was understood. Each hand-over drops conditions: the note keeps the number and loses
the `max`, the `if` or the unit. The writer cannot see it, because the note reads as complete. A formula can also be sound and still not
be the one in the source.

## How to avoid it

- Let somebody who wrote neither the notes nor the guide compare the guide with the code. Ask only for what is wrong, with the line.
- Tell them the usual faults: sign, unit, plane or space, limits, order, missing case, undefined term.
- Correct the notes and the graph too, or the next guide repeats the mistake.
- Open the worst corrections yourself before you accept them.

## How to notice it

Look for "our reading", "not in what we read" and formulas with a term that nobody defines. For many of them the answer was in the
source.
