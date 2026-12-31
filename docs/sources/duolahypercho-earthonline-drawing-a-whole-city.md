# duolahypercho/earthonline: drawing a whole city

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong, measured GPU-driven city techniques; take the ideas, never the Unreal-derived folders.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for independent code; Nanite pages, vegetation assembly and Lumen folders are under the Unreal EULA; map data ODbL; assets mixed |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 570 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["GPU object cull"]
  n1["City class lists"]
  n2["City clusters"]
  n3["City material bins"]
  n4["Cluster hierarchy"]
  n5["Cluster traversal"]
  n6["Virtual texture cache"]
  n7["Visible page requests"]
  n8["Resolved page table"]
  n9["Lawn sward cull"]
  n10["Posed page cull"]
  n11["Scanned rock LOD"]
  n12["Tree impostors"]
  n13["Light field feed"]
  n14["ReSTIR many lights"]
  n15["Traced reflections"]
  n0 -->|feeds| n1
  n0 -->|feeds| n2
  n2 -->|feeds| n3
  n3 -->|feeds| n7
  n7 -->|feeds| n6
  n6 -->|configures| n8
  n8 -->|feeds| n3
  n4 -->|streams| n5
  n5 -->|feeds| n4
  n9 -->|feeds| n10
  n13 -->|configures| n9
  n0 -->|checks| n11
  n0 -->|feeds| n12
  n14 -->|feeds| n15
```

- **GPU object cull**: chooses LOD, frustum and HZB test per object (`native/eo-render/src/lib.rs`)
- **City class lists**: splits opaque city by surface class with one pipeline each (`native/README.md`)
- **City clusters**: 128-triangle chunks, prefix-sum cull, late HZB (`native/eo-render/src/city_clusters.rs`)
- **City material bins**: id pass then one shader per material (`native/eo-render/src/city_bins.rs`)
- **Cluster hierarchy**: pages, parent fallback, error in metres (`native/eo-render/src/cluster_geometry.rs`)
- **Cluster traversal**: projects error to pixels and requests pages (`native/eo-render/src/cluster_draw.wgsl`)
- **Virtual texture cache**: page demand, replacement, uploads (`native/eo-render/src/virtual_texture.rs`)
- **Visible page requests**: tallies one lookup per visible pixel (`native/eo-render/src/virtual_texture/visible.rs`)
- **Resolved page table**: one read per lookup (`native/eo-render/src/virtual_texture/resolved.rs`)
- **Lawn sward cull**: places grass clumps on GPU (`native/eo-render/src/lawn_blades_sward_cull.wgsl`)
- **Posed page cull**: bounds moved blades per shadow page (`native/eo-render/src/lawn_blades_reach.wgsl`)
- **Scanned rock LOD**: per-piece level by projected radius (`native/eo-render/src/groundcover/rock_cull.wgsl`)
- **Tree impostors**: octahedral cards past mesh range (`native/eo-render/src/tree_impostors.wgsl`)
- **Light field feed**: indirect light for props from world cache (`native/eo-render/src/light_field.wgsl`)
- **ReSTIR many lights**: stochastic lamp shadows (`native/eo-render/src/restir_di.wgsl`)
- **Traced reflections**: rays, cap and history clamp (`native/eo-render/src/rt_reflect.wgsl`)

## What we took from it

### One shader per material in a heavy city: visibility first, then bins

Draw the opaque city to an id target (object+1, triangle) plus depth. A compute pass lists the on-screen triangles per shader (64 bins). Each list is drawn with a pipeline that has that one material built in, running the same vertex and fragment code, so interpolants and derivatives do not change. Cut-outs stay out and are drawn after. A material gets its own shader only above 0.2 % of city pixels, looked at every 16 frames, at most 4 builds at once; until it is ready its faces stay in the generic bin. [`city_bins.rs:6`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/city_bins.rs#L6)

- Solves: Per the author, Apple's compiler reserves memory for the largest path of an uber-shader and every pixel pays for it. One draw per material would cost more than it saves.
- Check: Time the city pass with the bins on and off. Two captures of one camera should match.

### Ask for texture pages from visible pixels only

A fragment shader that writes a feedback buffer cannot be skipped, so every hidden surface runs its full material. Instead each opaque pixel writes one of its page lookups to an R32Uint attachment (page, missing bit, count), a different one each frame over a cycle of 64. A compute pass tallies per 8x8 tile. Shaders then write no buffer and hidden-surface removal works again. [`visible.rs:4`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/virtual_texture/visible.rs#L4)

- Solves: One feedback write can undo early-Z for the whole city.
- Check: GPU capture: count fragment invocations of the city pass with and without the buffer write.

### Real lawn blades: world-locked clumps with rank-stable thinning

Clumps sit on a jittered world lattice (pitch 0.113 m, 2500 blades/m2 near). Blade i lives while i + h &lt; n(d), h a per-clump hash; full density to 4.5 m, then n ~ (4.5/d)^1.6. Survivors widen by 1/sqrt(keep), never under 0.85 px. Blades fade from 14 to 21 m into a ground material carrying the same colour field. A thatch quad to 4.5 m, lit at about 0.3 of the top, fills the dark gaps. [`lawn_blades_sward.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/lawn_blades_sward.rs#L15)

