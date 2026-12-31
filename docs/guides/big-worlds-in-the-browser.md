# Big worlds in the browser: a large open world in WebGPU

For an open world in a web page, with your own WebGPU renderer or custom passes. Level swaps, request priority, memory
caps and reversed depth are in [large worlds](large-worlds.md). Shadow bias, far shadows and water history are in
[steady and cheap pictures](steady-and-cheap-pictures.md).

**How far to trust it.** We built and ran none of this. Unless marked, a rule was **read** in the source of the linked projects.
"Reported" is an author's own measurement, "computed" is our arithmetic, "idea" was tried by nobody. Most constants are tuned
values with no measurement that we read. Most of the WebGPU part is from
[Leonida Unfolded](https://github.com/firtoz/leonida-unfolded), a browser city. It is GPL: ideas in our words, copy no code.

## Decide first

- Does your engine already stream, cache shadows and record bundles? Then use it and run only the checks.
- Which GPUs, and is there a fallback renderer? It sets budgets.
- What runs in workers? Decoding, meshing and ranking should not block frames.
- Does the sun move, and how high can the camera go? It sets shadow redraws and map sizes.

**Short on time:** steps 1, 2 and 3, then the `writeBuffer` rule in step 4.

## 1. Make the tests first

| Test | How | It fails when |
|---|---|---|
| Right path | Print adapter, render thread, memory and budgets per result | software or fallback adapter, or another path |
| Fixed motion | Move the camera by frame number: warm up, discard 12, keep 145 | one build run twice differs beyond your noise |
| A against B | Run both builds in both orders, twice | frames are missing, or queue depth drifts over 1 |
| Smooth streaming | Slide a 1 s window over submit times: idle, walk, turn, fly | a window has too few new frames (theirs: 40) |
| Heat and power | Log GPU power limit and clocks with frame times | a power limit looks like a regression |
| Shaders in CI, no GPU | A stand-in device records every shader module; naga or tint checks it | a shader does not compile |

- A fresh browser profile can report other memory and thread counts. The shader test says nothing about bindings or pixels.
- Report p95, p99, the worst gap and gaps over 100 ms. An average hides a half-second stall.

More on measuring: [performance](performance.md).

## 2. Load in the order the player looks

1. Read the camera's own ground cell first and send it if it is in view.
2. Take further coarse cells in batches. Before **each** batch, filter by the current view and sort by the newest camera. When
   no queued cell is visible, keep taking them, so prefetch goes on. Send each cell as soon as it is done.
3. For baked terrain pages, give reading and baking separate queues: several input slots, one bake slot. A job waits for its
   input, frees that slot, then waits to bake. Pick by rank in the **newest** wanted list, at the moment of dispatch. A short
   `setTimeout(0)` lets jobs that became ready together be compared.
4. Keep the coarse cell unless **every** part of the fine one decoded. Never cache a result that had a failure.
5. Select with a wider view (theirs: 1.3), and reuse it only while the current view's 4 corner rays fall inside. A margin given
   as an angle misses the trailing corners of a wide screen.
6. Reuse a cached area query of radius `R` only if it covers the whole near circle: `distance <= R - near_radius`, where
   `distance` is from the old query centre, all in metres.

**Caches and load time** (from [Earth Online](https://github.com/duolahypercho/earthonline), a native game):

- Loading and playing need different cache sizes. It gives tile caches 16 times their budget, with no idle expiry, until
  streaming settles or 600 s pass. Reported: tight budgets while loading took one step from 70.8 s to 164 s.
- Cache keys must hold every switch that changes the output, plus source and data hashes. Collect the switches by scanning the
  source, so a new one cannot be forgotten. Write entries whole, rename into place, and check a hash on read.
- Time out on **lack of progress** (bytes, finished jobs, a new source), not on total time alone. Theirs: 180 s without
  progress, 420 s for a stage, 540 s for the start.
- If a loading screen has a time limit, log it and keep coarse stand-ins, or the player meets a half-built world.

**Check:** time to first ground; turn during loading; make one asset throw (no hole, a reload retries); flip one cached byte.

## 3. Workers, uploads and memory

- Let workers send separate attribute arrays as transferred buffers. A compute shader can write the interleaved vertex buffer.
  The source packs 36 bytes a vertex and batches small meshes (under 16,384 vertices, at most 8 MiB a batch) into one
  dispatch. **Check:** compare bytes with a simple CPU packer on random meshes.
- Cap uploads by bytes **and** time: Earth Online found that a byte budget alone still hitches on a busy CPU.
- Free each payload once it is sent. Reported: dropping one finished job of hundreds of MB at once stalled 15 ms.
- Count GPU bytes yourself by wrapping create and destroy (why, and the caps: [large worlds](large-worlds.md)). A mip level is:

```
bytes = ceil(w / b) * ceil(h / b) * layers * block_bytes * samples
        // w, h: size of the mip in texels; b: block side (4 for BC, 1 uncompressed)
        // block_bytes: 8 for BC1 and BC4, 16 for other BC formats, bytes per texel if uncompressed
```

- That counts requests, not driver memory. **Check:** load and unload a region twice; the total returns to the same value.

## 4. The order of GPU writes

**`queue.writeBuffer` lands before the whole command buffer that you submit after it.** It does not sit between your passes.
If two draws or dispatches in one submission share a buffer and you rewrite it between them, **both see the last write**. No
error is raised.

- Give each run its own range; a second batch flush in one submission needs its own scratch buffers.
- Idea: a ring of ranges with offsets, or a copy recorded in the command encoder, which keeps its place in the order.
- **Check:** draw two different index sets through one reused buffer in one frame. With the fault, the first draws wrong.

## 5. Terrain materials from ID and weight maps

The source stores 4 material IDs per texel and a weight map at twice that resolution (1024 and 2048 texels per 512 m sector).
**Never filter IDs.** Filtering weights across a change of ID gives one material the weight of another: coloured fringes.

1. For each weight slot and each axis, interpolate only if both texels hold the **same ID** in that slot. Otherwise keep the
   value of the first (lower coordinate) texel, and take its ID.
2. The fourth weight is `1 - w0 - w1 - w2`, clamped to 0..1 per texel, then filtered like the others.
3. **Computed trap:** slots treated separately need not add to 1. With slot 0 held at 0.9 and slot 1 interpolated from 0.1
   toward 1.0 at `t = 0.4`, the four sum to 1.36 if the fourth is 0 in both texels.
   The source later divides the four by their total.

Cleaner when baking pages: where the four surrounding ID texels differ, shape the weights per corner set, scale each set by
its bilinear coefficient and **add by material ID**. Sample each texture once. Before mipmaps, spread covered texels into
uncovered neighbours, so no black creeps in.

**Check:** paint a border where the ID in slot 0 changes and compare the methods close up.

## 6. Shadows: cache, then crossfade

**Sizes** of one city (half extent: half the side of the covered square):

| Map | Pixels | Half extent | Texel, computed |
|---|---|---|---|
| Detail | 2048 | 21 m | 2 cm |
| Near | 2048 (1536 in interactive worker play, 3072 strong machine) | 140 m | 14 cm (18, 9) |
| Distant, off below 48 m altitude | 1024 | 630 m | 1.23 m |

The near half extent grows to 210 m at 42 m altitude (back at 36 m) and to 280 m at 100 m (back at 92 m), so it does not flap.

**Redraw rules for the near map**, a depth array with two layers:

1. Redraw when centre, sun, extent or casters change. Still: a new centre or sun redraws at once, casters alone wait 120 ms.
   Moving: only for casters or a centre drift over 0.09 of the extent, at most every 340 ms. Distant map: 750 ms.
   A forced redraw (rule 3) does not wait.
2. Draw into the **other** layer with its new projection. In the shader, blend from the old one over 180 ms.
3. Force a redraw when the extent changes, when the dot product of old and new sun directions is below 0.99998 (computed:
   0.36 degrees) or when the centre drifted over 0.2 of the extent. Over 0.35 drift, do not blend.
4. A walker in this map would step (our guess). Draw movers into a map that is redrawn every frame (idea).

**Stable centres.** With a moving scene origin, snap in world space, or shadows jump at each rebase:

```
c = round((local + origin) / step) * step - origin      // metres, per axis; local: wanted centre; origin: scene origin
```

The source uses steps of 8 m (detail map: 2 m). **Computed:** neither is a whole number of texels (8 m is 58.5 texels of the
2048 near map). For edges that do not shimmer, make `step` a whole multiple of the texel along the light's image axes (idea).

**Soft edges in 4 comparison taps.** A 4 x 4 footprint that moves smoothly, per axis:

```
t = uv * size                      // position in texels
base = floor(t + 0.5) - 0.5        // a texel centre
f = t - base                       // 0 to 1
w_lo = 3 - 2f    at  base - (1 - f) / w_lo
w_hi = 1 + 2f    at  base + 1 + f / w_hi
result = sum over the 2 x 2 taps of (wx * wy * compare_sample(position / size)) / 16
```

We checked with numbers that the bilinear comparison sampler then gives texel weights `1-f, 2-f, 1+f, f`.

**Checks:** count shadow passes per second on a walk; watch an edge through a redraw; force an origin move; cross each
altitude threshold both ways.

## 7. The sky in strips

A full sky and ambient-light bake in one frame is a hitch.

1. Bake a 1024 x 256 sky map into a **spare** texture, 64 rows a frame with a scissor rectangle (computed: 4 frames).
2. After the last strip, make its 6 mips and the diffuse ambient light.
3. Swap textures and blend old to new on screen over 220 ms.
4. With clouds, rebake in strips once the viewer has moved 320 m while moving, or 100 m once settled. New lighting (the sun)
   or cloud density rebakes all 256 rows in one frame, with no blend.

**Check:** fly; no frame spike at a rebake, no jump in ambient light. Sky physics and clouds:
[sky, light and weather](sky-light-and-weather.md).

## 8. Render bundles and pipelines

A render bundle is a recorded list of draws that is cheap to replay. Hand-written "dirty" flags go stale. Instead:

1. Build the list of visible draws every frame, and group it into runs.
2. Compare each draw with the recorded run: pipeline, all bind groups, buffers and draw arguments. Replay only on an **exact**
   match.
3. Record a bundle only after the same run was seen a second time and is long enough to pay. The stencil reference stays
   outside the bundle.
4. Do not `destroy()` a buffer or texture that a kept bundle uses: the bundle becomes invalid, although it holds a reference.
   Destroy after the bundle is rebuilt or dropped.

**Check:** count rebuilds with a still and a turning camera; compare with bundles off; evict a mesh while still and read
the validation errors.

**Compile pipeline variants asynchronously before their first draw.** Those that appear only when two kinds of tile overlap
are easy to miss. The author reports that compiling during a draw blocked the queue for hundreds of
milliseconds. **Check:** log every synchronous `createRenderPipeline` on a walk.

## 9. Resolution that follows the GPU, not the CPU

Frame time also rises when the CPU decodes, where fewer pixels do not help. Count only the time the renderer **waits because
2 submissions are already in flight**:

| Rule | Value |
|---|---|
| A frame is late: wait at least 8 ms and 0.35 of the frame, frame 18.2 ms or more | each wait capped at 50 ms |
| Window; reset after a gap of | 400 ms; 1,000 ms |
| Lower one step: 2+ late frames, late or waited share over 0.35, mean frame over 20.4 ms | scales above 0.75 |
| At 0.75 and under, one step needs both shares over 0.5 | mean frame over 25 ms at 0.75, 20.4 under it |
| Emergency (repeated waits over 50 ms or slow queue drains) | jump to 0.625; two steps if already under 0.75 |
| Raise one step after (under 0.75 the source raises faster, on extra conditions) | 4 windows, late share under 0.18 |
| Scales | 1, .88, .75, .625, .5, .4, .33, .25; never under 480 x 270 |

**Check:** a CPU busy loop must not move the scale. Overdraw must lower it, and it recovers later.

[Sources, one by one](../sources/README.md)
