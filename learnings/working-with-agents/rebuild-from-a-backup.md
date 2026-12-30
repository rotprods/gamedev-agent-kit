---
title: A backup exists when you have rebuilt something from it
programs: Python
evidence: measured
date: 2026-12-28
status: active
---

# A backup exists when you have rebuilt something from it

## What happened

Three times, the backup of a project was not complete. Files had been left out by their extension to save
space, and some of them were needed to build the map. We then unpacked the backup in an empty folder and
tried to build there. It failed at once: five small files were missing, and nobody had noticed.

## Why

We were checking that the file opened, not that it was enough.

## How to avoid it

1. Get the list of files that the program reads while it runs. Do not write it from memory.
2. Unpack the backup in an empty folder, and build there.
3. Do it again when a new kind of file appears.

## How to notice it

The backup has a list of extensions to leave out, or a note says "copied" and nothing else.
