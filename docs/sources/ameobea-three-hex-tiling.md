# Ameobea/three-hex-tiling

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Short and easy to patch in, but data maps go through a colour curve and the texture scale changes

| | |
|---|---|
| Repository | [Ameobea/three-hex-tiling](https://github.com/Ameobea/three-hex-tiling), commit `b27c110749` |
| Licence | MIT (LICENSE); shader adapted from a Shadertoy whose licence was not opened |
| Verdict | **learn**: take the ideas, not the code |
| Read | all of it: 33 of 32 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Import side effect"]
  n1["Chunk replacer"]
  n2["Uniform defaults"]
  n3["onBeforeCompile"]
  n4["onBeforeRender"]
  n5["Triangle lattice"]
  n6["Offset samples"]
  n7["Contrast blend"]
  n0 -->|calls| n1
  n0 -->|configures| n3
  n2 -->|feeds| n4
  n3 -->|configures| n1
  n1 -->|calls| n5
  n5 -->|feeds| n6
  n6 -->|feeds| n7
```

- **Import side effect**: patches ShaderLib and material prototypes (`src/index.ts`)
- **Chunk replacer**: swaps four texture2D calls under a define (`src/shaders.ts`)
- **Uniform defaults**: adds four uniforms to standard and physical (`src/shaders.ts`)
- **onBeforeCompile**: sets the define and remembers the shader (`src/materials.ts`)
- **onBeforeRender**: copies material params to uniforms (`src/materials.ts`)
- **Triangle lattice**: finds three cells and barycentric weights (`src/shaders/tileBreakingNeyret.frag`)
- **Offset samples**: random offset per cell, textureGrad (`src/shaders/tileBreakingNeyret.frag`)
- **Contrast blend**: mean plus deviations over length(W) (`src/shaders/tileBreakingNeyret.frag`)

## What we took from it

### Three.js hex patch blends normal and roughness through a gamma curve

three-hex-tiling sends map, normalMap, roughnessMap and metalnessMap through one function. That function raises every sample to 2.2, blends, then takes the 1/2.2 root. For data maps this bends the blend: two normal X values 0.3 and 0.7 in equal parts give 0.545 instead of 0.5, a tilt of 0.09 after decoding (computed, not rendered). Blend data maps without any colour curve. [`tileBreakingNeyret.frag:7`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L7)

- Solves: Lit result tilts and roughness rises inside the blend zones.
- Check: Feed two flat normal maps with opposite X and read the normal at the middle of a blend; it must be flat.

### Three.js hex patch changes the texture size by about 2.3 times

Inside the shader U = uv*patchScale/8*2^1.8 and the sample coordinate is U/patchScale, so the effective UV is 0.435*uv whatever patchScale is. Turning hex tiling on makes features about 2.3 times larger. Multiply texture.repeat by 2.3 to keep the old size. [`tileBreakingNeyret.frag:21`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L21)

- Solves: A/B comparisons and real-metre texture scale break when hex tiling is switched on.
- Check: Tile a checker of known metre size with and without the patch and measure one square.

### Hex patch leaves AO, emissive and other maps repeating

Only map, normalMap, roughnessMap and metalnessMap are rewritten. Any other map on the same UVs still tiles the plain way, so it no longer lines up with the albedo. Move AO into a tiled map the patch covers, or do not use it. [`shaders.ts:48`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders.ts#L48)

- Solves: Misaligned cracks and shading after enabling hex tiling.
- Check: Put a marked AO or emissive map on a hex tiled material and see if marks follow the albedo.

### Cheap contrast-keeping blend with mip mean

Read the texture mean from the smallest mip (LOD bias 99). Blend the three deviations from the mean with weights W, divide by length(W), add the mean back. No precomputed histogram table is needed. It needs mipmaps, and high contrast textures can clip. [`tileBreakingNeyret.frag:62`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L62)

- Solves: A plain weighted average of three samples looks washed out.
- Check: Compare the standard deviation of a blended flat patch with the source texture.

### The patch takes over onBeforeCompile

The library writes onBeforeCompile and customProgramCacheKey on the material prototypes it patches. A project that patches the same materials can conflict, which the README also warns about. [`materials.ts:84`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/materials.ts#L84)

- Solves: Lost shader patches such as wind or wetness.
- Check: Add your own onBeforeCompile to a hex material and check both effects.

### Skip weak hex samples with a high weight exponent

Weights are barycentric values raised to 8 and normalised; a fetch is skipped when its weight is under 0.01. For weights 0.5, 0.3, 0.2 the normalised values are 0.983, 0.017, 0.0006 (computed), so only two fetches run. Raising the exponent cuts fetches and sharpens hex borders. Skipped weight is not renormalised. [`tileBreakingNeyret.frag:37`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L37)

- Solves: Hex tiling costs up to 3 fetches per map.
- Check: Count non-skipped samples with a debug colour over the screen.

### Source of the three-hex-tiling shader may not be MIT

The package is MIT, but its shader header says it is adapted from a Shadertoy. Shadertoy's default licence, from my own knowledge, is CC BY-NC-SA unless the author states another. Check the source page before shipping the code; the mmikk demo is a clearly MIT alternative. [`tileBreakingNeyret.frag:2`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L2)

- Solves: Licence risk in a commercial game.
- Check: Open the linked Shadertoy and read its licence line.

### Explicit gradients for offset samples

UV derivatives are taken from U/patchScale before the per-cell offset is added and passed to textureGrad. Implicit derivatives would jump at cell borders and pick a tiny mip. [`tileBreakingNeyret.frag:24`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/src/shaders/tileBreakingNeyret.frag#L24)

- Solves: Seams at cell borders.
- Check: Swap to texture() and look for thin lines.

### Hex tiling is fixed at material creation

It cannot be switched on or off later; only its parameter values can change. [`README.md:49`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/README.md#L49)

- Solves: A quality-level toggle needs a new material.
- Check: Toggle it at run time and compare.

### Tested Three.js range is old

The author tested three 0.151 to 0.173 and gives no support outside it. The patch relies on exact shader chunk text. [`README.md:25`](https://github.com/Ameobea/three-hex-tiling/blob/b27c1107495eb5c85d5ceab4ea3cb6d03fe2e1bb/README.md#L25)

- Solves: A newer release may silently not patch.
- Check: Check the compiled shader contains textureNoTileNeyret.

## What nobody has read

- .github and demo asset files: no shader code
