---
title: Keep your own copy of map data that expires
programs: Overture Maps
evidence: cited
date: 2026-12-31
status: active
---

# Keep your own copy of map data that expires

## What happened

We wrote that a map extract needed no copy, because "it can be downloaded again". It cannot. Overture keeps each release for
60 days at most, that is two monthly releases, and then removes the files
([retention policy](https://github.com/OvertureMaps/docs/blob/main/docs/release-calendar.mdx)).

## Why

A project that lasts longer than the data cannot be rebuilt from its scripts. A newer release has other buildings and other
outlines.

## How to avoid it

1. Before you skip a copy, read how long the source keeps that version.
2. Save the extract of your area outside the machine, with the release, the date, the licence and a checksum.
3. Put the release in the script, not "latest".

## How to notice it

The script has an address with a date in it.
