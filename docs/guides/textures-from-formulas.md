# Textures from formulas

Make tiling materials and wear masks with code, set wear by a share of the surface, and check the result with numbers.

**How far to trust it.** Everything here is **read**: seen in the source or documents of other projects, and not run by us.
"Its author reports" is that author's own measurement. "Computed" is our arithmetic, checked in a short script, never rendered.
"Idea" is a choice that nobody here has tried.

Tools, channel order and the existing texture check are in [Textures, light rigs and 2D rigs](texture-light-and-rig-tools.md).
Causes of wear and how it looks far away are in [Ground and wear](ground-and-wear.md).

## Decide first

| Question | Answer |
|---|---|
| Tiling material, or wear on one mesh? | Tiling: filters on a square that wraps. One mesh: bake its maps first (step 5) |
| Size of one tile in metres, and size in pixels? | Fixes feature sizes, normal strength and texel density. Write both down |
| Little time? | Steps 1, 6 and 8 |

## 1. Noise that tiles

No edge repair if **every** layer wraps.

1. Give each noise a whole number of cells across the tile (Material Maker: 4 by default, 1 to 32).
2. Read each lattice value at `mod(cell + seed_offset, cells)`.
3. For each octave, double the cell count. Halve the weight, sum, and divide by the sum of weights.

