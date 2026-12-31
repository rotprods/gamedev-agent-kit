---
title: Give each parallel build its own temporary files
programs: Blender, Python
evidence: observed
date: 2026-12-30
status: active
---

# Give each parallel build its own temporary files

## What happened

Several plants were built at the same time in one folder. Each build wrote its textures to the same two
temporary names. Some builds stopped. Others could load the picture of another plant and finish.

## Why

The temporary file name did not depend on the thing that was built. A script that is safe alone is not safe
twice at once.

## How to avoid it

1. Put the name of the item, or a new temporary folder, in every temporary path.
2. For a file that all builds must share, take a lock while one writes it.
3. Run two builds at once on purpose and compare their files with builds run one by one.

## How to notice it

A model with the texture of another one, or a failure that does not happen when you run it alone.
