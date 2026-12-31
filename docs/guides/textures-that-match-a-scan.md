# Textures that match a scan

Give a generated or painted texture the grain, gloss and marks of a scanned material, and prove it with a script.

**How far to trust it.** The method and its numbers are **read** in
[VibeTextureDesigner](https://github.com/ViniCortez/VibeTextureDesigner) (MIT in its README), not run by us on a texture.
"Scans" means its author's own measurements, mostly on a few props. "Computed" is our arithmetic on synthetic data. "Idea" is
untried. Treat every limit as a starting point.

Noise, baking, wear shares, soft edges and tiling: [Textures from formulas](textures-from-formulas.md). Causes of marks:
[Ground and wear](ground-and-wear.md).

## Decide first

| Question | Answer |
|---|---|
| Is there a reference? | A scan of the same material and condition. Without one, use the tables and tune |
| From which view was it made? | From one photo or a text, you can compare amounts of marks, not their places |
| Texel density? | Sizes in texels below are at 2048 px. Scale by `size/2048`, and compare at a similar density in mm (idea) |
| Little time? | Steps 1, 2, 3 and 4, then the flat fill test in step 9 |

Words used: **L\*** is CIELAB lightness, 0 to 100. **a\*, b\*** are its two colour axes. **Covered** texels are those on the mesh.
A **part** is one material id. **Grain** is fine variation without marks.

## 1. Make silent failures loud

- **Lint the recipe.** A misspelt key does nothing and nothing fails: in one of the author's recipes 13 of 30 details changed
  nothing. For each place (layer, mask, noise, fill, detail), list the keys it reads.

```python
import difflib
for key in layer.keys() - KNOWN:                       # KNOWN: the keys this place reads
    near = difflib.get_close_matches(key, KNOWN, n=1)
    print(f"{where}: unknown key '{key}'", f"(did you mean '{near[0]}'?)" if near else "")
```

  Also warn on a fill beside a material, a mask setting without a mask and a detail with zero swing. Unknown operation, map or
  layer names are errors. **Check:** write `octave` for `octaves`: one line names it.
- **Say what did nothing.** Wear that draws on no part (rust on plastic) or hits a cap prints why.
- **Compute on covered texels, per part.** Noise centred on the whole map, empty UV space included, made every part 8 to 15 %
  paler.
- **Blur inside UV islands only.** At 48 px a plain blur moved a mask by more than 0.05 on 34 % of one object and drew seam lines.
- **Delete old renders first**, then fail if a picture is missing. Blender can exit with code 0 when its script fails.

## 2. Measure grain per octave

On colour L\*, roughness × 100 and normal tangent x × 100, of the reference and of your map:

```
s_0..s_8 = 0, 0.6, 1.2, 2.4, 4.8, 9.6, 19.2, 38.4, 76.8      Gaussian sigma in texels; 0 = the map itself
band_k   = blur(map, s_(k-1)) - blur(map, s_k)              k = 1..8
G_k      = median of std(band_k) over 64 x 64 tiles of flat, unmarked, covered surface
```

`check_grain.py`, in the skill `game-asset-conventions`, measures the bands and compares two textures. We tried it on scans.
Starting the finest band at the unblurred map is our reading. Compare band by band: one overall variance hides blotches plus
white noise, which look like clouds with salt.

| Scans, std per band | New paint | Aged paint (a fuel can) |
|---|---|---|
| Colour, L\* | 0.17 to 0.29 | 0.5 to 0.7 |
| Roughness × 100 | about 0.3 to 0.4 | 2.7 to 3.2 in every band |
| Normal x × 100, finest to coarsest | 0.40 to 0.04 | 5.4 to 0.22 |

Ageing raised gloss grain about 8 times and colour grain about 3 times. Colour noise alone leaves an aged look plastic.

## 3. Let tone and gloss follow the form

Before any wear. Large shapes come from baked maps of the mesh, not from noise.

| Layer | Where | Effect |
|---|---|---|
| Shelter | a baked shelter map × noise about 0.05 m across | darker and rougher |
| Touch | up-facing and wide convex places, minus shelter | smoother |
| Ground | lowest part, gone at `min(0.35 * object_height, 0.5 m)` | dull |

Change roughness `r` (0 to 1) as a share of the room left, so it never clips. `g` is your gain, from -1 to 1:

```
r_new = r + g * (1 - r)   if g > 0
r_new = r + g * r         otherwise
```

**Check:** average colour and roughness over 32 × 32 blocks inside a part. Fit them on height, occlusion (near and far), curvature
and facing direction. Score on **held-out** blocks (the source uses 8 folds). Computed: pure random values, 40 blocks and 8 inputs
score 0.2 on the data they were fitted to.

- In one review the form explained 30 to 66 % of the large gloss changes on scans, almost none on generated maps. The checker's
  notes give 5 to 66 % on scans and 0 to 3 % on random fields. So judge against your reference, not one floor.
- Its rule: when the reference has 0.15 or more, reach at least half of it. Keep the spread of block means under 1.6 times the
  reference's, plus 0.5 L\* or 0.01 roughness.

## 4. Add only the grain that is missing

Full noise on a scanned base doubles its grain. The mesh's own normal map counts as present relief.

```
add_k = sqrt(max(target_k^2 - present_k^2, 0))        per band, per channel, per part
```

- **Measure the noise with the same ruler.** Computed: noise made as one band and scaled to std 1 reads only 0.4 to 0.6 in that
  band when the sum is measured again (the finest reads 0.97). Start with `gain_k = add_k`, measure, multiply each gain by
  `(add_k / measured_k)^0.8`, and repeat. Computed: 12 rounds brought five bands within 0.09 of a flat target.
- **Stop colour and roughness grain early.** A scan's large bands hold age and handling. Replayed as noise they looked like
  camouflage on a box and a pot. Cap band 6 (up to sigma 19) at 1.2 times the median of bands 1 to 5, and set 7 and 8 to zero.
  **Check:** blur your map by 40 texels: only shapes caused by the form remain.
- **Changing the noise changes the wear.** Before thresholds, remap the new noise to the old one's quantiles, so each level covers
  the same share.

## 5. One noise for colour, gloss and height

Independent noise per channel reads as three unrelated films. In each band, mix a shared noise `n0` with an own one (all std 1):

```
colour    =  0.70 * n0 + sqrt(1 - 0.70^2) * n1
roughness = -0.87 * n0 + sqrt(1 - 0.87^2) * n2
height    =  0.75 * n0 + sqrt(1 - 0.75^2) * n3
```

The weights are the source's; this simple form is ours. Computed correlations: colour and roughness -0.61, colour and height 0.53,
roughness and height -0.65. A dark fleck is rougher and lower. Scans at 2 to 16 texels: -0.6, 0.24 to 0.62, and -0.30 to -0.75.

**Let grain gather.** Kurtosis says how often strong spots occur; even (Gaussian) noise has 3 and reads as felt. Calm places of 12
scans had 5 to 17 at one texel and 3 to 5 at 30 texels. Multiply each finer band by a strength field built from larger ones:

```
g        = a larger-band noise, normal with std 1
strength = (1 + s * g / 8)^8, divided by its rms      about exp(s * g): s is the spread of its logarithm
```

`s` = u times 1.0 (three finest bands), then 0.9, 0.7, 0.5, 0.35, 0.25; u is 0.2 to 0.6 by material, 0.5 by default.
Computed: kurtosis about 4.7 at s = 0.35, 7 at 0.5, 9.6 at 0.6, with std unchanged. Run the gains of step 4 again afterwards.

Do not blur calm places. The calmest tenth of a real part keeps 0.3 to 0.9 of the usual 1 to 2 texel grain. Marks of 4 to 32
texels should vary across the part: coefficient of variation (std over mean, in 32 × 32 blocks) at least 0.3, or 0.6 of the
reference's.

## 6. Vary colour along its own hue

Equal random noise on a\* and b\* gives pink and green camouflage. Move lightness and saturation along the colour's own direction:

```
C    = sqrt(a^2 + b^2)
u    = (a, b) turned up to 15 degrees toward red, plus (0.85, 1.81), scaled to length 1    a grey drifts warm yellow
step = dC * min(1, 0.15 + C / 18)                         greys move little
if step < 0:  step = M * (exp(step / M) - 1),  M = 0.6 * C + 0.3      paler, never past grey
(L, a, b) = (L + dL, a + step * u_a, b + step * u_b)
```

The author measured turns of 0 to 35 degrees on 13 scans. **Check:** plot a\*, b\* of one material: a thin streak, not a disc.

## 7. Films, chips and cloth

- **A film writes colour and roughness only** (dirt, dust). In the source a dirt fill carried a flat normal, and at 0.5 opacity it
  removed half of the scan's relief. **Check:** the normal map is identical with and without the layer.
- **A chip needs a halo**, or it looks like a sticker. Metal shows through for about 3 mm, fading in crumbs of 2.5 mm noise, not a
  blurred ring. Paint within 5 to 15 mm is darker, greyer, often rougher. A 1 mm lip stands just outside. Break the ring with
  8 mm noise. **Check:** plot colour and metalness along a line across the edge.
- **Woven cloth** needs threads, 2.6 to 4.6 texels apart at 2048, along each island's UV axes. On 64 × 64 normal tiles with a Hann
  window, divide the power of the strongest FFT peak and its 3 × 3 neighbours by all power at periods of 2 to 10 texels. Require
  0.3.

| Peak share | Value |
|---|---|
| Six scanned cloths; paint, wood, brass | 0.39 to 0.94; 0.08 to 0.16 |
| White noise (computed) | 0.02 |
| One thread direction; two equal ones (computed) | 0.82; 0.41 |

Count only **half** of the FFT plane. Computed: on the full plane each peak has a mirror twin, and two good directions score 0.25.

## 8. Compare marks by kind

One distance score hides which kind of mark is wrong. First shift each part's L\* median to the object's median, or a dark part
beside a light one counts as a cloud (computed: two flat parts read 4.5 % pale and 4.5 % dark clouds, and 0 once levelled).

Windows are shares of the object's size.

| Kind, pale and dark apart | Found where |
|---|---|
| Fleck | L\* is more than 6 from its local mean, window 0.025 |
| Cloud | a median (window 0.006, lightly blurred) is more than 4 from the mean (window 0.12) |

For roughness the thresholds are 0.08 and 0.06 (our reading: fleck, then cloud). Compare the share of area for each kind, per
part.

| Level | Shares differ by more than | and (result + 0.4 %) / (reference + 0.4 %) is outside |
|---|---|---|
| Critical | 1 point | 0.5 to 2.0 |
| Medium | 0.5 point | 0.67 to 1.5 |

Computed: a flat fill passes a kind that covers 0.5 % or less of the reference. Rare marks need a count as well (idea).

| Also compare | How | Flag |
|---|---|---|
| Fleck shape | coherence of the structure tensor of the fleck mask: 0 dots, near 1 scratches | gap over 0.04, or 0.08 |
| Fleck strength | mean L\* step | ratio over 1.3, or 1.6 |
| Colour lost in pale flecks | chroma lost | over 1.15, or 1.3, times the reference's |
| Places | blur both fleck or cloud masks by 0.03 of object size | see below |

The two numbers in a flag are read by us as medium and critical. For places, **critical** if over half of your spots sit where the
reference's density is under a quarter of its mean, or if the two density maps correlate under 0.25 and that share is over 0.3.
Ignore correlation for even grain. Skip places when the reference view cannot fix them.

## 9. Find faults statistics miss, then set the limits

| Fault | Test (2K texels) | Fails when |
|---|---|---|
| Drawn hard edges | a one-texel step of 6 L\* or 0.12 roughness, no half step near it in the reference | over 1 %, or long |
| Cut scratches | normal x, y minus box mean (radius 6); cross-line slope averaged over 17 texels, best of 12 angles | see below |

The 1 % is of an island's texels. "Long": edge texels in lines (7 or more in 7 x 7) number over 0.5 x sqrt(island area).

A groove reads above 0.03, or 3 times the part's usual, away from bevels. Fail over 1 % of a part: good builds had 0.0 to
0.5 %, cut-in scratches 1.4 to 30 %. Test edges 3 texels inside islands of 2000 texels or more.

**Calibrate every check** on three things before it ships: scans, a flat fill, and random clouds; better, also a known bad build.
Keep the gap between them beside the limit. Example: soft blobs without detail on paint were 0 to 37 % on originals and 91 to 94 %
on camouflage, so the limit is 55 %. Without both sides measured, a check is a guess.

Scores can improve while the picture gets worse. Render reference and result with the same command, camera and light, plus
one low grazing light, and look first.

## Sources

[Sources, one by one](../sources/README.md)