From [Material Maker](https://github.com/RodZill4/material-maker). To see the failure, set 4.5 cells: a seam appears.

**Do not trust a threshold to give a share.** Material Maker's value noise passes each random lattice value through
`sin(2 pi (p + offset)) / 2 + 0.5`, so values pile up near 0 and 1. Computed: 20 % of lattice values are above 0.9, not 10 %.
Cut by share instead (step 6).

**Cells (Voronoi).** One jittered point per wrapped cell. Find the nearest in 3 x 3 cells. Then search 5 x 5 around it for the
smallest `dot((a + b) / 2, normalize(b - a))`, with `a` and `b` the vectors from the pixel to the nearest and to another point.
That is the distance to the border: a threshold gives cracks of even width.

## 2. Break the straight edges

**Warp.** Move the sample point along the slope of a second noise `h`:

```
offset = (h(u + e, v) - h(u - e, v),  h(u, v + e) - h(u, v - e))
out(u, v) = input((u, v) + amount * offset)
```

The source uses `e = 0.1` in UV units and amounts near 0.1. It tiles if the inputs do.

**Slope blur**, the main shaper of chips and drips: smear a mask along the slope of a height or noise map. In
[Material Maker](https://github.com/RodZill4/material-maker):

```
g     = (h(x+1, y) - h(x, y),  h(x, y+1) - h(x, y)) * size_px      h from 0 to 1, with wrapping
dir   = g / |g|                      no change where |g| = 0
sigma = s * |g|                      in pixels; the node ships with s = 20
out(p) = sum(w_i * mask(p + i * dir)) / sum(w_i)
w_i   = exp(-i^2 / (2 * sigma^2)),   i = 0 .. 50, in pixels, to one side only
```

**Keep it one-sided.** Each pixel reads towards higher ground, so the mask runs downhill. Centred on `p` it only blurs: on a straight edge
with `sigma` 5 px, one side moves the edge 3 px and centred moves it 0 (computed).

## 3. Normal and occlusion from height

**Normal**, our formula (signs computed on a dome):

```
p    = tile_size_m / size_px                               metres per pixel
dhdx = (h[row, col+1] - h[row, col-1]) / (2 * p)           h in metres, indexes wrap
dhdy = (h[row-1, col] - h[row+1, col]) / (2 * p)           up the image
n    = normalize(-dhdx, -dhdy, 1)                          green up (OpenGL)
rgb  = n * 0.5 + 0.5                                       DirectX: use 1 - green
```

This gives the same slopes at 512 and at 2048 px. If you copy a filter with a "strength" instead, scale it by the size in pixels,
and compare filters: Material Maker's factors make its plain central difference half as strong as its Sobel (computed).

**Cavity occlusion**, without rays:

```
low = clamp(blur(h) - h, 0, 1)       only places below their surroundings, h in 0..1
ao  = (1 - low) ^ strength           strength 1.5 by default
```

The blur is a Gaussian whose width is set for 2048 px and scaled by `size_px / 2048`. Keep the subtraction one-sided: an absolute
value darkens ridges too. On bricks, only the mortar darkens.

## 4. Height when you have none

[Terrain3D](https://github.com/TokisanGames/Terrain3D) stretches luminance to 0..1, applies `0.5 - sin(asin(1 - 2 * l) / 3)`
(inverse smoothstep), and blurs by resizing to a quarter and back. It is wrong wherever dark does not mean low.

## 5. Bake the maps of one mesh

A tiling graph does not know your mesh. Material Maker's command line cannot load one, so its mesh-map nodes give no real wear
there. Bake in Blender.

1. Give every object its own mesh data. Imported copies that share one mesh bake with the same wear.
2. Unwrap. Join material slots if your baker reads only the first one (Material Maker does).
3. Create a **transparent** image. Bake each object with `margin=0` and `use_clear=False`. Coverage is `alpha > 0.5`.
4. Pad every map but coverage yourself, by 16 pixels.
5. Signed curvature in Cycles, from two `Ambient Occlusion` nodes, local only, 32 samples, same distance, one with `Inside` on:
   `c = clamp((ao_normal - ao_inside) * 3 + 0.5, 0, 1)`. On a bevelled box, flat must read 0.5, edges above, inner corners below.
6. Distance: 4 to 10 pixels on the surface, under the thickness of thin walls (from
   [VibeTextureDesigner](https://github.com/ViniCortez/VibeTextureDesigner)).
7. Probe at 512 px. While 40 % or more of covered pixels are above 0.97 or below 0.03, divide the distance by 4 (up to 5 times).

[Ground and wear](ground-and-wear.md) has our measured distances for an edge mask. They may be longer than this pixel rule.
Without a bake, use both principal curvatures of the mesh: an edge only where both are positive, a cavity only where both are
negative, nothing on saddles. Divide by the object size, because the unit is 1/length.

## 6. Wear as a share of the surface

Ask for "2.5 % of the surface", not for a threshold: a threshold gives a different amount on every model.

```
score   = noise + sum(weight_i * driver_i)        per covered pixel
t       = quantile(score over covered pixels, 1 - share)
mask    = smoothstep(clamp((score - t) / (2 * soft) + 0.5, 0, 1))
```

`mask > 0.5` then covers exactly `share`, unless many pixels have the same score. `soft` is half the edge width, in score units.
Drivers are edges, scratches and gaps. The source weighs edges +3.6, scratches +1.6 and gap noise -2.6 on its own scales, so
tune them.

| Its starting shares | Used | Worn | Heavy |
|---|---|---|---|
| Paint chips | 0.8 % | 2.5 % | 6 % |
| Rubbed edges | 3.5 % | 6.3 % | 9 % |

What its author reports from 13 scanned Poly Haven props at 2K, a useful set of targets:

| Measure | Value |
|---|---|
| Chips | 0.7 to 2.8 % of the paint; half of that area in pieces 3.5 to 12 mm wide |
| A "used" can with 8.7 % in big slabs | read as wrong |
| Sheltered places | 4 to 15 L* darker (CIELAB lightness), roughness +0.12 to +0.35 |
| Foot of an object | 2 to 7 L* darker, roughness +0.04 to +0.22 |
| Faces that look up | never rougher, so top dust changes colour only. Not true of glossy car paint: [dust there raises the roughness](car-paint-and-sun-shadows.md) |
| Calm areas | keep 53 to 87 % of the usual grain |

Two rules from the same source. **Films have no relief:** scratches, dirt, dust, stains and fade change colour and roughness
only; chips, dents, folds and rust may change the normal. **Dirt fades are wide:** at least 10 pixels at 2K from the core to
under 0.1 (an original had about 35).

**Tear the soft edges, do not blur them.** With the soft ramp `s` (0..1) and a crumb noise `r` spread evenly over 0..1:

```
half = 0.6 * min(1, 4 * s * (1 - s)) + 0.001
c    = smoothstep(clamp((s - r) / (2 * half) + 0.5, 0, 1))
out  = 0.3 * s + 0.7 * c
```

Computed: at `s = 0.3`, `c` is above one half on 30 % of pixels, and `out` averages about 0.3. 
Make crumbs 1.5 times the fade width.

## 7. Repetition: hex tiling done right

Three samples per map on a triangle lattice, each tile turned and shifted at random. Method from
[hextile-demo](https://github.com/mmikk/hextile-demo).

1. Lattice from `uv * 2 * sqrt(3)`, skewed to triangles. Take the three corners and their barycentric weights `w_i`.
2. `W_i = (1 + 0.6 * (D_i - 1)) * w_i^7`, then divide by the sum. For colour `D` is luminance. For normals
   `D = sqrt(q / (1 + q))`, with `q` the squared length of the slope. Bright or bumpy tiles win, so contrast survives.
3. Sample with explicit gradients turned by the same rotation as the UV. Automatic ones draw seams at tile borders.
4. Normals: turn each sample into a height slope `(-n.x / n.z, -n.y / n.z)`, rotate it **back** (the inverse of the UV
   rotation, computed), blend, then `n = normalize(-slope.x, -slope.y, 1)`. Never average rotated RGB normals. Limit `n.z` from
   below so that the division stays finite, and check green with a dome lit from above.
5. Before tiling, the mean normal of the map must be flat. A tilted mean turns with each tile and shows as patches. Terrain3D
   rotates all normals while `z` of the unit mean is under 0.999 (2.6 degrees, computed).

**The ready Three.js patch** [three-hex-tiling](https://github.com/Ameobea/three-hex-tiling) (MIT) has traps:

- It blends normal and roughness through a 2.2 gamma curve: 0.3 and 0.7 give 0.545, not 0.5 (computed). Blend data linearly.
- Its effective UV is 0.435 of yours (computed): features look 2.3 times larger. Multiply `texture.repeat` by 2.3.
- Only colour, normal, roughness and metal are patched, so occlusion and emission no longer line up.
- It takes over `onBeforeCompile`, so test it with your other shader patches.
- The shader says it was adapted from a Shadertoy. Open that page's licence before you ship: it may forbid commercial use.

## 8. Pack, then check

Channel order for each engine: [the table](texture-light-and-rig-tools.md). Packed and normal maps are linear. Write colour
values in sRGB: converting to linear first makes them far too dark.

Terrain3D saves a texture by storing occlusion in the **length** of the normal: multiply it by `0.5 + 0.5 * sqrt(ao)` at pack
time, read `ao = (2 * length(n) - 1)^2` in the shader, then normalise. All layers of a texture array need one size and format.

Compute every number **on covered pixels only** (mesh coverage, step 5). One author reports halved medians without it.

| Check | How | Fails when |
|---|---|---|
| Visible repetition | see below | score above 0.25 |
| Seams, normals, packing | `check_texture.py`, in [the tool guide](texture-light-and-rig-tools.md) | it says so |
| Flat mean normal | mean of decoded X and Y | not near 0 |
| Wear share | covered pixels with mask above 0.5 | far from the asked share |
| Curvature clipped | share above 0.97 or below 0.03 | 0.4 or more |
| Grain inside a fade | 2 px high-pass RMS divided by the mean | under 0.12 |
| Broken download | minimum roughness on covered pixels | above about 0.98 |

Repetition score: luminance at 1024 px or less, subtract a box blur of radius `min(w, h) / 32`, autocorrelate by FFT with 2x
zero padding, then take each peak minus the highest value on a ring around it (8 px: idea). Under 0.12 there is none. Computed:
noise repeated 4 x 4 scores near 1. A crashed check or a missing mask is a FAIL.

A good score is not a good picture: compare with a reference under the same light. How to compare grain, gloss
and marks: [textures that match a scan](textures-that-match-a-scan.md).

## 9. Download textures safely

Licences: [Where to get game assets](where-to-get-assets.md). A dropped connection can look like a clean end of file.
The method of [sozai-search-mcp](https://github.com/kanaworksai-hue/sozai-search-mcp):

1. HTTPS to listed hosts only, redirects included.
2. Write to a `.part` file. Check `Content-Length` (not on compressed replies) and the MD5 if given, then rename.
3. Cap size and file count, keep every zip path inside the target, unpack in a staging folder.
4. Beside each material, write map names, normal convention and tile size in metres.

With the [Poly Haven API](https://github.com/Poly-Haven/Public-API): take `nor_gl` for green up. Dimensions are millimetres with
z up: divide by 1000 and swap axes for a y-up engine.

## Sources

[Sources, one by one](../sources/README.md)
