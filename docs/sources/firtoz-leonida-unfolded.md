# firtoz/leonida-unfolded

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong WebGPU streaming, memory and benchmark methods; GPL code, and it reads commercial game files, so take ideas only.

| | |
|---|---|
| Repository | [firtoz/leonida-unfolded](https://github.com/firtoz/leonida-unfolded), commit `fe0271be4c` |
| Licence | GPL-3.0-only |
| Verdict | **link**: good to know that it exists |
| Read | 7 %: 488 of 6584 KB of text, on 2026-12-31 |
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

## What we took from it

### Scale resolution from time blocked on a full GPU queue

Do not steer on frame time. Count only the time the renderer waits because 2 submissions are already in flight (ignore waits under 8 ms, cap one sample at 50 ms). Sample 400 ms windows, reset after a 1000 ms gap. A blocked share of 0.35 lowers one step (0.5 is an emergency, 2 steps); 4 windows under 0.18 raise it. Scales 1, .88, .75, .625, .5, .4, .33, .25, never under 480x270. [`street-webgpu-resolution.hot.ts:9`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/webgpu/street-webgpu-resolution.hot.ts#L9)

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

### Cover turns with the frustum corners, not an angle margin

A turn margin given as an angle misses the trailing corners of a wide screen. Project the 4 corner rays of the padded view into the selection set. [`street-world-preparation.hot.ts:13`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/world/street-world-preparation.hot.ts#L13)

- Solves: Corners pop in during turns on wide displays.
- Check: Turn fast at 21:9 and watch the trailing corners.

### Clamp impostor atlas taps to their own view tile

Filtering or chroma taps at the edge of one view in an impostor atlas read the neighbour view. Clamp the coordinate to the current tile, premultiply by coverage, and dilate colour into transparent texels before mips. [`street-canopy-atlas.ts:141`](https://github.com/firtoz/leonida-unfolded/blob/fe0271be4c88b31e167cf54fdb801bd0d8936aab/src/explore/foliage/street-canopy-atlas.ts#L141)

- Solves: Coloured or dark fringes and ghost limbs on far trees.
- Check: View a far tree against sky at each view change.

## What nobody has read

- most of src/explore/world, view, assets, inspection, webgl, index: budget; app glue, older WebGL path and tools
- streaming scene and region workers, dynamic terrain and terrain page workers: large and tied to the game's formats; only priority, constants and scheduler read
- most WebGPU passes (terrain, object, layered, shadows, water pass, sky, vertex packing, block untile): budget; constants and selected shaders read instead
- materials loaders and decoders, environment sky and clouds: game formats and assets; not reusable
- scripts/reference-tracking capture, solver .ts and .cpp files; scripts/benchmark-fps.ts: budget; README, alignment, sky heading, landmarks and draft correction read