- Solves: Density falls smoothly with no popping, and the last blade grows in instead of appearing.
- Check: Move the camera back slowly and compare mean lawn colour and coverage at 3, 8, 14 and 25 m.

### Cluster cull the city with prefix sums, not atomic append

Cut each draw into chunks of at most 128 triangles in the draw's own order. Each frame: sizes, a prefix-sum scan, hide the original command, expand, early test (frustum and last late pass's hidden bit), emit, one indirect draw per group, then a late HZB test of all candidates. A command whose clusters do not fit under the 131072 candidate limit stays in the old list whole. [`city_clusters.wgsl:8`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/city_clusters.wgsl#L8)

- Solves: Each cluster's slot comes from the sizes before it, so the draw order is the same every frame and equal-depth faces keep the same winner. Atomic append would reshuffle them.
- Check: Freeze the camera and diff two frames; any change on coplanar faces means the order is not stable.

### A missing LOD page lowers detail but never opens a hole

Cluster hierarchy in pages of 4096 indices (16 KiB per GPU slot), clusters of at most 128 triangles, no cluster across a page. Root pages are pinned. A parent's children are one packet that fits one page, so a cut is never half resident; if a page is missing only the parent draws. Both sides of each cut evaluate the same predicate on the same page table. [`cluster_geometry.rs:6`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/cluster_geometry.rs#L6)

- Solves: Streaming becomes a quality problem, not a crack or missing-building problem.
- Check: Cap uploads to zero after load and orbit the camera: no holes, only coarse shapes.

### Keep a virtual texture cache from swapping pages for ever

Two rules. A page replaces a resident one only if its mean request rate is 4 times higher with visible-pixel feedback (2 times otherwise). A parent that only stood in for a missing child, and gave its slot to that child, may not take a slot back from a page a pixel asks for. Also: pass a missing page's demand to coarser parents at half weight, keep the coarse tail pinned, and block a failed read for 120 cache epochs. [`virtual_texture.rs:947`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/virtual_texture.rs#L947)

- Solves: Symptom: with too few slots a still camera keeps streaming and textures blink between two sharpness levels.
- Check: Shrink the pool, hold the camera still: uploads must fall to zero.

### Waiting for a draw-count readback cost 4-5 ms

Without indirect-count draws (Metal through wgpu) the renderer reads draw counts back a few frames late and draws to a bound of peak plus half plus 256. An overflow that was recovered by waiting for a new cull held the render thread 4-5 ms, once per frame in flight. The fix: let the overflowing read-back itself raise the coming bounds; only a cold start or a camera cut waits. [`README.md:3702`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/README.md#L3702)

- Solves: It pushed turn-arounds past the 10 ms budget.
- Check: Log every frame the CPU waits on the GPU; do a fast 180 degree turn.

### No multi-draw count on Metal: draw encoding alone can blow the budget

On the author's M-series machine at 1080p the city overview costs about 4.8 ms of CPU draw encoding plus 3.9 ms of city draw, so the low tier cannot meet 8 ms there. Medians: street walk 3.2 (low), 6.0 (high), 7.9 ms (hyper); city overview 10.7, 15.1, 20.0 ms. [`README.md:2999`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/README.md#L2999)

- Solves: The CPU cost of draws, not shading, sets the floor for a wide city view on this API.
- Check: Time encode on the render thread separately from GPU passes on an overview camera.

### Page feedback from hidden surfaces cost 51 ms for one probe face

Reflection probe faces that wrote texture page requests made the GPU shade every hidden layer of the city behind the face: 51 ms for one face in a saved underground frame against 1.5 ms without the requests. The fix is to draw probe faces with no feedback write. [`README.md:2817`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/README.md#L2817)

- Solves: Any side view (probe, mirror, minimap) that writes feedback loses hidden-surface removal.
- Check: GPU time per probe face with feedback on and off.

### Ray structures far from the origin get very slow

Dense meshes stored in world coordinates far from the map origin made single rays take milliseconds, and a shop full of small goods more than doubled the frame. Build each acceleration structure round a whole-metre origin near its centre and let the instance transform put it back. [`README.md:2301`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/README.md#L2301)

- Solves: It looks like a ray-count problem but is float precision in the tree.
- Check: Time rays against the same interior near the origin and 5 km away.

### Find the triangles on screen without one atomic per pixel

In the mark kernel a pixel skips its triangle if the left or upper neighbour shows the same one. The rest set one bit per triangle with atomicOr; only the pixel that set the bit first is counted. One pixel in 64 per frame is also sampled to estimate each material's share of the screen. [`city_bins.wgsl:179`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/city_bins.wgsl#L179)

- Solves: Gives a duplicate-free triangle list and a cheap material histogram from the visibility buffer.
- Check: Count list entries against unique triangle ids read back from the id target.

### Bake only whole-number material values into specialised shaders

When specialising a shader per material, write in as constants only values with no fraction (switches and codes that code branches on). Read fractions such as roughness or scale at run time. A folded fraction lets the compiler merge it with neighbours and round differently, so the specialised pass is not pixel-equal to the generic one. [`signature.rs:19`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/city_bins/signature.rs#L19)

- Solves: Without this the two paths differ, and materials switching between them can be seen.
- Check: Diff a capture with specialised shaders against the generic ones.

### Occlusion-test boxes need a centimetre of slack

The late pass tests each cluster box against the depth pyramid. A wall cluster's box is flat and lies in the wall's own depth, so it can be hidden by itself. Grow the box by 0.01 m before the HZB test. The frustum test also gets a margin of 1 NDC unit plus 8 pixels on screen. [`city_clusters.wgsl:261`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/city_clusters.wgsl#L261)

- Solves: Symptom: flat walls flicker or vanish when the late occlusion pass is on.
- Check: Render with occlusion on and off and count differing pixels on flat walls.

### Protect the whole working set before evicting a page

In the residency update, first mark every page wanted this frame, then pick victims by least recent use among unmarked pages, then upload up to a per-frame cap. Doing both in one loop lets a late hit evict a page an early miss just asked for, or the reverse. [`cluster_geometry.rs:141`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/cluster_geometry.rs#L141)

- Solves: Symptom: pages reload every frame although the pool is nearly large enough.
- Check: Feed a fixed request set slightly under capacity twice; the second pass must upload nothing.

### Cluster error to pixels, with a safe rounding direction

pixels = error_m x focal_px / depth, depth being the nearest box corner along the view direction; refine while above the tolerance. Skip a cluster whose projected diameter is under 1.25 px. Simplification error adds up the hierarchy (inherited + step, rounded up), and a parent's error must exceed its child's. When errors are packed to 16-bit floats, round up: rounding down can reject a child while the full-precision parent asks to refine. [`traversal.rs:131`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/cluster_draw/traversal.rs#L131)

- Solves: Two tests that disagree by one rounding step drop or double a patch of surface.
- Check: Unit test the packed predicate against the full-precision one around the threshold.

### Simplifier guards for hard-surface city meshes

Collapse only independent interior vertices onto existing corners. Require ring valence 3 to 32 and exactly 2 shared neighbours, reject any flipped face, and reject a UV collapse if a surviving face's area squared grows more than 4 times or its UV winding flips. Vertex identity includes all packed attributes, so seams lock. Open borders and non-manifold edges stay, checked by comparing directed edge balance before and after. [`cluster_geometry.rs:341`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/cluster_geometry.rs#L341)

- Solves: These are the usual ways automatic LOD tears walls or smears textures.
- Check: Compare the boundary edge multiset before and after; assert no degenerate or duplicate faces.

### Virtual texture budget numbers that run in a city

4096-texel virtual sets, 128-texel tiles with a 16-texel border; one page-table entry serves all three compressed maps. At most 24 reads in flight, 1 MiB uploaded and 350 microseconds of pump time per frame. Anisotropy is up to 16 taps along the major axis, and the footprint is clamped so it stays inside the 16-texel gutter. [`virtual_texture.rs:54`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/virtual_texture.rs#L54)

- Solves: A starting point with a hard per-frame cost ceiling.
- Check: Log upload bytes and pump time per frame during a fast turn.

### Resolve the page table on the CPU so a lookup is one read

At publish time the CPU finds, for every virtual page, the resident ancestor that serves it, and writes one word: column, row, slice, extra level, mip, resident bit. The shader does one table read in place of a walk up the mips, and can look up both mips and two anisotropic samples together. Off by default in the source. [`resolved.rs:4`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/virtual_texture/resolved.rs#L4)

- Solves: A walk is a chain of dependent reads, and a road pixel makes dozens of lookups.
- Check: Compare samples and page requests with both tables; they should be equal.

### Place grass on the GPU from the drawn ground, with cheap rejects

A compute pass walks the lattice around the camera (jitter 0.1 + 0.8h of a cell), takes height from the same triangle that draws the ground, rejects lawn weight under 0.36, steep slopes and hard-surface cells, marches 8 directions up to 1.6 m to find kerb and path edges, drops the thatch quad within 0.25 m of them, and uses the depth pyramid only past 14 m. At most 98304 instances of 78 vertices (quad plus 4 blades of 3 Bezier segments). [`lawn_blades_sward_cull.wgsl:224`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/lawn_blades_sward_cull.wgsl#L224)

- Solves: Grass never floats or sinks, and never covers a kerb.
- Check: Sample random roots and compare their height with a ray cast on the ground mesh.

### Cull wind-moved casters with a bound built from the same terms

To draw a grass clump only into the shadow pages it can reach, bound root offsets, height, lean, sway, trample and width plus 2 cm. The bound reads the same terms as the vertex pose function, and any term added to the pose must get its amplitude in the bound. [`lawn_blades_reach.wgsl:3`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/lawn_blades_reach.wgsl#L3)

- Solves: A bound that lags behind the animation clips shadows of blades that moved further than expected.
- Check: Test: evaluate the pose at extreme wind and assert every vertex is inside the bound.

### Pick rock LOD edges from each level's measured error

A level with error e (share of the extent) on a sphere projected to R pixels is off by at most 2eR pixels. So draw level l under R = 1.0 px / (2 e_l), each edge capped by the one before. The source simplifies to errors 0.01, 0.02, 0.04, 0.08 and draws nothing under 0.8 px. [`scan.rs:107`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-landmarks/src/rocks/scan.rs#L107)

- Solves: Gives LOD distances per asset from one pixel tolerance, not hand-set ranges.
- Check: Overlay the two levels at the switch radius; outlines should differ by 1 px or less.

### Decide which plants get an impostor by size, never by name

A plant model without a card gets one if it still covers more than 8 screen pixels at the distance where its mesh stops drawing. The card's alpha is rescaled per view and per mip to the coverage of the mesh itself. [`plant_pictures.rs:8`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/tree_impostors/plant_pictures.rs#L8)

- Solves: A name list goes stale as assets are added; the rule catches every new plant.
- Check: Script over the asset list: mesh end distance, projected size, has a card.

### Reservoir light index must survive atomic reordering

Both light lists are filled by atomic append, so a light's slot changes between frames while a temporal reservoir remembers the slot. The source's variant sorts lights into a canonical order by their payload bits and compares the payload with last frame's before reusing a sample. [`restir_di.wgsl:109`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/restir_di.wgsl#L109)

- Solves: Symptom: many-light (ReSTIR) history lights pixels with the wrong lamp, seen as noise or bias on a still view.
- Check: Still camera, shuffle the light buffer each frame; the image must not change.

### GPU lists consumed next frame make shadow casters lag

Rock instance selection for shadows is read by the next frame's shadow passes, while cascades are fitted this frame. Grow the cascade test sphere by 2 m. Shadows cast to 450 m and use one level coarser than the camera. [`rock.rs:63`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/groundcover/rock.rs#L63)

- Solves: Symptom: shadows pop in one frame late at cascade edges during fast camera motion.
- Check: Fly fast past the rocks and capture consecutive frames at a cascade border.

### A 10 ms frame written as a line per system

Target at 1080p: world culling 0.2, world draw 2.0, cars and props 0.6, people 0.8, sun shadows 1.5, sky and water 0.6, post 1.5, UI 0.2, encode 0.5, uploads 0.4, main thread 0.5, reserve 1.0 ms. The same file says the standard paths really run at 11 to 16 ms median on an M-series GPU. [`README.md:4625`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/README.md#L4625)

- Solves: The honest gap matters: the budget was not met.
- Check: Bench fixed camera paths and fail on median and worst frame.

### Reuse cached visibility only when the point is the same point

The indirect-light feed keeps each half-resolution pixel's probe visibility bits. It accepts last frame's record only if depth agrees within 0.5 % plus 2 mm and the traced point reprojects within one full-resolution pixel, retraces one screen tile in eight each frame, drops records after 7 frames, and drops links that cross geometry that changed. [`history.wgsl:31`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/light_field/history.wgsl#L31)

- Solves: Temporal reuse without these gates smears light across edges and moving doors.
- Check: Open a door with a still camera and watch for trailing light.

## What nobody has read

- native/eo-render/src/cluster_geometry/nanite_pages/, native/eo-render/src/lumen/, native/eo-render/src/rigid_vegetation/assembly/: Unreal EULA code; only recorded that it exists
- native/eo-render/src/rigid_vegetation (other files), light_field support/posed/sampling, rt_reflect.rs and waves, most of restir_di: budget; sampled or unopened
- native/eo-render/src/lawn_blades.rs and older tuft shaders, cluster_draw brick/raster files, tests: budget
- native/README.md outside the sections on switches, draw lists, tiers, budget and known issues: budget
