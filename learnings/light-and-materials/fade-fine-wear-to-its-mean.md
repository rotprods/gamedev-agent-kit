---
title: Fade fine wear to its mean, and keep metal apart from paint
programs: Three.js r188, WebGL2
evidence: measured
date: 2026-12-30
status: active
---

# Fade fine wear to its mean, and keep metal apart from paint

## What happened

On a 1 m box with 4.5 mm specks, fading the specks to zero changed the brightness by up to 34 % from far away. Fading to
the mean held it within 0.3 % without metal. With bare metal the plain mix made the box 38 % too bright at 40 m. A
texture with mipmaps did the same (39 %).

## Why

The shader takes matte colour as colour × (1 − metal). Half paint and half metal gives a grey that neither has.

## How to avoid it

With w as the worn share: diffuse = paint × (1 − w), specular = mix(0.04, metal, w), and set roughness by the share of
reflected light. It held within 0.7 % from 1 to 40 m and cost 0.10 ms at 3840 × 2160 on an Apple M1. Use a mean for each
zone: one mean for the whole object erases the worn edges.

## How to notice it

A worn metal object turns pale or milky as it moves away.
