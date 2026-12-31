---
title: See each check fail once before you trust it
programs: C++20, Python
evidence: measured
date: 2026-12-25
status: active
---

# See each check fail once before you trust it

## What happened

We added faults on purpose to a small game: 9 in the rules and 7 in the code that connects them to the
engine. The tests found all 16. Before that, one of our own tests was wrong. It failed all the time, so it
seemed to find faults that it knew nothing about.

In another project, one check hid its result behind a time limit, and another looked for the text of an
old version and failed with the good one.

## Why

A check that is always green and a check that is always red look the same as a good one, until something
changes.

## How to avoid it

1. Run the checks on correct code first. A test that fails for another reason also seems to catch every fault. If they are not green, stop: nothing after that proves anything.
2. Break the code on purpose, one fault at a time, and see which check goes red.
3. If a fault survives, write the missing check.
4. Treat a time limit that runs out as a failure, and say it.

## How to notice it

A check has never been red, or it ended with exit code 124, which `timeout` returns when time runs out.
