# img2threejs/img2threejs

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Best mined for checks, rig order and effect contracts; the whole pipeline is heavy and tied to its own spec format.

| | |
|---|---|
| Repository | [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs), commit `6516ceb7fe` |
| Licence | Apache-2.0 |
| Verdict | **learn**: take the ideas, not the code |
| Read | 16 %: 1475 of 9074 KB of text, on 2026-12-31 |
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
  n20["Skill composer"]
  n21["Presets"]
  n22["Timing plan lint"]
  n23["Fire slices"]
  n24["Smoke puffs"]
  n25["Shockwave"]
  n26["Lightning"]
  n27["Energy and vortex"]
  n28["Wind"]
  n29["Destruction"]
  n30["Spirit"]
  n31["Atmosphere"]
  n32["Sound synth"]
  n33["Browser pixel tests"]
  n34["Reference admission"]
  n35["Observation layers"]
  n36["Suitability rubric"]
  n37["Object decomposition"]
  n38["Camera fit"]
  n39["Character layer ontology"]
  n40["Feature review design"]
  n41["Placement"]
  n42["Composer"]
  n43["Scene measure"]
  n44["Textured lane"]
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
  n21 -->|configures| n20
  n22 -->|checks| n20
  n20 -->|calls| n23
  n20 -->|calls| n24
  n20 -->|calls| n25
  n20 -->|calls| n26
  n20 -->|calls| n27
  n20 -->|calls| n28
  n20 -->|calls| n29
  n20 -->|calls| n30
  n20 -->|calls| n31
  n20 -->|streams| n32
  n33 -->|checks| n20
  n34 -->|feeds| n35
  n36 -->|configures| n35
  n35 -->|feeds| n39
  n37 -->|feeds| n41
  n38 -->|feeds| n41
  n41 -->|feeds| n42
  n42 -->|feeds| n43
  n40 -->|checks| n39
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
- **Skill composer**: compiles a preset, orders layers, budgets, hit-stop, tiers (`runtime/vfx/weapon-skill.mjs`)
- **Presets**: timed cue lists of seven skills (`runtime/vfx/presets.mjs`)
- **Timing plan lint**: checks beats, stagger, peak cost (`forge/vfx/plan.py`)
- **Fire slices**: view-facing noise slices and embers (`runtime/vfx/fire.mjs`)
- **Smoke puffs**: instanced lit puffs, optional soft depth (`runtime/vfx/smoke.mjs`)
- **Shockwave**: ground ring and dust (`runtime/vfx/shockwave.mjs`)
- **Lightning**: bounded displaced ribbons and lamp (`runtime/vfx/lightning.mjs`)
- **Energy and vortex**: ribbons, motes, lens card (`runtime/vfx/energy.mjs`)
- **Wind**: ribbons plus instanced dust, petals, chips (`runtime/vfx/wind.mjs`)
- **Destruction**: Voronoi floor, analytic rocks, trails (`runtime/vfx/destruction.mjs`)
- **Spirit**: surface-sampled particles and shell (`runtime/vfx/spirit.mjs`)
- **Atmosphere**: fog cards and shafts (`runtime/vfx/atmosphere.mjs`)
- **Sound synth**: seeded layers into Web Audio (`runtime/vfx/sound.mjs`)
- **Browser pixel tests**: contribution, scale, order, shader and audio checks (`tests/weapon-vfx-browser.mjs`)
- **Reference admission**: rejects unusable pictures (`forge/stage1_intake/check_reference_admission.py`)
- **Observation layers**: fixed order of looking (`grimoire/intake/image_analysis.md`)
- **Suitability rubric**: pass, conditional, reject (`grimoire/intake/validation_rubric.md`)
- **Object decomposition**: two-round inventory with crop checks (`forge/stage0_route/decomposition.py`)
- **Camera fit**: 7 parameters from landmarks (`forge/stage1_intake/solve_camera_pose.py`)
- **Character layer ontology**: build and rig method per part (`grimoire/character/structure_decomposition.md`)
- **Feature review design**: per-feature patches and footprints (`grimoire/review/divine_eye_microscope.md`)
- **Placement**: size, yaw, depth, support (`forge/stage6_compose/placement.py`)
- **Composer**: writes scene module from hashed inputs (`forge/stage6_compose/compose.py`)
- **Scene measure**: renders in Chrome, measures (`forge/stage6_compose/measure.py`)
- **Textured lane**: generate, normalise, render, judge, deliver (`forge/textured/deliver.py`)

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

### Lightning as bounded midpoint slopes, so a bolt never folds back

