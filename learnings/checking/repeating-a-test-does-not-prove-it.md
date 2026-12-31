---
title: The same number twice does not prove that the test is right
programs: Python
evidence: measured
date: 2026-12-31
status: active
---

# The same number twice does not prove that the test is right

## What happened

An experiment said that 49 % of some generated levels could not be finished. A second session ran it again, got the same 49 %
and accepted it. A reviewer who had not written it looked at how a landing was tested: only at the position of each tick, so a fast
fall went through thin floors. With the path between two ticks tested too, it was 2 %.

## Why

Running a program again shows that it always gives the same answer. It does not show that it measures what its name says.

## How to avoid it

1. Before you accept a surprising number, write what else could give it. Test that first.
2. Draw some of the cases that failed and follow them one by one.
3. Measure it in a second way, with other code.
4. Give the test to somebody who did not write it, and ask how it could be wrong.

## How to notice it

The only proof of a number is that it came out again.
