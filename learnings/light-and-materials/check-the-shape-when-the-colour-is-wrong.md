---
title: Check the shape when the colour looks wrong
programs: Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Check the shape when the colour looks wrong

## What happened

The water near the camera was milky turquoise, and in the photo you could see the sand. We changed the tint.
It was not the tint. The model was 1.6 to 2.1 m deep there, and the photo shows about 40 cm. We added a
shelf of sand, and the colour was right without touching the material.

The same happened with the light. A plant that hung in the sun should have been in the shade: a wall was missing
behind it.

## Why

Much of the colour in a picture is geometry: how deep the water is, what makes shade, what is reflected. A
material that is changed to hide a wrong shape is then wrong in all the other views.

## How to avoid it

1. Before you change a material, measure the shape at that place: depth, distance, what stands in front of the
   sun.
2. Compare it with the photo in metres.
3. Make the colour of water depend on its depth. Then the shape corrects the colour.
4. Change the material only if the shape is right.

## How to notice it

A material needs a special value for one camera only.
