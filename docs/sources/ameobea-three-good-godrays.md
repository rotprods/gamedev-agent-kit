# Ameobea/three-good-godrays

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small, complete and current pass for Three.js; clear formulas

| | |
|---|---|
| Repository | [Ameobea/three-good-godrays](https://github.com/Ameobea/three-good-godrays), commit `2d15ba9239` |
| Licence | Zlib-style terms in LICENSE (copyright Casey Primozic, from N8python/goodGodRays) |
| Verdict | **adopt**: use it |
| Read | all of it: 95 of 95 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Light shadow map"]
  n1["Depth blit"]
  n2["Volume planes"]
  n3["Scene depth"]
  n4["Ray march"]
  n5["Value bilateral"]
  n6["Depth-aware upsample"]
  n7["Composite"]
  n0 -->|feeds| n1
  n1 -->|feeds| n4
  n2 -->|configures| n4
  n3 -->|feeds| n4
  n4 -->|feeds| n5
  n5 -->|feeds| n6
  n3 -->|feeds| n6
  n6 -->|draws| n7
```

- **Light shadow map**: 2D or cube depth of the light (`src/illumPass.ts`)
- **Depth blit**: uncompared copy for PCF maps (`src/illumPass.ts`)
- **Volume planes**: six planes of frustum or cube (`src/illumPass.ts`)
- **Scene depth**: from the composer (`src/index.ts`)
- **Ray march**: lit samples with attenuation (`src/godrays.frag`)
- **Value bilateral**: denoise at low resolution (`src/bilateralFilter.frag`)
- **Depth-aware upsample**: 4x4 weighted by depth (`src/compositor.frag`)
- **Composite**: mix scene to light colour, encode sRGB (`src/compositor.frag`)

## What we took from it

### God rays: clip the ray to the light's shadow volume, then march

Per pixel: camera ray to the scene depth, clipped by six planes (slab test). Directional light uses its shadow camera frustum; point light uses a cube around it. No steps are spent outside the volume. The pass runs at half resolution by default, with 60 steps. [`godrays.frag:204`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L204)

- Solves: Beams from shadow maps without a froxel volume; also works when the light is off screen.
- Check: Debug view of steps taken: pixels whose ray misses the volume must cost zero.

### Ray march formula with numbers

Each sample adds lit * (rayLength*density) * (1 - distToLight/shadowFar)^k; the sum is divided by the step count. Output is 1-exp(-sum), capped at maxDensity. Library defaults: density 1/128, maxDensity 0.5, k = 2, 60 steps, half resolution. [`godrays.frag:263`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L263)

- Solves: Gives a start point that does not blow out, whatever the ray length.
- Check: Double the step count: mean brightness must stay the same.

### Upsample low resolution beams with a depth weight

Godrays are stored with linear depth in alpha of a half float target. At full resolution take 4x4 low texels, weight = Gaussian in texels (sigma 1.0) times Gaussian of relative depth difference (sigma 0.02). The 2x2 mode uses sigma 0.5. [`compositor.frag:77`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/compositor.frag#L77)

- Solves: Half resolution fog otherwise haloes around silhouettes.
- Check: Look at a pillar edge against bright fog at scale 0.25.

### Cube shadow faces hold depth along the major axis, not distance

To compare a point against a cube depth map, take z = max(|x|,|y|,|z|) of the light-to-point vector, then dp = far*(z-near)/(z*(far-near)). Using the radial length shadows wrongly towards face corners. Flip dp for a reversed depth buffer. [`godrays.frag:133`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L133)

- Solves: Point light beams or custom shadows are wrong away from face centres.
- Check: Put a light in a box room and compare custom lighting with engine shadows in the corners.

### Three.js PCFShadowMap depth cannot be read as plain depth

With PCFShadowMap the shadow depth texture has a compare function, so a sampler2D cannot read it. The library blits the depth into its own uncompared DepthTexture each frame. From r183 PCFSoftShadowMap is turned into PCF, so it needs the copy too. It also switches to unpacked depth from r182. [`illumPass.ts:224`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/illumPass.ts#L224)

- Solves: Custom volumetrics read garbage or raise sampler errors after a Three.js upgrade.
- Check: Check shadow.map.depthTexture.compareFunction at run time, not the shadow type.

### Early out once the beam is saturated

Stop the loop when the running sum passes -ln(1-maxDensity)*sampleCount, because the capped output cannot change. With maxDensity 1 it never fires. [`godrays.frag:257`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L257)

- Solves: Saves steps in the brightest pixels.
- Check: Heat map of steps; the output must be the same with the break removed.

### Hide bands by changing the step count per pixel

Noise is interleaved gradient noise from the pixel position. Sample count = round(base + (base/8 + 2)*noise), so 60 becomes 60 to 70, and samples sit at i/count along the ray. It is static, so no history buffer is needed. [`godrays.frag:255`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L255)

- Solves: Banding at low step counts.
- Check: Freeze the camera and compare 30 fixed steps with this; no rings.

### Adaptive steps floored by shadow texel size

Optional: steps = clamp(rayLength / max(stepSize, 0.5*shadowTexelWorldSize), 8, 125). Sampling finer than half a shadow texel adds nothing. Texel size is frustum width / map width for the sun and 2*far/width for a point light. [`godrays.frag:248`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/godrays.frag#L248)

- Solves: Short rays waste steps and long rays band.
- Check: Step heat map with a fixed 0-150 scale.

### Godrays library supports only a stated Three.js range

The package declares three >= 0.125.0 and &lt; 0.188.0, with postprocessing ^6.33.4. It reads private framebuffer handles of the renderer, so a new release can break it. [`package.json:60`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/package.json#L60)

- Solves: Version pinning.
- Check: npm install against the target three version and look for peer warnings.

### The blur kernel pays for zero taps

Each bilateral blur kernel array starts and ends with 0, but the loop still fetches those rows. The default SMALL size fetches 7x7 = 49 texels and uses 25 (computed, assuming the postprocessing enum SMALL = 1). The blur weights by value only; depth is handled later in the upsample. [`bilateralFilter.frag:18`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/bilateralFilter.frag#L18)

- Solves: Half of the blur cost is wasted.
- Check: Reduce KSIZE by one with the zero ends removed: same image.

### Dithering before sRGB encoding gets amplified in dark pixels

In the compositor the dithering chunk (active only if the material enables dithering) runs on the linear colour, before the sRGB encode. Near black the encoding slope is 12.92, so a one step dither becomes several steps of grain (computed). Encode first, then dither. A second encoding pass after it also gives coloured grain. [`compositor.frag:116`](https://github.com/Ameobea/three-good-godrays/blob/2d15ba9239a94be0f21bffbebd2fbd1588214405/src/compositor.frag#L116)

- Solves: Grain in dark areas.
- Check: Render a black scene and read the pixel spread.

## What nobody has read

- .github workflow only partly relevant; generated and media files: no code
