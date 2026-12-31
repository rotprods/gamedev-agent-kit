# Steady and cheap pictures: a sharp image in motion, shadows at a fixed cost

For a picture that must stay sharp and still while the camera moves: temporal antialiasing (TAA, which averages
jittered frames), glass, motion blur, and shadows for a large scene, for people who can change render
passes. Basic shadow setup, ambient occlusion and motion blur are in [light and materials](light-and-materials.md).

**How far to trust it.** We built and ran none of this. Unless a line says otherwise it was **read** in the source of the
linked projects. "Reported" is an author's own measurement, "calculated" is our arithmetic, "idea" was tried by nobody.
Most numbers come from one city game, [Earth Online](https://github.com/duolahypercho/earthonline). Many of its effects
are off by default, and parts of it are adapted from Unreal: take the method and write your own code.

## Symptom, cause, fix

| You see | Likely cause | Step |
|---|---|---|
| Soft even when nothing moves | history read with a jitter error | 2 |
| Wires and leaf tips step or crawl | history clip box too tight when still | 3 |
| Prints behind feet and doors, camera still | nothing rejects the old history | 3 |
| Waves and glints smear | history does not follow water | 3 |
| Edges flicker after TAA | an effect reads jittered depth | 3 |
| A window's reflection trails | reprojected as if painted on the pane | 4 |
| Windows blend in the wrong order | panes sorted by centre | 5 |
| Broken car edges under a chase camera | motion blur takes the road's speed | 6 |
| Blocky shadow on the character | cascade splits ignore what is near | 7 |
| Stripes, gaps at the foot, shimmer | hand tuned bias, moving depth origin | 7 |
| Lamps flicker, camera still | light list order changes each frame | 9 |
| Crevices bright under a low sun | material occlusion never touches the sun | 10 |

## Decide first

- Does the engine already have TAA or cached shadows? Then use them, and run the checks.
- What moves: camera, people, cars, water, doors? Each mover needs motion vectors or a rejection rule.
- Does the sun move? A still sun lets far shadows be drawn once.

**Short on time:** steps 1, 2 and 7, then what you see in the table.

## 1. Build the still and moving tests

Hold the camera about 16 frames and compare with a supersampled picture of the same view. Then walk a fixed route with a
figure crossing, past a window, a wire fence and water. Add debug views of motion vectors, rejected pixels and the shadow
term. When a picture has settled: [prove visual work](prove-visual-work.md). Precision far from the origin and moving terrain
grids: [large worlds](large-worlds.md).

## 2. Reproject without blur

The pixel shows a jittered point. If you find its history with the previous **unjittered** matrix, you read about half a
pixel off, at a new offset each frame. Take the difference of two unjittered projections:

```
prev_uv = pixel_uv + (project(VP_prev, P) - project(VP_now, P))
          // P: world point under the pixel; VP_prev, VP_now: view-projection matrices without jitter;
          // project: point to screen uv; add the object's own motion for movers
```

**Check:** a still camera with TAA is as sharp as the supersampled reference.

## 3. Keep and reject history

**Clip the history** to the colours around the current pixel (variance clipping: mean plus or minus `k` standard
deviations, here in YCoCg, a brightness and two colour axes, with bright values compressed).

| Pixel | Box half-width `k` | Share of the new frame |
|---|---|---|
| Still | 1.85 to 2.0 | 0.06 |
| Moving | 0.95 at 1.2 px per frame | rises with speed, 0.22 at 35 px per frame |
| Moving object | 0.72 | 0.12 to 0.28 |
| Newly uncovered | 0.72 | 0.85 |

A still box of 1.25 clips thin wires to whichever side the sample fell. For upscaling, keep a **lock** per pixel for thin detail
(on still, high contrast pixels: lock * 0.92 + 0.18 * score; else 0 at once). It widens the box and lets less of the new frame
in. Debug view: lit on wires and railings, black on movers.

**Cases that motion vectors miss:**

- **A shoe leaves still ground.** Depth and motion there are now the ground's, and correct, so the old picture stays for
  about a second. Mark pixels that a mover wrote. Where the mark is found and no mover is in the 3 x 3 around it, drop the
  history.
- **Water.** Camera reprojection does not move waves. Mark water and give it less history. One browser game
  ([Leonida Unfolded](https://github.com/firtoz/leonida-unfolded), GPL: ideas only) keeps 0.64 at grazing view and 0.28 from
  above, against 0.85 elsewhere. It also rejects history whose depth differs by more than the larger of 35 mm and 4 %.
- **Sparkles against rain.** In a 3 x 3, `k` equally bright pixels among dark ones have a z-score of `sqrt((9 - k) / k)`:
  2.8, 1.9 and 1.4 for `k` = 1, 2, 3. Damp the extra current-frame weight of water with `smoothstep(1.5, 2.05, z)`.

**Effects that read depth, normals or stencil** (outlines, edge glow) must run **before** temporal smoothing, because those
buffers are jittered each frame. In Unreal, move the post material's blendable location before TSR or TAA; its input is then
linear scene light ([Unreal MCP](https://github.com/ChiR24/Unreal_mcp)).

## 4. Reflections that hold still

**A window's reflection moves like the mirror image, not like the glass.** For a flat pane:

```
M = eye + ray * (t_pane + t_hit)      // ray: unit eye ray; t_pane: distance to glass; t_hit: reflected ray length
```

Reproject `M` with the previous matrix. Keep two history candidates, surface and mirror, and take the one closer to the
current colour. If both differ too much (squared colour error, fading out between 0.0025 and 0.04), drop both. Skip all this
when the eye only turned.
**Check:** walk past a window that reflects a tree: no smear.

## 5. Glass

1. Draw blended panes farthest first, by the distance to the **nearest point** of the glass, not its centre. Equal keys sort
   by object id, so the order never flickers.
2. A long pane still fails. For wide flat panes near the camera (there: within 40 m), add order rules from the pane's plane: of
   the panes it covers on screen, those wholly on the eye's side are drawn after it, those wholly behind before it. Sort the
   rules topologically and count cycles. Reported: at most 10,000 pairs, about 0.1 ms.
3. Give plain glass its own small shader: in one city 1,825 of 1,833 panes were plain, and it ran in about half the time
   (reported). Write each indirect draw into its sorted slot and merge neighbours that share a shader.
4. **Unreal, thin glass** (same source as in step 3): Translucent with Thin Translucent shading, per
   pixel forward lighting, base colour 0, roughness 0.02, IOR 1.5, colour through the transmittance output. Opacity must
   be 0 where drawn, or the glass is black. For a shadow use a shadow pass switch (1 there) and turn on casting dynamic
   shadow as masked. With Substrate, use the coloured transmittance blend mode.

**Check:** look along a long shopfront with small objects behind its far end.

## 6. Motion blur at edges

Basics and shutter length: [light and materials](light-and-materials.md), step 11. Two faults come with TAA:

- The blurred picture is antialiased but depth and motion are not. A silhouette pixel can take the road's speed, and the car
  edge breaks into scraps. Take the motion of the **nearest** pixel in the 3 x 3.
- Under a chase camera, mark whether a speed is the object's own. A followed car (own speed under 0.5 px) takes nothing from
  the ground streaming past. The ground takes nothing from an object slower than a quarter of the ground's own speed.

Keep steps near 1.5 px (there: up to 14 taps a side). **Check:** follow a car at speed: a sharp outline and no dots along
its shadow.

## 7. Sun shadows: cascades and bias

**Give the first cascades to what is near the lens.** Earth Online uses three 3072 px cascades to 160 m. With a walker in
shot, the first two end at 7.5 and 28.2 m: 5 mm a texel on the body instead of 20. With the player's car: 12 and 28.2 m
(8 mm). From the driver's seat: 3.5 and 22 m (3 mm on the dash). The price: past 28 m the street gets 12 cm a texel, not 5.

**Bias from texel size, not by hand.** All values in texels; multiply by the texel's size in metres.

```
phi    = min(max(66.7, 90 - sun_altitude), 75)        // degrees: steepest slope protected
need   = 0.5 * tan(phi)                               // depth error to cover
offset = max(0, min((need - 0.25) / cos(phi), (1.5 - need) / (1 - cos(phi))))   // push along the normal
pull   = max(0.25, need - offset * cos(phi))          // push along depth
```

66.7 is the angle on a wall seen at a slant, `acos(cos(52) * cos(50))`. Above 71.5 degrees the offset is 0 and `pull` covers all.
**Check:** a post on flat ground under a low sun: no stripes, gap under 2 texels.

**Stop shimmer.** Snap the box to whole texels, and also snap its depth origin: round it up to a multiple of 64 depth steps
(about 0.3 to 0.5 m with 16 bit depth). Each still point then rounds the same. **Check:** bounce the camera and diff
the shadow term.

**Casters that lag.** If the GPU picks casters now for next frame's passes, grow the test sphere (there: by 2 m).

## 8. Far shadows that are rarely redrawn

Past the cascades, Earth Online keeps two rings: ring 1 is 2 km across at street level, ring 2 reaches the far plane. Each is
4096 px, 16 bit depth, with a front and a back layer (**calculated:** 128 MiB for all four layers).

1. Redraw into the back layer in 2 x 2 scissored tiles, **one tile a frame**, culled per tile, then swap.
2. Start a redraw only when the sun turned 0.05 degrees (about every 12 s of real time) or the camera moved 1/8 of the ring
   radius along the ground. Restart one that is under way only past half a radius or 2 degrees.
3. Fade by ground (horizontal) distance from the eye, from 0.6 to 1.0 of `0.875 * radius`, so a new centre never steps.
4. Grow ring 1 with eye height: 1,000 m radius up to 150 m high, then doubling each time the height doubles. Add 10 %
   hysteresis at each step. Depth reach is `height / sin(sun altitude)`, at most 8,000 m, altitude at least 2 degrees.
5. Take the scene's floor from the **terrain**, not from objects: a model's parts at -1,704 m faded a whole city's far shadows.

**Check:** standing still, no tiles are drawn. Walk and climb: no line or pop.

## 9. Lamp shadows and stable lamp lists

Earth Online caches lamp shadows as tiles: at most 48 lamp tiles of 512 px in a 16 bit atlas, plus tiles for moving lamps and
headlights (**calculated:** up to 32 MiB). A selected lamp keeps its tile and map. At most 2 new maps a frame, nearest first.
Only the 4 nearest lamps are redrawn every frame with cars and people, plus up to 8 vehicles with headlights. The lamp looks
down with a half angle of 72 degrees, near plane 0.25 m, receiver bias 0.04 m plus 1.5 texels along the normal, 4 taps.

- A stored depth is only valid with the near and far it was drawn with. Store the pair with the tile. If it differs, retire
  the tile at once.
- **Light lists filled by atomic append change every frame.** With a limit of 32 lights per cluster, a different 32 survive
  and lamps flicker. Rank all lights by distance to the eye, break ties by fixed properties, and write each list in that
  order with a running total (prefix sum). Let shop and accent lights rank after street lamps and headlamps.

**Check:** turn in place: new maps never pass 2 a frame and fall to 0 when still. Read one crowded list in two frames: same
order.

## 10. Micro shadows from the material's ambient occlusion

Under a low sun, mortar joints and paver gaps should lose light. Multiply the sun's diffuse **and** specular by (Chan 2018):

```
micro = saturate(abs(dot(n, l)) + 2 * ao^2 - 1)     // ao: 0 to 1 from the material; n normal; l direction to sun
```

`ao = 1` changes nothing. Divide a scanned AO map by the mean of its set first. **Calculated:** raw worn asphalt, mean 0.64,
would lose 68 % of its sun at `dot(n, l) = 0.5`. Never feed it screen-space AO, and skip surfaces that a height march already
shadows. **Check:** low sun on brick: joints darken, a flat road does not.

[Sources, one by one](../sources/README.md)
