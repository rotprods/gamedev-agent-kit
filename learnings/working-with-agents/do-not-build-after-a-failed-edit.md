---
title: Do not build if the edit before it failed
programs: Blender 5.3, Python
evidence: observed
date: 2026-12-29
status: active
---

# Do not build if the edit before it failed

## What happened

Twice, a script that edits several files stopped halfway. Some changes were in and others were not. The
next command built and rendered the scene all the same, and we judged a picture that did not have the
change.

## Why

The commands were joined with `;`, which goes on after an error. The message was far above the result.

## How to avoid it

1. Join edit, check and build with `&&`.
2. In the script, check that every text to replace is there before you write the first file.
3. If the result does not change, suspect first that the edit is not in.

## How to notice it

The new render is identical to the one before.
