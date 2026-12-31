# Performance: find what is slow and fix it in order

For a game or a 3D scene that runs slowly, stutters, loads for too long or runs out of memory.

**How far to trust it.** **No speed-up of any technique below was measured by us.** Most rules come from reading source
code and engine documentation.

| Mark | Meaning |
|---|---|
| **Measured** | we have a number of our own, from another build of ours (Three.js r188, Apple M1) |
| **Read** | we saw it in the source code, specification or documentation file listed at the end |
| **Reported** | the engine maker or the author says so, and we did not check it at the source |
| **Idea** | a starting value or a piece of reasoning. Test it |

Unity and Unreal statements are all **reported**: their documentation was not opened.

## Decide first

| Symptom | Likely limit | Try first |
|---|---|---|
| Much faster in a very small window | GPU, pixels | Less transparency and overdraw, fewer shadow lights, cheaper post effects |
| Much faster with game logic paused | CPU, game code | Profile scripts, physics, animation |
| Many equal objects | CPU, draw commands | Instancing, in cells |
| Many different objects, one material | CPU, draw commands | Batching, by area |
| Many triangles, or tiny triangles far away | GPU, vertices | Levels of detail, then impostors |
| Turning away from things does not help | Culling broken | Split large groups, fix bounds |
| Walls hide most of the scene and it is still slow | Drawing hidden things | Occlusion culling |
| Single slow frames in action | Creation during play | Object pool, preload shaders and textures |
| Crash, reload or blurry textures | Texture memory | Smaller textures, KTX2 |
| Slow only to start | Download and decoding | Mesh and texture compression |

## Order of work

1. Fix one device, one build (not the editor) and one camera route with the worst view. Frame cap and V-Sync off.
2. Record the median and the slowest 1 % in milliseconds, not frames per second.
3. Run the same build twice: the difference is your noise. Our first paint timing moved between 6 and 11 ms because
   another program was running (measured).
4. Name the limit, CPU or GPU. Do not add their times; the slower one sets the frame.
5. Remove waste, then apply one technique for that limit.
6. Run the same route. Compare numbers **and pictures**, and report device, build, route, limit and milliseconds
   before and after. Stop when the slowest 1 % fits the budget.

Budgets: 30 fps is 33.3 ms, 60 fps 16.7 ms, 72 fps 13.9 ms, 120 fps 8.3 ms. On a phone, plan for about 65 % of this, so
that heat does not slow it down (reported, Unity).

## How to read the counters

| Engine | Where | Trap |
|---|---|---|
| Three.js, `WebGLRenderer` | `renderer.info.render.calls` and `.triangles` | See below (read) |
| Three.js, `WebGPURenderer` | `renderer.info`; GPU time with `GPUTimer` (from r188) | Needs a timer extension; else `null` (read) |

Godot has View Information and a profiler, Unity its Profiler, Unreal `stat unit` and `stat gpu` (reported).

- With the WebGL extension `WEBGL_multi_draw`, a whole `BatchedMesh` counts as **one** call. Without the extension each
  part counts. Read triangles and frame time too. (read)
- `renderer.info` resets on every `render()`. With several passes, set `info.autoReset = false` and call `info.reset()`
  once per frame. (read)
- `resolveTimestampsAsync()` no longer works since r188. `GPUTimer` gives `delta` in milliseconds:
  `timer.begin()`, render, `await timer.end()`. (read)

## The techniques

### Frustum culling: do not draw what is outside the view

- **Symptom:** looking at the sky or a wall does not make triangles fall.
- **Cost:** a cheap test per object on the CPU. The engines do it by default.
- **Fix:** split large meshes and groups into cells; start with 32 to 64 m for a walking game (idea). Tiny cells bring
  the draw commands back. Objects that vanish at the screen edge have bounds that are too small.

**One group is culled as one object.** This is true of Three.js `InstancedMesh` and Godot `MultiMesh` (read). A forest in
one group is drawn whole if one tree is in view. Make one group per cell and species.

In Three.js, the bounding sphere of an `InstancedMesh` or a `BatchedMesh` is computed once, when first needed. `setMatrixAt`
does not reset it. After moving instances, call `computeBoundingSphere()`. (read)

### Occlusion culling: do not draw what is hidden

- **Symptom:** rooms, corridors or dense streets where walls hide a lot.
- **Cost:** the test itself, plus occluders. **Worse when** little is hidden: open fields, views from above.
- **Engines:** Godot: a project setting plus occluders from static objects; the automatic bake skips `MultiMesh` and
  particles (read). Unity: a bake, or GPU occlusion culling. Unreal: on by default. Three.js: hide rooms by code.
