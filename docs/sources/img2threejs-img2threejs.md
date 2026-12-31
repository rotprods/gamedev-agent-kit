# img2threejs/img2threejs

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Best mined for checks, rig order and effect contracts; the whole pipeline is heavy and tied to its own spec format.

| | |
|---|---|
| Repository | [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs), commit `6516ceb7fe` |
| Licence | Apache-2.0 |
| Verdict | **learn**: take the ideas, not the code |
| Read | 7 %: 620 of 9074 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Image intake"]
  n1["Route choice"]
  n2["Sculpt spec"]
  n3["Spec validator"]
  n4["Factory generator"]
  n5["Render capture"]
  n6["Image scorer"]
  n7["Turntable gate"]
  n8["Mesh gates"]
  n9["Model review"]
  n10["Correction loop"]
  n11["Workflow state"]
  n12["Skin weights"]
  n13["Action design"]
  n14["Animation runtime"]
  n15["Rig gates"]
  n16["Textured route"]
  n17["Scene composition"]
  n18["VFX modules"]
  n19["VFX review"]
  n0 -->|feeds| n2
  n1 -->|configures| n2
  n1 -->|configures| n16
  n3 -->|checks| n2
  n2 -->|feeds| n4
  n4 -->|draws| n5
  n5 -->|feeds| n6
  n5 -->|feeds| n7
  n8 -->|checks| n4
  n6 -->|feeds| n9
  n6 -->|feeds| n10
  n9 -->|feeds| n10
  n7 -->|feeds| n10
  n10 -->|feeds| n2
  n10 -->|feeds| n4
  n11 -->|configures| n10
  n4 -->|feeds| n12
  n12 -->|feeds| n13
  n13 -->|streams| n14
  n15 -->|checks| n14
  n18 -->|feeds| n19
  n17 -->|draws| n5
