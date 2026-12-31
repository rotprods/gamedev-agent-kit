# gokayfem/image-to-sculpt

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Complete, readable pipeline with numbers and a no-API synthetic test; the best source of the six.

| | |
|---|---|
| Repository | [gokayfem/image-to-sculpt](https://github.com/gokayfem/image-to-sculpt), commit `6e1f4d807f` |
| Licence | MIT |
| Verdict | **adopt**: use it |
| Read | 84 %: 211 of 250 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["case folder"]
  n1["front maps and views"]
  n2["paid call wrapper"]
  n3["view registration"]
  n4["visual hull"]
  n5["exact distance field"]
  n6["fit passes"]
  n7["cameras and rasteriser"]
  n8["map checker"]
  n9["Blender replay"]
  n10["report"]
  n11["synthetic subjects"]
  n1 -->|feeds| n3
  n2 -->|calls| n1
  n3 -->|feeds| n4
  n4 -->|feeds| n5
  n5 -->|streams| n6
  n6 -->|feeds| n5
  n7 -->|draws| n6
  n8 -->|checks| n6
  n8 -->|feeds| n10
  n0 -->|feeds| n9
  n11 -->|feeds| n0
```

- **case folder**: case.json, steps, ledger (`skills/image-to-sculpt/scripts/i2s/case.py`)
- **front maps and views**: mask, depth, normals, generated views (`skills/image-to-sculpt/scripts/i2s/inputs.py`)
- **paid call wrapper**: budget and request id before wait (`skills/image-to-sculpt/scripts/i2s/falio.py`)
- **view registration**: finds each view camera (`skills/image-to-sculpt/scripts/i2s/register.py`)
- **visual hull**: inflate, carve, screen, symmetry (`skills/image-to-sculpt/scripts/i2s/hull.py`)
- **exact distance field**: band distances plus transform (`skills/image-to-sculpt/scripts/i2s/sdf.py`)
- **fit passes**: per-vertex targets, two solves (`skills/image-to-sculpt/scripts/i2s/fit.py`)
- **cameras and rasteriser**: numpy z-buffer (`skills/image-to-sculpt/scripts/i2s/geom.py`)
- **map checker**: metrics and sheets per view (`skills/image-to-sculpt/scripts/i2s/maps.py`)
- **Blender replay**: turntable, views, export (`skills/image-to-sculpt/scripts/blender/build.py`)
- **report**: acceptance table (`skills/image-to-sculpt/scripts/i2s/report.py`)
- **synthetic subjects**: ground truth test (`skills/image-to-sculpt/scripts/i2s/synth.py`)

## What we took from it

### Roughness ratio catches lumps that IoU and normal angle miss

Roughness = angle between a normal map and its own 3 px Gaussian blur, inside the mask eroded by 8 px. Report mean sculpt roughness / mean reference roughness: target 0.75-1.25, above 1.3 means lumps. IoU once rose while roughness doubled. [`maps.py:27`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/maps.py#L27)

- Solves: One score hides bumpy or melted surfaces.
- Check: Script it on two normal renders; add noise to the mesh and the ratio must rise.

### Never trust the angle you asked a generator for: search the camera

Register each generated view against a rough volume: every 10 degrees of azimuth by elevations -15, 0, 15, 30, 45, with scale from the silhouette height (clamped 0.6-1.6) and offset from box centres, scored as silhouette IoU + 0.3 x normal agreement - 0.03 x (angle from request/180) at quarter size; then halve steps (4 deg, 0.03 scale, 2 px) on the best 3 and refine on an exact rasteriser. Keep |az| within 60 deg of the requested |az| and elevation within 30 deg. [`register.py:3`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/register.py#L3)

- Solves: Views asked at +45, +90, -90 were really at +19, -123, +35.
- Check: The repo test: a view asked at 30 deg but taken at 72 is found at 72.0.

### Silhouettes cannot separate (az, el) from (180-az, -el) on a symmetric subject

On a left-right symmetric subject a back view from above has the same outline as a front view from below. Generators swap left and right often but front and back rarely, so restrict the search to the requested |az| band, and let the partner nearer the request win when its score is within 0.03. [`register.py:162`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/register.py#L162)

- Solves: A whole-circle search put the back views of a bust and a bulldog in front.
- Check: tests/test_register.py: a back view stays a back view.

### Screen views against the hull of the others before carving

After a first carve, re-register every view; reject any training view with silhouette IoU below 0.80 against the hull and record the reason. A view with a changed pose or extra limb carves away real volume; the test view with raised arms scored 0.68 against 0.98 for a good one. [`hull.py:221`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/hull.py#L221)

- Solves: One bad generation cuts the model.
- Check: Add a deliberately wrong-pose view; it must be rejected.

### Where the photo sees, the photo alone governs; only its depth is used

Generated-view weights are multiplied by (1 - photo weight) squared, never averaged with the photo. Generated depth is discarded (views disagree by centimetres). Each generated normal map first gets one global rotation by Kabsch, applied only if under 8 degrees. [`fit.py:275`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/fit.py#L275)

- Solves: Averaging flattens noses, brows and knuckles, and creases appear where the dominant view changes.
- Check: Compare face close-ups with and without the weighting; tilt_deg is logged per pass.

### Two solves per pass: stiff for outline, flexible for normals

Silhouette and depth targets go through a very stiff thin-plate field (lam_low 1e6 then 3e5, about 15-20 cm on a 1 unit subject) and normals through a flexible one (lam 3000, 100, 6 for forms, surface, detail; about 4 cm, 1.7 cm, 5 mm). Passes and max step: 10 at 0.003, 14 at 0.002, 14 at 0.0012, 4 polish at 0.001. Normal maps are never blurred; only stiffness limits each stage. [`fit.py:38`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/fit.py#L38)

- Solves: One flexible field makes ridges along limbs; blurred targets erase small features.
- Check: Roughness ratio should settle between 0.8 and 1.2 across passes.

### A region no view sees needs a new view, not smoothing

When a web or flat back survives every pass, request views that look into it (from above at -30:25 and 30:25 for arm gaps, 0:-20 under a chin), then carve and fit again. Cut with generated views only inside a chosen region: their outlines disagree by a few pixels and shred fingers. [`lessons.md:18`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/references/lessons.md#L18)

- Solves: Agents keep smoothing what has no data.
- Check: The pink web region on the sheet closes after the new view.

### Visual hull with tolerances and a depth limit

Keep a voxel when every view silhouette distance &lt;= tolerance (1 px for the photo, max(2 px, 0.8% of subject height) for generated views) and it is not more than 0.012 units in front of the photo depth. Out-of-frame points take the nearest border pixel, so space survives only where the subject runs off the edge. Keep the largest component. [`hull.py:104`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/hull.py#L104)

- Solves: Generated views are not exactly consistent; a zero tolerance shreds the hull.
- Check: Record voxels removed per cut; a view that removes far more than the others is suspect.

### Solve on a Taubin copy, move the original, soft-limit the step

Each pass smooths a copy (Taubin, 10 iterations, lambda 0.5, mu -0.53) to compute targets, then displaces the unsmoothed surface by step x tanh(t/step) and rebuilds the field. [`fit.py:310`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/fit.py#L310)

- Solves: Solving on raw marching-cubes facets carves staircases; moving the smoothed copy shaves features each pass; a hard clip leaves steps.
- Check: Run many passes on a sphere: radius must hold and no rings appear.

### Keep an exact distance field; never mirror the field

After every operation set exact point-triangle distances in a 6-voxel band and a Euclidean distance transform elsewhere. Fields that are only distance-like become voxel staircases when moved; sampling the field at mirrored voxels left moire rings and copied an off-centre feature. Put symmetry on the per-vertex targets instead. [`lessons.md:45`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/references/lessons.md#L45)

- Solves: Staircases, rings and doubled features after a few edits.
- Check: Test: median error under 0.1 voxel and gradient norm 1.

### Opening removes webs; closing fills the gap you want

To remove webs, flaps and specks thinner than 2r, erode then dilate the distance field with exact re-distancing between (default r = 1.2 voxels) and keep the largest piece. Closing does the opposite and fills gaps. Open real gaps with a silhouette cut: field = smooth max(field, (outline distance px - tolerance) x depth / focal). [`fit.py:342`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/fit.py#L342)

- Solves: Webs between arm and body survived smoothing.
- Check: Test: a one-voxel web disappears and the ball stays.

### Acceptance targets written before fitting

Photo view: IoU >= 0.97, mean outline distance &lt;= 2.5 px, median normal angle &lt;= 10 deg, depth error &lt;= 15/1000 of subject. Training mean: IoU >= 0.92, normals &lt;= 18 deg, roughness 0.75-1.25. Held-out: IoU >= 0.85, normals &lt;= 22 deg. Never lowered after a failure. [`acceptance.json:3`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/templates/acceptance.json#L3)

- Solves: Gives an agent a stop rule with numbers.
- Check: The report prints target, value, pass or fail per line.

### Inflated-silhouette proxy from one mask

To get a first volume from the front only: take the medial axis, give each pixel the radius R of its nearest skeleton pixel and its distance e to the outline; half thickness = sqrt(e(2R-e)). This makes round cross-sections and is good enough to solve view cameras. [`hull.py:70`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/hull.py#L70)

- Solves: Registration needs a volume before any other view is aligned.
- Check: Render the proxy from the front: its outline must equal the mask.

### Offline synthetic case with known shape tests the whole pipeline

Build a figure from SDF primitives, render its front maps and fake generated views with random camera error (10 deg sigma in azimuth, 3% scale, 5 px offset), noisy normals and one wrong-pose view; then require rejection of the bad view, recovered cameras and a fit closer to truth than the hull (symmetric mean surface distance). [`synth.py:140`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/i2s/synth.py#L140)

- Solves: Proves a reconstruction tool without paid calls.
- Check: python3 i2s.py demo DIR --quick

### Turntable pivot: update the view layer before parenting

After creating an empty and setting its location, its matrix_world is stale until bpy.context.view_layer.update(); without it matrix_parent_inverse is wrong and the object jumps or orbits. [`build.py:125`](https://github.com/gokayfem/image-to-sculpt/blob/6e1f4d807f419ba8ec8f4adb9efb8ab79633f680/skills/image-to-sculpt/scripts/blender/build.py#L125)

- Solves: Silent wrong turntable in headless scripts.
- Check: Frame 0 must equal the un-parented render.

## What nobody has read

- tests/, pages/, adapters other than universal, gallery, CI files: tests repeat the code; site and manifests
