# ViniCortez/VibeTextureDesigner

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Code plus measured numbers for masks, wear shares and texture checks; small enough to reuse in parts.

| | |
|---|---|
| Repository | [ViniCortez/VibeTextureDesigner](https://github.com/ViniCortez/VibeTextureDesigner), commit `700b795700` |
| Licence | MIT (README; licence file not seen in the map) |
| Verdict | **adopt**: use it |
| Read | 34 %: 729 of 2140 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Mesh prep"]
  n1["Mesh map bake"]
  n2["Map I/O and padding"]
  n3["Form maps"]
  n4["Runs"]
  n5["Mask presets"]
  n6["Compositor"]
  n7["Rule checks"]
  n8["Look scores"]
  n9["Tiling detector"]
  n10["Preview renders"]
  n11["Agent skill"]
  n12["Material fetch"]
  n13["Spectrum grain"]
  n14["Measured spectra"]
  n15["Conditions table"]
  n16["Wear builder"]
  n17["Recipe lint"]
  n18["Layer compositor"]
  n19["3D grunge"]
  n20["Compare"]
  n21["Reference reader"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n2 -->|feeds| n3
  n2 -->|feeds| n6
  n3 -->|feeds| n6
  n4 -->|feeds| n6
  n5 -->|configures| n6
  n12 -->|feeds| n6
  n6 -->|feeds| n7
  n7 -->|checks| n6
  n6 -->|feeds| n10
  n6 -->|feeds| n8
  n11 -->|configures| n1
  n11 -->|calls| n7
  n9 -->|checks| n6
  n14 -->|feeds| n13
  n13 -->|draws| n18
  n15 -->|configures| n16
  n16 -->|feeds| n18
  n17 -->|checks| n18
  n19 -->|feeds| n18
  n18 -->|feeds| n20
  n18 -->|feeds| n7
  n7 -->|calls| n20
  n21 -->|feeds| n20
```

- **Mesh prep**: unwraps and packs, copies shared meshes (`tools/blender/prep_mesh.py`)
- **Mesh map bake**: curvature, AO, position, normals, ids, coverage (`tools/blender/bake_mesh_maps.py`)
- **Map I/O and padding**: loads maps, grows 16 texel gutter (`tools/vtd_maps.py`)
- **Form maps**: shelter, sky, wide curvature from position and normals (`tools/vtd_form.py`)
- **Runs**: traces drips down the real surface (`tools/vtd_runs.py`)
- **Mask presets**: edge wear, chips and dirt specs (`library/masks/edge_wear.json`)
- **Compositor**: layers, dissolve shares, torn fades (`tools/layer_composite.py`)
- **Rule checks**: numbered pass/fail checks on the output (`tools/vtd_check.py`)
- **Look scores**: cloud and shape-following tests against a reference (`tools/vtd_look.py`)
- **Tiling detector**: autocorrelation repetition score (`src/tiling.rs`)
- **Preview renders**: neutral and low light renders, broken map test (`tools/blender/render_preview.py`)
- **Agent skill**: rules and workflow for the agent (`skills/vtd-texturing/SKILL.md`)
- **Material fetch**: downloads CC0 materials (`tools/fetch_material.py`)
- **Spectrum grain**: adds only the missing grain per octave (`tools/vtd_spectrum.py`)
- **Measured spectra**: std per octave per material (`library/spectra.json`)
- **Conditions table**: wear and exposure amounts per condition (`library/conditions.json`)
- **Wear builder**: turns a condition into ordinary layers (`tools/vtd_wear.py`)
- **Recipe lint**: finds keys that do nothing (`tools/vtd_recipe.py`)
- **Layer compositor**: masks and layers into PBR maps (`tools/layer_composite.py`)
- **3D grunge**: procedural fields on the position map (`tools/vtd_grunge.py`)
- **Compare**: spots, places, shapes against a reference (`tools/vtd_compare.py`)
- **Reference reader**: regions and region stats from an asset (`tools/vtd_reference.py`)

## What we took from it

### Set wear by share of surface, not by threshold

Build a score per texel: noise plus weighted drivers (edges +3.6, scratches +1.6, gap noise -2.6). Cut it at the quantile 1-share, so exactly that share of the surface gets the mark on any mesh. Starting shares: paint chips 0.8 % used, 2.5 % worn, 6 % heavy; rubbed edges 3.5, 6.3, 9 %. Keep about 16 levels of soft width and break crumbs with octaves down to 2 texels. [`layer_composite.py:1073`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L1073)

- Solves: A threshold on curvature or noise gives a different amount on every model. The agent can then only tune by eye.
- Check: Count texels with mask > 0.5 over covered texels only. It must match the asked share within a small margin on three unlike meshes.

### Measure grain as energy per octave

Blur the map with Gaussians of sigma 0.6, 1.2, 2.4 ... 77 texels (at 2048). Each band is the difference of two successive blurs. Take its std in 64-texel tiles of flat unmarked surface and keep the median over tiles. Do it for L*, roughness x100 and normal tangent x x100. Eight numbers per channel then describe a material's grain, and a generated map can be compared band by band. [`vtd_spectrum.py:167`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L167)

- Solves: A mottle plus white noise has energy only at both ends and looks like clouds with salt. Scans have similar energy in all octaves.
- Check: Run the same statistic on a scan and on the generated map and compare the eight numbers.

### Add only the grain that is missing

Before adding noise, measure the layer's own per-octave std on covered texels. Add per octave sqrt(max(target^2 - present^2, 0)). A scan or rich material gets little and a flat fill gets all. The mesh's normal map is counted as present relief. [`vtd_spectrum.py:511`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L511)

- Solves: Adding full grain on top of a scan doubles it.
- Check: Re-measure after: each octave should be near the target, not above it.

### Stop colour and gloss grain at about 60 texels

A measured spectrum also holds large octaves. Those came from ageing, shelter and handling on the scan. Replayed as noise they made camouflage on a cardboard box and a ceramic pot. For colour and roughness, cap octave 6 (sigma 19 texels) at 1.2 times the median of the five finer ones and zero octaves 7 and 8. Large tone must come from masks that follow the form. [`vtd_spectrum.py:149`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L149)

- Solves: Stops camouflage patches from a spectrum match.
- Check: Look at the map blurred by 40 texels: only form-driven shapes should remain.

### Compare marks by four kinds, in Lab

On L*, with window sizes as shares of object size: a fleck is more than 6 L* from a 0.025 local mean; a cloud is where a 0.006 median, lightly blurred, is more than 4 L* from a 0.12 mean. Count pale/dark flecks and clouds per region; for roughness use 0.08 and 0.06. Critical when shares differ by more than 1 point and the ratio (with 0.4 % added to both) leaves 0.5-2.0; medium above 0.5 point and outside 0.67-1.5. [`vtd_compare.py:73`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_compare.py#L73)

- Solves: One distance score hides which kind of mark is wrong.
- Check: A flat fill must score 'too few' in every kind the reference has.

### Gloss and tone must follow the form

Add layers driven by baked form before any wear: shelter (baked shelter map times noise of 0.05 m) makes covered places darker and rougher; touch (up-facing and wide convex curvature, minus shelter) makes them smoother; ground (lowest part, fading by 0.35 of height, capped at 0.5 m) is dull. In a review the form explained 30 to 66 % of the large gloss changes of scanned originals and almost nothing of the generated ones. [`vtd_wear.py:156`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_wear.py#L156)

- Solves: One gloss over a whole prop looks airbrushed.
- Check: Regress blurred roughness on AO, up-facing, curvature and height for yours and a scan.

### Calibrate checks on originals, flat fills and random clouds

Each limit in the checker carries the range it was set from: scanned originals against known bad builds. Large tone that follows shape: originals 5-66 %, random fields 0-3 %. Soft blobs without detail on paint: originals 0-37 %, camouflage 91-94 %, limit 55 %. A check ships only when both sides of the gap were measured. [`vtd_check.py:134`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L134)

- Solves: Invented thresholds pass bad work or fail good scans.
- Check: For each new check, run it on a scan, a flat fill and a random-cloud texture.

### Lint recipes: a misspelt key does nothing silently

Before compositing, list for every place (layer, mask, noise, fill, detail) the keys it reads. Warn on unknown keys with the nearest name, on 'fill' beside 'material', on a mask key without a mask, and on a detail with no swing. Errors: unknown op, map or layer name. 13 of 30 details in one recipe changed nothing. [`vtd_recipe.py:153`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_recipe.py#L153)

- Solves: An agent believes its edit worked because nothing failed.
- Check: Write 'octave' for 'octaves': one line must name it.

### Measured wear amounts: chips are 0.7-2.8 % of paint

On 13 Poly Haven props at 2K the author measured chips at 0.7-2.8 % of the paint, half of that area in pieces 3.5-12 mm wide. A 'used' can that had 8.7 % in big slabs read wrong. Wear is small and mostly crumbs. [`SKILL.md:270`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/SKILL.md#L270)

- Solves: The kit marks 'about 1 % used, 3 % worn' as an idea. This is a measurement (author's, from original textures) that agrees.
- Check: Threshold the chip mask, report the area share and the size histogram of connected pieces in mm.

### Curvature mask from two local AO bakes

In Cycles, subtract an AmbientOcclusion node with Inside on from a normal one, both local only, 32 samples, same distance. Write (concave - convex) * 3 + 0.5, clamped. 0.5 is flat, above is edge, below is crease. Set the distance to 4-10 texels and under the thickness of thin walls. [`bake_mesh_maps.py:452`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/blender/bake_mesh_maps.py#L452)

- Solves: Gives signed curvature from any mesh with no plug-in and no vertex count dependence.
- Check: Bake a beveled cube: flat faces read 0.5, edges above, an inner corner below.

### Thin walls saturate the curvature bake: test and shorten

Symptom: on thin parts most texels read full edge or full crease, so edge wear covers whole panels. One console had 39 % of texels pure black at 6 mm. Fix: probe at 512 px; while 40 % or more of covered texels are above 0.97 or below 0.03, divide the distance by 4, up to 5 tries. [`bake_mesh_maps.py:71`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/blender/bake_mesh_maps.py#L71)

- Solves: A default distance that suits a crate ruins a 1 mm sheet. The agent does not see it unless it measures.
- Check: Script: compute the clipped share of the curvature map on coverage and fail above 0.4.

### Blurred mask edges kill grain: tear them instead

To fade dirt, take the soft ramp s and a crumb noise remapped to uniform 0-1. half = 0.6*min(1, 4s(1-s)) + 0.001; c = smoothstep((s - noise)/(2*half) + 0.5); result = 0.3*s + 0.7*c. Uniform noise makes a 30 % ramp cover 30 %. Crumb size is 1.5 times the fade width. [`layer_composite.py:1366`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L1366)

- Solves: A plain blur leaves 0.01-0.08 of the fine detail inside the fade and reads as soft or low resolution. The floor the author uses is 0.12.
- Check: Inside the fade band measure 2 px high-pass rms over the mean. Fail under 0.12.

### Blender bake: clear and margin hide what is off the mesh

Symptom: every texel looks covered, or one object's margin overwrites another's islands. Cause: use_clear fills the image with opaque black, and margins are written per object. Fix: create a transparent image, bake each object with margin=0 and use_clear=False, take coverage = alpha > 0.5, then pad all maps yourself by 16 texels. [`bake_mesh_maps.py:495`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/blender/bake_mesh_maps.py#L495)

- Solves: A coverage map is what every later measurement and share cut depends on.
- Check: After the bake, share of alpha > 0.5 must equal the summed UV area within a few percent.

### Measure textures only on covered texels

All maps except coverage are padded 16 texels into the gutter. Statistics over the whole image mix padding and empty space: in one case medians were halved, and the gutter once hid twice the reference's relief. Every median, share and check must use the coverage mask. [`baking.md:79`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/baking.md#L79)

- Solves: Agents often take np.mean of the full image and then tune to a wrong number.
- Check: A check script should refuse to run without a coverage mask.

### Numbers measured on real scanned props

From 13 Poly Haven props at 2K: detail is 0.4-1.7 L* per octave at all sizes from 1 to 100 texels. Sheltered places are 4-15 L* darker and 0.12-0.35 rougher. Faces that look up are never rougher, so top dust is a color change only. The foot is 0.04-0.22 rougher and 2-7 L* darker. Calm areas keep 53-87 % of the usual grain. [`measuring.md:104`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/measuring.md#L104)

- Solves: Gives an agent targets for shelter, top and ground wear in place of guesses.
- Check: Split covered texels by AO, normal up and height; compare median L* and roughness per group.

### Detect visible tiling with autocorrelation peak prominence

Downscale to at most 1024 px, take luma, subtract a box blur of radius min(w,h)/32, run masked normalised autocorrelation by FFT with 2x zero padding. Score each peak as its value minus the highest value on a ring around it. Under 0.12 no repetition, under 0.25 faint, above visible. The ring test rejects long ridges such as wood grain. [`tiling.rs:41`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/src/tiling.rs#L41)

- Solves: The kit checks seams but has no repetition check. This one is about 100 lines of numpy.
- Check: Feed it a tile repeated 4x4 (score near 1) and white noise (near 0).

### Old surfaces have far more gloss and normal grain

Std per octave measured on scans, finest first. New paint: roughness x100 about 0.3-0.4, normal x100 0.40 falling to 0.04. Aged paint (a jerrycan): roughness 2.7-3.2 in every octave, normal 5.4 falling to 0.22, colour L* 0.5-0.7 against 0.17-0.29 new. So ageing raises roughness grain about 8 times but colour grain only about 3 times. [`spectra.json:5`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/library/spectra.json#L5)

- Solves: Aged looks made with colour noise only stay plastic.
- Check: Measure std of roughness per band on your map against these rows.

### One noise drives colour, gloss and height

Each octave mixes three independent noises through a Cholesky root so the channels correlate: colour takes 0.70, roughness 0.87 and height 0.75 of a common noise, with roughness sign reversed. A darker fleck is then rougher and lower. Measured on scans at 2-16 texels: L* vs roughness -0.6, L* vs height +0.24 to +0.62, roughness vs height -0.30 to -0.75. [`vtd_spectrum.py:58`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L58)

- Solves: Independent noise per channel reads as three unrelated films.
- Check: Correlate the high-passed channels in pairs; the signs must match.

### Grain must gather in places

On calm places of 12 scans the marks of one octave have a kurtosis of 5 to 17 at one texel and 3 to 5 at 30 texels. Gaussian noise has 3 everywhere and reads as felt. Multiply each finer octave by a strength field built from the larger octaves, about exp(s x g) divided by its rms (g normal noise), where s, the spread of its logarithm, is u (0.2-0.6, default 0.5) times 1.0 (fine) to 0.25 (coarse). [`vtd_spectrum.py:65`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L65)

- Solves: Even noise looks synthetic even when its spectrum matches.
- Check: Kurtosis of the finest band: near 3 is too even.

### Vary colour along its own hue, not across

Work in CIE Lab. Variation moves lightness and saturation along the colour's own a*b* direction, turned up to about 15 degrees toward red (measured 0-35 degrees on 13 scans), plus a warm yellow (0.85, 1.81) so a grey drifts that way. Darkening steps are soft-limited to 0.6 x chroma + 0.3. Two equal random a and b axes gave pink and green camouflage. Near grey the step shrinks: it is scaled by min(1, 0.15 + chroma/18). [`vtd_spectrum.py:460`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_spectrum.py#L460)

- Solves: Random per-channel or a/b noise creates rainbow speckle.
- Check: Scatter plot a*, b* of one material: a thin line through the hue, not a disc.

### Level each part before counting clouds

A dark part beside a light part is counted as a large cloud. A flat fill with no mark read 15.9 % pale and 18.9 % dark clouds, while the original read 13.3 and 18.9. Shift every part (material id) to the object's median before spot detection. [`vtd_compare.py:187`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_compare.py#L187)

- Solves: Otherwise cloud shares measure the colour scheme, not wear.
- Check: Run the detector on a flat fill per part: it must report about zero.

### Measure the shape and strength of flecks

Streakiness is the coherence of the structure tensor of the fleck mask: 0 round dots, near 1 scratches, weighted by edge energy. Also take the mean L* step of the flecks and the chroma they lose. Flag a streak gap over 0.04/0.08, a step ratio over 1.3/1.6, and pale flecks that lose 1.15/1.3 times more chroma than the reference's. [`vtd_compare.py:318`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_compare.py#L318)

- Solves: Counts can match while the result has white round salt where the reference has faint faded scratches.
- Check: Feed dots and then lines of equal area: streak goes from near 0 to near 1.

### Large tone must follow the shape as much as the reference

Average colour and roughness over blocks of 32 texels inside one part. Fit them on height, AO, far AO, curvature and facing direction, weighted down for unseen texels. The explained share must be at least 0.5 of the reference's when the reference has 0.15 or more. The spread must stay under 1.6 times the reference's plus 0.5 L* or 0.01 roughness. [`vtd_check.py:1394`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L1394)

- Solves: Dirt and fading placed by noise look scattered without cause.
- Check: A random-noise version of the texture must fail.

### Calm places keep their grain, marks gather

In real textures the calmest tenth of a part keeps 0.3 to 0.9 of the usual 1-2 texel grain, while marks of 4-32 texels vary across the part (coefficient of variation at least 0.3, or 0.6 of the reference's). Blurring calm places was wrong: leather kept 0.43 of its grain against 0.90. [`vtd_check.py:930`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L930)

- Solves: Uniform marks look generated; blurred calm places look low-res.
- Check: Measure both per part in 32-texel blocks.

### Paint chips need a halo

Around a chip, metal shows through for about 3 mm, fading; as crumbling grains of 2.5 mm noise, not a blurred ring. The paint within 5-15 mm is darker, greyer and often rougher. A 1 mm lip stands just outside. Break the ring with noise of 8 mm. [`layer_composite.py:2092`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L2092)

- Solves: A chip cut by one mask edge looks like a sticker.
- Check: Profile colour and metalness across a chip edge.

### A film must not write a flat normal

A dirt or dust fill carried a flat normal. Blended at 0.5 opacity it removed half of a scan's relief under every dirty place. A film writes colour and roughness only; it leaves normal and height below untouched. [`layer_composite.py:2546`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L2546)

- Solves: Silent loss of relief under dirt.
- Check: Difference the normal map with and without the dirt layer.

### Centre detail noise on the mesh texels only

A detail swing is centred on its mean. Taken over the whole map, the zeros in empty UV space pulled the mean down and made every part 8 to 15 % paler, more with looser UVs. Compute means, quantiles and contrast over covered texels, per part. [`layer_composite.py:2274`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L2274)

- Solves: A wrong albedo that depends on UV packing.
- Check: Same recipe on tight and loose UVs: same median colour.

### Keep coverage when the noise changes

Before applying levels, remap a new noise to the quantiles of the old one (257 steps, order kept). Thresholds then cover the same share of any object. For a chosen share, remap to a normal distribution. Octaves finer than 2 texels are dropped. [`vtd_grunge.py:206`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_grunge.py#L206)

- Solves: Swapping noise style or adding octaves silently changes how much wear there is.
- Check: Coverage at fixed levels before and after.

### Dirt fades are much wider than masks usually make them

On an original boot set the mud fades over about 35 texels of a 2K map with clumps inside. The tool's first masks stopped within 2-6. The check asks for at least 10 texels from the mask core to where it drops under 0.1. Torn widths used: 10-12 grime, 140 rims, 64 ground, 96 default. [`dirt.md:46`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/dirt.md#L46)

- Solves: Hard dirt outlines are a common reason wear looks like a sticker.
- Check: Distance transform from core (mask > 0.5) to mask &lt; 0.1, median, in texels scaled to 2K.

### Crease dirt lines cannot come from blurred AO or curvature

Symptom: a whole groove fills with dark blotches instead of a thin line at the foot of the wall. Cause: after blurring, the groove floor is as concave as the crease (floor reads 0.99-1.04 of the line). Fix: high-pass the curvature inside each UV island and keep only line-like responses (16 directions). Real lines are 10-12 texels at 2K and darken only a few percent. [`dirt.md:70`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/dirt.md#L70)

- Solves: AO-multiplied grime is the usual recipe and it does not give this look.
- Check: Compare mean dirt on the groove floor with the value on the crease line; floor must be clearly lower.

### Films get color and gloss, never relief

Scratches, rubbed edges, dirt, dust, stains and fade change only color and roughness. Relief is for things with depth: chips, dents, folds, rust. The author records this as the first feedback on the tool. [`SKILL.md:215`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/SKILL.md#L215)

- Solves: A film with a normal or height map looks like a stuck-on crust.
- Check: Compare normal map detail under each film mask with just outside it; ratio should stay near 1 (the tool allows 1.25).

### A missing mask or a crashed check is a FAIL

The checker fails when a layer's mask was not saved, reports a check that threw as FAIL with the error, and lists what it could not check as skipped. Without the first rule a composite with no masks ended with 0 failed for a good texture and a flat fill alike. [`vtd_check.py:467`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L467)

- Solves: Agent-written checkers often pass when there is nothing to look at.
- Check: Run the checker on an empty folder and on a flat color. Both must report failures.

### Numbers can improve while the picture gets worse

Look first at the same light and camera, reference beside result, plus a second render with low grazing light; then run checks; change one thing and look again. Noise with the right histogram scores 0 difference and a flat fill can beat a good texture on color medians. [`measuring.md:15`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/measuring.md#L15)

- Solves: An agent that optimises one score will ship a worse texture.
- Check: Keep a board of paired renders per iteration and require it before accepting a number.

### Flat white roughness means a broken download

If a roughness map is white everywhere, treat the asset's maps as broken: the author hit this on a Poly Haven ammo box (metallic too), which rendered as a black, metallic, matte box. A white metallic map alone can be correct, for an all-metal object. [`render_preview.py:155`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/blender/render_preview.py#L155)

- Solves: Cheap test that saves a whole wrong iteration.
- Check: Script: fail when min of covered roughness is above about 0.98.

### Real wear follows shape: test the large tone

Fit the blurred large-scale tone on height, shelter, edge and direction slices with ridge regression, scored on 8 held-out folds. Originals explain 0.2-0.6 of it, a random field 0.0. [`vtd_look.py:156`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_look.py#L156)

- Solves: Catches the 'noise on top' look that histograms cannot see.
- Check: Cross-validated R2 under about 0.2 flags tone with no cause.

### Single-user meshes before unwrap and bake

Symptom: identical parts of an imported glTF bake with the same wear. Cause: import shares one mesh between them. Fix: copy the mesh data per object before unwrapping. [`baking.md:16`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/baking.md#L16)

- Solves: Common with kit-bashed and AI-made models.
- Check: Script: fail when any mesh datablock has more than one user before the bake.

### Score where marks are, apart from how many

Blur both spot masks by 0.03 of object size. Report the correlation of the two density maps, and the share of result spots sitting where reference density is under a quarter of its mean. Critical if that share is over 0.5, or correlation is under 0.25 and share over 0.3. Ignore correlation for even grain. If the result was made from one photo or text, drop position and judge amounts on the whole object. [`vtd_compare.py:377`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_compare.py#L377)

- Solves: Equal counts in wrong places still look wrong; an unfair position test can never pass.
- Check: Shuffle the mask by UV islands: counts stay, misplaced rises.

### Delete old renders and check files, not exit codes

Blender ends with code 0 when its Python script fails. The review deletes the earlier pictures first, runs one identical command for result and reference (only the texture folder differs) and fails if any expected picture is missing. [`vtd_compare.py:790`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_compare.py#L790)

- Solves: A stale picture from the last version stands in for a failed render.
- Check: Break the script on purpose: the run must fail.

### Change roughness as a share of the headroom

An exposure term gives a gloss value g. Add g*(1 - r) if g is positive and g*r if negative, where r is the part's roughness, then round to 0.02. Parts with the same change share one layer. [`vtd_wear.py:174`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_wear.py#L174)

- Solves: A fixed offset clips on matte parts and overshoots on glossy ones.
- Check: Roughness stays inside 0..1 for any base without clipping.

### Scale wear by coverage, cap at 0.6, spill into opacity

A condition gives each effect a number times the user's amount. It multiplies the mask's share, count or area, not the opacity. A share is capped at 0.6 of the surface; the excess multiplies opacity up to 1. When both are full the tool prints that it stopped, and when a requested effect draws on no part it prints why. [`vtd_wear.py:321`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_wear.py#L321)

- Solves: An agent asks for 3x wear and silently gets 1.4x, or nothing.
- Check: Ask for rust on plastic: a line must say why nothing happens.

### Find drawn hard edges the reference does not have

Inside UV islands, 3 texels from the border, a one-texel step of 6 L* or 0.12 roughness is hard if the reference has no half step within 3 texels. Fail an island (2000+ texels) when such texels exceed 1 %, or when those with 7 neighbours in 7x7 total more than 0.5 times the square root of its area. The length test catches blobs that a share hides on large islands (0.3 %). [`vtd_check.py:1322`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L1322)

- Solves: Binary dirt masks and splits through dirt.
- Check: Threshold a dirt mask at 0.5: it must fail.

### Detect scratches in the normal map by line integral

Take normal x,y minus its box mean of radius 6. Average the slope across a line over 17 texels in 12 directions and keep the maximum: grain cancels, grooves add up. A groove reads above 0.03 or 3 times the part's usual, away from bevels. Cut-in scratches covered 1.4-30 % of a part; good builds 0.0-0.5 %, limit 1 %. [`vtd_check.py:739`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L739)

- Solves: Grain statistics cannot see scratches on leather, board or worn paint.
- Check: Stamp lines into the height: the share must rise.

### Verify woven cloth by its thread peak

On 64-texel Hann-windowed normal tiles, take the strongest FFT peak and its 3x3 neighbours as a share of all power between 2 and 10 texels. Six scanned cloths gave 0.39-0.94, paint, wood and brass 0.08-0.16, white noise 0.02; require 0.3. Threads are 2.6-4.6 texels apart at 2048 and run along the UV axes of each island. [`vtd_check.py:1556`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_check.py#L1556)

- Solves: Cloth with grain but no threads reads as plastic.
- Check: Run on a noise normal map: about 0.02.

### Blur masks inside UV islands

A plain UV blur mixes in empty space and neighbouring islands, which sit elsewhere on the mesh. At 48 px it moved a mask by more than 0.05 on 34 % of one object and drew lines at seams. Average only the run of texels of the same island. [`layer_composite.py:930`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L930)

- Solves: Seam lines and leaked wear.
- Check: Blur a mask that is 1 on one island: neighbours stay 0.

### Leather grain numbers

On a scanned ottoman: cells about 7 x 3.5 mm, crevices 1 mm wide covering a fifth of the surface, walls across the pull wide and strong, walls along it thin, no cell with a flat top. Cells under 5 texels cannot be drawn. [`vtd_grunge.py:941`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/vtd_grunge.py#L941)

- Solves: Plain Voronoi leather looks like bricks or print.
- Check: Measure crevice share and cell aspect.

### Hex colors are sRGB; do not convert twice

Recipe colors are written as sRGB swatch values. A value converted to linear before writing to an sRGB map came out twice too dark. [`recipe.md:26`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/recipe.md#L26)

- Solves: A frequent agent mistake in texture code.
- Check: Write a swatch, read the PNG back, compare the 8-bit value.

## What nobody has read

- tools/vtd_prop.py, vtd_brief.py, vtd_fast.py, vtd_swatch.py, vtd_image.py: not opened
- tools/layer_composite.py lines 1-640 and 2860-3035, parts of 1-1412 not read by the first reader: budget
- tools/vtd_grunge.py lines 331-759, 1151-1714; library/conditions.json 185-357: budget
- tools/vtd_regions.py, vtd_runs-related, vtd_look1.py, examples/, tests/, src/*.rs: budget or out of packet
