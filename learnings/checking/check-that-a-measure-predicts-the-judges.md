---
title: Do not trust an image measure until it predicts a new pair
programs: Blender 5.3.1, Python
evidence: measured
date: 2026-12-30
status: active
---

# Do not trust an image measure until it predicts a new pair

## What happened

We measured marked area, contrast of large marks and calm area at 200 × 150 pixels. It ordered two pairs of worn boxes
as the judges had. We then built a third box that passed it, and 0 of 4 judges chose that box.

## Why

The measure rewarded large marks, which the judges read as smooth paint. It was made from the pairs that it explained.

## How to avoid it

1. Write the limits before you render.
2. Treat a measure as a guess until it ranks boxes that were not used to make it.
3. Add a control that should not win. Ours won, which showed the mistake.

## How to notice it

The number goes up and people, or judges, like the picture less.