- **Check:** milliseconds with it on and off; turn fast around a corner and look for missing objects.

### Batching and instancing: fewer draw commands

- **Symptom:** the CPU is the limit and there are many objects.
- **Instancing:** one geometry, many copies. **Batching:** different static geometries with one material.
- **Cost:** memory, and coarser culling. **Worse when** the GPU is the limit: neither removes a triangle or a pixel.
- **Check:** CPU milliseconds fall, not only the count of calls.

| Engine | What to do |
|---|---|
| Three.js | `InstancedMesh`; `BatchedMesh` culls and sorts each instance by default, which costs CPU (read) |
| Godot | Forward+ instances equal mesh and material by itself, not with alpha blending. Else `MultiMesh` (read) |
| Unity 6, URP and HDRP | SRP Batcher with GPU Resident Drawer; static batching off (reported) |
| Unreal | Instanced static meshes or the foliage tool (reported) |

### Levels of detail and impostors: less detail far away

- **Symptom:** many triangles, or triangles smaller than a pixel on far objects.
- **Cost:** memory for the extra levels, work to make them, and visible switches.
- **Worse when:** a cross-fade draws two levels at once for many objects; a dense forest of cards moves the cost to
  overdraw. (idea)
- **Switch distance** (idea, geometry): for a geometric error `e` in metres to stay under one pixel,
  `distance = e × screen_height_px / (2 × tan(vertical_fov / 2))`.

| Engine | Notes |
|---|---|
| Three.js | `LOD` picks by distance divided by `camera.zoom`: field of view and object size do not count (read) |
| Three.js | `addLevel(object, distance, hysteresis)`: hysteresis is 0 by default and a fraction of the distance (read) |
| Three.js r188 | `lod.transition = true` cross-fades inside the hysteresis band; off by default (read) |
| Godot | Automatic levels on import of glTF, .blend, Collada and FBX, not OBJ by default; threshold 1 pixel (read) |
| Godot manual ranges | Fades work only in Forward+. In Mobile and Compatibility a fade mode also removes hysteresis (read) |
| Unreal | Nanite for dense opaque meshes. Masked leaf cards can cost more with it than without (reported) |

- Start with hysteresis 0.1 (idea). Check by crossing a switch point back and forth: no flicker.
- **Impostors** are pictures of the object. A flat card suits one viewing side; if the camera moves around, use views
  from many directions (octahedral), with normals so that the card reacts to light
  ([how to build one](foliage.md)). One project measured that its
  impostor cut kept only 41 to 60 % of a crown's outline (reported, Earth Online): compare covered pixels at the switch.

### Baked light: pay once

- **Symptom:** GPU time goes to lights and shadows that never change.
- **Cost:** bake time, a second UV set without overlaps, memory and download.
- **Worse when:** the objects move, or there is a day cycle.
- **Start:** Godot's default texel size is 0.2 m for small and medium scenes; 0.5 m for large ones (read).
- **Check:** same view before and after; no light leaks or seams; the light is not applied twice. Moving objects need
  probes.

### Object pools: no creation during play

- **Symptom:** single slow frames when bullets, effects or enemies appear. It does not improve a slow average.
- **Cost:** memory that stays in use. **Worse when** a reused object keeps old speed, timers, trails or events.
- **Start:** create at loading the largest number seen in play, plus a reserve; decide what happens when full (idea).
- **Check:** the slowest frames improve in heavy action, and memory stays flat.

### Mesh compression: smaller download and vertices

- **Symptom:** slow download or load; large vertex memory.

| Choice | Gives | Costs |
|---|---|---|
| Quantization only (`KHR_mesh_quantization`) | Smaller file and vertex memory | Small rounding error, no decoder |
| meshopt (`EXT_meshopt_compression`) | Geometry, morph targets, animation; fast decoding | A decoder; needs gzip or Brotli on top |
| Draco (`KHR_draco_mesh_compression`) | Often very small static geometry | Slower decoding; may change vertex order and count (read) |

- The meshoptimizer author reports 3 to 6 GB/s native decoding on desktop. We found no phone measurement. Pick by load
  time on your target device, with the server's real compression, not by file size.
- `gltfpack -i in.glb -o out.glb` quantizes. `-cc` adds meshopt compression (`EXT_meshopt_compression`). `-cz` or
  `-ce khr` writes the newer `KHR_meshopt_compression`, a release candidate that not every loader reads. (read)
- **It merges meshes by default.** If code looks for parts by name use `-kn`; `-km` keeps materials, `-ke` keeps extra
  data. `-si 0.5` halves the triangles. (read)
