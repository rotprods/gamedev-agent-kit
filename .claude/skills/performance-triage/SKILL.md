---
name: performance-triage
description: Use when a game or 3D scene runs slowly, stutters, heats the device, loads for too long, runs out of memory or has too many draw calls or triangles, and before adding LOD, instancing, impostors, atlases, baking or mesh compression.
---

# Performance triage

Find the limit first. Then change one thing. Details: `docs/guides/performance.md`.

## Steps

1. Use a real build on the target device, frame cap and V-Sync off, one camera route that includes the worst view.
2. Record the median and the slowest 1 % in milliseconds (60 fps = 16.7 ms).
3. Run the same build twice. A gain smaller than that difference proves nothing.
4. Name the limit:

| Test or sign | Limit |
|---|---|
| Much faster in a very small window | GPU pixels: overdraw, shadows, post effects |
| Much faster with game logic paused | CPU game code |
| Much faster with objects hidden | Draw commands or triangles |
| Only single frames are slow | Creation of objects, shaders or textures during play |
| Only the start is slow | Download and decoding |
| Crashes or blurry textures | Texture memory |

5. Apply one technique for that limit.
6. Repeat the route. Compare numbers and pictures. Keep the change or undo it.
7. Stop when the slowest 1 % fits the budget.

If you cannot run the build or read a timing, say so and report the change as untested.

## Traps

- Three.js `InstancedMesh` and Godot `MultiMesh` are culled as one object. Make one group per cell of the world.
- Three.js does not update instance bounds on `setMatrixAt`: call `computeBoundingSphere()`.
- Three.js: with `WEBGL_multi_draw` a whole `BatchedMesh` is one call in `renderer.info`, and the counters reset on each
  `render()` (`info.autoReset`). Read triangles and time too.
- Three.js r188: `resolveTimestampsAsync()` no longer works; use `GPUTimer` with `WebGPURenderer`.
- Instancing and batching help the CPU. They remove no triangles or pixels.
- A small JPG is not a small texture: 2048 RGBA with mipmaps is about 21 MiB.
- `gltfpack` merges meshes: use `-kn` if code finds parts by name, and test the code.

## Report

Device, build, route, limit found, milliseconds before and after for each change, and visual defects to watch: pop-in,
trees that sway together, flat impostors, lines in atlases.

## Status

Tried once in writing, with one question about a slow Three.js forest. Two plans made with this skill repeated the baseline and
gave milliseconds. Two made without it did not. Nobody has made a game faster with it yet.
