# Large worlds: stream them without holes

For a map too big to load or draw at once. City tiles, facades and people are in
[cities and streets](cities-and-streets.md). Finding what is slow is in [performance](performance.md).

**How far to trust it.** We built and ran none of this. Every rule was **read** in the source code or documentation of the
projects linked below. "Reported" is an author's own measurement, "our arithmetic" is ours, "idea" was tried by nobody.

## Decide first

| Question | Why |
|---|---|
| Does your engine stream already? | If so, use it first and check it against the rules below |
| Frame time, and upload bytes per frame? | Streaming without a cap becomes stutter |
| Memory for meshes and textures? | It fixes pools and load radii |
| Farthest point from the origin? | Past a few km, plan local coordinates |

**Short on time:** use engine streaming, keep each coarse model until its replacement can be drawn, and run the still
camera check at the end.

## Order of work

Budgets and fixed camera routes; cells with coarse and fine levels; streaming with its swap rule, tested with slow loading;
terrain; virtual textures if ordinary ones do not fit; GPU culling only if a measurement asks for it.

## Budgets

A split of a 10 ms frame by system is in [cities and streets](cities-and-streets.md). It is a target:
[Earth Online](https://github.com/duolahypercho/earthonline) reports that its standard paths ran at 11 to 16 ms median.
Its author also reports, on an Apple M series GPU at 1080p: street walk 3.2 to 7.9 ms and city overview 10.7 to 20.0 ms
from lowest to highest quality. In the overview,
about 4.8 ms of CPU encoded draws on Metal: time the render thread apart.

## Streaming without holes

**Two boxes per cell** (from [CodeWalker](https://github.com/dexyfex/CodeWalker), a map viewer). The content box holds the
geometry and serves ray tests. The streaming box is that geometry, each object grown by its own draw distance; load the
cell when the camera is inside. One radius per cell cannot serve both a bench and a tower.

- If a parent can override a child's draw distance, compute the boxes with the value in force
  ([Sollumz](https://github.com/Sollumz/Sollumz)). Else a far cell may load late (idea).
- Split cells by draw range too, so one far object does not inflate the box of many small ones.

**The swap rule**

1. Draw the parent until **all** its children can be drawn, then swap in one frame. In this scheme never draw both.
2. "Loaded" is not enough. [Leonida Unfolded](https://github.com/firtoz/leonida-unfolded) waits until the child drew opaque
   pixels in the previous frame, or all its colour inputs are ready (textures, pipeline).
3. A parent lives in the same file as the child or in that file's direct parent, and its child count matches what can
   load. One child too many keeps the parent on screen for ever.

The other choice is a dithered band that draws both levels ([cities and streets](cities-and-streets.md)).

**Paged geometry** (Earth Online): pin the root pages. Put all children of one parent in one page, so a cut is never half
resident. If the page is missing, draw the parent. A slow disk then costs detail, not holes.

**Order and pace**

- Rank requests by distance and screen centre. Leonida's score, lowest first, with `d2` the squared distance in m² to the
  box and `off` the squared screen distance of its rectangle from the centre, capped at 1:

```text
score = d2 + max(d2, 16) * off * 3        (add 1,000,000 if off screen)
```

- Mark every page wanted this frame first, then evict the least recently used of the rest, then upload up to a cap. In
  one loop, early and late requests evict each other and pages reload every frame.

**Check:** slow the disk and fly: no sky through ground. Allow no uploads after loading and orbit: coarse, but whole.

## Levels of detail

Refine while the error in pixels is above your tolerance:

```text
focal_px = screen_height_px / (2 * tan(vertical_fov / 2))
pixels   = error_m * focal_px / depth_m      (depth: nearest corner of the box, along the view direction)
```

- Store 16 bit errors rounded **up**, or a patch can be dropped or drawn twice.
- One asset on its own: if a level's error is a share `e` of its size and it covers `R` pixels of radius, it is off by at
  most `2 e R` pixels. For 1 pixel, use it while `R < 1 / (2 e)`: errors of 1, 2, 4 and 8 % give 50, 25, 12.5 and 6 pixels.

## Drawing on the GPU

For a measured limit in draw commands or hidden surfaces. This is Earth Online's method; write your own code.

1. Cut each draw into chunks of at most 128 triangles. Cull them in a compute pass.
2. Give each survivor its slot by a **prefix sum** (the running total of the sizes before it), not by atomic append. The
   draw order then repeats, and faces at equal depth do not flicker.
3. Test occlusion against a depth pyramid. Grow each box by 0.01 m first: a flat wall can hide itself.
4. Without an indirect draw count (Metal through wgpu), counts arrive frames late. Draw to a padded bound and let an
   overflow raise it, without waiting. Its author reports that waiting cost 4 to 5 ms.
5. If one large material shader is slow: draw triangle ids first, then each material's triangles with its own shader.
   Leave cut-outs out. Compare both paths pixel by pixel.

**Check:** with a frozen camera, compare two frames, and occlusion on and off on flat walls.

## Virtual textures

Only the seen pieces of huge textures stay in memory. Earth Online's numbers: 4096 texel virtual sets,
128 texel tiles with a 16 texel border, and at most 24 reads in flight, 1 MiB uploaded and 0.35 ms of work per frame.

- **Ask for pages from visible pixels only.** A fragment shader that writes a buffer cannot be skipped, so hidden surfaces
  get shaded. Write one lookup per pixel to a colour target, a different one each frame, and count them in compute.
- **Probes and mirrors write no requests.** Reported: 51 ms for one probe face with them, 1.5 ms without.
- Pin the smallest mips. When a page is missing, pass half its demand to the coarser page.
- **Stop thrash.** Replace a resident page only if the new one is asked for clearly more (there: 4 times). A parent that
  gave its slot to its child may not take it back from a page that a pixel still asks for.

**Thrash:** with a still camera, textures blink between two sharpness levels. Shrink the pool to test.

## Large terrain

The layout is that of [Terrain3D](https://github.com/TokisanGames/Terrain3D) (MIT, for Godot).

### Clipmap: flat grids that follow the camera

Make the grids once; the vertex shader reads heights. With `N` = 48 quads per tile and 7 levels (its defaults):

| Level | Tiles | Cell size | Snaps to |
|---|---|---|---|
| 0 | 16 of N x N | `spacing` | `2 * spacing` |
| i | 12 of N x N, plus thin strips | `2^i * spacing` | `2^(i+1) * spacing` |

At 1 m spacing that reaches 6,144 m each way with about 405,000 triangles, strips not counted (our arithmetic).

Blend each ring into the next, or it pops and cracks:

```text
d     = max(|x - target_x|, |z - target_z|) / ring_cell_size     (distance in cells)
morph = smoothstep(0, 1, (d - N - 4) / (N - 4))                  (starts at d = 52, full at d = 96)
position_xz = lerp(own_vertex, coarser_ring_vertex, morph)
height      = lerp(height_at_own_vertex, height_at_coarser_vertex, morph)
```

| Trap | What you see | Do |
|---|---|---|
| Flat bounding box on displaced meshes | pieces vanish as the camera turns | set bounds from min and max height, plus a margin |
| Engine writes motion for a moved grid | textures flicker with temporal effects | give it no previous transform |
| Normals from vertices far away | dull distant hills | compute normals per pixel from unfiltered height texels |
| Bilinear height query, triangle mesh | props float or sink | off by up to `abs(h00+h11-h10-h01)/4`; ray cast there |

### Control map: one 32 bit word per vertex

| Field | Bits | Field | Bits |
|---|---|---|---|
| base texture id | 27-31 | UV scale (8 steps) | 7-9 |
| overlay id | 22-26 | hole | 2 |
| blend | 14-21 | navigation | 1 |
| angle (16 steps of 22.5 degrees) | 10-13 | autoshader | 0 |

- It is stored as the raw bits of a float image. Resizing, filtering or colour conversion destroys it. Ids 15 or 31 on the
  base with 30 or 31 on the overlay read as infinity or not a number (our arithmetic), so "cleaning" the image breaks them.
- Scale code 0 means 0.5, not 1. One tile is `2 / uv_scale` metres: 20 m at the default 0.1.
- **Autoshader:** textures follow the shape, and you paint only exceptions. On auto points painted angle and scale are
  ignored. With `n_y` the upward part of the normal and `y` the height in metres (defaults `slope` = 1, `reduction` = 0.1):

```text
overlay_weight = clamp(2 * slope * (n_y - 1) + 1 - reduction * 0.01 * y, 0, 1)
```

At height 0 the flat ground is all overlay, the mix is half at 41 degrees and all base from 60 degrees.

### Heights, textures, collision

- Import 16 or 32 bit heights. Note metres per sample, minimum and maximum. A whole range under 2 suggests a 0 to 1 file.
- Replace missing data **before** import. In Terrain3D, NaN and minus infinity pass through at scale 1 and offset 0.
- All textures of one array need the same size, format and mip setting, or the terrain shows white.
- Collision only near the player: reused small heightfields (16 cells, radius 64), split on the drawn diagonal.
- Build a terrain occluder from the **lowest** height in each window, so it never sticks out above the drawn ground.

## Far from the origin

Float step sizes by distance, and moving the origin, are in [cities and streets](cities-and-streets.md). Also:

- Keep mesh vertices local, and each mesh origin in double precision on the CPU. Send the GPU the difference.
- Reproject temporal history relative to the previous eye, never through world coordinates.
- Build ray structures around a whole metre origin near each mesh. Earth Online reports rays taking milliseconds without it.
- **Reversed depth** stops far decals and kerbs from flickering: 32 bit float, clear to 0, compare "greater". The
  projection, depth bias sign and size, and every reader of depth change with it.
- **Check:** two planes 5 mm apart seen from 300 m, and a camera 50 km out.

## Day tables and far lights

- Store each look value once per time sample: hour `h`, hold `dur`, value `v`. It holds, then blends to the next sample:

```text
gap   = (h_next - h) mod 24        hours to the next sample
since = (now - h) mod 24           use this sample while since < gap
w     = 0 if since <= dur, else (since - dur) / (gap - dur)
value = v + (v_next - v) * w
```

- One table per weather. Blend in time inside the current and the next weather, then between the two by progress.
- Far lights are their own small list. Switch one off when the model that owns it is visible, or it doubles.
- **Check:** no step at midnight, no brightness jump as you approach a lamp.

## In a browser (WebGPU)

Leonida Unfolded and Sollumz are GPL, and CodeWalker names no licence: take the ideas, not the code.
Write order, shadow caching, sky baking and render bundles: [big worlds in the browser](big-worlds-in-the-browser.md).

- **No figure for free memory.** Count your own bytes on every create and destroy. Start uncapped; after a failed allocation
  and an eviction that freed enough, cap the caches at what was resident before.
- **A failed `createBuffer` does not throw.** Create a whole job inside out-of-memory and validation error scopes, and
  publish it only when all pass.
- Upload in 1 MiB slices with a yield between. Caps there: geometry 16 MiB a frame (4 while moving), textures 8 MiB (2).

## The still camera check

Stop the camera where the load is heaviest, turn temporal effects off, and wait. Page and mesh uploads must fall to zero,
two captures must be identical, and memory must stay flat. If not, look for a pool that is too small, pages that replace
each other, an unstable draw order or a leak. Then drive across many cell borders, turn fast and report the slowest frames.

[Sources, one by one](../sources/README.md)
