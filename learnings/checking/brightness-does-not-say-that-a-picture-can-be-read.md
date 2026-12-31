---
title: Do not accept a picture because its brightness and contrast are normal
programs: Any renderer or engine
evidence: measured
date: 2026-12-30
status: active
---

# Do not accept a picture because its brightness and contrast are normal

## What happened

A check accepted a still by its mean and standard deviation of brightness (0.41 and 0.22). Nobody could read
the picture: the camera was inside the geometry. Sky was 0.4 % of the pixels, and brown surfaces filled 87 %
of the top band.

## Why

A dark roof over a light wall has a normal mean and a high contrast. The two numbers say nothing about where
things are.

## How to avoid it

1. Measure something that the view must contain, for example the share of sky, or of the target object.
2. Measure something that it must not contain, for example one colour that fills the top of the frame.
3. Keep the bad picture and check that your test rejects it.
4. Still open the picture. These numbers reject bad frames; they do not say that a frame is good.

## How to notice it

The check passes and you have not looked at the image.
