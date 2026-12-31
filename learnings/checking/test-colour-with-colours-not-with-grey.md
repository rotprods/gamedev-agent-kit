---
title: A grey card hides the colour error of a video
programs: ffmpeg
evidence: measured
date: 2026-12-31
status: active
---

# A grey card hides the colour error of a video

## What happened

We encoded flat patches as yuv420p video and read them back as RGB with ffmpeg 6.1.1. Colour patches came back 0.9 to 1.5
steps of 255 darker. With the scaler flags `area+accurate_rnd+full_chroma_int` the error was under 0.1. A flat grey patch showed
no error with either setting.

## Why

Grey has no colour signal, so the rounding of the colour channels never shows in it.

## How to avoid it

Set those flags when you turn video frames into pictures that a program will compare. Test the path with several colours.

## How to notice it

Send known colour patches through the same encode and decode, and compare the mean of each channel.
