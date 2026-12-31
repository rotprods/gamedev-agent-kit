# agargaro/octahedral-impostor

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Version 0.0.1: readable bake and draw, but no parallax and a transform bug

| | |
|---|---|
| Repository | [agargaro/octahedral-impostor](https://github.com/agargaro/octahedral-impostor), commit `ca0046a49f` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 94 %: 79 of 84 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Bounding sphere"]
  n1["Grid to direction"]
  n2["Atlas bake"]
  n3["Bake shader"]
  n4["Material patcher"]
  n5["Draw vertex"]
  n6["Draw fragment"]
  n7["Normal blend"]
  n0 -->|configures| n2
  n1 -->|feeds| n2
  n3 -->|draws| n2
  n2 -->|feeds| n4
  n4 -->|configures| n5
  n5 -->|feeds| n6
  n6 -->|calls| n7
```

- **Bounding sphere**: size and centre of the target (`src/utils/computeObjectBoundingSphere.ts`)
- **Grid to direction**: hemi-octahedral view directions (`src/utils/octahedronUtils.ts`)
- **Atlas bake**: ortho views into two targets (`src/utils/createTextureAtlas.ts`)
- **Bake shader**: unlit albedo, normal, depth (`src/shaders/atlas_texture/octahedral_atlas_fragment.glsl`)
- **Material patcher**: injects chunks into any three material (`src/core/octahedralImpostorMaterial.ts`)
- **Draw vertex**: view pick, weights, plane UVs (`src/shaders/impostor/octahedral_impostor_shader_vertex.glsl`)
- **Draw fragment**: three taps, alpha test, unpremultiply (`src/shaders/impostor/octahedral_impostor_shader_map_fragment.glsl`)
- **Normal blend**: weighted normals into lighting (`src/shaders/impostor/octahedral_impostor_shader_params_fragment.glsl`)

## What we took from it

### Impostor view picked in the wrong space when the mesh itself is moved

The vertex shader gets the camera in local space with inverse(impostorTransform * modelMatrix), but draws with model * impostorTransform. The two agree only when modelMatrix is identity. Moving, turning or scaling the impostor mesh gives the wrong view. Use inverse(modelMatrix * instanceMatrix * impostorTransform). [`octahedral_impostor_shader_vertex.glsl:9`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_vertex.glsl#L9)

- Solves: Views jump or do not match after placing the impostor in the world.
- Check: Place the impostor 50 m from the origin, orbit it and compare with the real mesh.

### Three views with barycentric weights on the grid

Map the view direction to a point on an N x N grid. In the cell with fraction (x,y) use the corner, (1,0) if x>y else (0,1), and (1,1). Weights are min(1-x,1-y), |x-y| and min(x,y); they sum to 1. Each view's UV comes from intersecting the camera ray with that view's own plane, per vertex. [`octahedral_impostor_shader_params_vertex.glsl:75`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_params_vertex.glsl#L75)

- Solves: Smooth view changes with 3 samples instead of 4.
- Check: Sweep the camera and check no popping at cell borders.

### Hemi-octahedral maths

Encode: p = d / (|x|+|y|+|z|), uv = ((1+p.x+p.z)/2, (1+p.z-p.x)/2). Decode grid g = index/(N-1): x = g.x-g.y, z = g.x+g.y-1, y = 1-|x|-|z|, then normalise. Views sit on the grid corners, so the outer row looks from the horizon. This code does not clamp y, so from below it shows mirrored top views. [`octahedronUtils.ts:8`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/utils/octahedronUtils.ts#L8)

- Solves: The base mapping for any octahedral impostor.
- Check: Round trip random directions with y>0: error near zero.

### Top view rotated 90 degrees when the grid count is odd

With odd N one view looks straight down. Three.js lookAt then gives a camera right of +X, but the shader switches its up vector to (-1,0,0) and gets a right of -Z. The cell is drawn turned by 90 degrees (computed from the code, not run). Even N never hits the pole. Use one shared basis function for bake and draw. [`octahedral_impostor_shader_params_vertex.glsl:57`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_params_vertex.glsl#L57)

- Solves: Canopy seen from above does not match the mesh.
- Check: Bake a tree with a mark on the +X side at N=13 and look from straight above.

### Bake on a transparent black clear, divide by alpha at draw

Cells are cleared to RGBA 0 and texels under alpha 0.2 are discarded in the bake. Filtering and mipmaps then act like premultiplied colour, so the draw shader divides the blended RGB by blended alpha. Cut-out test uses alphaClamp (default 0.4). This is exact only when baked alpha is 0 or 1. [`octahedral_impostor_shader_map_fragment.glsl:54`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_map_fragment.glsl#L54)

- Solves: Dark fringes around impostor leaves.
- Check: View a white object on a bright sky: no dark rim.

### Atlas cells have no padding and no half-texel clamp

Cell UV is clamped to 0..1, so bilinear taps and mips at a cell edge read the next view. The atlas is filled edge to edge with the object's bounding sphere and has full mipmaps. Clamp half a texel inside, or leave a margin. [`octahedral_impostor_shader_params_fragment.glsl:59`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_params_fragment.glsl#L59)

- Solves: Lines or ghost leaves at card edges at distance.
- Check: Colour each cell differently and look for bleed at 200 m.

### No parallax and no real depth in this version

Depth is baked into the normal alpha, but the parallax call is commented out and nothing writes fragment depth. The card shows ghosting between views and cuts into ground as a flat plane. The full octahedral draw path is also not written; only hemi works. [`octahedral_impostor_shader_map_fragment.glsl:4`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_map_fragment.glsl#L4)

- Solves: Know what is missing before adopting it.
- Check: Orbit slowly and watch for doubled branches.

### Forest settings used by the demo

200,000 trees: full mesh under 10 units, simplified mesh (error 0.05) from 10, impostor from 50. Atlas 4096 with 24x24 views (about 170 px a view), alphaClamp 0.5. Shadows use a 3x10x3 box, not the impostor. No frame time is given. [`world.ts:117`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/examples/showcase/world.ts#L117)

- Solves: A concrete start point for instanced forests.
- Check: Measure frame time and compare silhouettes at the switch.

### Baker stores unlit albedo plus view-space normals

The bake swaps every material for a shader that writes albedo (no lights) to target 0 and the normal of the bake camera plus depth to target 1, in one pass per view. At draw the blended normal is used directly as the view normal, so lighting follows the sun. The error is up to the angle between the camera and the baked view. [`octahedral_atlas_fragment.glsl:56`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/atlas_texture/octahedral_atlas_fragment.glsl#L56)

- Solves: Impostors that react to a moving sun.
- Check: Turn the light and compare mesh and impostor shading.

### Early discard on a dominant view

If one view weight is at least 1-alphaClamp and that view's alpha is under alphaClamp, discard before fetching the other two. It is a shortcut, not exact: the other views could still have lifted the blend over the threshold. [`octahedral_impostor_shader_map_fragment.glsl:20`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/shaders/impostor/octahedral_impostor_shader_map_fragment.glsl#L20)

- Solves: Fewer fetches in empty card area.
- Check: Compare coverage with the branch off.

### cameraFactor other than 1 breaks the bake

cameraFactor scales both the camera zoom and the distance, while the far plane stays at two radii. Above 1 the object is cropped by zoom and pushed towards the far plane. Keep it at 1, or set margin through the ortho size only. [`createTextureAtlas.ts:273`](https://github.com/agargaro/octahedral-impostor/blob/ca0046a49fef8f8c75745a6e49e52752ef3cf8e3/src/utils/createTextureAtlas.ts#L273)

- Solves: Cropped atlas cells.
- Check: Bake with 1.5 and inspect the atlas.

## What nobody has read

- .github and media: no code
