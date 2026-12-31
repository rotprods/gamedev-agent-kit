# mmikk/hextile-demo

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Cleanest and best explained hex tiling with correct normals

| | |
|---|---|
| Repository | [mmikk/hextile-demo](https://github.com/mmikk/hextile-demo), commit `43c3ed7e18` |
| Licence | MIT (illum.h carries its own zlib-style notice) |
| Verdict | **adopt**: use it |
| Read | 3 %: 84 of 2506 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Triangle grid"]
  n1["Per tile rotation"]
  n2["Colour hex"]
  n3["Normal hex"]
  n4["Far world variant"]
  n5["Surface gradient"]
  n6["Triplanar"]
  n7["Histogram variant"]
  n8["Lighting"]
  n0 -->|feeds| n2
  n0 -->|feeds| n3
  n1 -->|configures| n2
  n1 -->|configures| n3
  n3 -->|feeds| n5
  n5 -->|feeds| n6
  n2 -->|feeds| n8
  n6 -->|feeds| n8
```

- **Triangle grid**: three vertices and weights (`hextile-demo/hextiling.h`)
- **Per tile rotation**: angle from integer vertex (`hextile-demo/hextiling.h`)
- **Colour hex**: 3 gradient samples, luminance weights (`hextile-demo/hextiling.h`)
- **Normal hex**: 3 derivative samples, slope weights (`hextile-demo/hextiling.h`)
- **Far world variant**: fraction-safe offsets (`hextile-demo/hextiling_rws.h`)
- **Surface gradient**: converts and resolves normals (`hextile-demo/surfgrad_framework.h`)
- **Triplanar**: three projections blended (`hextile-demo/shader_lighting.hlsl`)
- **Histogram variant**: table based blend (`hextile-demo/shader_lighting.hlsl`)
- **Lighting**: GGX plus sky (`hextile-demo/shader_lighting.hlsl`)

## What we took from it

### Hex tiling weights: brightness or slope, then power 7

Lattice: st*2*sqrt(3), skewed to triangles, giving three vertices and barycentric weights w. Final weight = lerp(1, D, 0.6) * w^7, normalised. For colour D is luminance (0.299, 0.587, 0.114); for normals D is the sine of the slope, sqrt(d/(1+d)) with d = |derivative|^2. Bright or bumpy tiles win, so no histogram tables are needed. [`hextiling.h:97`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling.h#L97)

- Solves: Plain blends lose contrast and flatten normals.
- Check: Show weights as colour; compare contrast with the source.

### Blend hex normals as derivatives, rotated back

Turn each sample into a height derivative, rotate that 2D vector by the tile rotation, blend the three, then apply once: n = normalize(N - surfaceGradient). Never average rotated RGB normals. [`hextiling.h:89`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling.h#L89)

- Solves: Correct normals with rotated tiles and on triplanar.
- Check: Rotate a tile with one ridge under a side light: the lit side must stay the same side.

### A normal map whose mean is not flat shows tilt under rotation

When tiles rotate, any average tilt in the normal map turns with each tile and shows as patches in light. A tiling normal map is not always a tiling height map. Fix by rebuilding it from a fitted height map with slopes allowed over 45 degrees. [`README.md:30`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/README.md#L30)

- Solves: Blotchy lighting on hex tiled ground.
- Check: Script: mean of decoded X and Y over the map must be near 0.

### Rotate the sample gradients with the UV

Each tile rotates st around the tile centre and adds a hashed offset. Pass ddx and ddy multiplied by the same rotation to SampleGrad. Automatic derivatives across tile borders pick a wrong mip and draw seams. [`hextiling.h:135`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling.h#L135)

- Solves: Seam lines and wrong sharpness at hex borders.
- Check: Show the mip level used; no thin lines on tile borders.

### Keep precision far from the origin

For world-projected tiling, sample with camera-relative coordinates and pass the offset to absolute space as a constant. Split that offset into integer and fraction for the lattice, and apply frac to the rotated offset term. [`hextiling_rws.h:71`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling_rws.h#L71)

- Solves: Textures swim or block kilometres from the origin.
- Check: Teleport 100 km and compare a close-up.

### Surface gradient lets UV, triplanar and volume normals add up

Every bump source becomes a gradient lying in the surface plane; add them with weights and resolve once by n = normalize(N - sum). Triplanar weights are max(|n|-0.2, 0)^3, normalised. No per-projection tangent frame is needed. [`surfgrad_framework.h:141`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/surfgrad_framework.h#L141)

- Solves: Mixing a base normal map with tiled detail without wrong tangents.
- Check: Detail on a sphere: no seams where projections change.

### Optional gain curve on hex weights

A gain step with parameter r raises border contrast when r > 0.5 (k = log(1-r)/log(0.5)). Demo starts colour at 0.7, normals at 0.5 (off), rotation strength 0, with the slider up to about 25. [`hextiling.h:201`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling.h#L201)

- Solves: Start values for tuning.
- Check: Sweep r and look at hex edges.

### Tangent normal to derivative with a safe clamp

deriv = -(x, -y)/max(|z|, max(|x|,|y|)/128), so slopes stay within 128. The sign flip is for a texture origin at top left. [`surfgrad_framework.h:32`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/surfgrad_framework.h#L32)

- Solves: Divide by zero and flipped Y when porting.
- Check: A dome normal map lit from above must be bright on top.

### Histogram preserving variant, if tables are acceptable

Blend in a gaussianised space: subtract 0.5 from the weighted sum, divide by sqrt(sum of squared weights), add 0.5, then look up the inverse table by mip level. Needs a precompute step per texture. [`shader_lighting.hlsl:270`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/shader_lighting.hlsl#L270)

- Solves: Best contrast for colour when a build step exists.
- Check: Compare histograms of output and source.

### Colour code the hex lattice to debug

A debug mode maps each vertex's weight to red, green or blue by (x - y) mod 3, so neighbours never share a colour. Use it to see tile size and blend width before judging the texture. [`hextiling.h:182`](https://github.com/mmikk/hextile-demo/blob/43c3ed7e18e1e4539fa9323f72d5e2a65147ebb3/hextile-demo/hextiling.h#L182)

- Solves: Tile rate and exponent are hard to tune by eye on the final image.
- Check: Turn it on and count tiles across one texture repeat.

## What nobody has read

- DXUT, meshimport, geommath, C++ host code: library and app code, as the packet says
