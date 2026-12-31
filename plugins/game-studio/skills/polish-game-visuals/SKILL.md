---
name: polish-game-visuals
description: Use when a game, 3D scene or render works but looks flat, fake, plastic, cheap or unfinished, when somebody asks to make it more realistic or more professional, or when effects have to be added without losing frame rate.
---

# Polish game visuals

Repair the fault that the player sees most, one change at a time, and prove each one with pictures and milliseconds.

## 1. Fix the frame

Write down who looks and from where, the device and its frame time, the style in one line, what must not change, and the limits: 8
passes (our starting value), 2 tries for each fault. What the user praised is protected.

## 2. Baseline

1. Make a branch or a copy. Find the source of each asset; do not edit exports.
2. Save three fixed views (normal play, the slowest place, a low close-up) and one route of 10 s with the same input and seed.
3. Record GPU time with the frame cap off: median and slowest 1 %.
   For a still render without a game, use render time at a fixed size and sample count, and leave the route out.
4. Capture twice with no change. If the pictures differ, freeze clouds, seeds and exposure first.

If you cannot run the project, say so and give instructions, not claims.

## 3. Name up to five faults

For each: the place in the picture, what is seen, what the repaired picture shows, and the camera that proves it.
"Needs realism" is not a fault. Sort by how often the player sees it. Between equals, use the order of this table.

| Order | You see | Do first |
|---|---|---|
| 0 | Black slots, holes, flickering patches | The geometry: two faces in one plane, gaps, faces turned round |
| 1 | Too dark, burnt, or colours that shift | Exposure on a grey ball, then the tone curve (AgX or ACES). Tone map once |
| 2 | Sky, light and reflections disagree | One sky for all three: an HDRI, or a gradient without a sun, with the sun lamp where the sun is in the image, and not counted twice. On a grey card, sun to sky is about 4 to 1 at noon |
| 3 | Black or yellow shade | Bounce light and a bluer sky, compared with a photo. Not saturation |
| 4 | A box, a toy, no scale | Outline and proportion, bevels, a 1.8 m figure beside it |
| 5 | Things float | Shadow area fitted to what is seen, contact shadows, ambient occlusion on indirect light only |
| 6 | Plastic | A different mean roughness for each material, then variation at three sizes, then fine normals |
| 7 | Too clean, or dirt everywhere | Marks with a cause. On props: small, high contrast, on the faces that are seen, with calm areas between (tested on one box, not on walls) |
| 8 | Repeated tiles | Macro variation, turned tiles, blending by height |
| 9 | Dead water, wax or leaves | Water: depth colour and Fresnel. Skin and leaves: light through the thin parts |
| 10 | No depth | Height haze. Light shafts only where they say something |
| 11 | Actions feel weak | Particles born at the contact, in the direction of the force. Motion blur with an off switch |
| 12 | The parts do not belong together | Grading, last, with one hue kept for signals of the game |

Numbers, defaults of the engines and a test for each:
[light and materials](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/light-and-materials.md),
[ground and wear](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/ground-and-wear.md),
[water](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/water.md),
[rain and wet paving](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/rain-and-old-paving.md),
[shimmer, far shadows and lamps](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/steady-and-cheap-pictures.md),
[textures that match a scan](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/textures-that-match-a-scan.md),
[all techniques, one by one](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/technique-atlas.md). Open only the one that the fault needs.

## 4. One pass

1. Change one thing on one sample, from its source, behind a switch that gives the old picture back.
2. Capture the same views and route. If nothing changed, it was the wrong file or a cache.
3. Keep it only if the fault is gone, it holds in motion, the time is inside the budget and nothing protected changed.
4. After two failed tries the diagnosis is wrong. Look with grey materials, with lights off or from another angle, then try once
   more or leave it open.

Too slow? Find the limit first, CPU or GPU, with a very small window: [performance](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/performance.md).

## 5. A judge that did not build it

After each large step, give a fresh agent the pictures without saying which is new. Ask which one is worse, where and why, and
then again in a new session with the sides swapped. If the answer changes, it cannot tell. Ask for no marks. Add one
pair of equal pictures: if it finds a fault there, drop its answers. In our test, judges found 55 of 56 planted faults, and began to doubt
at 2 pixels: make the fault at least 5 pixels wide.

## 6. Finish

Stop when no fault is seen from normal play, or at a limit. Report pairs of pictures from the same cameras, time before and after,
the visible choices that were not in the request, and what stays open or was not checked.

## Status

The order joins a public prompt of art direction, the passes of a city project and our tests of judges and wear. The loop has not been run on a
whole game. One agent ran three passes on a street in Blender: the low close-up showed a fault that two programs had missed.
An older skill of ours only for wear lost to an agent without it, so wear here is one row and not a recipe.
