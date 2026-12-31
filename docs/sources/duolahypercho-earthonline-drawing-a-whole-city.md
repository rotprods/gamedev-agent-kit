# duolahypercho/earthonline: drawing a whole city

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong, measured GPU-driven city techniques; take the ideas, never the Unreal-derived folders.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for independent code; Nanite pages, vegetation assembly and Lumen folders are under the Unreal EULA; map data ODbL; assets mixed |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 989 of 127063 KB of text, on 2026-12-31 |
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
  n16["Sun cascades"]
  n17["Far sun rings"]
  n18["Lamp shadow atlas"]
  n19["Traced sun shadow"]
  n20["Lit fog froxels"]
  n21["Glass sort"]
  n22["Window weather"]
  n23["Reflection pyramid"]
  n24["Far city for mirrors"]
  n25["Temporal resolve"]
  n26["CMAA2"]
  n27["Falling leaves"]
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
  n17 -->|feeds| n16
  n17 -->|feeds| n20
  n16 -->|feeds| n20
  n18 -->|feeds| n20
  n20 -->|feeds| n25
  n19 -->|checks| n16
  n24 -->|feeds| n21
  n23 -->|streams| n25
  n21 -->|feeds| n25
  n22 -->|configures| n21
  n25 -->|configures| n26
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
- **Sun cascades**: 3 cascades to 160 m (`native/eo-render/src/look.rs`)
- **Far sun rings**: Cached 2-ring depth maps, a tile a frame (`native/eo-render/src/far_shadow.rs`)
- **Lamp shadow atlas**: GPU-chosen lamp and headlight tiles (`native/eo-render/src/light_shadow.rs`)
- **Traced sun shadow**: Half-res trace, temporal, a-trous (`native/eo-render/src/rt_shadow.wgsl`)
- **Lit fog froxels**: Lamp and sun scatter in fog (`native/eo-render/src/lit_fog.wgsl`)
- **Glass sort**: CPU order, GPU places commands (`native/eo-render/src/glass_runs.rs`)
- **Window weather**: Rain and fog on panes (`native/eo-render/src/pane_weather.wgsl`)
- **Reflection pyramid**: Mips of history with Hi-Z (`native/eo-render/src/sky_reflect.rs`)
- **Far city for mirrors**: Boxes in the ray scene (`native/eo-render/src/reflected_city.rs`)
- **Temporal resolve**: TAA/TSR, reads shadows, fog, velocity (`native/eo-render/src/sky_resolve.wgsl`)
- **CMAA2**: Spatial AA fallback with no history (`native/eo-render/src/cmaa2.wgsl`)
- **Falling leaves**: Stateless leaf particles (`native/eo-render/src/props_leaf_fall.wgsl`)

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

### Far sun shadows: two cached rings drawn a quarter a frame

