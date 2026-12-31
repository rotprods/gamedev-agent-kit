---
title: Stop when the light version of a model is missing
programs: Blender 5.3, Three.js
evidence: measured
date: 2026-12-31
status: active
---

# Stop when the light version of a model is missing

## What happened

A viewer of a landscape drew 22 million triangles. A level of detail of one plant was missing, and a `try` hid it and used the
full plant for the far copies. With the level in place and an export that stops when one is missing, it draws 2.6 million.

## Why

The fallback gives the right picture and the wrong cost, so nothing looks broken.

## How to avoid it

1. In the export, stop when a level is missing, and print its name.
2. Catch only the error that you expect, and never without a line in the log.
3. Print the triangles of each kind, copies included, and set a limit for the total.

## How to notice it

It is slow, and the picture is perfect.