```

- **Image intake**: Probes image, fits camera, extracts colour and material evidence (`forge/stage1_intake/solve_camera_pose.py`)
- **Route choice**: Picks procedural or textured route (`forge/stage0_route/route.py`)
- **Sculpt spec**: JSON plan of parts, materials, rig (`forge/stage2_spec/new_sculpt_spec.py`)
- **Spec validator**: Rejects bad shapes and rigs before code (`forge/stage2_spec/validate_sculpt_spec.py`)
- **Factory generator**: Turns spec into a Three.js factory (`forge/stage3_build/generate_threejs_factory.py`)
- **Render capture**: Screenshots of the model (`forge/stage4_review/render_bridge.py`)
- **Image scorer**: Hard gates plus weighted image signals (`forge/stage4_review/divine_eye.py`)
- **Turntable gate**: Four angles and hole flood fill (`forge/stage4_review/turntable_gate.py`)
- **Mesh gates**: Integrity, self-intersection, penetration, joint loops (`forge/stage4_review/self_intersection.py`)
- **Model review**: Model judgement after hard gates (`forge/stage4_review/vlm_gate.py`)
- **Correction loop**: Stop and refine decisions (`forge/stage4_review/correction_loop.py`)
- **Workflow state**: Tracks pass, caps, history (`forge/_shared/workflow_state.py`)
- **Skin weights**: Geodesic weights and seam blending (`forge/stage5_rig/geodesic_skinning.py`)
- **Action design**: Procedural clips to numeric targets (`forge/stage5_rig/action_design.py`)
- **Animation runtime**: Plays clips and exposes seek (`forge/stage5_rig/emit_animation_runtime.py`)
- **Rig gates**: Coverage-checked rig and clip tests (`forge/stage5_rig/rig_gates.py`)
- **Textured route**: Generator mesh, normalize, likeness, decide (`forge/textured/decide.py`)
- **Scene composition**: Places objects from a solved camera (`forge/stage6_compose/placement.py`)
- **VFX modules**: Deterministic weapon effects (`runtime/vfx/core.mjs`)
- **VFX review**: Flash, visibility and residue measures (`forge/vfx/review.py`)

## What we took from it

### An outline score cannot see the inside of a shape; compare interior pixels as a second number

Silhouette IoU used about 11% of grid cells (grid 192). A face with a face part deleted scored 0.8803, the same as the finished one; adding a whole mouth moved it 0.0002 the wrong way. The fix aligns both figures by bounding box, area-means to a 192 grid and takes mean absolute grey difference over cells that are figure in both. A head crop is about the top 19%. [`interior_difference.py:9`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/interior_difference.py#L9)

- Solves: Loops that optimise outline IoU report progress while faces and panels stay empty.
- Check: Delete one interior part and rescore: the outline number must not move and the interior number must.

### A closed mesh can fold through itself and pass edge counts; test with rays

An eye socket pushed through the skull left boundaryEdges=0 and nonManifold=0. Test: from up to 4000 vertices step out by 0.001 of the bbox diagonal, cast 3 non-axis rays, take majority parity; a vertex found inside is a defect. Grazing hits (cos&lt;1e-4) count as undecided, and incident triangles are excluded by welded position. Report the sampled share. [`self_intersection.py:9`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/self_intersection.py#L9)

- Solves: Watertightness checks say nothing about self-overlap.
- Check: Push one pole of a sphere through the opposite side: edge counts stay 0, the ray test must fail.

### Skin a rigid mesh in code: bake to world, bind with identity, update matrices before building the skeleton

Order: bones parent-first with offset = joint − parent joint; keep pose pivots at zero; updateMatrixWorld(true); new Skeleton; bake each mesh world matrix into its geometry, mesh at identity under the root, bind(skeleton, new Matrix4()); apply the pose to bones after binding; set a flag so the bake cannot run twice. Without the update a vertex at (0,2,0) read (0,3,0). Keeping the pivot and binding with matrixWorld gave half the swing. [`generate_threejs_factory.py:2037`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage3_build/generate_threejs_factory.py#L2037)

- Solves: Each wrong variant renders something plausible and deforms wrongly.
- Check: Rotate one bone 90° and compare one vertex with the hand-computed position; at rest all vertices must match the unskinned mesh.

### Turntable gate: find background enclosed inside the figure, and fail if the mask did not segment

Render 0/90/180/270 (±5°); a missing angle fails. Flood fill background from the border; what stays unreached is a hole. Fail if the largest is over 4 px and holes exceed 0.01 of the area. An area-collapse ratio 0.15 alone does not see holes. On a dark gradient the gate once read area=0.9966 and passed with confidence, so an unisolated mask now blocks. [`turntable_gate.py:105`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/turntable_gate.py#L105)

- Solves: A hole through a head is invisible to area and outline scores, and a bad mask passes everything.
- Check: Feed a gradient-background shot and a shell with one face removed; both must fail.

### Voxel geodesic weights with 1/d^3 stop arm bones pulling on the chest

Voxelise (default 32, max 96) by sampling triangles at half-voxel steps, flood fill outside with 1 voxel padding, run Dijkstra from each bone through solid voxels with 26 neighbours costing 1, √2, √3. Weight 1/d^3, d clamped at 0.5, top 4. Far chest vertex: arm share 8.6% at power 2, 2.8% at 3, 0.9% at 4. Report unreachable vertices. [`geodesic_skinning.py:40`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/geodesic_skinning.py#L40)

- Solves: Straight-line distance jumps across gaps between limb and torso.
- Check: Raise one arm and measure how far a far-side chest vertex moves.

### Fill open seams between overlapping parts by blending weights with the other part's vertices; welding does not

For each vertex within R=0.006 of body height of another part, new weights = own + sum over all vertices within R of w_q·(1−d/R)², then top 4 renormalised, written after all reads. Over 176 posed frames background holes fell from 974 px in 30 blobs to 287 in 15, and dark creases rose 16% (31,316 to 36,470 px). Welding coincident vertices left 28 of 132 frames cracked, because parts overlap and do not share a rim. [`skin_conditioning.py:30`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/skin_conditioning.py#L30)

- Solves: Part-built characters crack at shoulders when posed.
- Check: Render posed frames from several angles and count background pixels enclosed by the figure.

### Rig gates must count coverage: a clip or mesh that nobody sampled is a failure

The gate list checks: every clip drives its bones (binding reaches the node within 2^-23 over at least 5 times), at least 64 vertices per mesh per frame and all finite, bind pose restores to 1e-12, skinned count equals visible mesh count, planted foot slide at most 0.01 of height, no joint scale, mesh data byte-identical after rigging. A gate without input reports unevaluated, never pass, and the clip list never comes from the harness's own report. [`rig_gates.py:21`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/rig_gates.py#L21)

- Solves: Animation failures are silent: a wrong track name just does nothing.
- Check: Rename one bone: the clip must fail, not play still.

### Photosensitive-flash meter for effect captures, run over the frame sequence

Capture at 24 Hz or more. Split the frame into up to 24×24 blocks; a change is 55/255 in R, G or B or 0.10 relative luminance from the last turning level, so ramps count once. Seven opposing changes in under 1 s are treated as more than three flashes; flag if over 60% of the area does it together or 25% separately. Also flag white over 18% of pixels, black frames, and residue over 2% at the end against an effects-off render. [`review.py:32`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/vfx/review.py#L32)

- Solves: Effects tuned by eye strobe easily and agents never see it in stills.
- Check: Run a synthetic 4 Hz full-screen flash and a single strike: only the first must flag.

### Effect lights: keep them in the scene at zero intensity, never toggle visible

Toggling an effect light's visibility changes the scene light count and three.js recompiles every lit material, which stutters on the first strike. Park idle lights with intensity and distance 0. [`core.mjs:85`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/core.mjs#L85)

- Solves: The hitch appears exactly at contact, the worst moment.
- Check: Log renderer.info.programs before and during the first effect.

### Check that a recess is really cut: allow only implicit geometry with subtraction for cavity parts

Components named like recesses (cavity, canal, recess, nostril, eye socket, or a hollow role) must be implicit SDF with a subtract operation. A deny-list of relief and card types had let a solid convex sphere pass as an eye socket. [`validate_sculpt_spec.py:149`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage2_spec/validate_sculpt_spec.py#L149)

- Solves: A schema validator that lists wrong shapes misses the next wrong shape.
- Check: Submit a sphere named nostril and expect an error.

### A gate that reads a missing key with a default is switched off

The scale hard gate (max error 0.08) read camelCase keys from a snake_case result, got 0.0 for both and could never fire. Index required measurements directly and fail on absence, and keep one known-bad fixture per gate that must fail. [`divine_eye.py:295`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/divine_eye.py#L295)

- Solves: Defaults turn typos into passing results.
- Check: Break each gate's input on purpose and confirm the gate fails.

### Keep hair, decals and panels rigid; automatic weights give hair neck weight

The geodesic path from the neck to a hair vertex runs through the skull, so hair took 8.1% neck weight on a fixture. Parent hair, detail, decal and panel parts to one bone instead of skinning them, and keep per-vertex part ids so they can be pinned. [`geodesic_skinning.py:308`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/geodesic_skinning.py#L308)

- Solves: Hair then stretches when the neck bends.
- Check: List vertices of rigid parts with more than one non-zero weight.

### Recalculate vertex weights with a zero-sum fallback before normalizeSkinWeights

Envelope weight is max(0,1−(d/r)²)², top 4. A vertex outside every envelope sums to zero and three.js then binds it to bone 0, usually the hips, which makes spikes. Give such a vertex weight 1 on the nearest bone. [`generate_threejs_factory.py:2224`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage3_build/generate_threejs_factory.py#L2224)

- Solves: One stray vertex ruins a pose and no error is raised.
- Check: Count vertices whose raw weight sum is zero before normalising.

### Judge effects against an effects-off render at the same pose and camera

Capture beauty, effects-off and a binary subject mask at anticipation, commitment, contact, consequence and aftermath. Require frame difference at contact to exceed commitment by 0.02, motion between key beats 0.01, and flag if under 35% of subject pixels stay within 48 grey levels of the clean render. Numbers only point; a reviewer still says whether the weapon is visible at contact, with a new reason for each accepted flag. [`review.py:34`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/vfx/review.py#L34)

- Solves: Glow and dust hide the thing the effect is about.
- Check: Make the effect fully cover the weapon and confirm the flag fires.

### Effects as a pure function of action time: seeded random by index, cue ages, absolute-time trail samples

Each effect draws from the cue list and a position: live cues are those with age &lt; duration, newest N win; random values come from a hash of seed and index; trails sample the blade socket at past absolute times; particles use closed-form drag and gravity. Seek, pause and replay give the same frame. [`core.mjs:13`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/core.mjs#L13)

- Solves: Frame-stepped simulation cannot be captured or reviewed repeatably.
- Check: Render a frame by seeking and by playing to it; the PNGs must match.

### Implicit surface nets: winding errors leave normals right, and boundary cells alias

With normals from the field gradient, a flipped winding shows only as a hollow shell under back-face culling. Quads must be emitted only where all four cells exist: at resolution 8 a sphere touching its bounds gave 60 out-of-range and 108 aliased index reads, and undefined silently became index 0. Pad bounds past the surface. [`generate_threejs_factory.py:990`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage3_build/generate_threejs_factory.py#L990)

- Solves: Typed arrays do not throw on bad indices.
- Check: Assert all indices &lt; vertex count and signed volume > 0.

### Gate taper and paired parts: tip/root radius at most 0.55, left and right must be mirrors

Hair locks with tip/root 0.58 to 0.79 read as noodles while the reference measured 0.087; compare narrowest and widest station. Negating both x and z is a 180° turn that keeps handedness, so a -l/-r pair must negate x only, checked in world space with left = +X when forward is +Z. [`validate_sculpt_spec.py:304`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage2_spec/validate_sculpt_spec.py#L304)

- Solves: Both errors look acceptable from the front.
- Check: Compute ratios from the spec and compare mirrored world points of each pair.

### Whole-image outline and SSIM run on coarse grids, so small features are absent, not scored low

Luma terms are computed at 64×64 and edges at 96×96. A feature a few pixels wide in a 1920 px reference disappears before comparison. Judge such features from crops of each part. [`divine_eye.py:68`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/divine_eye.py#L68)

- Solves: A high score is read as detail matching.
- Check: Remove a thin detail and compare scores.

### Test interpenetration with edge midpoints and face centres, not only corners

A bar driven through a block has no corner of either inside the other. Sample vertices, edge midpoints and face centroids (about 2000), and need at least 2 reliable rays of 3 per point. A brute-force version did not finish in 10 minutes, so grid the triangles. [`pairwise_penetration.py:215`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/pairwise_penetration.py#L215)

- Solves: Vertex-only tests pass the worst case.
- Check: Cross two thin boxes and expect a hit.

### Require at least 3 edge-loop bands near each joint

Window radius 0.35 of bone length along the axis (not a sphere), radial cap twice that; count separate bands (split where the gap exceeds half the mean gap), not vertices. A capsule shaft with one band has nothing to bend; place rings by construction in the generator. [`joint_loops.py:36`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/joint_loops.py#L36)

- Solves: Dense end caps fool a vertex count.
- Check: Bend the joint 90° and look for a sharp collapse.

### Loop and gait targets for procedural walk and run clips

Walk: duration 1.0-1.2 s, speed 0.40 body heights/s, foot contact 0.60 (double support 0.20). Run: 0.80 heights/s, contact 0.40 (flight 0.20). Legs half a cycle apart, foot lift 0.12 of stride. A clip loops only if each joint returns within 0.5° and the hip within 0.01 of height; if unmeasured the value is null. Measured from one rig with 11 clips, so treat as a start. [`action_design.py:1012`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/action_design.py#L1012)

- Solves: Gives an agent numbers instead of adjectives.
- Check: Sample the clip and compare speed, contact share and loop error.

### Skinned meshes need frustumCulled=false or a bounds update in three.js

The bounding sphere of a SkinnedMesh is computed at rest, so a limb swung outside it makes the whole mesh vanish at screen edges. The generator switches culling off for skinned meshes. [`generate_threejs_factory.py:2316`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage3_build/generate_threejs_factory.py#L2316)

- Solves: The bug only shows at some camera angles.
- Check: Pose an arm far out and pan until only the arm is on screen.

### A shape-similarity rescue that keeps the background is not background free

The module says the foreground mask drops the background, but the mask only sets a padded box; the unmasked grey is sampled, so gradients enter the HOG. The score (rescue threshold 0.48; real pairs about 0.53-0.58, a different shape 0.43) can lift an IoU-only rejection. Mask the pixels before the descriptor. [`objectness.py:87`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/objectness.py#L87)

- Solves: The margins are about 0.05, within background effects.
- Check: Change only the background and compare the score.

### Check a swept arc only after proving the sweep defines a plane

Fit a PCA plane and require (λ2−λ3)/λ2 ≥ 0.35 before measuring bend radius; a short thick sweep is a rod and gives a confident meaningless radius. Then fit the centre by coarse-to-fine grid search and take span as 360 minus the largest gap, with a straight cone as negative control. [`swept_arc_gate.py:219`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage4_review/swept_arc_gate.py#L219)

- Solves: A fit always returns a number.
- Check: Run it on a straight cone: it must fail.

### Weld a capsule by position and drop degenerate triangles

A raw CapsuleGeometry(0.35,0.7,16,32) has 194 boundary edges. mergeVertices with all attributes welds nothing; position-only mergeVertices leaves 66 false non-manifold edges from 64 degenerate triangles. Deduplicate by position and remove triangles with two equal corners. [`NOTES.md:32`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage5_rig/NOTES.md#L32)

- Solves: Topology checks report defects that are only artifacts.
- Check: Count edges used once or more than twice after welding.

### Count islands and open edges on welded positions for imported GLB

glTF splits vertices at UV seams, so raw non-manifold counts inflate (43,462 against 245 on one generated model). Weld only in a union-find or a copy, keep UVs. Delete islands under 100 vertices and under 0.002 of the largest. [`inspect.py:7`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/textured/inspect.py#L7)

- Solves: Raw counts cause needless repair passes.
- Check: Report both counts.

## What nobody has read

- forge/stage0_route, most of stage1_intake and stage6_compose, forge/_shared: routing, journals and authority plumbing; budget
- runtime/vfx wind, spirit, fire, energy, smoke, sound, shockwave, atmosphere, weapon-skill; most of destruction and lightning; forge/vfx/plan.py: effect shaders and presets; budget
- grimoire/character head_construction, structure_decomposition, readiness/*, intake/*; most of docs/design and grimoire/review: prose guidance; budget
- forge/textured render, sheet, deliver, jev_backend; tests: plumbing; tests only used to confirm limits
