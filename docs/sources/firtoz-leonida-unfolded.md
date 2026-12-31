# firtoz/leonida-unfolded

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong WebGPU streaming, memory and benchmark methods; GPL code, and it reads commercial game files, so take ideas only.

| | |
|---|---|
| Repository | [firtoz/leonida-unfolded](https://github.com/firtoz/leonida-unfolded), commit `fe0271be4c` |
| Licence | GPL-3.0-only |
| Verdict | **link**: good to know that it exists |
| Read | 13 %: 840 of 6584 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Camera view"]
  n1["Stream priority"]
  n2["Capacity tiers"]
  n3["World frame"]
  n4["Terrain level"]
  n5["Terrain page scheduler"]
  n6["GPU admission"]
  n7["Memory ledger"]
  n8["Pressure recovery"]
  n9["CPU budget"]
  n10["Resolution control"]
  n11["Depth tiles"]
  n12["Canopy culling"]
  n13["Water"]
  n14["Plant ground field"]
  n15["Temporal resolve"]
  n16["Scene worker"]
  n17["Region loader"]
  n18["Terrain page worker"]
  n19["Terrain scheduler"]
  n20["Decoder and shade helpers"]
  n21["GPU vertex packer"]
  n22["Block untile"]
  n23["Shadow scheduler"]
  n24["Caster selection"]
  n25["Shadow passes and sampling"]
  n26["Terrain passes"]
  n27["Sky"]
  n0 -->|feeds| n1
  n1 -->|feeds| n3
  n2 -->|configures| n3
  n3 -->|calls| n4
  n4 -->|feeds| n5
  n3 -->|streams| n6
  n5 -->|streams| n6
  n6 -->|feeds| n7
  n6 -->|calls| n8
  n8 -->|checks| n7
  n9 -->|configures| n3
  n10 -->|configures| n15
  n11 -->|checks| n3
  n12 -->|draws| n3
  n3 -->|draws| n13
  n14 -->|draws| n15
  n13 -->|feeds| n15
  n16 -->|calls| n17
  n17 -->|feeds| n21
  n16 -->|feeds| n18
  n18 -->|calls| n19
  n18 -->|calls| n20
  n18 -->|feeds| n22
  n21 -->|feeds| n26
  n23 -->|calls| n24
  n24 -->|feeds| n25
  n25 -->|feeds| n26
  n27 -->|feeds| n26
```

- **Camera view**: pose, speed and turn of the player (`src/explore/view/street-camera-projection.hot.ts`)
- **Stream priority**: ranks work by distance and screen centre (`src/explore/streaming/street-priority.ts`)
- **Capacity tiers**: picks worker and cache sizes from the machine (`src/explore/streaming/street-capacity.ts`)
- **World frame**: selects chunks and level swaps (`src/explore/world/street-world-frame.hot.ts`)
- **Terrain level**: keeps parent until the child drew (`src/explore/world/street-world-terrain-lod.hot.ts`)
- **Terrain page scheduler**: orders page bake work (`src/explore/terrain/street-terrain-scheduler.ts`)
- **GPU admission**: allocates whole jobs under error scopes (`src/explore/webgpu/street-webgpu-geometry-admission.hot.ts`)
- **Memory ledger**: counts requested GPU bytes (`src/explore/webgpu/street-webgpu-memory.ts`)
- **Pressure recovery**: learns limit and evicts (`src/explore/webgpu/street-webgpu-pressure.ts`)
- **CPU budget**: shrinks ranges when selection is slow (`src/explore/webgpu/street-webgpu-selection-budget.hot.ts`)
- **Resolution control**: scales pixels from queue waits (`src/explore/webgpu/street-webgpu-resolution.hot.ts`)
- **Depth tiles**: culls from the last depth (`src/explore/webgpu/street-webgpu-occlusion.ts`)
- **Canopy culling**: compacts far tree instances (`src/explore/webgpu/street-webgpu-canopy-culling.ts`)
- **Water**: FFT ocean, shoreline and shading (`src/explore/webgpu/street-webgpu-water-shader.ts`)
- **Plant ground field**: darkens ground under plants (`src/explore/webgpu/street-webgpu-foliage-coverage.ts`)
- **Temporal resolve**: blends history (`src/explore/webgpu/street-webgpu-temporal-shader.ts`)
- **Scene worker**: Catalog queries, sends meshes with transferred buffers (`src/explore/streaming/street-scene.worker.ts`)
- **Region loader**: Ranks terrain cells and structures, flushes in steps (`src/explore/streaming/street-region.disk.worker.ts`)
- **Terrain page worker**: Bakes composed terrain textures (`src/explore/terrain/street-terrain-pages.disk.worker.ts`)
- **Terrain scheduler**: Input slots and one bake slot, ranked (`src/explore/terrain/street-terrain-scheduler.ts`)
- **Decoder and shade helpers**: Optional extra workers with local fallback (`src/explore/terrain/street-terrain-pages.disk.worker.ts`)
- **GPU vertex packer**: Interleaves attribute arrays in compute (`src/explore/webgpu/street-webgpu-vertex-packing.ts`)
- **Block untile**: Reorders tiled BC data on GPU (`src/explore/webgpu/street-webgpu-block-untile.ts`)
- **Shadow scheduler**: Decides when and where each map is redrawn (`src/explore/lighting/street-shadows.ts`)
- **Caster selection**: Builds caster lists from resident meshes (`src/explore/world/street-world-shadows.hot.ts`)
- **Shadow passes and sampling**: Depth maps and receiver filter (`src/explore/webgpu/street-webgpu-shadows.ts`)
- **Terrain passes**: Merged tables and overview batches (`src/explore/webgpu/street-webgpu-terrain-passes.hot.ts`)
- **Sky**: Strip-baked environment and cloud mask (`src/explore/webgpu/street-webgpu-sky.ts`)

## What we took from it

### Scale resolution from time blocked on a full GPU queue

Do not steer on frame time alone. Count the time the renderer waits because 2 submissions are already in flight (cap one wait at 50 ms; a frame is late if it waits at least 8 ms and 0.35 of the frame and lasts 18.2 ms or more). Sample 400 ms windows, reset after a 1000 ms gap. Above 0.75 scale, one step down needs 2+ late frames, late or waited share over 0.35 and mean frame over 20.4 ms; at 0.75 and under, both shares over 0.5 (mean over 25 ms at 0.75). Repeated waits over 50 ms or slow queue drains jump to 0.625, or 2 steps if under 0.75. 4 windows with late share under 0.18 raise it (faster under 0.75, on extra conditions). Scales 1, .88, .75, .625, .5, .4, .33, .25, never under 480x270. [`street-webgpu-resolution.hot.ts:9`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-resolution.hot.ts#L9)

- Solves: Frame time also rises from CPU stalls such as decoding, which lowering pixels does not fix.
- Check: Add a CPU busy loop: the scale must not move. Add overdraw: it must step down and later recover.

### Allocate GPU jobs under an error scope and publish only when whole

Reserve the full job (all buffers of one geometry job, or a batch of 4 textures, 2 batches at once) inside out-of-memory and validation error scopes. Nothing enters the resident maps until every scope has settled. On out of memory, free by priority, retry once, then defer the item. [`street-webgpu-geometry-admission.hot.ts:24`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-geometry-admission.hot.ts#L24)

- Solves: createBuffer returns an invalid object instead of throwing, so a half-built asset gets bound and breaks whole frames.
- Check: Force a failure with a huge allocation: the frame still draws and the item retries or waits.

### Learn the memory limit from a real failure

WebGPU reports no free memory. Start uncapped. After a failed allocation, when eviction freed at least what was needed, set the combined cache limit to min(old limit, resident bytes before). Evict in order: inactive terrain, farthest meshes not drawn this frame, textures. [`street-webgpu-pressure.ts:30`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-pressure.ts#L30)

- Solves: Fixed budgets are too low for big GPUs and too high for small ones.
- Check: Run on a small GPU: after the first failure the resident total stays under one value.

### Reversed float depth, and what changes with it

depth32float, clear to 0, compare greater; layers millimetres apart stay distinct hundreds of metres away. All else must follow: depth bias changes sign, float bias units are far finer than 24-bit ones (they use 64), readers use 1 - depth, and the matrix writes clipW - clipZ so near is 1. [`street-webgpu-constants.ts:479`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-constants.ts#L479)

- Solves: Coplanar decals, markings and kerbs flicker at distance with standard depth.
- Check: Two planes 5 mm apart seen from 300 m: no flicker. Check decals still sit in front.

### Keep the painted parent until the child has really drawn

A resident child tile may have uploaded nothing opaque, or lack its textures or pipeline, so swapping on 'loaded' leaves a hole. Swap only when the child drew opaque pixels in the previous frame, or all its colour inputs are ready. A far range is shortened only after its replacement drew. [`street-world-terrain-lod.hot.ts:45`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/world/street-world-terrain-lod.hot.ts#L45)

- Solves: One-frame holes and grey flashes at every level change.
- Check: Throttle disk and fly: no frame may show sky through ground.

### Check all WGSL without a GPU

Run the renderer's own setup against a proxy device that records every createShaderModule, over several flag combinations, then validate each module with naga and tint. It proves the WGSL compiles, not that bind group layouts match or that pixels are right. [`check-shaders.ts:2`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/scripts/check-shaders.ts#L2)

- Solves: Headless CI and agents have no GPU, and a shader typo surfaces only in a browser.
- Check: Break one generated shader: the script must fail.

### Prove the benchmark measures the path you think

Before any number, check the adapter is not a software or fallback one, and confirm which thread renders: here the flag exploreRenderer=webgpu selects the main thread although it reads like the worker path. A fresh browser profile can report other memory and thread counts, which changes budgets. [`SKILL.md:26`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/.agents/skills/leonida-webgpu-benchmark/SKILL.md#L26)

- Solves: An agent benchmarks the fallback path or other budgets and reports a false gain.
- Check: The script prints adapter, renderer path and budgets with each result and fails on swiftshader or llvmpipe.

### Scripted benchmark that rejects its own bad runs

Use one visible tab, wait 4.3 s of stable counts, warm the route, then drive a fixed periodic motion per submission (period 144, 1.5 m strafe, 6 degree yaw), discard 12 frames and keep 145. Run both builds in both orders, twice. Fail a run when frame ids are missing or queue depth drifts by more than 1. Report p95, p99 and intervals over 100 ms. [`webgpu.ts:184`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/.agents/skills/leonida-webgpu-benchmark/scripts/webgpu.ts#L184)

- Solves: Hand-driven camera paths and dropped frames make two builds look different when they are not.
- Check: Run the same build as A and B: the gap must be inside the stated noise.

### Blend ID-and-weight splat maps only where IDs match

Terrain control is a material-ID map (4 IDs per texel) plus a weight map at twice the resolution (1024 and 2048 per 512 m sector). Each weight is interpolated along x or y only if the two texels on that axis hold the same ID in that slot; otherwise it takes the value and ID of the first (lower coordinate) texel. The fourth weight is 1 minus the other three, clamped to 0..1 per texel and filtered like them. [`street-dynamic-terrain.ts:659`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/terrain/street-dynamic-terrain.ts#L659)

- Solves: Filtering weights across an ID change applies one material's weight to another and draws wrong-coloured fringes.
- Check: Paint a border where slot 0 changes ID; compare plain bilinear with the guarded version at close range.

### Writes through queue.writeBuffer land before the whole command buffer

queue.writeBuffer calls run before the command buffer submitted after them. If two draws or dispatches of one submission share a buffer and it is rewritten between them, both see the last write. Give each run its own index buffer, and give a second batch flush in the same submission its own scratch buffers. [`street-webgpu-terrain-passes.hot.ts:634`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-terrain-passes.hot.ts#L634)

- Solves: One draw silently takes another draw's indices or inputs.
- Check: Draw two different index sets through one reused buffer in one frame; the first comes out wrong.

### Cascade bias and filter size in texels, not in constants

Texel size in metres is 2 / (length(lightRowX) * mapWidth). Near-cascade depth bias is that texel times mix(0.18, 1.1, 1 - N.L), converted to depth units. The receiver is first pushed 0.035 m along its normal (0.11 m for the far map). Caster pipelines use depthBias 2 and slope scale 1.6. [`street-webgpu-shadows.ts:137`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-shadows.ts#L137)

- Solves: A fixed bias is wrong as soon as map size or extent changes: acne on one cascade, floating shadows on another.
- Check: Change map size from 3072 to 1024; no new acne and contact stays.

### Cache the near shadow map and crossfade when it is redrawn

The near cascade is a two-layer depth array. It is redrawn when centre, sun, extent or casters change. Still: a new centre or sun redraws at once, casters alone wait 120 ms. Moving: only for casters or centre drift over 0.09 of extent, at most every 340 ms (distant map 750 ms; 410 and 840 ms in the paced interactive worker). The new projection goes into the other layer and the shader blends from the old one over 180 ms. A redraw is forced on extent change, sun dot below 0.99998 or drift over 0.2 of the extent; no blend over 0.35 drift. [`street-shadows.ts:345`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/lighting/street-shadows.ts#L345)

- Solves: Redrawing every cascade every frame costs too much, and a sudden re-projection pops.
- Check: Walk and count shadow passes per second; watch a shadow edge during a redraw.

### Bake the sky environment a strip at a time

The 1024x256 sky map (6 mips) is baked into a spare texture 64 rows per frame with a scissor rectangle. Mips and diffuse irradiance run only after the last strip. Then the textures swap and the screen blends from old to new over 220 ms. With clouds, a rebake starts when the viewer has moved 0.32 km while moving or 0.1 km when settled; new lighting or cloud density rebakes all 256 rows in one frame, with no blend. [`street-webgpu-sky.ts:575`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-sky.ts#L575)

- Solves: A full sky and irradiance bake in one frame is a hitch.
- Check: Fly and watch frame times: no spike at rebake, no jump in ambient light.

### Replay render bundles only when every binding and argument matches

The painter still issues every visible draw. Draws are grouped into runs found by index buffer. Each draw's pipeline, four bind groups, buffers and draw arguments are compared with the recorded run; only an exact, second identical use records a bundle of at least a minimum length. Stencil reference stays outside bundles. [`street-webgpu-scene-bundles.hot.ts:213`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-scene-bundles.hot.ts#L213)

- Solves: Gets bundle speed without hand-written dirty flags, which go stale when objects enter or leave view.
- Check: Count bundle rebuilds with a still and a turning camera; pictures must match the unbundled path.

### Count GPU bytes by wrapping create and destroy

Wrap device.createBuffer, createTexture and destroy and keep a live total. A texture mip is ceil(w/block) x ceil(h/block) x layers x block bytes x samples; BC1 and BC4 use 8 bytes per 4x4 block, other BC formats 16. A FinalizationRegistry catches objects dropped without destroy. It counts requested bytes, not driver heaps. [`street-webgpu-memory.ts:5`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-memory.ts#L5)

- Solves: The browser gives no video memory figure, so budgets have nothing to act on.
- Check: Load and unload a region twice: the total must return to the same value.

### Do not destroy a resource that a kept render bundle holds

Explicit destroy() makes a retained GPURenderBundle invalid although the bundle holds a reference. Defer the destroy until the bundle is rebuilt or dropped. [`street-webgpu-memory.ts:84`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-memory.ts#L84)

- Solves: Streaming eviction breaks a cached static scene.
- Check: Evict a mesh while the camera is still: no validation errors.

### Slice uploads and yield to input

Geometry uploads are capped at 16 MiB a frame, 4 MiB while moving; textures 8 MiB, 2 MiB moving. Each transfer is cut in 1 MiB slices with a timer yield between them. Destroyed-but-not-released resources are capped at 24 MiB or 512 objects. [`street-webgpu-geometry-admission.hot.ts:117`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-geometry-admission.hot.ts#L117)

- Solves: One large upload blocks input and the next frame.
- Check: Stream during a turn and count intervals over 50 ms with the slice on and off.

### Keep vertices local and subtract the view origin per frame

Each mesh keeps local vertices and its own world origin in double precision on the CPU. Each frame the GPU gets mesh origin minus a region origin. The temporal pass reprojects relative to the previous eye, never through world coordinates. Caches built for one origin are dropped when it changes. [`street-webgpu-geometry.hot.ts:241`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-geometry.hot.ts#L241)

- Solves: 32-bit positions jitter and history smears far from the world origin.
- Check: Place the camera 50 km out: edges and temporal history must look as at the origin.

### Rank streaming work by distance and screen centre

Score = d2 + max(d2, 16) x offset x 3, where d2 is squared distance to the box and offset is the squared screen distance of its projected rectangle from the centre, capped at 1. Off-screen items add 1,000,000. Mip side asked = next power of two of 1.5 x projected pixels, minimum 128. [`street-priority.ts:460`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/streaming/street-priority.ts#L460)

- Solves: Pure distance loads what is behind the camera before what the player looks at.
- Check: Turn and stand still: the screen centre sharpens first.

### Self-occlusion guard for CPU occlusion from last depth

Read back a coarse tile of the farthest depth (24 px tiles) from the last frame, at most every 300 ms. Only near opaque static geometry may occlude, objects nearer than 12 m are never tested, and depth margin is 0.000005 in reversed depth. A skipped draw can then never be the depth that justified skipping another. [`street-webgpu-occlusion.ts:89`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-occlusion.ts#L89)

- Solves: Temporal occlusion culling can hide an object using its own or a moving object's old depth, and it flickers.
- Check: Stand still with water and rollers in view for a minute: the draw list stays stable.

### Cull far instances in one compute workgroup per draw

Each workgroup owns one indirect draw, scans its tiles in source order and compacts visible instance indices with a prefix sum. Bounds are computed in double precision and borderline cases are kept with a relative tolerance. Source order keeps the same depth ties as the CPU ranges, so overlapping cutouts do not flicker. [`street-webgpu-canopy-culling.ts:45`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-canopy-culling.ts#L45)

- Solves: CPU culling of many instance tiles costs frame time; unordered GPU compaction changes which leaf wins.
- Check: Compare a still image with GPU culling on and off: identical.

### Keep ocean phase as a fraction of a turn

A float time loses wave phase after long sessions. Store each frequency's phase step as a 32+16 bit fraction of a turn per 100 ms step and use integer wrap. The error stays below 0.0001 rad after 2^32 steps. The FFT is 256x256 in 3 bands, with a blend between two steps. [`street-ocean-fft.ts:24`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/water/street-ocean-fft.ts#L24)

- Solves: Waves stutter or freeze in long-running worlds.
- Check: Start the clock at 30 days: motion must look as at zero.

### Flood-fill shoreline at full resolution

Mark sea by flood fill from open water on the full-resolution height grid, and only then coarsen (stride 8) for far meshes. A canal can reach the sea through a passage narrower than one coarse sample. Basins below sea level with no path from the border stay dry. [`street-ocean-shoreline.ts:176`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/water/street-ocean-shoreline.ts#L176)

- Solves: Coarse flood fill dries canals; a plain height test floods inland pits.
- Check: A test map with a one-cell canal and an inland pit.

### Blend water reflection from facet to mean normal at grazing angles

Normal mips average towards flat, so far water at grazing angles turns into a mirror. Blend the reflection from the facet normal to the mean as the pixel footprint grows from 0.24 to 4 m, and widen sun-glint roughness (GGX 0.11) with footprint from 0.08 to 3 m. Another path stores slope and slope squared in mips and integrates Beckmann in a 2D table. [`street-webgpu-water-shader.ts:129`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-water-shader.ts#L129)

- Solves: Aliasing, sparkle or a mirror sea at the horizon.
- Check: From 2 m high, far sea is darker than the sky just above and does not crawl.

### Give animated water less temporal history

Camera reprojection does not move waves or reflections. Mark water with a stencil bit and use history weight 0.64 at grazing and 0.28 from above, against 0.85 (0.78 moving) elsewhere. Also clamp luma to mean plus or minus 1.6 sigma and reject history beyond max(35 mm, 4%) depth. [`street-webgpu-temporal-shader.ts:127`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-temporal-shader.ts#L127)

- Solves: Ghost trails and smeared waves under temporal AA.
- Check: Watch a sun glint from a still camera and from a moving one.

### Ground shading under plants from a small compute field

Splat plant footprints into a 288 x 288 field of 0.25 m cells around the eye, snapped to 8 m, keeping the maximum (shrub 0.68, grass 0.22, cap 0.8). Fade with height of the receiver from 0.12 to 0.6 m and apply only where the normal is up (>0.55). Rebuild only when the window moves or a chunk inside changes. Reserve half a snap step at the edge. [`street-webgpu-foliage-coverage.ts:12`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-foliage-coverage.ts#L12)

- Solves: Plants look pasted on the ground where shadow maps cannot resolve them.
- Check: Toggle it at noon under shrubs; walk 8 m and look for a jump.

### Join two terrain materials by height, not by UV mix

At a chart seam, sample each chart at its own coordinates over a 45 mm overlap. Share = proximity x smoothstep(-0.5, 0.5, 3 x height difference), and rotate each normal by its chart rotation. Never interpolate UVs between charts. [`street-webgpu-terrain-seams.ts:3`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-terrain-seams.ts#L3)

- Solves: UV interpolation between charts smears a band of stretched texels.
- Check: Look along a seam between paving and soil at 1 m.

### Record the GPU power limit with every benchmark

The project's GPU sat at a 10 W limit during parts of the changed runs. They repeated the affected pairs for both builds without the limit before reporting. Log power and clocks beside frame times. [`frame-pacing.md:37`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/docs/goals/webgpu/frame-pacing.md#L37)

- Solves: A power or thermal limit looks like a code regression or hides a gain.
- Check: The result file has power and clock samples for both builds.

### Count frames in every rolling second, not the average

The goal is at least 40 new scene frames in every rolling second during streaming, idle, walking, turning and flight, with long frames checked separately. Report the minimum count, p95, p99 and worst gap for each action. [`frame-pacing.md:5`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/docs/goals/webgpu/frame-pacing.md#L5)

- Solves: An average hides a half-second stall during streaming.
- Check: A script slides a 1 s window over submission times and fails under the floor.

### Held-out pixel error can hide world drift

When camera poses are solved from landmarks, keep at least 2 holdouts, but also check against settled renders: low held-out error inside one solver can coexist with a drifting world if the triangulated points drift together. [`README.md:36`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/scripts/reference-tracking/README.md#L36)

- Solves: An agent reports a matched reference video while the path has slid.
- Check: Render the solved poses and compare edges over the whole shot, not only at anchors.

### Score picture alignment with edge directions and a best shift

Downscale both frames to 192x108, keep gradients above 44, score each pixel by both edge weights times 0.25 + 0.75 cos2 of the angle between edges, normalise by the energies and multiply by overlap^0.35. Search shifts of +-76 by +-14 px in steps of 2. Report score at pose, best shift and gain for every frame; mask HUD and moving things. [`alignment.ts:10`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/scripts/reference-tracking/alignment.ts#L10)

- Solves: Colour differences cannot tell a wrong camera from different light.
- Check: Shift a render by 10 px on purpose: the best shift must report it.

### Pack vertices on the GPU, many meshes in one dispatch

Workers send separate attribute arrays; a compute shader writes the interleaved vertex buffer (36 bytes: position 16, uv 8, normal 8, tint 4). Meshes under 16384 vertices are batched: a job table is followed by one job index per 64-thread workgroup, so one dispatch packs many meshes, then copyBufferToBuffer splits the output. Batch limit 8 MiB; minimum 512 road or 1024 decal vertices to use it. [`street-webgpu-vertex-packing.ts:119`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-vertex-packing.ts#L119)

- Solves: Interleaving on the CPU costs main-thread time, and one dispatch per small mesh costs overhead.
- Check: Compare packed bytes with a CPU packer for random meshes; count dispatches.

### Four comparison taps that act as a [1,2,1] tent

For a fractional texel offset f, use per-axis weights lo = 3 - 2f and hi = 1 + 2f and tap positions base - (1-f)/lo and base + 1 + f/hi. The bilinear comparison sampler merges adjacent texels, so four taps weighted and divided by 16 cover a 4x4 footprint that moves continuously. [`street-webgpu-shadows.ts:139`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-shadows.ts#L139)

- Solves: Soft, stable shadow edges at 4 taps instead of 9 or 16.
- Check: Slide a camera slowly: the edge must not step.

### Snap shadow centres in world space, not in the local origin

With a moving scene origin, the centre is snapped as round((local + origin) / step) * step - origin (step 8 m for cascades, 2 m for the 21 m detail map). The vertical overhead map also rounds its image-axis offsets to whole texels relative to the world origin. [`street-shadows.ts:102`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/lighting/street-shadows.ts#L102)

- Solves: Snapping in local coordinates makes shadows jump or crawl when the origin is rebased.
- Check: Force an origin rebase while looking at a shadow edge.

### Cascade sizes and altitude hysteresis of a browser city

Near map 2048 (3072 on 8 GiB and 8 threads, 1536 in interactive worker play) with 140 m half extent; distant 1024 with 630 m; detail 2048 with 21 m. The near extent grows to 210 m at 42 m altitude and returns at 36, and to 280 m at 100 and returns at 92. The distant map is off below 48 m altitude. [`street-shadows.ts:246`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/lighting/street-shadows.ts#L246)

- Solves: Fixed extents are too coarse on foot or too small in flight; hysteresis stops flapping.
- Check: Climb and descend across each threshold and count extent changes.

### A second, vertical depth map darkens ambient light under cover

A top-down depth map (140 m half extent, fading between 0.5 and 0.75 of it) marks points with something above them. The gap test is filtered over 4 texels (0.5 to 1.75 m). Two visibility samples, straight above and 1.5 m along the horizontal normal, give ambient multiplied down by 0.75, up to 0.9 when well sheltered. [`street-webgpu-shadows.ts:165`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-shadows.ts#L165)

- Solves: Under bridges and canopies the sky ambient stays too bright, and screen-space AO cannot reach that far.
- Check: Toggle under a bridge; open streets must not change.

### Separate input slots from the single bake slot, rank at dispatch time

Terrain page jobs first wait for one of N input slots, then give it back and wait for the one shading slot. Each take picks the job with the best rank in the newest page order; jobs not in the order sort after all listed ones. Dispatch is deferred by setTimeout 0 so pages that become ready together are compared; an idle helper worker takes the next one, with local shading if it fails. [`street-terrain-scheduler.ts:56`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/terrain/street-terrain-scheduler.ts#L56)

- Solves: A slow read blocks no CPU work, and a camera turn reorders work already queued.
- Check: Trace page order after a fast turn: visible pages bake first.

### Publish one coarse ground cell first, then re-rank every batch

The region worker reads just the camera's cell and sends it if it is in the frustum. Then base cells are taken in batches of the read limit, filtered by the current frustum and sorted by the newest camera before each batch. If none are visible it still takes queued ones, so prefetch continues. Each finished cell is flushed at once. [`street-region.disk.worker.ts:446`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/streaming/street-region.disk.worker.ts#L446)

- Solves: Gives ground under the player early and keeps the order right while the player turns.
- Check: Time to first ground; turn during load.

### Keep the whole coarse cell if any detail part fails

A fine terrain cell replaces its coarse one only when every part decodes. On failure the fine build returns nothing; the coarse build rolls its arrays back to the length before the bad asset. Results with a failure are never written to the cache. A cell whose bounds are incomplete stays eligible for loading. [`street-region-terrain-cell.disk.worker.ts:154`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/streaming/street-region-terrain-cell.disk.worker.ts#L154)

- Solves: A half-built replacement leaves a hole, and a cached one keeps it forever.
- Check: Make one asset throw: no hole, and a reload retries.

### Compile water variants before the first draw

Depth and colour pipeline variants that appear when inland and overview tiles first overlap are compiled asynchronously at startup. Rare combinations still fall back to a synchronous createRenderPipeline, cached by a key of all pipeline constants. [`street-webgpu-water.ts:382`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-water.ts#L382)

- Solves: Compiling during a draw blocked the queue for hundreds of milliseconds (author's comment).
- Check: Log every synchronous createRenderPipeline during a walk; none should appear.

### Reject a refracted sample that lies in front of the water

The screen offset for refraction follows the wave slope, scaled by min(depth,5) and divided by 1 + 0.035 * distance, then clamped to the viewport. If the depth at the bent point is nearer than the water plane (margin 0.08), use the straight sample; also blend back to it when the two colours differ by 0.15 to 0.41. [`street-webgpu-water-shader.ts:375`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-water-shader.ts#L375)

- Solves: Stops poles and hulls above water from smearing into the refraction.
- Check: Put a post in shallow water and move around it.

### Cover turns with the frustum corners, not an angle margin

A turn margin given as an angle misses the trailing corners of a wide screen. Select with a wider view (1.3) and reuse it only while the current view's 4 corner rays fall inside. [`street-world-preparation.hot.ts:13`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/world/street-world-preparation.hot.ts#L13)

- Solves: Corners pop in during turns on wide displays.
- Check: Turn fast at 21:9 and watch the trailing corners.

### Clamp impostor atlas taps to their own view tile

Filtering or chroma taps at the edge of one view in an impostor atlas read the neighbour view. Clamp the coordinate to the current tile, premultiply by coverage, and dilate colour into transparent texels before mips. [`street-canopy-atlas.ts:141`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/foliage/street-canopy-atlas.ts#L141)

- Solves: Coloured or dark fringes and ghost limbs on far trees.
- Check: View a far tree against sky at each view change.

### Hide opacity in the unused fourth lane of a packed normal

The 16-bit normal has a free fourth lane. Byte opacity is stored as opacity * 128 and decoded from the snorm value by multiplying with 32767 / (255 * 128), so all 256 steps survive. [`street-webgpu-vertex-packing.ts:91`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-vertex-packing.ts#L91)

- Solves: Saves a vertex attribute without rounding the byte.
- Check: Round-trip 0..255 through the vertex fetch.

### Trim only the ends of instance ranges on the CPU

For near cascades the CPU walks in from both ends of each instance range while the pivot is beyond the cull range plus max(0.01 m, range * 1e-5). The vertex shader still rejects the interior ones by returning a clip position of (2,0,0,1). Instance order and indices stay the same. [`street-webgpu-shadows.ts:1369`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-shadows.ts#L1369)

- Solves: Saves vertex work without compacting buffers or breaking per-instance data.
- Check: Same shadow pixels with trimming on and off.

### Cloud shadows as a small world-snapped mask

A 128x128 buffer covering 8 km, its origin snapped to 2 km steps, is computed by one dispatch only when lighting or the tile changes. Strength is cover*5 clamped, times a fade above sun height 0.12. [`street-sky-constants.ts:50`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/environment/street-sky-constants.ts#L50)

- Solves: Ray marching clouds per lit pixel is too costly.
- Check: Cross a 2 km boundary: no visible jump.

### Reuse a wide catalog query only if it covers the whole near circle

A cached query of radius R around a point serves a new point only if the distance is at most R minus the near radius. While the player crosses regions (moved 128 m or less, held 2.5 s) the wide query is cut to 240 m, then repeated at full radius. [`street-scene.worker.ts:1448`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/streaming/street-scene.worker.ts#L1448)

- Solves: Partial overlap cannot prove that nothing is there, and a full-size query is stale before it ends.
- Check: Teleport and walk; compare the wanted set with a fresh query.

### Demote over-budget decoded images to WeakRef instead of dropping them

An LRU of decoded terrain materials has a byte budget and an entry cap. Over budget, the oldest entries keep only a WeakRef, so an image still held by a running bake is found again without a second decode. Pending loads are shared, and a full mip chain also serves base-only reads. [`street-dynamic-terrain.ts:371`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/terrain/street-dynamic-terrain.ts#L371)

- Solves: Avoids duplicate decodes without growing the strong cache.
- Check: Count decodes per id during a fly-through.

### Batch terrain with spare room, and halve the run when over budget

When a batch is built, spare space is reserved (8 MiB vertices, 2 MiB indices, 24 MiB textures, 4 layers per array) so later cells are appended. If the whole run cannot fit a limit or budget, an existing batch serves the longest matching prefix, or the run is retried at half length. Batches unused for more than one frame are retired first. [`street-webgpu-terrain-passes.hot.ts:654`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-terrain-passes.hot.ts#L654)

- Solves: Rebuilding merged terrain for every new tile causes upload spikes.
- Check: Log rebuilds and appends while moving.

### Stable coverage rows and merged ranges in one overview buffer

Overview tiles share one vertex, index and coverage buffer, allocated at twice the need. A tile keeps its row while it leaves the selection, so only changed mask rows are written. Indices are repacked only when appended gaps overflow. Adjacent resident spans merge into one draw. [`street-webgpu-terrain-passes.hot.ts:1571`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-terrain-passes.hot.ts#L1571)

- Solves: Selection changes cost a few bytes, not a rebuild.
- Check: Upload bytes per frame during a turn.

### Shape each neighbouring material set, then merge by ID

Where the four ID texels around a point differ, height-shaping and sharpening run once per corner set, each set's weights are scaled by its bilinear coefficient and summed by material ID. Every texture is then sampled once at the surface UV. [`street-dynamic-terrain.ts:1278`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/terrain/street-dynamic-terrain.ts#L1278)

- Solves: Removes blocky material edges in close pages without filtering IDs.
- Check: Close-up of a sector-ID border.

### Fill uncovered texels by breadth-first dilation before mips

After rasterising a terrain page, all covered texels seed a queue; each pop copies RGBA and normal to uncovered 4-neighbours until the page is full. [`street-dynamic-terrain.ts:850`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/terrain/street-dynamic-terrain.ts#L850)

- Solves: Mip filtering cannot pull in black from outside the triangles.
- Check: View the page at a small mip.

### Budget for a planar water reflection

The reflection is at most 640x360, refreshed every 120 ms, limited to 220 draws and 780000 indices with casters within 580 m. A jump (distance squared over 400 or rotation over 0.2) refreshes at once. [`street-water-constants.ts:160`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/water/street-water-constants.ts#L160)

- Solves: Planar reflection is otherwise a second full scene.
- Check: Turn fast and watch for stale reflections.

## What nobody has read

- street-webgpu-object-pass, layered-pass, scene-shader, scene-bundles, pipeline-setup, geometry.hot: budget
- most of street-webgpu-water.ts, water roughness shader, water reflection and tiles, ocean.ts and ocean worker: budget; water only partly seen (shader lines 1-139 by the first reader or unread)
- most of street-scene.worker.ts and street-region.disk.worker.ts, terrain-passes outside the ranges read, street-dynamic-terrain.ts after line 1500: budget; read by ranges
- world chunk pass, visibility, texture selection, assets and archive code, tests: out of packet or game formats
