---
title: Tested on Linux does not mean tested
programs: Linux, macOS 26.5
evidence: observed
date: 2026-12-30
status: active
---

# Tested on Linux does not mean tested

## What happened

A shell script with every check of a project passed on Linux. On a Mac it could not finish, for three
reasons:

- The `grep` of macOS has no option `-P`.
- `timeout` is not installed. It comes with `brew install coreutils`.
- The compiler options `-mavx2 -mfma` do not exist on ARM.

## Why

Scripts use what the computer of their author has, and nobody writes it down.

## How to avoid it

1. Look for the commands that you need at the start, and stop with their name if one is missing.
2. Use Python or Perl instead of options that only one version of `grep` or `sed` has.
3. Choose compiler options from the processor that you find.
4. Write in the README on which systems you ran it, with the date.

## How to notice it

The README says "tested" and does not say where.
