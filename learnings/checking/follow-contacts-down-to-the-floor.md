---
title: Follow the contacts of each part down to the floor
programs: Blender 4.5
evidence: measured
date: 2026-12-25
status: active
---

# Follow the contacts of each part down to the floor

## What happened

A script looked for gaps between each part and the part that holds it. It accepted two parts that floated
in the air, because each one was resting on the other. There was no gap between them.

The published script that we started from had the same fault, and so did our first version of it.

## Why

"It touches something" is not the same as "something holds it".

## How to avoid it

1. For each part, write which part or parts hold it.
2. Start from the parts that touch the floor, and go from contact to contact.
3. Every part that you have not reached at the end is floating, even if it touches another one.
4. Test it with two parts in the air that hold each other.

## How to notice it

The check says that there are no gaps, and in the picture something has no support.