- gltfpack uses **one position grid for the whole file**, 14 bits by default, sized by the largest axis of the meshes
  together (read). The worst error per axis is half a step: about 1.4 mm for 46 m at 14 bits (arithmetic). Raise `-vp` to
  16 or split the file. Modules exported to separate files have separate grids and can show cracks (idea).
- Three.js: call `GLTFLoader.setMeshoptDecoder`. The decoder works on the main thread unless you call
  `MeshoptDecoder.useWorkers()`. `DRACOLoader` uses up to 4 workers by default. (read)
- **Check:** wire bytes, load time on the device, names and counts the game needs, and pictures from close up.

### Textures: sheets and GPU compression

- **Symptom:** memory use, crashes, long uploads. A small JPG is not a small texture: it unpacks to 4 bytes per texel.
- **Arithmetic:** 2048 × 2048 RGBA with mipmaps is about 21 MiB; at 1 byte per texel (BC7, ASTC 4×4) about 5 MiB.
- **KTX2** (`KHR_texture_basisu`): ETC1S for colour with calm areas; UASTC for normals and packed maps, which are linear
  data. Width and height **must** be multiples of 4. Include mipmaps. (read)
- In the Khronos lamp example memory fell from 96 to 21 MB, the file only from 13 to 10 MB (reported).
- **Worse when:** ETC1S on detailed or normal maps leaves blocks. On a device without BC7 or ASTC, the specification says
  UASTC data maps should be unpacked to plain RGBA, so they save no memory there. (read)
- In Unity, glTFast does not compress images that are inside a `.glb` (reported: a 2048 px PNG costs 21.3 MB in the build).
  Write `.gltf` with separate images, or shrink them first.
- Three.js: call `detectSupport(renderer)` on the `KTX2Loader` before loading (read).
- **Texture sheets (atlases)** let unique props share a material, so they can be batched. They do not work for surfaces
  that repeat: use a texture array or a separate material. Small mipmaps mix neighbours: leave padding and fill it with the
  edge colour; 8 px at 1024 and 16 px at 2048 is a start (idea).
- **Check:** give each tile one strong colour and look from far and at a low angle. No foreign colour.

### Wind on many trees

- **Symptom:** frozen forest, or wind that costs too much or looks mechanical.
- **Method:** move vertices in the shader, still at the root, with a phase from each plant's position (idea).
- **Cost:** vertex work in the colour **and** shadow passes. **Worse when** it runs on far trees: fade it by distance.
- **Start:** sway 0.2 to 0.5 Hz, leaves 2 to 4 Hz, tip 1 to 3 % of the height (idea).
- **Check:** shadows move with the tree; bounds include the largest movement; GPU time with wind on and off.

### Audio voices

- **Symptom:** crackles, important sounds vanish, or audio takes CPU time.
- **Cost:** grows with voices and with the effects on each. Unity has 32 real and 512 virtual voices by default; Unreal
  uses Sound Concurrency groups (reported).
- **Start:** 16 to 32 voices, with a smaller cap per group such as steps, impacts and engines (idea).
- **Check:** trigger 100 sounds in one second. The important one is heard, with no crackle.

## When it looks wrong

| What you see | Cause | Fix |
|---|---|---|
| Fewer draw calls, same frame time | The GPU was the limit | Run the small-window test again |
| `LOD` level flickers | No hysteresis | Set it; in Godot Mobile also turn fade off |
| meshopt file barely smaller | Served without gzip or Brotli | Fix the server |

## Not done

No benchmark of any technique was run, and nothing was tried on a phone, in Unity or in Unreal.

## Sources

Read on 2026-12-30. Licences from each licence file that day; not legal advice.

| Source | Commit | Licence |
|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) `src/objects`, `src/renderers` | 88a99efe17, and tag r188 | MIT |
| [meshoptimizer and gltfpack](https://github.com/zeux/meshoptimizer) | f098fa617d | MIT |
| [Godot docs](https://github.com/godotengine/godot-docs) `tutorials` | c8f2332886 | see its `LICENSE.txt` |
| [Godot](https://github.com/godotengine/godot) `GeometryInstance3D.xml` | b729a56c89 | not opened |
| [glTF extensions](https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0) | 748284ce8a | terms in each file |
| [KTX artist guide](https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md) | 1a0a6b6aba | not opened |
| [Draco](https://github.com/google/draco) | d6c1acf366 | Apache-2.0 |
| [Earth Online](https://github.com/duolahypercho/earthonline) `Docs/VEGETATION-PLAN.md` | 0293a06310 | Apache-2.0 |
