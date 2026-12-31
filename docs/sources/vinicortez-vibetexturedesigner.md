# ViniCortez/VibeTextureDesigner

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Code plus measured numbers for masks, wear shares and texture checks; small enough to reuse in parts.

| | |
|---|---|
| Repository | [ViniCortez/VibeTextureDesigner](https://github.com/ViniCortez/VibeTextureDesigner), commit `700b795700` |
| Licence | MIT (README; licence file not seen in the map) |
| Verdict | **adopt**: use it |
| Read | 14 %: 302 of 2140 KB of text, on 2026-12-31 |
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

## What we took from it

### Set wear by share of surface, not by threshold

Build a score per texel: noise plus weighted drivers (edges +3.6, scratches +1.6, gap noise -2.6). Cut it at the quantile 1-share, so exactly that share of the surface gets the mark on any mesh. Starting shares: paint chips 0.8 % used, 2.5 % worn, 6 % heavy; rubbed edges 3.5, 6.3, 9 %. Keep about 16 levels of soft width and break crumbs with octaves down to 2 texels. [`layer_composite.py:1073`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/tools/layer_composite.py#L1073)

- Solves: A threshold on curvature or noise gives a different amount on every model. The agent can then only tune by eye.
- Check: Count texels with mask > 0.5 over covered texels only. It must match the asked share within a small margin on three unlike meshes.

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

### Hex colors are sRGB; do not convert twice

Recipe colors are written as sRGB swatch values. A value converted to linear before writing to an sRGB map came out twice too dark. [`recipe.md:26`](https://github.com/ViniCortez/VibeTextureDesigner/blob/700b795700bb27eab2ff5ee6f46924d3ade12208/skills/vtd-texturing/references/recipe.md#L26)

- Solves: A frequent agent mistake in texture code.
- Check: Write a swatch, read the PNG back, compare the 8-bit value.

## What nobody has read

- tools/layer_composite.py (most of 3035 lines): only dissolve, fades, streaks and crease parts read
- vtd_check.py middle and end, vtd_grunge.py, vtd_spectrum.py, vtd_compare.py, vtd_prop.py, vtd_wear.py, vtd_reference.py, vtd_recipe.py: budget
- library/masks other than edge_wear and edge_chips, library material/spectra/scan data, examples, tests, rest of src (Rust): data, repeats or budget
