# azakhary/humanoit

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Code is MIT and worth adapting in parts; it is tied to its own body data and Epic-licensed character assets.

| | |
|---|---|
| Repository | [azakhary/humanoit](https://github.com/azakhary/humanoit), commit `959065747c` |
| Licence | MIT for original code and docs (excludes models, data, artwork, media; third-party parts keep their own licences) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 3 %: 528 of 18644 KB of text, on 2026-12-31 |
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

## What nobody has read

- src/head (about 60 files): read budget
- src/portrait: eyes and skin, largely covered by the kit guide
- most of src/automation: only editor.js, review-capture.js, head-field.js read
- most of src/clothing: garment builders, shaders, pattern and draft, night: read budget
- most of src/extremities: leg anatomy, sculpt, foot detail: read budget
- most of scripts/qa and scripts/fit, hair panels and lock motion, most docs: UI tests and budget
