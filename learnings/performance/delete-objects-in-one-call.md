---
title: Delete many Blender objects in one call
programs: Blender, Python
evidence: measured
date: 2026-12-31
status: active
---

# Delete many Blender objects in one call

## What happened

A script that joined two large scenes went from 5 minutes to 1 after two changes: it linked objects to a
collection outside the scene, and it deleted in one call. We believed that both helped. We then measured each
one alone in Blender 5.3.1, in a scene of 20,000 small objects:

| Step | Time |
|---|---:|
| Delete 3,000 objects with `bpy.data.objects.remove`, one by one | 24.8 s |
| Delete the same 3,000 with `bpy.data.batch_remove` | 3.1 s |
| Link 5,000 objects to a collection inside the scene | 1.63 s |
| Link 5,000 objects to a collection outside it | 1.57 s |

Only the deletion mattered.

## Why

Each separate removal pays a cost that grows with the size of the file. One call for the whole list pays most
of it once.

## How to avoid it

1. Collect the objects in a list and call `bpy.data.batch_remove(objects)`.
2. When two changes go in together, time each one alone before you teach either of them.

## How to notice it

A cleanup takes far longer in the full scene than the same cleanup in a small one.