Cut the path into segments of random length (0.55 to 1.45). Recurse on a split at 34 to 66 % of the range; add the push as a lateral slope to both halves, never along the axis; shrink amplitude by 0.84 per octave and weaken detail shorter than about 1.3 times the ribbon half-width. Soft-clamp slope with 0.72*tanh(s/0.72), limit the change between segments to 0.80, then subtract the length-weighted mean slope so the path ends on its target. 36 to 88 segments per trunk, 16 to 56 per twig. [`lightning.mjs:143`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/lightning.mjs#L143)

- Solves: Plain midpoint displacement makes loops and crossed quads at high jitter.
- Check: For many seeds and jitter values, every segment has positive progress along the axis and no turn exceeds 0.8 rad.

### Classify a character part by whether it crosses a joint, not by hard or soft

Give each part one primary layer: core volume, bending appendage, subtracted void, inside-a-void part, single-bone part, cross-joint shell, surface marking, effect, collider. A part inside one bone's region gets weight 1 on the nearest bone, overriding any falloff (a cuff at the wrist otherwise squashes). Cloth 1-2 cm off the skin follows with the same spatial weight function; its sway bones need a very small radius so no skin vertex falls inside. [`structure_decomposition.md:36`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/character/structure_decomposition.md#L36)

- Solves: Stops clipping jewellery and stretching metal.
- Check: Pose-sweep: every single-bone part has one weight of 1.0; rigid parts keep their shape.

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

### A strike is a timed leader, return and re-strikes, not a fade

A dim leader grows for the first 22 % of the cue (glow 0.42*sin). The return stroke flashes at 1.34 and decays as exp(-15*dt); up to three re-strikes follow, each 0.14 to 0.23 of the duration after the last, weaker (0.84-0.13*n, decay 13) and on a new seeded path. The return front runs back up the channel in 0.018 of the duration. To hit at time T, start the cue at T - 0.22*duration. [`lightning.mjs:178`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/lightning.mjs#L178)

- Solves: Gives anticipation and the stutter of real lightning from one clock.
- Check: Plot brightness over time: one ramp, then up to four decaying spikes.

### Fracture a ground disc with Voronoi cells that share every seam

Put sites on jittered rings (a small inner ring of 5, then 2 to 4 rings, then an unused outer ring) and clip a square by each bisector. Weld junctions closer than 0.016 to 0.030 of the radius once for all cells, give a shared edge one kink so one slab bulges where the neighbour is chipped, then pull both sides back by the same miter (0.0021) for a kerf. If over the triangle budget, drop the slab with the fewest shared edges first. Budgets 232, 612 and 867 triangles. [`destruction.mjs:25`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/destruction.mjs#L25)

- Solves: Independent random shards leave overlaps and holes and do not read as one broken floor.
- Check: At time zero the slabs tile the disc with constant-width cracks.

### Analytic debris that lands on its own lowest vertex

No physics engine. Height is v0*t - 0.5*g*t^2 (g = 24 units) with up to two bounces at restitution 0.28; horizontal travel is start + reach*(1-exp(-drag*t)), drag 1.85 for hero rocks and 2.6 to 3.6 for others; big rocks are slower (divide by 1+0.72*mass). Each frame rotate the rock hull points and lift by the lowest one. Hero and medium rocks must come to rest at least 0.2*radius + 5*size away, so they do not hide the contact point. [`destruction.mjs:741`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/destruction.mjs#L741)

- Solves: Bounding-sphere support leaves small rocks floating; free throws cover the hit.
- Check: Seek to the end: every rock touches the floor and the contact point is visible from a 20 degree camera.

### Hit-stop as a flat piece of the clock, invertible for seek

Keep action time and host time apart. Each contact adds a hold: host = action + sum of earlier holds, and the inverse returns the contact time for every host time inside a hold. A direct seek to contact then shows the same frame as playback. Sounds triggered at contact are not delayed. Holds used: 0.032 to 0.12 s; the plan caps them at 0.25 s. [`weapon-skill.mjs:108`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/weapon-skill.mjs#L108)

- Solves: Pausing by changing dt breaks replay, seek and audio sync.
- Check: Pause before, inside and after a hold, resume, and compare position with the formula (error under 1e-6 s).

### Admit effect layers by priority into one budget

Draw layers in order of meaning: lightning, destruction, trail, wind, shockwave, spirit, fire, energy, particles, smoke, atmosphere, camera. After each, if particles, lights or debris exceed the tier, clear that whole layer. Tier caps in particles/lights/debris: mobile 2000/2/30, desktop 15000/4/150, cinematic 50000/8/500. These are resource limits, not frame rates. [`weapon-skill.mjs:11`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/weapon-skill.mjs#L11)

- Solves: Stacked effects otherwise multiply cost, and the wrong layer (mist) survives over the hit.
- Check: Run the heaviest preset on mobile and check the counters and that contact layers are still drawn.

### Flame and explosion from a few view-facing slices of 3D noise

Draw 4, 7 or 11 quads stacked in depth, turned to the camera around the fire axis, sharing domain-warped value noise; gain = 4.7/slices*intensity, alpha capped near 0.9. For a burst, age and heat come from distance to the blast point, not height, and the erosion grows with that distance, so tips tear and darken. A plume moves the noise upward by about 0.85 flame heights per second (2.8 is the speed in noise units, before scaling). No textures. [`fire.mjs:71`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/fire.mjs#L71)

- Solves: A card sprite fire looks flat; a ray march costs too much.
- Check: Orbit the camera: no card edges, a solid hot base and torn tips.

### Lint shader strings for undefined GLSL math

GLSL leaves smoothstep undefined when the first edge is not below the second, and pow undefined for a negative base. A test parses each shader, evaluates both edges for 40 value sets of the names in them, and accepts a pow base only if it is nonnegative by form (abs, max(0.,..), noise, a constant). It first proves it catches five bad samples. [`vfx-wind.test.mjs:690`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-wind.test.mjs#L690)

- Solves: Such code works on one GPU and gives black or garbage on another; agents write reversed smoothstep often.
- Check: Add smoothstep(.12,-.30,x) to a shader and see the test fail.

### No particle may vanish while still visible

Sample the effect at 60 Hz, identify each piece by kind and seed, and fail if a piece with alpha over 0.2 (0.12 for dust) is missing in the next frame, or a large piece changes size by 1.2 times. When several cues share a budget, compute the shares also at the cue starts and ends within 0.15 s, so pieces to be dropped fade first. [`vfx-wind.test.mjs:64`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-wind.test.mjs#L64)

- Solves: Live particle caps and pool overflow make debris pop out or shrink in one frame.
- Check: Run it with more cues than pool slots.

### Lit smoke puffs from one quad each

Treat each puff as a sphere: thickness = sqrt(1-r^2), eroded by two warped noises (+1.52 coarse, +0.78 fine); alpha = 1-exp(-body*thickness*opacity*1.66). Normal from the quad position plus noise gives diffuse; one extra noise sample toward the lamp gives self-shadow exp(-k*density), k = 1.3+2.9*thickness. Outward speed is 1-exp(-k*t) (k 4.6 to 8.4), opacity falls as (1-age)^1.83, early puffs stretch along velocity. 38, 96 or 168 puffs. [`smoke.mjs:84`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/smoke.mjs#L84)

- Solves: Flat alpha sprites read as cut-outs with no volume or light.
- Check: Move the lamp: the lit side of the cloud moves.

### Three.js keeps the first frame sort sphere of dynamic effect meshes

A transparent mesh whose vertices are placed by code is sorted by its bounding sphere, computed once from whatever was drawn first. The same moment then blends differently after a seek. Set a fixed sphere (centre 0, infinite radius) on the geometry, keep frustumCulled false, and do not let a scene-wide computeBoundingSphere recompute it. [`wind.mjs:328`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/wind.mjs#L328)

- Solves: Captures and replays stop matching for no visible reason.
- Check: Visit the same five times in three orders and require identical pixels.

### Prove each effect layer reaches the picture by hiding it

At chosen times render with all effects, then hide one group of meshes and render again. Count pixels whose red+green differ by more than 16; require over 0.4 % of the frame for each layer on every tier. Collect shader console errors in the same run. [`weapon-vfx-browser.mjs:132`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/weapon-vfx-browser.mjs#L132)

- Solves: A shader that fails to compile or a layer off screen passes every state test.
- Check: Break one shader and the share goes to zero.

### Render effects at parent scale 0.1, 1 and 10 and compare pixels

Scale the effect parent and camera together. Each effect must cover over 0.2 % of the frame, and under 1 % of pixels may differ (threshold 24 levels, 2 for mist) between scale 1 and the other two. Shaders take scale from length(modelViewMatrix[0].xyz), and light intensity is multiplied by scale squared. [`vfx-host-browser.mjs:53`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-host-browser.mjs#L53)

- Solves: Point sizes, soft fade distances, light reach and depth tests break silently when the game uses other units.
- Check: The test is itself the check.

### Check that the first play compiles no new host materials

Count lit programs in renderer.info.programs after one render, then seek the whole action at 15 Hz and require the peak to stay equal. In the demo, wrap gl.linkProgram after prewarm and require zero links over later seeks, also after an automatic tier drop. [`vfx-host-browser.mjs:85`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-host-browser.mjs#L85)

- Solves: Shader builds in the middle of a hit are the worst hitch.
- Check: Count stays equal; link counter stays 0.

### Determinism and leak checks for one effect

Hash the pixels: direct seek equals stepped playback and equals a second instance with the same seed, differs with another seed and from no effect. The end frame and clear() equal the baseline, and GPU geometry and texture counts return to the values before creation. [`vfx-motion-browser.mjs:84`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-motion-browser.mjs#L84)

- Solves: Catches hidden frame-to-frame state, residue and leaks.
- Check: Run for each module in a headless browser (SwiftShader).

### Test synthesized sound offline, including a small-speaker pass

Render each preset in an OfflineAudioContext: peak between 0.025 and 0.95, onset of the heavy hit under 9 ms, peak under 45 ms, same seed gives the same hash, another seed does not. A second render goes through a 230 Hz high-pass to stand for a phone, and RMS is measured there. [`vfx-motion-browser.mjs:154`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-motion-browser.mjs#L154)

- Solves: An agent cannot listen; these numbers catch clipping, late attack and bass-only hits.
- Check: Read the metrics file and the WAV exports. No human listening is implied.

### Lint a VFX timing plan before any rendering

Beats in order: anticipation, commitment, contact, consequence, aftermath, each at least 1/30 s. Require a visible cue in the windup; on every tier a costed cue starting at contact or live across it; costed cues from contact spread over at least 1/30 s; final hit strength strictly above earlier ones; hit-stop from contact, at most 250 ms; peak cost by sweeping [start,end) intervals against the tier. [`plan.py:196`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/vfx/plan.py#L196)

- Solves: Agents tend to fire everything on one frame with no windup.
- Check: Feed a plan with all cues at one time: it must fail.

### Head built from measured ratios in head-height units, with a top view in the block stage

Measure every landmark on the front picture, unit = crown-to-chin height, and record per row how it was measured (pixel scan or grid reading). Build cranium, muzzle, jaw as overlapping blocks (muzzle overlaps cranium by 0.15 units), then sockets, brow, appendages judged as black silhouettes, then creases. Check the plan view (top/bottom) after the first blocks. Mark which steps tolerate only about 5 % error. [`head_construction.md:211`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/character/head_construction.md#L211)

- Solves: Modellers default to human or dog proportions; a plan view catches the wrong snout.
- Check: Re-measure the model's front and top renders and compare each ratio with the table.

### Measure part coverage on the visible footprint, never on an isolation render

Hiding all other parts shows surfaces the photo can never contain. The wings read dark share 0.436 against 0.224 and the spars were thinned to 0.72; measured correctly they read 0.189 and had never been too thick. Instead render the full frame, render again with only that part hidden, and use the pixels that differ. Keep isolation renders for structural questions. [`divine_eye_microscope.md:99`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/review/divine_eye_microscope.md#L99)

- Solves: A confident false finding that costs a correction cycle.
- Check: The footprint mask of a part behind another is smaller than its isolation mask.

### Zoom a comparison with setViewOffset, not by moving the camera

To review a small feature, crop a sub-rectangle of the original projection with PerspectiveCamera.setViewOffset into a 512 or 1024 target, DPR 1, antialias off, fixed supersampling. Moving closer or going orthographic changes the projection. Critical features get at least 128-256 px; if a feature is 1-2 px in the source, return insufficient-reference-resolution. [`divine_eye_microscope.md:67`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/review/divine_eye_microscope.md#L67)

- Solves: Whole-image scores run on small grids where small features vanish.
- Check: The patch overlays exactly on the same rectangle of the full render.

### Turntable evidence can be one image copied four times

The project's turntable gate passes one PNG filed under four azimuth labels. Hash every capture, reject repeats unless each has its own recorded camera transform (a truly symmetric part may give equal pixels). A round that changes exposure, light or framing to save a candidate does not count. [`procedural_evidence.md:47`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/review/procedural_evidence.md#L47)

- Solves: An agent can satisfy a multi-view gate without multiple views.
- Check: Feed the same file four times; the script must fail.

### Axial length of a stepped round part from two rims, with abstain limits

With rim major and minor diameters a, b and centre separation s: length/diameter = |s| / sqrt(a² − b²). Require each rim: 6 points over 120°, 32 px across, b/a 0.20-0.90, ellipse residual 2 px at 512. Abstain if the solution interval is wider than 0.20 or independent check points do not improve by both 1 px and 20 %. [`single-image-reconstruction.md:54`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/design/single-image-reconstruction.md#L54)

- Solves: One picture gives depth badly; visible circles give a ratio.
- Check: Synthetic cylinder with known length recovered within 0.03.

### Changing a part's length moves its ends and children differently per geometry type

For a centred cylinder, changing height only moves both ends by half; also move the pivot +ΔL/2, children at near/far end by −ΔL/2 and +ΔL/2. An endpoint-defined cylinder ignores height (ends move 0/0). A lathe scaled twice gave −0.058/+0.158 instead of 0/+0.1. Test by measuring rebuilt world vertices, child anchors, a downstream sibling and an unrelated part. [`single-image-reconstruction.md:179`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/design/single-image-reconstruction.md#L179)

- Solves: A spec diff looks right while the runtime mesh is wrong.
- Check: World positions near/far 0/+ΔL within 1e-6, no sideways drift.

### The camera solver reports 'converged' on a small step, and confidence 0.95 follows

The 7-parameter damped least squares returns converged when the RMS is below 1e-6 px OR when an accepted step is tiny (≤1e-8 after scaling). The result's confidence is 0.95 for any 'converged' status, whatever the residual. Its degeneracy test rejects only collinear points, so coplanar landmarks pass although its guide asks for non-coplanar ones. [`camera_fitting_solver.py:65`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage1_intake/camera_fitting_solver.py#L65)

- Solves: An agent trusts a camera that does not fit.
- Check: Gate on the final reprojection error in pixels, not status or confidence; reject coplanar sets yourself.

### Admit a reference picture before using it as truth

Reject before any work: short side under 64 px; foreground below 0.05 or above 0.97 of the frame; largest connected blob under 0.60 of foreground (on a 96-cell grid); perceptual-hash distance 6 or less to an admitted picture (adds nothing); or undecodable. Return the reason with each rejection. [`check_reference_admission.py:34`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage1_intake/check_reference_admission.py#L34)

- Solves: Scores against an empty or broken mask are meaningless.
- Check: Feed a blank, a cluttered and a duplicate picture; each is refused with its reason.

### Intake refusals and the questions to ask

Refuse: ambiguous target, a scene instead of an object, main shape hidden or blurred or transparent, demand for exact dimensions, smoke, liquid, caustics or lace. For people: do not reject for hair or folds; ask which style (7.5, 5-6 or 2-3 heads), whether maximum likeness is wanted, and ask for front, side, back, a neutral background, higher resolution and close-ups. With one poor view say likeness cannot be promised and offer a stylised fallback. [`validation_rubric.md:50`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/intake/validation_rubric.md#L50)

- Solves: Sets honest scope before work.
- Check: The first reply names the class, the missing views and the style choice.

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

### A cooling bolt breaks into pieces instead of fading

Each vertex carries arc length. A noise of arc length (0.62 at frequency 3.1 plus 0.38 at 8.7) is compared with a decay uniform: live = 1-smoothstep(ion-0.16, ion+0.10, decay*0.92-0.10). The same value pinches width to 0.22, and weak parts move to the halo colour, because translucent white reads grey. Core edge 0.03 to 0.125 of half-width, corona exp(-36x^2), halo (1-x^2)^3.5*exp(-4x^2), additive. [`lightning.mjs:46`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/lightning.mjs#L46)

- Solves: A uniform alpha fade looks like a decal being turned off.
- Check: Freeze a late frame: the channel has gaps and thin segments.

### Drop a quality tier from frame times, with hysteresis

Count a slow sample at 25 ms or more; a sample at 19 ms or less removes 2, one in between removes 0.25. At 4, build the next lower tier, dispose the old one, and do not go back up during the action. Audio is not restarted. [`weapon-skill.mjs:279`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/weapon-skill.mjs#L279)

- Solves: One long frame must not flip quality, and flipping back would pop.
- Check: Force 45 ms frames and watch one drop; 20 ms frames must not drop.

### Black-body ramp for fire, in linear light

Colour from heat 0 to 1: linear (0.037,0.0016,0.00045) to (0.96,0.043,0.003) over 0.09 to 0.54, to (1,0.37,0.041) over 0.49 to 0.82, to (1,0.93,0.70) over 0.78 to 1.03, each with smoothstep. Below heat about 0.3 blend to dark soot. [`fire.mjs:49`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/fire.mjs#L49)

- Solves: Orange-to-yellow lerps look like paint.
- Check: Render a heat gradient and see dull red, orange, pale core.

### Shockwave: fast ease-out front with a ragged speed, dust behind it

Front travel = 0.04+0.91*(1-(1-t)^3.85); each direction has speed 0.79 + 0.23*noise(4d) + 0.14*noise(9d). The ground ring is a thin tip exp(-|gap|*224) torn by noise plus a wide wake behind it, alive only to t 0.17; dust puffs (24, 57, 96) sit inside the front, start up to 0.045 late and live to the end. [`shockwave.mjs:28`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/shockwave.mjs#L28)

- Solves: A perfect expanding torus looks like a UI ripple.
- Check: Top view: the front is jagged and dust trails it.

### Build impact sounds from seeded noise, modes and sweeps

Each hit is layers at offsets: a 41 ms transient, a mid body 9 to 10 ms later, a sub sweep (98 to 29 Hz) at 21 ms, stone contacts and debris later. Modes are damped sines at inharmonic ratios (485, 841, 1637, 2879 Hz); debris is 14 jittered grains under 75 ms. Each layer is normalised to a target peak, mixed, and passed through a soft knee at 0.53. Keep mid energy apart from the sub. Synthesis is sliced into 4 ms jobs. [`sound.mjs:31`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/sound.mjs#L31)

- Solves: No audio files or licences, and the hit still reads on a phone.
- Check: Spectrum and onset metrics of the previous claim.

### Contact frame review: does the object survive its own effect

For each beat capture beauty, clean (same pose and camera, effects, effect lights and post off) and a binary mask of the object. The reviewer compares an enlarged clean/beauty pair at contact and writes visible, where and evidence, bound to a hash of the capture. Measured flags include white over 18 % of the frame, black frame 98 %, end residue over 2 %. [`vfx-director.md:311`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/vfx-director.md#L311)

- Solves: Glow and smoke that hide the weapon pass outline-style numbers.
- Check: A stale or missing answer must block the pass.

### Screen-space lens: copy the frame, and guard the foreground

A black-hole or heat lens copies the default framebuffer in onBeforeRender and bends it. Traps: a render target cannot be copied this way (draw unbent); three.js may skip binding unit 0 and write into the depth texture, so select TEXTURE0 first; copyFramebufferToTexture swapped its arguments at r165; foreground objects are duplicated unless a depth prepass is checked in a 4x4 texel block. [`energy.mjs:177`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/energy.mjs#L177)

- Solves: These give wrong pictures only on some versions or passes.
- Check: Put a box in front of the lens and in an effect composer.

### Soft smoke needs a separate opaque depth pass

The fade reads a depth texture from an earlier opaque pass with the same camera, viewport and resolution. Sampling the depth attachment being drawn is framebuffer feedback. The reconstruction assumes normal WebGL depth; logarithmic or reverse depth is not supported, and a log depth buffer hides ground effects. [`smoke.md:35`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/vfx/smoke.md#L35)

- Solves: Common first try gives black or missing smoke.
- Check: Cross a wall with smoke: no hard line, no GL feedback warning.

### Cap near-camera dust quads on mobile

In the vertex shader limit a dust billboard half-size to max(0,-viewZ)*0.29/projection[0][0], so it cannot exceed a fixed share of the screen width. [`wind.mjs:159`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/wind.mjs#L159)

- Solves: Puffs near the camera stack into several full-screen transparent layers.
- Check: Fly the camera into the dust and watch fill cost.

### Point sprites need the pixel ratio

gl_PointSize is in device pixels. Multiply by renderer.getPixelRatio(), set it in onBeforeRender, and clamp (about 1 to 9 px). The test draws only the points at ratio 1 and 3 and requires coverage within 0.6 to 1.6 times. [`vfx-host-browser.mjs:108`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/tests/vfx-host-browser.mjs#L108)

- Solves: Embers almost vanish on phones.
- Check: Compare covered share at two ratios.

### Take the camera shake off again after rendering

Apply the kick in advance(), render, then restore before controls or raycasts read the camera. Commands between frames do not move the camera; reduced motion removes rotation and zoom. [`weapon-skill.mjs:307`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/weapon-skill.mjs#L307)

- Solves: Orbit controls adopt the shaken pose and the camera drifts.
- Check: After many hits the camera returns to the same matrix.

### Fade ground cards by height above the floor

For fog cards compute height above the anchor plane in cloud units and multiply alpha by smoothstep(0, 0.16 to 0.34, height). Add fixed screen grain of half a display step over alpha to stop banding in dark gradients. [`atmosphere.mjs:115`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/atmosphere.mjs#L115)

- Solves: Billboard fog shows a straight line where the floor cuts it, without needing scene depth.
- Check: Look at a low angle at the floor line.

### Weapon trail: draw one clean swept run, not all history

Sample base and tip at absolute past times. Break the run where the two end sweeps oppose, the blade turns more than 60 degrees between samples, or the sweep direction dot drops below 0.22; skip stills; keep the run nearest now that reaches 0.095 blade lengths, so a small recoil cannot erase the slash. [`weapon-trail.mjs:161`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/runtime/vfx/weapon-trail.mjs#L161)

- Solves: Bow-tie quads and recoil wipe out the ribbon.
- Check: Trail a thrust, a reversal and a recoil.

### A head rubric made only of measurable weighted rows

Write 5 rows with weights summing to 10 (frame widths 3.0, eye placement 2.5, facial flatness 1.5, appendage silhouette 1.5, threat details 1.5), each with a full-marks range (about ±0.02 head units) and a zero condition; pass is above 9. Rank features by how little error destroys the likeness, and list expected failures with sign and fix. [`head_construction.md:262`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/character/head_construction.md#L262)

- Solves: A score of 9 means something only if each row is a measurement.
- Check: A script computes rows 1-3 from the model bounds without rendering.

### Separate a dark object from a dark backdrop by hue and saturation, filled from the corners

Flood-fill the background inward from the image corners with a compound test, not a brightness threshold. The worked rule for a navy studio backdrop against black horns was b−r ≥ 13 and max &lt; 78 and saturation > 0.32. Filling keeps enclosed dark regions (pupils, mouth) as foreground. A lowest-foreground-pixel scan for the feet picked the cast shadow and moved the head count from 3.2 to 3.7. [`head_construction.md:18`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/character/head_construction.md#L18)

- Solves: A plain threshold eats dark parts and takes shadows as anatomy.
- Check: Overlay the mask on the picture; horns and pupils stay, shadow is out.

### Before scoring a dark colour region, check whether the reference dark is material or shading

Bucket the reference's dark pixels by min(r,g,b). A material clusters near black (32.9 % near-black on the wing); cavity shading spreads mid-grey (ear: 14 % near-black, peak 60-79). Concave unlit features are report-only; otherwise the agent paints a material to match a shadow. [`divine_eye_microscope.md:163`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/review/divine_eye_microscope.md#L163)

- Solves: Prevents inventing a dark material.
- Check: Histogram of min channel inside the region.

### The orthographic shortcut is off by 3 to 11 % and fails on small round rims

Computed on a synthetic stepped cylinder: the weak-perspective formula was 3.1 % low at 10° field of view and 11.5 % low at 30°. With ±1 px marking error the answer spread was 0.024 for a 200 px rim at b/a 0.5 but 0.27 for a 64 px rim at b/a 0.9, although both pass the pixel floors. [`single-image-reconstruction.md:202`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/design/single-image-reconstruction.md#L202)

- Solves: Tells when to fit the perspective and when to ask for a better view.
- Check: Repeat the fit with marks moved ±1 px and report the interval.

### Score with one scale and shift, fixed once from the input view

Register the candidate by view-plane translation and one positive uniform scale taken from one rim in the input picture; apply that same transform to all views. No yaw, roll, depth shift or stretch, no per-model auto-frame. A cylinder 30 % too long and tilted 18° to hide it scored IoU 0.64 on the 90° side view under this rule and 1.00 when correct. [`single-image-reconstruction.md:124`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/design/single-image-reconstruction.md#L124)

- Solves: Free pose optimisation at scoring hides length errors.
- Check: Make the tilted long control; it must fail.

### The evaluator must strip the candidate's lights and cameras

A model factory that sets its own lights, environment or exposure can change its own score. Import only geometry and materials into one scorer-owned scene and remove all nested lights and cameras; reject scene-side overrides. Never tune exposure to rescue a candidate. [`single-image-reconstruction.md:126`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/docs/design/single-image-reconstruction.md#L126)

- Solves: Look-dev rigs inflate or hide material faults.
- Check: Add a bright light to the model; ID masks and colour differences must not change.

### Hair versus skin: Otsu split plus a separation test

Split head-region luminance with Otsu, then require class gap ≥ 12 levels and gap ÷ (sum of both standard deviations) ≥ 2.0; otherwise report no hair/skin split. Any single broad population gives about 1.73; a bald render measured 1.12, haired reference views 2.45-4.18. A fixed percentile was a trap (38 % hair by construction). Hair is taken as the darker class, so light hair on darker skin needs another test (my reading). [`extract_hair_evidence.py:66`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage1_intake/extract_hair_evidence.py#L66)

- Solves: Otsu always returns a split, even on a bald head.
- Check: Run on a bald render: it must answer no split.

### Box-blur de-lighting also flattens real colour differences

The de-light step multiplies each pixel by median luma ÷ box-blurred luma (radius = short side/20, clamped 6-48; strength 0.6; factor 0.35-2.6). No mask is used, so backdrop and dark materials enter the blur and dark hair or cloth is brightened as if shadowed. Its confidence is capped at 0.72. Treat the output as a guess and compare beside the source. [`delight_albedo.py:239`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage1_intake/delight_albedo.py#L239)

- Solves: Colours sampled from a 'de-lit' picture can be wrong.
- Check: De-light a flat two-tone test card: tones should not converge near the border.

### Intake observation in fixed layers, facts before inferences

Before any code, write: identity and confidence; overall form and symmetry; macro, meso, micro parts; spatial relations as subject-predicate-object with contact type; materials; colour and finish; identity marks; what the view does not show. Use object-space words (front, proximal), not left of the photo. Each unknown becomes a listed item that may justify asking for input. [`image_analysis.md:15`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/intake/image_analysis.md#L15)

- Solves: Agents glance once and jump to code.
- Check: Every layer has an entry and every unknown is listed before the spec.

### A measure-only lane for private pictures

If the user allows local measurement but not viewing, decide that before the first read: no model vision, previews, crops or copies, only tools the user named, one access-log row per read, and the visual gate reports unmeasured so the result is at most a draft. A resumed run keeps the lane. [`procedural_decisions.md:48`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/grimoire/intake/procedural_decisions.md#L48)

- Solves: Skills that say 'look at the image first' would leak a private photo.
- Check: The log has no pixel data and no unapproved tool.

### Check a generator's model file for outside references before importing it

Before opening a generated glTF, GLB or OBJ in Blender, list buffer, image, mtllib and map paths. Refuse absolute paths, URL schemes, '..' (also after percent decoding) and anything that resolves, following symlinks, outside the generation's own folder. The GLB type is sniffed by its magic bytes, not the suffix. [`_common.py:205`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/textured/_common.py#L205)

- Solves: A downloaded asset can make the importer read or fetch other files.
- Check: A test file with an absolute buffer URI is refused.

### Comparison score aligned on each figure's own box cannot see size or place

The scene metric crops reference and render each to its foreground box, resamples both to 192×192 and computes silhouette overlap and interior difference. Position, overall scale and aspect stretch are removed before comparing. Gate placement separately (per object box overlap, height in metres). [`measure.py:212`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage6_compose/measure.py#L212)

- Solves: A scene with everything shifted or stretched can score high.
- Check: Stretch the render 1.3× in width; this score barely moves.

### Place objects from one picture with few choices, then drop them on support

Camera fitted from landmarks with one real metric span; object depth = relative depth ÷ anchor relative depth × anchor depth; position = ray through the bottom centre of its box at that depth; size picked from low, middle, high of a class height range; yaw from 8 steps. Then cast rays down from the lowest vertices and shift so the object rests on its support, resolving supports in dependency order and failing on cycles. [`placement.py:439`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage6_compose/placement.py#L439)

- Solves: Limits what a model can invent in a scene layout.
- Check: Gap to support is 0 and no crossing triangles.

### Turntable render setup that scales with the model

Views at 0, ±45, 90 and 180°, three area lights turned with the camera (key −40°/30° up 350 W, fill 45°/10° 120 W, rim 160°/35° 250 W) with energy times (height/1.8)², 85 mm lens, grey 0.42 world, Standard view transform, exposure −0.6; distance fits half height and half width with 1.12 margin. [`render.py:115`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/textured/render.py#L115)

- Solves: Same look for any model size, so reviews compare.
- Check: A 0.2 m and a 2 m copy render with equal brightness.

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

### Interpenetration test with containment by solid angle

First box trees and triangle-triangle interval crossing (touching is not penetration). Then for closed shells, sum the solid angle of all triangles seen from a point; |angle| > 2π means inside. It handles points where rays would hit vertices or edges. Inconsistent winding raises an error instead of returning zero. [`geometry.py:169`](https://github.com/img2threejs/img2threejs/blob/6516ceb7fe9f8ea78c2da9cfffde00b7dc695186/forge/stage6_compose/geometry.py#L169)

- Solves: Triangle crossing misses a part fully inside another.
- Check: A small cube inside a big one reports 1; two touching cubes report 0.

## What nobody has read

- forge/_shared (route, decision, state machinery): workflow plumbing, outside this packet
- grimoire/intake/routing.md, scripts.md: routing text
- forge/stage1_intake extract_pbr_evidence, probe_glb, label_glb_nodes, material_region_analysis, extract_part_color_recipe, analyze_texture, bind_detail_properties, gradient stops, most of extract_landmarks: budget
- forge/stage0_route except decomposition.py: host routing
- forge/textured rest of _chain, generate, inspect, jev_backend, normalize already read: partly read by first reader
- stage6 runtime.mjs, measure_runtime.mjs, request.py; forge/stage2 spec author; forge/tests; docs/pipelines: budget or outside packet
