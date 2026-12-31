# azakhary/humanoit

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Code is MIT and worth adapting in parts; it is tied to its own body data and Epic-licensed character assets.

| | |
|---|---|
| Repository | [azakhary/humanoit](https://github.com/azakhary/humanoit), commit `959065747c` |
| Licence | MIT for original code and docs (excludes models, data, artwork, media; third-party parts keep their own licences) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 5 %: 997 of 18644 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Wearer refit"]
  n1["Garment own skin"]
  n2["Cloth contact BVH"]
  n3["Stretch fit"]
  n4["Fold clearance"]
  n5["Hidden body mask"]
  n6["MetaHuman reader"]
  n7["MetaHuman clothing"]
  n8["Hair contact field"]
  n9["Hair settle"]
  n10["Hair dynamics"]
  n11["Strand reduction"]
  n12["Strand renderer"]
  n13["Photo landmarks"]
  n14["Fit residuals"]
  n15["Rig solver"]
  n16["Quality floors"]
  n17["Compare script"]
  n18["Editor commands"]
  n19["Body girth measure"]
  n20["Parametric shirt draft"]
  n21["Pattern model"]
  n22["2D pattern editor"]
  n23["Pattern mesher"]
  n24["Start-pose arrangement"]
  n25["Gathers and pleats"]
  n26["Precision handles"]
  n27["Curvature-keeping smoothing"]
  n28["Scan wrap layer"]
  n29["Brow tissue solver"]
  n30["Lip contact"]
  n31["Procedural dentition"]
  n32["Nail shells"]
  n33["Nail seating"]
  n34["Foot posing"]
  n35["Agent head fit tool"]
  n36["Lighting lab"]
  n6 -->|feeds| n7
  n7 -->|feeds| n1
  n7 -->|feeds| n5
  n1 -->|calls| n5
  n0 -->|calls| n2
  n3 -->|calls| n2
  n4 -->|feeds| n3
  n8 -->|feeds| n9
  n8 -->|feeds| n10
  n8 -->|streams| n12
  n9 -->|feeds| n11
  n11 -->|feeds| n12
  n13 -->|feeds| n14
  n14 -->|feeds| n15
  n16 -->|checks| n15
  n18 -->|feeds| n17
  n19 -->|feeds| n20
  n20 -->|feeds| n21
  n22 -->|configures| n21
  n21 -->|feeds| n23
  n24 -->|calls| n23
  n23 -->|calls| n25
  n28 -->|feeds| n26
  n26 -->|feeds| n27
  n29 -->|feeds| n30
  n31 -->|feeds| n30
  n32 -->|feeds| n33
  n33 -->|draws| n34
  n35 -->|configures| n28
  n36 -->|checks| n35
```

- **Wearer refit**: moves a garment from one body to another by skin patches (`src/clothing/wearer-fit.js`)
- **Garment own skin**: skins imported garments with their own weights (`src/clothing/own-skin.js`)
- **Cloth contact BVH**: closest point, inside test, continuous sweep (`src/clothing/cloth-contact.js`)
- **Stretch fit**: projects cloth out of the body with clearance (`src/clothing/stretch-fit.js`)
- **Fold clearance**: lifts buried folds as patches (`src/clothing/fold-clearance.js`)
- **Hidden body mask**: chooses skin to hide under clothes over poses (`src/metahuman/clothing-mask.js`)
- **MetaHuman reader**: parses .mhpkg character data (`src/metahuman/read.js`)
- **MetaHuman clothing**: converts and binds outfit meshes (`src/metahuman/clothing-wear.js`)
- **Hair contact field**: signed grid of the dressed torso (`src/hair-studio/contact.js`)
- **Hair settle**: routes and relaxes long hair (`src/hair-studio/settle.js`)
- **Hair dynamics**: XPBD guide motion (`src/hair-studio/dynamics.js`)
- **Strand reduction**: view-dependent span budget (`src/hair-studio/strand-reduction.js`)
- **Strand renderer**: draws followers with coverage blending (`src/hair-studio/render.js`)
- **Photo landmarks**: MediaPipe face and pose detection (`src/app/auto-align/detect.js`)
- **Fit residuals**: maps detections to rig vertices and camera (`src/app/auto-align/features.js`)
- **Rig solver**: damped finite-difference least squares (`src/app/auto-align/solve.js`)
- **Quality floors**: rejects regional regressions (`src/app/auto-align/drawing-quality.js`)
- **Compare script**: numeric render versus reference report (`scripts/fit/compare.mjs`)
- **Editor commands**: permission-gated agent tools over the editor (`src/automation/editor.js`)
- **Body girth measure**: reads neck, chest, waist, seat and arm girths from the unposed body (`src/clothing/dress-shirt.js`)
- **Parametric shirt draft**: writes panels, seam spans, collar and cuffs in mm (`src/clothing/dress-shirt.js`)
- **Pattern model**: panels of lines and quadratics with seams, pins, validation (`src/clothing/pattern.js`)
- **2D pattern editor**: draw, cut, sew, pin and mirror panels (`src/clothing/draft.js`)
- **Pattern mesher**: triangulates panels and pairs stitches (`src/clothing/pattern-mesh.js`)
- **Start-pose arrangement**: wraps panels on body sections and sleeves on arm bones (`src/clothing/pattern-fit.js`)
- **Gathers and pleats**: opens surplus cloth into folds (`src/clothing/pattern-gathers.js`)
- **Precision handles**: solves compact kernels for point edits (`src/head/precision.js`)
- **Curvature-keeping smoothing**: moving least squares levels and local strokes (`src/head/smoothing.js`)
- **Scan wrap layer**: per-vertex offsets and eye aim, carries facial joints (`src/head/wrap.js`)
- **Brow tissue solver**: cage, skull, muscle cables, energy solve (`src/head/tissue/index.js`)
- **Lip contact**: closes lips after skinning (`src/head/lip-contact.js`)
- **Procedural dentition**: crowns and gums batched per arch (`src/head/dentition.js`)
- **Nail shells**: plate geometry and materials on measured beds (`src/extremities/finger-nails.js`)
- **Nail seating**: grooves skin around the nail (`src/extremities/nail-seat.js`)
- **Foot posing**: toe separation, webs, relax and floor (`src/extremities/foot-rig.js`)
- **Agent head fit tool**: preview, review and apply with tokens (`src/automation/headfit.js`)
- **Lighting lab**: masks and gates before colour transfer (`scripts/fit/render-lab/confidence.mjs`)

## What we took from it

### Pose-aware hidden body mask that trades holes against poke-through

Mark a body vertex hideable if a ray from it meets the garment within 6 cm outward or 4 cm inward with normals agreeing by at least 0.3, and it is at least 1 cm from uncovered skin. Then, over every check pose, sample 7 points per body triangle from 24 views (elevations -25/0/40, 8 azimuths). Score each as area times view cosine: positive where hiding opens a hole, negative where showing the skin draws a patch over the cloth (skin up to 2 cm outside, not within 6 mm of an open cloth edge). Greedily unhide the vertex with the largest positive gain until none is left. [`clothing-mask.js:173`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/metahuman/clothing-mask.js#L173)

- Solves: A static hide mask that is right in the T pose leaves holes or shows skin when posed, and hand tuning it per garment does not scale.
- Check: Render the dressed body with the mask in the check poses over a bright background: count background pixels inside the body outline and skin pixels over cloth.

### Refit a garment to another body with per-vertex skin patches

For each cloth vertex take source-body skin within r = nearest distance * 1.4 + 3 cm. Weight each skin vertex by (1-(d/r)^2)^2 * area * (shared skin-weight fraction^2 + 1e-4). Find the best rigid turn of the patch source to target (Horn quaternion, 60 power iterations), rotate the cloth offset from the patch centre by it, and add the target patch centre. Skin more than 6 skeleton steps from the vertex joints is down-weighted, so an arm does not drag the trunk of a shirt. [`wearer-fit.js:386`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/wearer-fit.js#L386)

- Solves: Nearest-vertex or weight-copy refits shear offsets, collapse folds and let the arm capture torso cloth.
- Check: Refit onto the same body: cloth must not move. Refit onto a bigger chest: the gap to skin should stay within a few mm of the source gap.

### Fit a face or body to a photo by damped Gauss-Newton through the real rig

Residuals are 2D landmarks projected from the posed editor rig. Each rig control is probed by finite difference to fill a Jacobian, a penalised least-squares step is solved, then tried at scales 1, .5, .25, .125, .0625 after rounding to the slider quantum. Accept only if loss + penalty*|x| drops by more than 1e-5 and a validity test passes. Columns are reused and re-probed every 3 iterations when rotations are large. [`solve.js:32`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/app/auto-align/solve.js#L32)

- Solves: It needs no differentiable model, works with any rig an agent can drive, and the answer stays within slider values a user can edit.
- Check: Fit a render of a known slider setting and compare recovered sliders and landmark error.

### Draft a shirt from measured body girths

Measure the unposed body: girth = convex hull perimeter of the vertices within 9 mm of a cut plane. Collar = smallest of 5 neck slices (20 to 60% from neck to head joint) x 1.04; chest is measured at shoulder height minus (0.42 x bicep girth + 30 mm). Each torso panel takes a quarter of girth plus ease; waist is never under 0.84 x chest and seat never under waist. Lengths get extra cloth: front depth + 42 mm, back + 32 mm (all scaled by (neck - hip height)/515 mm). [`dress-shirt.js:82`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/dress-shirt.js#L82)

- Solves: Garments generated by an agent fit any body and do not change size when the arm is raised.
- Check: Draft for two different bodies: seams match in length and the quarter girths follow the body.

### Precise face handles: solve all together, zero is a pin

Each handle has a compact kernel f(d) = (1-d)^4 (4d+1) with d = distance/radius (default 23 mm, range 4 to 90). Solve all handles as one linear system (LU with row pivoting, factored once per layout), so each edited point reaches its exact target and zero-offset points stay still. Cap the result at 24 mm and 256 points. [`precision.js:63`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/precision.js#L63)

- Solves: Local likeness corrections that do not drift when handles overlap.
- Check: Set two near handles to different targets: both vertices land exactly.

### Far cloth falls back to joint motion by a trust value

Trust = smoothstep from 0 at the end of the search (about 27 cm) to 1 at 10 cm (close) on the distance to the closest skin of the vertex's own body part. The result is trust * patch transform + (1-trust) * mean joint shift of the skinning. Vertices with no skin nearby follow joints only. [`wearer-fit.js:431`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/wearer-fit.js#L431)

- Solves: Loose hems and brims have no meaningful nearest skin; forcing a surface fit folds them.
- Check: Refit a wide skirt: the hem must move smoothly, with no spikes where the nearest skin jumps leg.

### After refit, raise the steering skin, not the cloth

Sample cloth vertices and edge midpoints that the author left outside the skin. Require the same height after refit, capped at 3 mm. Where short, move the hidden skin that drives the fit (up to 5 rounds, stop under 0.1 mm, at most 1 cm total, within 8 cm) and recompute. Only skin in the patch of the sample's own part may ask for a raise. Cloth the author sank into the skin stays sunk. [`wearer-fit.js:553`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/wearer-fit.js#L553)

- Solves: Pushing each cloth vertex out breaks layers, stitched seams and decals; moving the driver moves all layers together.
- Check: Count samples below their source height before and after; layered items (shirt under strap) must keep their order.

### Register the camera with identity fixed before deforming

First solve only placement and view angle for each photo with the face held fixed. Its error is the baseline a deformation must beat. Later steps are rejected if the edge gap of any view grows by more than 0.5 photo pixels. [`fit-face.js:96`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/app/auto-align/fit-face.js#L96)

- Solves: Otherwise a change of crop or scale looks like a better face, and one view improves while another gets worse.
- Check: Feed the fit a rescaled copy of the current render: it should change no identity control.

### Silhouette IoU only accepts or rejects, never drives the Jacobian

Dense mask overlap changes in pixel steps, so finite differences of it are noise. Use smooth landmark and span residuals for the Jacobian, and use CPU-rasterised IoU to choose between iterates. A later pass is kept only if no view falls below baseline - 0.002 and the mean gain is above 0.0005. [`fit-body.js:49`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/app/auto-align/fit-body.js#L49)

- Solves: Optimising pixel overlap directly gives a solver that stalls or jitters.
- Check: Perturb one control by the probe step: IoU change is often zero while landmark residual is not.

### Per-region floors so a better torso cannot hide a worse hand

Once a region already scores well, a candidate must not lose it: full body and bands (>=0.90) may drop at most 0.005; arm, forearm, wrist, palm and each hand (>=0.80) 0.005; fingers (>=0.65) 0.01. A region that disappears also fails. [`drawing-quality.js:85`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/app/auto-align/drawing-quality.js#L85)

- Solves: A single aggregate score lets an agent trade a small visible part for a large easy one.
- Check: Bend one finger wrongly and improve the hips: the candidate must be rejected.

### Signed narrow-band field shared by CPU hair and GPU followers

Rasterise the outer front and back of the dressed torso along depth into a grid with 6 mm cells (81x97x89), then taxicab-propagate. Distance is stored as bytes in 0.5 mm units with 128 at the surface. CPU guides and the follower vertex shader read the same bytes and push out along the gradient in 4 passes. [`contact.js:4`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/contact.js#L4)

- Solves: Hair over shoulders and collars needs contact that is cheap enough for thousands of followers and matches between simulation and draw.
- Check: Sample guide and follower points after settle: none below the margin (6 mm).

### Solve the sleeve cap height from the armhole

Target cap length = mean of front and back armhole lengths + 3 mm ease. Keep the sleeve width (bicep girth + ease, halved) fixed and bisect the cap height 24 times between 30 and 230 mm until half a cap, an S of two quadratic curves, has the target length. [`dress-shirt.js:240`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/dress-shirt.js#L240)

- Solves: Sleeve and armhole sew without gathers or tears on any body.
- Check: Compare cap arc length with armhole arc length: they differ by the 3 mm ease.

### Mesh a pattern panel and verify with Euler's count

Ear-clip the outline, then add a triangular lattice (row step spacing x sqrt(0.75)), rejecting points closer than 0.56 x spacing to the outline or a pin, and flip interior edges to Delaunay. Both sides of a seam get the same stitch count: round(max(length_a, length_b)/spacing), sampled by arc length. Final check: triangle count must equal 2V - 2 - B (V vertices, B boundary vertices), else refuse the panel. [`pattern-mesh.js:240`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/pattern-mesh.js#L240)

- Solves: Catches overlapping or broken outlines before the simulator sees them.
- Check: Feed a self-touching outline: the count check throws.

### Make room for cloth at the armpit before draping

Arms down can touch or pass through the ribs. On a copy of the skin used only by the solver, push arm and trunk vertices apart until there is 14 mm between them, half each side, only where their normals face each other. Fade from 8 to 50 mm below the armpit, spread over 8 neighbour passes, repeat up to 3 rounds. [`dress-shirt.js:771`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/dress-shirt.js#L771)

- Solves: Stops two layers of cloth starting entangled under the arm.
- Check: Lower the arms fully and drape: sleeve and body panels stay on their own sides.

### Smooth skin without shrinking it

For each vertex fit a quadratic height field over neighbours in its tangent frame (radius 2.9 sigma, weights area x Gaussian x normal agreement, skip normals with dot under 0.35) and move only along the normal to the fitted height, limited by 0.65*tanh(d/0.65) mm. Precompute three cumulative levels (sigma 5.2, 7.5, 9 mm) and let the slider or paint interpolate between them. [`smoothing.js:158`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/smoothing.js#L158)

- Solves: Laplacian smoothing flattens cheeks and chin; this keeps broad curvature.
- Check: Smooth a sphere patch: radius stays; bumps under sigma disappear.

### Guard sculpt strokes against slow collapse

Accept a brush step only if, for every incident triangle, dot(n_before, n_after) >= 0.55 x |n_before|^2, where before is the start of the whole stroke, not the last dab. If it fails, halve the step down to 1/16. Walk the footprint over mesh edges, not by distance, so the other side of a crease is not touched. [`relax.js:36`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/relax.js#L36)

- Solves: Per-dab checks let a long drag turn triangles over little by little.
- Check: Drag one spot for a long time: no inverted triangles.

### Displacements must carry the joints that lie on the skin

A scan-fit offset layer moves skin, but facial joints that lie on that skin stay behind, so a blink bends the lids about the old place. For each facial joint within 0.1 template units (cm) of the skin, move it by the Gaussian-weighted (0.15) mean offset of nearby vertices; parents whose children all ride take their average. Store offsets as int16 steps of 3 micrometres. [`wrap.js:117`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/wrap.js#L117)

- Solves: Expressions break after a likeness wrap although the neutral face looks right.
- Check: Wrap to a very different face, then blink: the lid margin follows the globe.

### Nail as one closed shell with a soft contact clamp

Build nail, side folds and underside as one shell (thickness 0.45 mm, thumb 0.54) over the measured bed. Where it meets skin use lift(x)=0 below -0.08 mm, x above 0.08, (x+0.08)^2/0.32 between, not max(x,0). Fit a gentle C-section from 3 samples across the bed (rise clamped to 0.10 to 0.48 of the radius); do not project the whole nail on the skin. [`finger-nail-plate.js:6`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/finger-nail-plate.js#L6)

- Solves: A hard clamp leaves a ridge that breaks the highlight; projected nails copy skin triangles and hook the tip.
- Check: Sweep a strip light over the nail: the reflection stays one line.

### Apply only the latest reviewed candidate

Agent tool for a risky fit: preview returns an id and a fit id only if every safety flag is clean; apply accepts only that id, and only if the character, the file hash, the folder and a snapshot of the state are unchanged, and no motion is running. Any new attempt deletes the older id. [`headfit.js:162`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/automation/headfit.js#L162)

- Solves: An agent cannot apply a stale or failed result.
- Check: Edit the character between preview and apply: apply is refused.

### Prove a map reached the shader before comparing

Before scoring a normal map, check the override is on, the array texture has the expected size, strength and green sign uniforms match the saved look, and count non-flat texels. Then score off and on on one fixed set of visible pixels, with absolute error and 1.5 mm local contrast separately, per region; switching the map off must give the baseline pixels. [`normal-score.mjs:22`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/fit/render-lab/normal-score.mjs#L22)

- Solves: A map that silently failed to load scores as 'no visible effect'.
- Check: Break the attachment: the check throws instead of reporting zero change.

### Block colour transfer from a photo until lighting gates pass

Render shadow, specular, scatter and two relight probes. Exclude a pixel when shadow >0.008 or >3% of its linear value, specular >0.024 or 6%, scatter >0.004 or 1.7%, relight change >0.32, facing &lt;0.29, or a model to photo gap over 1.15 stops. Allow transfer only if geometry is approved, cameras align and the private renderer matches the editor (mean difference &lt;=0.35 bytes, changed pixels &lt;=0.5%). [`confidence.mjs:29`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/fit/render-lab/confidence.mjs#L29)

- Solves: Shadows and highlights painted into albedo.
- Check: Relight the result: no painted shadow stays.

### Seven samples per triangle and backing skin stop false holes

Visibility of hidden skin uses the centre, a point near each corner and one near the middle of each edge (barycentric .9/.05/.05 and .48/.48/.04). A hidden point is not a hole if the garment's own inner face is within 4 cm behind it, or if other shown skin lies within 1.2 cm behind it. [`clothing-mask.js:16`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/metahuman/clothing-mask.js#L16)

- Solves: A centre-only sample misses slivers between triangles, and a naive test reports holes that the eye would see filled.
- Check: Hide one triangle under a single-sided skirt with thigh behind it and check that no hole is scored.

### Route long hair over one shoulder, then relax

Follow the authored lock until it first hits the body, then lay the remaining length over one side chosen by that first contact, rotating segment by segment to keep length. Relax with up to 28 damped Verlet steps (stop when motion &lt; 0.15 mm after 7). Margin varies per strand: 7 mm + 4 mm*frac(id*0.618); a 5 mm hash pushes strands apart (radius 4 mm). [`settle.js:82`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/settle.js#L82)

- Solves: Plain push-out leaves long hair split through the neck or flipping sides, and a single margin makes a flat shell.
- Check: Settle a waist-length groom on a clothed torso: no strand crosses from one side to the other after first contact.

### Check segment midpoints, not only hair points

An edge can cross a collar with both end points clear. After settle, test points at 0.25, 0.5 and 0.75 of each segment near the collar (below y 1.53 m) and push the segment out. [`settle.js:210`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/settle.js#L210)

- Solves: Point-only collision shows hair slicing through clothing edges.
- Check: Ray or distance test at segment quarters, not at knots.

### Move the previous position with every contact correction

In Verlet or XPBD hair, after projecting a point out of the scalp or body add the same correction to the previous position (body contact then keeps 16 percent of the velocity as friction). Step 1/120 s, distance constraints over spans 1, 2 and 4 knots for bend, 4 iterations. [`dynamics.js:101`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/dynamics.js#L101)

- Solves: Without it a positional fix becomes velocity and the strand is launched on the next step.
- Check: Drop a strand onto the shoulder at rest: kinetic energy must decay, not jump.

### Blend hair coverage in one batch: depth test on, depth write off

The strand material is one batch with transparent true, depthWrite false, forceSinglePass and depth test against skin and clothes, so thin fibres add fractional coverage to the same pixel. [`render.js:256`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/render.js#L256)

- Solves: Writing depth makes sub-pixel strands punch holes in each other; turning depth test off shows hair through the head.
- Check: Zoom to where strands are under one pixel wide: the mass should be soft, with no dotted gaps and no hair visible through the skull.

### Screen-size strand budget with hysteresis

Budget 149,000 spans for a still portrait and 249,000 while moving, times (pixels per metre / 1750)^0.58, scale clamped to 0.28..2.4. Rebuild only when the scale changes by more than 1.18x. Swap levels by 256 interleaved whole-fibre groups so no partial swap draws more than the larger plan. [`strand-budget.js:3`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/strand-budget.js#L3)

- Solves: Gives strand hair a browser-sized cost that follows screen size without popping.
- Check: Dolly the camera and log span count and frame time; no visible pop at switch points.

### Lift a buried fold as one patch

Where cloth is more than 12 mm inside the skin, move the neighbourhood (4 cm radius, including both copies of a seam vertex) by a common outward offset, fading in with depth, before the per-vertex push-out. [`fold-clearance.js:1`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/fold-clearance.js#L1)

- Solves: Projecting each valley vertex separately crushes folds and leaves edges under the skin.
- Check: Fit a pleated top onto a larger chest and compare fold depth before and after.

### Negative closest-face distance is not proof of being inside

Near open edges or between limbs, the sign from the closest face normal is ambiguous. Treat a point as buried only if rays in both depth directions first hit an outward-facing surface. [`cloth-contact.js:195`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/cloth-contact.js#L195)

- Solves: Signed closest-point push-out yanks sleeves and hems into a neighbouring limb.
- Check: Place a test point just past a hem edge and between the thighs: it must not be classed as inside.

### Clearance certificates skip repeat contact queries

If the closest point is d away, a sample that moves less than d - clearance cannot touch. Store a safe radius max(0, distance - gap - 2 mm) per vertex and skip the BVH query inside it; drop all certificates when the skin changes. [`surface-clearance.js:42`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/surface-clearance.js#L42)

- Solves: Makes per-frame cloth clearance cheap while a user drags a slider.
- Check: Count queries per drag step with and without it; results must be identical.

### Seam copies must share mean skin weights

When rebinding a garment, weld open-edge vertices closer than 0.05 mm and give every copy the mean weights of the group. A body vertex is hidden only if all its UV-seam copies are hidden. [`clothing-wear.js:124`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/metahuman/clothing-wear.js#L124)

- Solves: Different weights on two sides of a seam open a crack in poses.
- Check: Pose the elbow and knee and measure distance between welded pairs: it must stay zero.

### MetaHuman data is centimetres, z up, left handed

To metres, y up, front +z: swap y and z and divide by 100. The importer also rejects a garment whose body joints differ by more than 2 mm from the character, and checks coordinate size (4 m) before any spatial search. [`clothing-wear.js:13`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/metahuman/clothing-wear.js#L13)

- Solves: Wrong axes mirror the outfit; a mismatched body gives a subtly wrong fit; a huge coordinate hangs a grid search.
- Check: Import an asymmetric item and check the side; compare joint positions before binding.

### MetaHuman package rules for a custom importer

The .mhpkg is a ZIP with a manifest; only an editable character package (assetType Character) works, body, face and map data must be uncompressed (Oodle cannot be decoded), and hair, brows, lashes, beard, makeup and skin materials are not carried over. Engine 5.8 moved texture overrides to TextureMaterialOverrides, so read both. [`metahuman-import.md:8`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/metahuman-import.md#L8)

- Solves: Saves an agent from a failed import and from expecting hair or makeup to arrive.
- Check: Open the ZIP, read the manifest, and list compression flags before converting.

### Godot leaves vertex colour off, so hair comes out white

Hair, brows, lashes, facial hair and mouth keep pigment in COLOR_0. Godot 4.7.2 imports it but does not use it until vertex_color_use_as_albedo is set, for example by a post-import script. [`game-engines.md:26`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/game-engines.md#L26)

- Solves: White hair after a glTF import looks like a broken export.
- Check: After import, check each hair material for vertex_color_use_as_albedo.

### Masked hair cutoffs and normal flip when leaving a glTF editor

If an engine needs masked instead of blended hair, start at alpha cutoff 0.24 for cards and 0.47 for the hair volume. For Unreal flip the green channel of the normal map and keep sRGB on for base colour only. [`game-engines.md:58`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/game-engines.md#L58)

- Solves: The usual 0.5 cutoff thins cards; unflipped green inverts relief.
- Check: Compare card coverage in engine against the source render.

### Measure finger shape on fixed skin pixels, photo against renders

Mark PIP and DIP in pixels. Take median widths across 5 nearby sections with subpixel threshold crossings at PIP and mid-shaft and compare their ratio. Sample flank pairs only where reference, before and after are all skin (eroded by 15 percent of radius), so one image cannot win by hiding pixels; report red-green gradient direction reversals. [`hand-profile.mjs:92`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/fit/hand-profile.mjs#L92)

- Solves: Small hand errors vanish in whole-image scores and agents approve them by eye.
- Check: Run on an identical pair: ratio error 0 pp. Swell one knuckle: the finger is named as worst.

### Register once and compare renders with more than IoU

A compare script takes same-framed PNGs and reports per region: IoU, row widths and gaps, top outline per column (first run of 3 foreground pixels), mean colour, p98 luma, third-to-third gradients, and dominant strand direction from the structure tensor. Occupied rows and columns need a minimum pixel count so one flyaway does not set the size. [`compare.mjs:113`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/fit/compare.mjs#L113)

- Solves: Gives an agent signed, local numbers to fix instead of a single similarity score.
- Check: Shift a render by 3 px and check that outline and row deltas report 3 px.

### Metamorphic tests for contact code

Rerun foot contact on a second synthetic mesh with reversed foot and digit order, an added root joint, rest origin moved 60 mm and double rim sampling, at 90 and 110 percent scale. Accept: centre of pressure within 1 mm, peak pressure within 0.01, penetration at most 0.01 mm, airborne pressure exactly zero, including after a seek. [`foot-contact.md:51`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/foot-contact.md#L51)

- Solves: Catches hidden dependence on vertex order, joint index or origin without any ground truth.
- Check: Run the same solver on both meshes and compare the table.

### A conforming round trip must be near zero

Conform the template to its own exported mesh: maximum vertex deviation under 0.02 mm, undo under 0.001 mm, the same after reopening; a mesh of wrong topology must be refused. [`conform.mjs:86`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/qa/conform.mjs#L86)

- Solves: Finds unit, axis, order and precision bugs in any import path.
- Check: Export, re-import, diff positions.

### Fit a fold profile to the surplus cloth

For gathers, the fold cross-section is a cosine wave; for a pleat it is up, then back by min(0.18 x width, 0.25 x surplus). Bisect the fold height 20 times until the profile arc length equals the cut length. Walk the profile at constant material speed, fade it over a set reach, and where two gathers overlap take the larger weight, never the sum. [`pattern-gathers.js:20`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/pattern-gathers.js#L20)

- Solves: Gathered cuffs and pleats start with the right amount of cloth instead of stretched triangles.
- Check: Arc length of the folded edge equals the flat cut length; corners are not moved twice.

### Wrap the start pose on convex body sections

Slice the posed body every 18 mm, without arm vertices. For each slice build front and back convex half-outlines, split each in 40 equal arc steps, and offset outward by the garment layer. Anchor the side seam at mid depth, not at the extreme-X vertex, which jumps between front and back. Then push any remaining vertex to 4 mm clearance (6 passes) before binding pins to skin triangles. [`pattern-fit.js:27`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/pattern-fit.js#L27)

- Solves: A closed, untangled first pose; the solver does not spend minutes on a bad start.
- Check: Orbit the unsimulated garment: no crossings, side seams stay on the sides.

### Transport one direction down the sleeve

Picking a new front axis at the elbow can flip the cuff. Carry the chest's up vector to the upper arm, map sleeve x once around the tube, and round the elbow with a quadratic fillet of half-width 0.45 x the shorter arm bone, slerping the frame. Then move cap vertices onto the armhole and diffuse that offset over 16 passes. [`pattern-sleeve.js:46`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/clothing/pattern-sleeve.js#L46)

- Solves: Sleeves twisted or with one stretched row, which becomes the rest shape for good.
- Check: Bend the elbow 90 degrees and check that the cuff seam has not rotated.

### Muscle-driven brow with a small tetrahedral cage

A cage of 23 x 18 columns at 6 mm and 4 depth layers slides on a registered skull. Muscles are tension-only cables with rest length x (1 - ratio x activation) (ratios 0.16 to 0.33). Volume energy per tet is (J-1)^2/J plus 12 x (J-1.45)^4 above 1.45, J&lt;=0.2 rejected. Solve from rest each time (no hysteresis) with L-BFGS (5 pairs, at most 52 iterations, Armijo 1e-4), then spread to the dense skin with cubic B-splines and bisect the amount down if any face folds. [`elastic.js:39`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/tissue/elastic.js#L39)

- Solves: Forehead wrinkles and frown bulge from anatomy, without sculpted shapes.
- Check: Full corrugator: brow moves down and in, minJ stays above 0.2, no hysteresis when released.

### Lips meet along the surface, never across the gap

Close lips from two paired seam paths: move upper 40% and lower 60% of the gap, with 0.2 to 0.56 mm extra pressure that is zero at the corners. Spread it by shortest path over mesh edges within 17 mm, cached on the template, so the jaw cannot swap the lips. Start the speech seal at 0.72 of the closing shape and cut reach by up to 78% when the jaw opens past 0.2. [`lip-contact.js:99`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/lip-contact.js#L99)

- Solves: Open lips on p, b, m, or lips that stick and drag the chin.
- Check: Play m at several jaw openings: seal closes when nearly shut and releases when wide.

### Teeth that never interpenetrate

Place crowns along an arch by arc length with real sizes (upper central 8.42 wide x 9.89 high x 6.69 mm deep, lateral 6.72, canine 7.16, then 7.03, 6.80, 10.3, 9.86). Squash any lateral extent beyond 0.452 x width into a limit of 0.048 x width with tanh, so each crown stays inside its station. Sample thin incisal edges in parallel strips across thickness, not a radial fan. [`dentition.js:292`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/dentition.js#L292)

- Solves: Procedural teeth that overlap or show slivers along the cutting edge.
- Check: No crown pair intersects at any spacing setting.

### Change finger shape on skin, bounded by the bones

Width belongs to skin: measure section centre and radius where mesh edges cross planes (the bone is often a mm off-centre) and scale about that centre. To move a knuckle, shift joints, skin and nail bed with one field, and scale all shifts together so no segment loses more than 30% or gains more than 45% of its length. [`finger-shape.js:46`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/finger-shape.js#L46)

- Solves: Hand proportion sliders that collapse the short middle bone or thicken one side only.
- Check: Extreme opposite sliders: no segment under 70% of its length, total length unchanged.

### Toes: reduce the bend until the floor is clear

When relaxing toes, do not clamp vertices to the floor, which flattens the pad. Bisect the curl (9 steps) until no vertex goes below, and share one clearance budget among toes that share a vertex. Then check neighbour gaps (0.065 mm) and bisect the whole relax amount (8 steps). Release middle toes first; aim at angles from lift progress so scrubbing does not add up. [`relax.js:206`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/relax.js#L206)

- Solves: Flat clipped toe pads and toes through each other.
- Check: Scrub back and forth: the same pose gives the same result.

### Fit key light elevation from up and down facing skin

Inside 9 mm cells, compare the darkness of the quarter of pixels facing most up with the quarter facing most down, in stops. The ratio cancels albedo and exposure, so it measures light direction. Skip cells with albedo difference over 0.12 stop or under 14 pixels; hold out a quarter of cells; keep a new rig only if the held-out score improves 4% and global error does not worsen. [`angular.mjs:42`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/fit/render-lab/angular.mjs#L42)

- Solves: Light direction cannot be recovered from mean brightness.
- Check: Render with a known key, run the fit, recover the elevation.

### Occlude hidden hair with the body only, never with clothing

CPU strand culling rasterises only the opaque body and requires all four grid corners to occlude a sample. Clothing is left out because it can move or be removed without the hair changing. [`strand-visibility.js:15`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/hair-studio/strand-visibility.js#L15)

- Solves: Culling against clothes leaves bald areas after an outfit change.
- Check: Cull, remove the garment, and compare with an unculled render.

### A browser ZIP library may check neither size nor CRC

The unzip library used here checks neither the entry size nor the CRC32 in the central directory, so the code reads both itself and returns an entry only when they match, with limits on archive size and entry count. [`package.js:60`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/metahuman/package.js#L60)

- Solves: A truncated or hostile asset package loads as valid data.
- Check: Flip one byte in a stored entry and import: it must fail.

### Assert a render is neither empty, black nor blown out

After rendering, read pixels: GL error 0, more than 50,000 opaque pixels, mean light between 2 and 250, and different quality profiles give different image hashes; a saved and reopened project gives the same hash. [`quality.mjs:53`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/scripts/qa/quality.mjs#L53)

- Solves: An agent otherwise reports success on a blank or unchanged viewport.
- Check: Break the shader on purpose: the assert must fail.

### Transfer an edited feature by fixed-point compensation

When the receiving head applies its own anatomy layers after a blend, do not copy the donor's final shape. Iterate 3 times: delta += goal - finish(delta, receiver), stop under 1e-6, and store the result in each region's local rotated frame. [`identity.js:193`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/identity.js#L193)

- Solves: Copying a nose between heads otherwise applies the receiver's offsets twice.
- Check: Blend a feature at weight 1 and compare the region with the donor.

### Wrap a muscle over bone with an upper hull

A cable over the orbital rim: sample bone height at 24 steps between the ends and take the upper convex hull of those heights; that taut polyline is the muscle length, and it is differentiable for the solver. [`path.js:6`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/head/tissue/path.js#L6)

- Solves: Muscles cut through bone if modelled as straight lines.
- Check: Move the insertion: the path slides over the rim without jumping inside.

### Recipe for a nail material

Free margin = nail colour 82% toward cool white, darker by up to 0.52 x sheer, polish mixed in. Roughness = 0.37 - 0.13 x polish - 0.30 x gloss, clamped 0.1 to 0.9; clearcoat = 0.32 + 0.55 x polish + gloss; clearcoat roughness about 0.19; normal strength 0.52 - 0.43 x polish. [`finger-nails.js:54`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/finger-nails.js#L54)

- Solves: Nails that look like painted skin or plastic.
- Check: Compare bare and polished under one key light.

### Press the skin around a nail into grooves

Depress the bed up to 1.65 mm (more in the middle: x(1-0.68u^2)), then shape the surrounding skin by signed distance to the nail rim, out to 4.4 units: a crease below the bevel, a rounded bank up to 1.87 mm on the sides, fading at the free edge. Add local subdivision only there and never push a loaded pad through the floor. [`nail-seat.js:26`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/nail-seat.js#L26)

- Solves: Nails that look glued on top of the finger.
- Check: Grazing light shows a groove around the nail in every pose.

### Separate a row of toes as one chain

Compute a signed gap for each neighbour pair, then relax offsets over 7 alternating passes. A chain is solvable only if the largest running sum of gaps fits the travel: add at most 5 mm per side, else scale all gaps down. Margin 0.46 mm times the artist's spacing factor (at least 0.5). [`foot-rig.js:99`](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/src/extremities/foot-rig.js#L99)

- Solves: Clamping pairs one by one pushes a toe into the next one.
- Check: Set all toes to converge: none crosses.

## What nobody has read

- src/clothing: shader*, night/*, fitted*.js, wardrobe.js, shawl*, couture*, tailored.js, trousers.js, loose*.js, knit*, jacket*, sweater*; dress-shirt.js lines 441-639; pattern-weld, seated-pleats, pattern-buttons: budget; mostly single garments and shading
- src/extremities: toe-plates.js past line 200, nail-bed.js, hand-landmarks end, hand-detail, sculpt, lower-leg*, leg*, calf*, knee, foot-detail, foot-skin, veins, folds, toe-occlusion: budget; leg and surface colour work
- src/head: dentition-related files (occlusion, occlusal, crown-transfer, jaw, proportions, regions, strokes, performance, smile, neck, weld, coupling, dmt), anatomy.js from line 186: budget
- src/automation (all but headfit.js), src/conform, src/wardrobe, scripts/fit/skin-transfer, camera-fit, beard, lip studies: budget