Past the cascades use ring 1 (2 km across at street level) and ring 2 (to the far plane), 4096 px Depth16 each, with a front and a back layer. A redraw fills the back in 2x2 scissored tiles, one tile a frame, culled per tile, then swaps. Redraw only when the sun turned 0.05 degree (about every 12 s at their clock) or the camera moved 0.125 of the radius along the ground; restart a redraw under way past 0.5 of the radius or 2 degrees. Fade by distance from 0.6 of 0.875 R to 0.875 R, by ground distance from the eye, so a re-centre never steps. [`far_shadow.rs:110`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/far_shadow.rs#L110)

- Solves: City-scale sun shadows at near-zero cost on most frames.
- Check: Count tiles drawn while standing still: zero. Walk: no line or pop at the ring edge.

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

### Cached lamp shadows: few new maps a frame, few redrawn

Street lamps get 512 px tiles in one Depth16 atlas, at most 48 lamps, plus tiles for moving lamps and headlights (up to 32 MiB). A lamp keeps its tile and its map while it stays selected; at most 2 new maps are drawn a frame, nearest first. Only the 4 nearest lamps are redrawn every frame with cars and people, plus up to 8 headlight vehicles. Lamp cone 72 degrees from straight down, near 0.25 m, receiver bias 0.04 m plus 1.5 texels along the normal, 4 taps at 0.75 texel, rim fade from 0.85. [`light_shadow.rs:21`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/light_shadow.rs#L21)

- Solves: Hundreds of lamps cannot each redraw a shadow map.
- Check: Turn in place under lamps: new-map count never passes 2 a frame and settles to 0 when still.

### Give the first cascades to what is near the lens

Three 3072 px cascades to 160 m normally use a half log, half uniform split. With a walker in shot the first two cascades end at 7.5 and 28.2 m (5 mm a texel on the body instead of 20 mm); with the player's car 12 and 28.2 m (8 mm); from a driver's seat 3.5 and 22 m (3 mm on the dash). The cost: beyond 28 m the street gets 12 cm a texel instead of 5 cm. [`shadow.rs:70`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/shadow.rs#L70)

- Solves: Blocky self-shadows on the character the player looks at.
- Check: Third-person close-up: sleeve shadow on the back has no blocks.

### Micro-shadow: let the AO map darken low direct light

Multiply sun diffuse and specular by saturate(|n.l| + 2*ao^2 - 1) (Chan 2018). Open surfaces keep all light; mortar joints and paver gaps lose grazing light. Use scan AO divided by the set's mean (measured means: worn asphalt 0.64, red brick 0.91), never screen-space AO, and not where a height march already shadows. [`micro_shadow.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/micro_shadow.rs#L15)

- Solves: Under a low sun crevices stay as bright as faces.
- Check: Low sun on brick: joints darken, a flat road does not.

### Sort glass by nearest point, then fix wide panes by their plane

Draw blended panes farthest first by the squared distance from eye to the nearest point of the glass, not the centre; skewed panes get a box turned about the vertical per separate piece (welded at 1 mm). A nearest point still fails for a long pane, so wide flat pieces within 40 m also order the panes they cover on screen that lie wholly on one side of their plane (at most 10,000 pairs, about 0.1 ms), by topological sort with cycle counting. Equal keys sort by object id so order never flickers. [`order.rs:3`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/glass_runs/order.rs#L3)

- Solves: Windows seen at an angle blend in the wrong order.
- Check: Long shopfront at a shallow angle with small objects behind its far end.

### Reproject a window's reflection by its mirror image, not the pane

In TAA, the reflection in glass moves like its mirror image, which lies on the eye ray at pane distance plus reflection hit distance. Reproject that point with the previous matrix and keep two history candidates (surface and mirror); pick by closeness to the current colour, and drop both when the smaller squared error passes 0.0025-0.04. Skip when the eye only rotated. [`sky_resolve.wgsl:56`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L56)

- Solves: A street reflected in a window trails for a dozen frames while walking.
- Check: Walk past a traced window: the reflected tree does not smear.

### Widen the history clip box for still pixels, tighten for motion

Variance clipping in YCoCg with Karis range compression: box half-width 1.85-2.0 standard deviations when still, 0.95 by 1.2 px/frame of motion, 0.72 for moving objects or disocclusion. Blend weight 0.06 still, rising with speed (0.22 at 35 px/frame), 0.12-0.28 on a moving object, 0.85 when newly uncovered, scaled by 1/(1+0.65*relative luma change) when still. A 1.25 still box clips thin wires and frond tips back to whichever side the sample fell. [`sky_resolve.wgsl:27`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L27)

- Solves: Stair steps on sub-pixel edges versus ghosting.
- Check: Still camera on wires: smooth after ~16 frames; walking figure: no trail.

### Reprojecting with an unjittered matrix blurs still pictures

The pixel shows a jittered point but the previous view-projection is unjittered, so the history is read about half a pixel off at a random offset each frame even when nothing moves. Fix: take the difference of the previous and current unjittered projections of the same point and add it to the pixel's uv. [`sky_resolve.wgsl:2402`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L2402)

- Solves: Permanent softness that looks like a filter problem.
- Check: Still camera: sharpness with TAA equals a supersampled reference.

### A foot leaving still ground keeps its old picture

After a shoe or door moves off static ground, depth and velocity at that pixel are the ground's and correct, so nothing rejects the stale history for about a second when the camera is still. Fix: write a 'a mover wrote this' mark in the confidence buffer (lock channel = 1) and force disocclusion when it is found where no mover is in the 3x3. [`sky_resolve.wgsl:2049`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L2049)

- Solves: Ghost feet and doors with a still camera.
- Check: Still camera, walker crossing: no lingering dark prints.

### Falling leaves with no state: share = rate x cycle / (slots x odds)

Each instance is a slot with a 14-26 s cycle hashed from instance id and cycle number. It picks one of at most 64 nearby trees with probability 1/sqrt(n) for the nearest (index = n*u^2) and then shows a leaf with chance rate*cycle/(slots*odds), so each tree sheds at its real rate whatever the slot count. Fall 0.8-1.5 m/s, drift 0.25-2.6 m/s with wind, rest 6-14 s; 55% flutter, 30% tumble, 15% spin. Release at least 2.4 m above ground. [`props_leaf_fall.wgsl:169`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/props_leaf_fall.wgsl#L169)

- Solves: Particles with no buffers, deterministic for captures.
- Check: Same clock gives the same frame; count leaves per tree per minute against its rate.

### Motion blur: dilate velocity at edges and spare the followed car

The blurred picture is resolved over jitter but depth and velocity are not, so a silhouette pixel takes the road's speed and a driven car's edge smears into scraps: take velocity from the nearest of the 3x3. Mark whether a speed is the object's own in the low bit; a followed car (own, under 0.5 px) takes nothing from the ground streaming past, and the ground takes nothing from an object slower than a quarter of its own speed. Clamp to 20 px at 1080p, zero on camera cuts, and use up to 14 taps a side so steps stay about 1.5 px. [`motion_blur.wgsl:85`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/motion_blur.wgsl#L85)

- Solves: Broken car edges and checker patterns under a chase camera.
- Check: Follow a car at speed: sharp silhouette, no dots along its shadow.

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

### Light clusters filled by atomic append change their set every frame

When a cluster can keep only 32 lights and threads append in race order, the kept 32 differ frame to frame and run to run: lamps flicker. Fix: rank all frame lights by distance to the eye with ties broken by position, kind, intensity and slot, then write each cluster list in that order with a prefix sum per 64-light chunk. Shop and accent lights rank after all street lamps and headlamps by adding a large offset to their distance. [`light_shadow.wgsl:10`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/light_shadow.wgsl#L10)

- Solves: Stable lighting and repeatable captures.
- Check: Read back one crowded cluster list in two frames with a still camera: same order.

### One stray vertex far underground killed a city's far shadows

The far ring's radius and depth range came from the lowest and highest point of every object. A station model with escalator joints at y = -1704 m made every aerial view pick the far-plane ring and the city's far shadows faded. Fix: take the floor from the terrain's lowest point, not from any object. [`far_shadow.rs:294`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/far_shadow.rs#L294)

- Solves: A scene-wide bound is only as good as its worst mesh.
- Check: Print the scene height range at load; fail if far outside the terrain.

### Shadow ring radius grows with eye height, with hysteresis

Ring 1 radius is 1000 m at street level and doubles each time eye height doubles past 150 m (about 6.7 times the height), capped at the far plane and snapped to it within 90%. Each step needs 10% hysteresis either side. The box is fitted in light space, centre snapped to whole texels, depth reach = height / sin(sun altitude), capped at 8000 m with altitude floored at 2 degrees. [`shadow.rs:370`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/shadow.rs#L370)

- Solves: Views from towers keep resolvable shadows without redraw ping-pong.
- Check: Hover at a step height: no repeated redraws.

### Snap the light-space depth origin, not only the texel grid

With 16-bit shadow depth, snapping x and y to texels is not enough: as the camera moves, the depth of each point shifts by a fraction of one depth step. Round the light-space depth origin up to a multiple of 64 depth steps (about 0.3-0.5 m) so each still point keeps the same fraction. [`shadow.rs:277`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/shadow.rs#L277)

- Solves: Removes shimmer of bias-marginal pixels while walking.
- Check: Bounce the camera over a still scene and diff the shadow term.

### Shadow bias pair computed from texel size and worst slope

Protect receivers up to phi = clamp(max(66.7, 90 - sun altitude), ..75) degrees. Required depth error = 0.5 tan(phi) texels. Normal offset in texels = max(0, min((required - 0.25)/cos phi, (1.5 - required)/(1 - cos phi))); depth pull-back = max(0.25, required - offset*cos phi) texels. Multiply both by the texel's world size. [`shadow.rs:137`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/shadow.rs#L137)

- Solves: One formula keeps acne and peter-panning in bounds for every cascade and ring instead of hand-tuned constants.
- Check: Post on flat ground at low sun: no stripes, shadow gap under 2 texels.

### A plain-glass shader halves the transparent pass

Of 1,833 panes in San Francisco 1,825 are plain glass, yet all paid for one shader that handles signs, rails and textured sheets. A specialised plain shader does the same sums in about half the time (the author's figure). Since blended panes cannot be batched by shader, a small compute kernel writes each indirect command to its sorted place and neighbours with one shader become one draw. [`glass_runs.rs:6`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/glass_runs.rs#L6)

- Solves: Specialise the common transparent case and keep sort order.
- Check: Time the see-through pass with and without; images identical.

### Per-pixel history confidence and thin-detail lock

A two-channel buffer keeps sample confidence (adds sample weight/10, decays with motion, disocclusion, reactivity) and a lock that is lock x 0.92 + 0.18 x score on still high-contrast pixels and 0 at once elsewhere. Blend weight = max(base, min(w/(n+w), 0.85) during warm-up); the lock widens the clip box from about 1.65 to 1.85 and cuts the weight to 0.65. Current colour is rebuilt from 9 samples with exp(-2.29 d^2) Blackman-Harris weights, depth-edge and luma weighted. [`sky_resolve.wgsl:2117`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L2117)

- Solves: Upscaling keeps thin wires without ghosting.
- Check: Debug-view lock: lit on wires and railings, black on moving objects.

### Tell one-pixel fireflies from rain streaks by z-score

In reactive pixels (water, rain) a lone bright pixel in a 3x3 has z = sqrt((9-k)/k): 2.8 for one pixel, 1.9 for two, at most 1.4 for streaks of three or more. So damp the reactive weight with smoothstep(1.5, 2.05, z) and keep streaks untouched. [`sky_resolve.wgsl:163`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_resolve.wgsl#L163)

- Solves: White sparkles on water without smearing rain.
- Check: Grazing choppy water: no single-pixel flashes.

### Ray-traced sun shadow: short history for close blockers

One ray per half-res pixel over the 0.5334 degree sun disc (interleaved gradient noise plus R2 shift). History is clamped to mean +/- 1.5 sigma within min/max, capped at 3 frames for blockers within 2 m and up to the full cap past 12 m, and at 3 under motion above 1-8 px. Two a-trous passes widen only with blocker_distance*tan(0.267 deg) in pixels, so contacts stay sharp. [`rt_shadow.wgsl:538`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/rt_shadow.wgsl#L538)

- Solves: Ghost shadows from walkers and cars.
- Check: Walking person at noon: no trail, soft far-building edges.

### Keep thin shadow lines dark through half resolution

A pole or railing shadow under 4 full-res pixels wide averages to faint grey and the sign looks detached from its post. Trace the other 3 pixels of the quad where visibility varies; if a texel is lit within two texels on both sides of a row, column or diagonal, push its value 85% toward the darkest sample. [`rt_shadow.wgsl:327`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/rt_shadow.wgsl#L327)

- Solves: Half-resolution shadows lose posts and wires.
- Check: Sign post shadow stays as dark as a wall shadow.

### Rain on glass: fade drop shapes into mean coverage by pixel size

Window water is computed per sheet in metres: wall rain from ISO 15927-3 (wind into the wall, rain rate, height), drier top under the window head, two bead sizes with at most one drop per cell, and runs that stick and slip (position f - 0.9 sin(wf)/w). Drops are drawn only while the pixel is under about 0.25-0.6 of a cell; beyond that the same cover becomes a mean share in uneven streaks, so far glass neither sparkles nor loses wetness. [`pane_weather.wgsl:245`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/pane_weather.wgsl#L245)

- Solves: Procedural rain on thousands of windows without textures or aliasing.
- Check: Zoom out in rain: no shimmer, same overall brightness.

### Far city in reflections as boxes on a separate ray mask

The detailed traced scene reaches 420 m (380 m along a ray); beyond it buildings were soft lumps of a 9 m height field. All far building boxes already exist, so keep them in the acceleration structure to 1500 m under their own instance-mask bit that only mirror rays ask, after they leave the detailed scene (16 m overlap). Shadow and bounce rays ignore them. [`reflected_city.rs:5`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/reflected_city.rs#L5)

- Solves: Glass towers and water mirror a believable skyline.
- Check: Mirror facing downtown shows window grids, not blobs.

### Screen reflections read a blurred mip chain of history

A few jittered taps of the last frame leave speckle from tail lamps and lit windows. Build 7 halvings of each history with a 13-tap mean and sample at the roughness lobe's footprint (levels 1-5). Store Hi-Z in the alpha so the march skips cells in about a third of the steps. [`sky_reflect.rs:5`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_reflect.rs#L5)

- Solves: Noisy glossy reflections at night.
- Check: Wet road with lamps: no speckle, stable.

### Read a tower's glass grid from its own facade parts

A tower's glass is one sheet per facade, so a shader that counts 3.6 m storeys and 1.5 m panes from the world origin draws ceilings and blinds across the real panes. At load, find the thin strips that run across most of the facade: horizontal ones are floor bands, vertical ones are mullions. Store that grid in a per-facade row and let the glass shader index it. [`tower_glass.rs:6`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/tower_glass.rs#L6)

- Solves: Interior mapping and reflections line up with the modelled facade.
- Check: Blinds and ceilings stop at the real floor bands on several towers.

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

### A cached depth map is only valid with the range it was drawn with

A lamp tile stores linear depth between near and the light's reach. The same luminaire can get another reach when a different emitter ranks first, and the old depth then decodes wrongly. The tile is kept only if the stored near/far pair equals the new one; mismatches are retired at once, even if the budget cannot redraw them this frame. [`light_shadow.wgsl:497`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/light_shadow.wgsl#L497)

- Solves: Avoids wrong shadows from reused cache tiles.
- Check: Change a lamp's range while it holds a tile: it must redraw, not stretch.

### Invalidate only the shadow pages under vertices that moved

A vertex rewrite (door, lift, gate) drops only static shadow pages under the old and new places; a write with identical places (colour change) or a texture or record upload drops none. Since a write names vertices, not triangles, widen the box by the longest diagonal ever seen for that range. [`shadow_local.rs:12`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/shadow_local.rs#L12)

- Solves: Streaming and small animations were wiping the whole shadow cache.
- Check: Open one door: redrawn page count is small and its shadow is right.

### A far lamp in fog is held to its froxel's size

Fog froxels aligned with the light clusters, log depth, jittered and blended with history. Each lamp uses window (1-(d/r)^4)^2 over max(d^2, rmin^2), rmin = max(froxel size, 0.42 m), extinction along the light path reduced by (1-g), a fade within 0.45-2 m of the eye, and a phase cap of 10.5. The lobe broadens with optical depth and the same lamp shadow map multiplies it. [`lit_fog.wgsl:548`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/lit_fog.wgsl#L548)

- Solves: Volumetric lamp glow without fireflies or light through walls.
- Check: Fog night: halo stable while walking, no bright froxels.

### Window fog from a dew-point margin, starting at the edges

Condensation shows where the indoor air's dew point exceeds the inner face temperature t_room - (t_room - t_out)*r_in/(r_in + r_glass + r_out). Use a lower glass resistance at the spacer rim and a higher surface resistance in still corners, so fog starts at the bottom edge and corners; over 2 K excess, runs clear tracks. Room use (food shop, office, damp room) sets the moisture. [`pane_weather.wgsl:266`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/pane_weather.wgsl#L266)

- Solves: Weather-driven window fog without authored masks.
- Check: Cold humid morning: restaurants and kitchens fog, offices barely.

## What nobody has read

- look.rs, look_light.wgsl, draw.wgsl, cc0.wgsl: very large core shaders; only the pieces seen through other files
- rt_reflect.wgsl/.rs, rt_gi, rt_scene, radiance_cache rest, ambient, probe_grid, surfaces_ao_gi: budget; only the top of radiance_cache read
- virtual_shadow*, shadow_bounds/keep, light_shadow_draw and casters: budget
- lumen/ (includes a probe direction jitter method), rigid_vegetation/ (a wind response method exists there): Unreal-derived or EULA folder; method only
- cmaa2.wgsl rest, cine_post, dof, motion_blur, metalfx, pane_weather.wgsl rest, tower_glass, window_*: budget
- far_canopy.wgsl, hlod_trees, people_hero_hair, agents car glass: budget or read by earlier readers
