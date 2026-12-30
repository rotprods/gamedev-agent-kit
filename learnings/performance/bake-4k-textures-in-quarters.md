---
title: Bake a 4K texture in quarters when memory is short
programs: Blender 4.5
evidence: measured
date: 2026-12-25
status: active
---

# Bake a 4K texture in quarters when memory is short

## What happened

Baking a 4096 px texture in one go stopped a computer with 2 GB of memory. In four parts of 2048 px it
finished.

## Why

The memory that a bake needs grows with the number of pixels. Double the side, and it is four times as
many.

## How to avoid it

1. Bake four parts of 2048 px, and join them.
2. Run one Blender at a time.
3. Keep textures small in test renders. Use 4K only for the export.
4. Do not save anything that you need in `/tmp`.

## How to notice it

The computer stops answering during a bake, or Blender closes without an error.
