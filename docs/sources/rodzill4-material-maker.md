# RodZill4/material-maker

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Short, portable formulas for noise, wear shaping, occlusion and mesh maps.

| | |
|---|---|
| Repository | [RodZill4/material-maker](https://github.com/RodZill4/material-maker), commit `bc8ed144ed` |
| Licence | MIT (LICENSE.md); some node code is others' (Inigo Quilez MIT, glslSmartDeNoise BSD-2) |
| Verdict | **adopt**: use it |
| Read | 3 %: 158 of 4642 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["CLI entry"]
  n1["Loader"]
  n2["Graph generator"]
  n3["Shader node"]
  n4["Node library"]
  n5["Common GLSL"]
  n6["Mesh Map node"]
  n7["Map generator"]
  n8["Curvature generator"]
  n9["BVH generator"]
  n10["Ray AO shader"]
  n11["Seam dilation"]
  n12["Material node"]
  n0 -->|calls| n1
  n1 -->|feeds| n2
  n4 -->|configures| n3
  n5 -->|feeds| n3
  n3 -->|feeds| n12
  n0 -->|calls| n12
  n2 -->|configures| n6
  n6 -->|calls| n7
  n7 -->|calls| n8
  n7 -->|calls| n9
  n9 -->|feeds| n10
  n7 -->|calls| n11
  n6 -->|feeds| n3
```

- **CLI entry**: loads .ptex and exports (`parse_args.gd`)
- **Loader**: builds node tree from JSON (`addons/material_maker/engine/loader.gd`)
- **Graph generator**: nests nodes, holds current mesh (`addons/material_maker/engine/nodes/gen_graph.gd`)
- **Shader node**: GLSL snippets with placeholders (`addons/material_maker/engine/nodes/gen_shader.gd`)
- **Node library**: noise, pattern, filter maths (`addons/material_maker/nodes/`)
- **Common GLSL**: rand, hsv (`addons/material_maker/shader_functions.tres`)
- **Mesh Map node**: exposes baked maps (`addons/material_maker/engine/nodes/gen_meshmap.gd`)
- **Map generator**: bakes position, normal, AO, curvature (`addons/material_maker/map_generator/map_generator.gd`)
- **Curvature generator**: vertex principal curvatures (`addons/material_maker/map_generator/curvature_generator.gd`)
- **BVH generator**: packs triangles into a texture (`addons/material_maker/map_generator/bvh_generator.gd`)
- **Ray AO shader**: AO, bent normal, thickness (`addons/material_maker/map_generator/ao_fragment.tres`)
- **Seam dilation**: fills outside UV islands (`addons/material_maker/map_generator/dilate_compute.tres`)
- **Material node**: renders maps and templates per target (`addons/material_maker/engine/nodes/gen_material.gd`)

## What we took from it

### Mesh-map nodes get no mesh from the command line

The --export-material argument list has no mesh option, and a mesh-map node only gets a mesh from the window (main_window). Without one, its texture is never built (get_map gives a 1x1 red error image for a missing mesh or missing UVs). So a .ptex that uses Mesh Map curvature, AO or position cannot give real wear from the command line. Derived from the code, not run. [`parse_args.gd:129`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/parse_args.gd#L129)

- Solves: An agent would export edge wear that silently ignores the mesh.
- Check: Export a graph with a Mesh Map AO node by CLI and look for a flat or red channel. Bake mesh maps in Blender instead and feed them as image nodes.

### Cavity and pointiness come from the signs of both principal curvatures

Vertex mean curvature H (edge dihedral angle times half edge length) and Gaussian K (angle deficit) over a third of the triangle areas give k1,k2 = H +/- sqrt(H^2-K). Vertices at one position are welded first. Cavity = -(k1+k2)/2 only where both are &lt;= 0; pointiness = +(k1+k2)/2 only where both are >= 0. Saddles give 0 in both. Units are 1/length with no upper bound, and values exist at vertices only, so a low-poly mesh smears them over whole faces. [`curvature_generator.gd:211`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/curvature_generator.gd#L211)

- Solves: Explains empty or over-strong edge masks from a mesh, and gives the formula for a script.
- Check: Bake a bevelled box and a saddle. Scale the mesh by 10: values drop by 10, so normalise by object size.

### Cavity occlusion from a height map in three steps

Blur the height (Gaussian, sigma given at 2048 px and scaled by size/2048). Take clamp(blurred - height, 0, 1). AO = (1 - that) ^ strength, strength 1.5 by default. The clamp keeps only places lower than their surroundings. The blend mode is named Difference but is a one-sided subtract, so copying 'difference' as an absolute value would darken ridges too. [`blend.mmg:85`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/blend.mmg#L85)

- Solves: A few lines give a believable occlusion or dirt-in-cracks mask with no rays.
- Check: On a brick height map only the mortar lines darken; brick tops stay at 1.

### Slope blur: smear a mask along the downhill direction

At each pixel take the gradient of a height or noise map, normalise it, and average 51 taps of the input along it, one texel apart, to one side only, with Gaussian weight. The sigma is the user sigma (20 in the node) times gradient strength, so flat places are not blurred. [`slope_blur2.mmg:200`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/slope_blur2.mmg#L200)

- Solves: Turns clean shape edges into broken, chipped or drip-like ones; the main wear shaper.
- Check: A square warped by noise gets ragged edges; with a flat height map it is unchanged.

### Tiling noise rule: whole-number cell counts, wrap the cell index

Each noise takes a size in cells (4 by default, 1 to 32, step 1). Lattice values are read at mod(cell + seed offset, size), and each octave doubles size. 'Folds' applies n = abs(2n-1) up to 5 times per octave; octaves are summed with persistence 0.5 and divided by the weight sum. The simplex version doubles coordinates and size to stay periodic. [`fbm2.mmg:25`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/fbm2.mmg#L25)

- Solves: A seamless texture needs no edge fix if every layer follows this rule.
- Check: Run check_texture.py --tile; try size 4.5 and see the seam.

### Mesh maps read only surface 0

Curvature, adjacency, BVH (ray AO, thickness) and the draw pipeline all build from surface 0 of the mesh. A mesh with several material slots gets maps for the first slot only, and the AO rays ignore the other slots as occluders. [`mesh_rendering_pipeline.gd:10`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/mesh_rendering_pipeline.gd#L10)

- Solves: Wrong or blank maps on multi-material props.
- Check: Bake a two-material mesh; the second UV set stays empty. Join materials before baking.

### Ray AO recipe and its defaults

Each texel casts 64 rays, one per GPU pass, into a uniform hemisphere (not cosine weighted). A miss, or a hit beyond max distance, counts 1. A hit counts 1 - cos(angle to normal), so grazing hits occlude little. Passes keep a running mean, then a 7x7 alpha-weighted box blur. Defaults: max distance 128 mesh units (in effect unlimited on a prop in metres), bias 0.005. [`ao_fragment.tres:264`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/ao_fragment.tres#L264)

- Solves: A complete, small AO baker to rebuild as own code; set the distance to the size of the cavities you want.
- Check: Bake a cube on a plane: open faces near 1, the contact dark. Change max distance from 128 to 0.05 and compare.

### GPU ray traversal stops after 256 node steps

The BVH walk loops at most 256 times with a stack of 128 and 8 triangles per leaf. On a dense mesh a ray can run out before it finds its hit and then counts as a miss, so AO is too light and thickness too high. Inferred from the loop bound; not run. [`ao_fragment.tres:99`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/ao_fragment.tres#L99)

- Solves: A home-made or borrowed shader ray tracer fails silently on heavy meshes.
- Check: Return a flag colour when the loop ends by count; or compare with a Cycles bake of the same mesh.

### Thickness is AO cast inward

Thickness reuses the AO pass: max distance is minus the bounding-box diagonal, so the normal flips and rays go inside. The value is hit distance divided by the diagonal; a miss is 1. It is therefore relative to the object size, not metres. [`map_generator.gd:142`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/map_generator.gd#L142)

- Solves: One baker gives both maps; thickness drives back light and fragile-edge wear.
- Check: A thin plate reads near 0, a solid ball much higher.

### Dilate UV islands once, reuse for every map

A seam map stores for each texel the UV of the texel to copy from: a horizontal pass finds the nearest covered texel within size/4 pixels, a vertical pass picks the closest of those in its column. Every mesh map is then remapped through this one texture. Cost is O(size x radius), not radius squared. [`map_generator.gd:117`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/map_generator/map_generator.gd#L117)

- Solves: Stops dark seams when mipmaps blend across UV island borders.
- Check: Render the mesh at a distance; no lines along UV seams. Compare a map before and after outside the islands.

### Warp: move UVs by the height slope

offset = (h(u+e) - h(u-e), h(v+e) - h(v-e)) with e = 0.1, then sample input at uv + amount * offset. The 'distance to top' mode multiplies by 1 - h(uv), so high places stay still. Amounts around 0.1 UV. [`warp.mmg:49`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/warp.mmg#L49)

- Solves: One function breaks straight lines in bricks, streaks and masks, and it tiles if both inputs tile.
- Check: Tile the result 2x2; no seam. Set amount 0 and get the input.

### Tiling Voronoi with true border distance

Jittered points per cell, cell index wrapped by size. Pass 1 (3x3) finds the nearest point. Pass 2 (5x5 around it) takes the minimum of dot((mr+r)/2, normalize(r-mr)), the distance to the bisector. A stretch vector inside the distance gives long cells. It returns centre, centre distance and border distance. [`voronoi2.mmg:53`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/voronoi2.mmg#L53)

- Solves: Cracks of even width, cobbles and flakes; F2-F1 gives uneven crack widths.
- Check: Threshold the border distance: lines of constant width that wrap at the edges.

### Tiling scratch layer in a few lines

Cells of size length: random angle = base + (r - 0.5) x randomness, a cosine bend (waviness), then value = border fade x (1 - x^2) x max(0, 1 - 1000 y^2). Several layers with new offsets are combined by max and doubled. It wraps because each layer is read at fract(uv + offset). [`scratches2.mmg:36`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/scratches2.mmg#L36)

- Solves: A scratch mask that can be written as an own function for roughness.
- Check: Tile 3x3: no seam; scratches end softly, not at cell edges.

### Tiled scatter with no seams

For each pixel loop the neighbour cells within 'overlap', wrap the cell index by the tile count, derive all random values from the wrapped cell position, rotate and scale the local UV, skip samples outside 0..1, and keep the maximum. It also returns the winning instance's position and local UV to colour or vary each copy. [`tiler_advanced.mmg:116`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/tiler_advanced.mmg#L116)

- Solves: Pebbles, rivets, chips and leaves that tile and can be coloured per copy.
- Check: Tile 2x2; copies crossing the border are whole. Lower overlap and see them clipped.

### Normal from height with resolution-free strength

Sobel with weights 1,2,1 times size x amount / 128; Scharr 3,10,3 times size x amount / 512; central difference times size x amount / 64; then 0.5 + 0.5 normalize(g, -1). The size factor keeps the slope the same when the bake resolution changes. [`normal_map2.mmg:231`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/normal_map2.mmg#L231)

- Solves: A normal map that does not flatten or sharpen when you change size.
- Check: Bake at 512 and 2048: same shading. Check the green direction with check_texture.py.

### The curvature preview node measures V with the U position step

mesh_curvature.mmg computes curvature as |normal difference| / |position difference| along U, then along V, but the second position difference repeats the U offset (eps, not eps.yx). Where texel density differs between U and V the V term is wrong. [`mesh_curvature.mmg:155`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/mesh_curvature.mmg#L155)

- Solves: Do not copy the formula as it stands.
- Check: Stretch UVs 4:1 on a cylinder and compare the two axes.

### Horizon AO from height: numbers

8 directions turned by a random angle, 'Steps' samples each with random start. For each sample gamma = angle above the tangent plane; only a new maximum adds sin(gamma) - sin(previous), weighted 1 - (d/radius)^2. AO = (1 - sum/8) ^ (1 + intensity). Graph values: radius 0.1 UV, angle bias 15 degrees, depth scale 0.08, 4 steps, then an edge-keeping denoise. [`hbao.mmg:139`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/hbao.mmg#L139)

- Solves: Better contact shading than blur subtraction when stones have steep sides.
- Check: Compare with the blur method on a pebble height map.

### Value noise here is bimodal, not uniform

Value noise maps each random lattice value p to sin(2 pi (p + offset))/2 + 0.5 (the offset lets it animate). The sine of a uniform number piles up near 0 and 1. A threshold therefore does not cover the share you would guess from it. Computed from the formula. [`fbm2.mmg:27`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/fbm2.mmg#L27)

- Solves: Explains wear coverage that does not match the threshold, and matters when porting.
- Check: Histogram the lattice values: peaks at both ends.

### Brick height and bevel from one rounded-box distance

Each pattern (running bond, herringbone, basket weave, Spanish bond) returns a box per brick. d = rounded box distance minus mortar; height = clamp(-d/bevel, 0, 1). Mortar, round and bevel are fractions of brick height (1/rows). The same box gives a per-brick id for colour. [`bricks2.mmg:36`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/bricks2.mmg#L36)

- Solves: One profile function serves every masonry pattern.
- Check: Bevel 0.001 gives hard bricks; mortar lines keep one width when columns change.

### Triplanar in mesh units from position and normal maps

Sample the texture at p.zy, p.zx and p.xy, weight by |n|^k and divide by the weight sum, k = 32 in the mesh node. p is decoded from the position map with the bounding box, so one tile is one mesh unit. The position map itself is stored 0..1 per axis, so it is stretched if read raw. [`mesh_triplanar.mmg:83`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/mesh_triplanar.mmg#L83)

- Solves: Seamless wear on a mesh with bad UVs.
- Check: On a long box the noise has the same grain on all faces.

### Command-line export ends without a mesh and without an error code

A wrong or missing target is replaced by the most similar profile name, a file that does not load is skipped, and the program ends with a plain quit(). Verify the files yourself: expected names exist, newer than the start, none blank. [`parse_args.gd:96`](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/parse_args.gd#L96)

- Solves: The exit status tells nothing.
- Check: Run check_texture.py on every expected file.

## What nobody has read

- most of the 409 .mmg nodes (SDF 2D/3D, weaves, splines, dirt's five tilers, clouds and directional noise): budget; many repeat one another
- painter tools, window and UI code, parser, renderer and pipeline internals, export templates in material*.mmg: UI or already covered by the kit
- .ptex examples: not in the file map
