---
title: Rock needs steps and blocks, not more noise
programs: Blender 5.3
evidence: observed
date: 2026-12-30
status: active
---

# Rock needs steps and blocks, not more noise

## What happened

A limestone hill made with smooth noise looked like a sand dune. Two rounds of changes to the noise did
not help. With layers in steps and broken blocks, it was read as limestone at the first try.

In another scene, layers that repeated at the same distance looked like whipped cream.

## Why

Rock breaks along layers and cracks. It has flat faces and sharp edges, and no two layers are equally
thick. Noise has none of that.

## How to avoid it

1. Look at how that kind of rock breaks in a photo, before you open the editor.
2. Make layers of different thickness, in steps.
3. Cut blocks out of them, and leave some at the foot.
4. Use noise only at the end, for the small relief.
5. Put the photo on top of the render, from the same camera.

## How to notice it

You are changing the scale of the noise for the second time.
