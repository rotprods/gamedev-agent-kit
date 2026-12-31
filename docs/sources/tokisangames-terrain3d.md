# TokisanGames/Terrain3D

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Working MIT clipmap terrain; code and documents give exact numbers. Link the add-on for Godot; learn the method elsewhere.

| | |
|---|---|
| Repository | [TokisanGames/Terrain3D](https://github.com/TokisanGames/Terrain3D), commit `2d1bf6272a` |
| Licence | MIT |
| Verdict | **adopt**: use it |
| Read | 24 %: 474 of 1962 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Terrain3DData"]
  n1["Terrain3DRegion"]
  n2["Importer"]
  n3["Clipmap mesher"]
  n4["Material"]
  n5["Main shader"]
  n6["Autoshader"]
  n7["Displacement buffer"]
  n8["Assets"]
  n9["Channel packer"]
  n10["Map sampler"]
  n11["Collision"]
  n12["Instancer"]
  n13["Particle grass"]
  n2 -->|feeds| n0
  n1 -->|feeds| n0
  n0 -->|streams| n5
  n3 -->|draws| n5
  n4 -->|configures| n5
  n6 -->|configures| n5
  n9 -->|feeds| n8
  n8 -->|feeds| n5
  n0 -->|feeds| n10
  n10 -->|feeds| n11
  n10 -->|feeds| n12
  n7 -->|feeds| n5
  n0 -->|streams| n13
```

- **Terrain3DData**: holds sparse regions, builds texture arrays and region map (`src/terrain_3d_data.cpp`)
- **Terrain3DRegion**: height, control, colour images and instances; one file each (`src/terrain_3d_region.cpp`)
- **Importer**: loads EXR or R16 and slices into regions (`project/addons/terrain_3d/tools/importer.gd`)
- **Clipmap mesher**: builds and snaps the LOD rings (`src/terrain_3d_mesher.cpp`)
- **Material**: assembles shader from inserts and sets uniforms (`src/terrain_3d_material.cpp`)
- **Main shader**: heights, normals, control decode, height blend (`src/shaders/main.glsl`)
- **Autoshader**: slope and height rule (`src/shaders/auto_shader.glsl`)
- **Displacement buffer**: 2D pass writing offsets near the camera (`src/shaders/displacement_buffer.glsl`)
- **Assets**: packs textures into arrays and lists meshes (`src/terrain_3d_assets.cpp`)
- **Channel packer**: packs albedo+height and normal+roughness (`project/addons/terrain_3d/menu/channel_packer.gd`)
- **Map sampler**: CPU height, normal and minimum queries (`src/map_sampler.cpp`)
- **Collision**: pool of heightfield shapes (`src/terrain_3d_collision.cpp`)
- **Instancer**: MultiMesh per cell and LOD (`src/terrain_3d_instancer.cpp`)
- **Particle grass**: GPU scatter from the maps (`project/addons/terrain_3d/extras/particle_example/particles.gdshader`)

## What we took from it

### Clipmap built from a few flat grids

Make flat grid meshes once and move them with the camera. LOD0 is 16 tiles of N x N quads (N = 48 by default) plus 2-unit trim strips. Each outer LOD is 12 tiles, 2+2 fill strips and 2+2 edge strips. LOD i has scale 2^i x spacing and snaps to a grid of 2^(i+1) x spacing. Which side the edge strips go on is chosen from the offset against the next LOD's grid (2^(i+2) x spacing). Default is 7 LODs. Heights are read in the vertex shader. [`terrain_3d_mesher.cpp:336`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_mesher.cpp#L336)

- Solves: A large terrain with fixed vertex count and no mesh streaming.
- Check: Wireframe view while moving: no gaps, ring centre follows the camera in 2-unit steps.

### Geomorph between clipmap rings

Per vertex, d = Chebyshev distance to the target divided by the ring scale. morph = smoothstep(0, 1, (d - N - 4) / (N - 4)). The vertex slides in XZ onto the coarser ring's vertex by morph, and its height is a lerp of the texel at the start and end positions. LOD0 also morphs from a one-diagonal grid to the alternating diagonals used by outer rings. [`main.glsl:199`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L199)

- Solves: Removes popping and cracks at ring borders.
- Check: Walk slowly over a ridge in wireframe; vertices near a ring edge must land exactly on the next ring's vertices.

### Autoshader rule: slope and height in one line

overlay_weight = clamp(2*slope*(n.y - 1) + 1 - height_reduction*0.01*y, 0, 1). Defaults: slope 1, height_reduction 0.1, base id 0 (the cliff texture), overlay id 1 (flat ground). With the defaults, flat ground at y = 0 is all overlay and it is all base once n.y &lt;= 0.5 (60 degrees). It applies where the auto bit is set and everywhere outside regions. The CPU query for the texture under a point repeats the same formula. [`auto_shader.glsl:17`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/auto_shader.glsl#L17)

- Solves: Terrain textures itself from shape; only exceptions are painted.
- Check: Ramp of known angles; at y = 0 and slope 1 the blend is 0.5 at n.y = 0.75.

### Detiling seed per control point, not per pixel

Random UV turn and shift come from hash(floor(vertex_position * uv_scale + 0.5)), with the vertex position, not the pixel position. Each of the 4 corner points samples with its own turn and they are blended by the same height weights, so there is no hard cell edge. The derivatives and the normal map XZ are turned back by the same angle plus the painted angle. Turn amplitude is random(-1..1) x detile x 2 pi. [`main.glsl:322`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L322)

- Solves: Breaks repetition with no extra lookup and no visible cell borders.
- Check: Set detiling high on a striped texture; look for straight seams and wrong-lit bumps.

### Normals must be straight before turning or detiling

A photo normal map whose average is tilted shows a reflective checkerboard once tiles are turned. Measure the mean normal of the texture. If dot(mean, +Z) &lt; 0.999, rotate every normal by the matrix that takes the mean to +Z, renormalise, and repeat up to 3 more times. [`channel_packer.gd:433`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/project/addons/terrain_3d/menu/channel_packer.gd#L433)

- Solves: Removes checkerboard shine from detiled ground.
- Check: Script: mean of decoded normal map; flag if z of the unit mean &lt; 0.999.

### Store AO in the length of the normal

Pack time: m = sqrt(AO)*0.5 + 0.5, and every decoded normal vector is multiplied by m (in 0..1 texel form: c*m + (1-m)*0.5). Shader: ao = length(n)*2 - 1, then ao*ao recovers AO, then n is normalised. The square root and the half range keep low AO from destroying normal precision. The shader also pushes AO toward 1 by height squared, so raised stones stay lit. [`terrain_3d_util.cpp:455`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_util.cpp#L455)

- Solves: Albedo, height, normal, roughness and AO fit in two textures.
- Check: Pack a known AO gradient, decode in a script, compare.

### Set the AABB of GPU-displaced terrain yourself

Meshes moved in the vertex shader keep a flat bounding box, so they are culled wrongly. Terrain3D sets each clipmap mesh AABB from the data's min and max height plus a cull margin, and updates it when heights change. Shader-made background noise is not in that range and needs an extra margin. [`terrain_3d_mesher.cpp:469`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_mesher.cpp#L469)

- Solves: Terrain pieces vanish as the camera turns.
- Check: Sculpt a tall peak and look so that only the peak is on screen.

### Control point to 32-bit layout

One uint32 per vertex: base id bits 27-31, overlay id 22-26, blend 14-21, angle 10-13 (16 steps of 22.5 degrees), scale 7-9 (8 steps), hole bit 2, navigation bit 1, autoshader bit 0. It is stored in a 32-bit float image by reinterpreting the bits. Any tool that resizes, filters, converts or compresses that image as colour destroys it. [`controlmap_format.md:10`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/doc/docs/controlmap_format.md#L10)

- Solves: Exact recipe for writing a control map from a script or generator.
- Check: Encode, save as EXR, reload, decode: every field must match bit for bit.

### Hidden x0.5 on texture UV scale

Code 0 of the 3-bit paint scale decodes to 0.5, not 1. UV = world metres x 0.5 (at 0% paint scale) x the asset's uv_scale (default 0.1). So one texture tile is 2 / uv_scale metres: 20 m at the default, about 51 pixels per metre for a 1024 texture. The paint options -60% to +80% map to multipliers 0.8 down to 0.1. The lightweight shader writes the 0.5 as a constant. [`main.glsl:35`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L35)

- Solves: Textures look stretched or blurred and texel density sums come out double.
- Check: Use a 1 m grid texture and measure one tile on flat ground.

### Make a height map from albedo when there is none

Take luminance 0.299R + 0.587G + 0.114B, stretch min..max to 0..1, shape with 0.5 - sin(asin(1 - 2*l)/3) (the inverse of smoothstep, which spreads the mid tones). The packer then blurs by resizing to 1/4 and back with cubic filtering. Target for authored height maps: centred on 0.5, extremes near 0 and 1. [`terrain_3d_util.cpp:496`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_util.cpp#L496)

- Solves: Height blending needs a height map that many texture sets lack.
- Check: Histogram of the result spans 0..1; blend borders follow stones. Wrong for textures where dark is not low.

### Upper layer settles by the lower layer's normal

When two layers are blended at a point, the overlay's height term is multiplied by clamp(world_normal.y, 0, 1), where world_normal is the base layer's detail normal put on the terrain normal. So the overlay sits on the upward faces of the base texture's bumps first. [`main.glsl:395`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L395)

- Solves: Snow, moss or sand lands on tops of stones, not on their sides.
- Check: Blend a smooth white layer over rock and turn the factor off and on.

### Per-pixel terrain normals from the height map

No normal map is stored. At each of the 4 corner points n = normalize(h - h_east, spacing, h - h_south) from texelFetch heights (8 heights in all), then the 4 normals are blended bilinearly. The document puts the saving at 3 to 4 MB of VRAM per 1024 region. Use texelFetch, not filtered sampling, or region borders show seams. [`main.glsl:476`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L476)

- Solves: Distant clipmap rings have few vertices but keep full lighting detail.
- Check: Compare lighting at far LODs with vertex normals on and off; look along region borders.

### Bilinear height query is not the triangle surface

The CPU height query interpolates the four corners bilinearly, while the near mesh and the heightfield collision are two triangles per cell. Inside a cell they differ by up to |h00 + h11 - h10 - h01| / 4 (worked out, not measured). Objects placed with the query can float or sink on twisted cells. [`map_sampler.cpp:161`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/map_sampler.cpp#L161)

- Solves: Props and scattered grass not quite touching the ground.
- Check: Script: for each cell compute that value; place items by ray cast where it exceeds the tolerance.

### Dynamic collision: a small pool of heightfield tiles

Collision exists only near the target: square heightfield shapes of 16 cells (range 8-64) inside a radius of 64 (range 16-256). Shapes are reused: keep those still in the circle, rebuild the rest only when the target crosses a 16-cell grid line. Holes are NaN heights. Each shape is turned 90 degrees and its data indexed to match, so the physics triangle diagonals match the drawn mesh. [`terrain_3d_collision.cpp:39`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_collision.cpp#L39)

- Solves: Full-terrain collision costs start-up time and memory.
- Check: Show collision shapes and overlay wireframe; diagonals must match. Time the update.

### Import check for real height data

Use 16 or 32 bit (8 bit terraces; Godot reads 16-bit PNG as 8). EXR holds real metres; R16/raw holds 0..65535 with no size or range inside, so write min, max and size in the file name (size is guessed square if not given). Ratio of metres per pixel to metres of height must be kept: a 20 m DEM needs upsampling, vertex spacing 20, or heights x 1/20. The importer warns when the whole height range is under 2 m, the sign of a 0..1 file. [`terrain_3d_data.cpp:1107`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_data.cpp#L1107)

- Solves: Terrain imports flat, spiky or terraced.
- Check: Script: bit depth, min, max, percentage of nodata, range > 2.

### NaN and -inf survive import at scale 1, offset 0

The importer replaces invalid heights only inside the loop that applies scale and offset, and that loop runs only if scale != 1 or offset != 0. A GeoTIFF with -inf sea (the guide hit this) then gives holes that cannot be painted over. Clamp nodata to a real value before import. [`terrain_3d_data.cpp:1016`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_data.cpp#L1016)

- Solves: Survey data has nodata that becomes broken terrain.
- Check: Script: count non-finite pixels in the EXR before import; it must be 0.

### All textures in an array must match

All albedo textures need one size, one format and one mipmap setting; so do all normal textures (the two groups may differ). On a mismatch the build stops and the terrain shows white. Packing: albedo+height in one, normal(OpenGL, AO in length)+roughness in the other; import VRAM compressed, mipmaps on, Normal Map disabled. [`terrain_3d_assets.cpp:227`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_assets.cpp#L227)

- Solves: The most common texture failure.
- Check: Script over the texture folder: width, height, format, mip flag per group.

### Instances in 32 m cells with shared LOD bounds

A MultiMesh is culled as one object, so instances are split into 32 x 32 m cells, one MultiMesh per cell, mesh and LOD, switched by visibility range. All LOD nodes of a cell get the LOD0 AABB so that the distance test is the same and no gap opens at a switch. A shadow impostor draws the near LOD without shadows plus a low LOD shadows-only that reuses the same MultiMesh. Upload the whole buffer in one call and cache count and AABB instead of reading them back. [`terrain_3d_instancer.cpp:279`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_instancer.cpp#L279)

- Solves: Culling, LOD and cheap shadows for hundreds of thousands of instances.
- Check: Fly past a LOD boundary and watch for holes; count draw calls per cell.

### GPU grass grid that does not swim

A grid of 9 x 9 particle emitters, each a 32 m cell with 0.5 m spacing, follows the camera in 1 m steps. Node positions are rounded to the instance spacing, all emitters use one seed, and the random offset is a hash of the world position, so a blade keeps its place. The shader reads height, control and colour maps, rejects by slope (n.y &lt; 0.87 with 0.15 dither), hole, texture and distance by writing NaN, and widens clumps up to 4x with distance. [`terrain_3D_particles.gd:213`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/project/addons/terrain_3d/extras/particle_example/terrain_3D_particles.gd#L213)

- Solves: Endless ground cover with no stored transforms.
- Check: Walk back and forth: the same tufts must stay in the same places.

### Occluder baked from the minimum height

For occlusion and far meshes, each coarse vertex takes the lowest height in a (2^LOD)^2 window, and any hole in it makes the vertex a hole. The occluder then never sticks out above the drawn terrain at any LOD. LOD4 is the default. [`map_sampler.cpp:196`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/map_sampler.cpp#L196)

- Solves: A sampled occluder hides things that should be visible behind a ridge.
- Check: Draw occluder and terrain together; no occluder pixel may be in front.

### Moving terrain mesh makes temporal effects flicker

A clipmap moves every few steps, so the engine writes motion vectors for ground that did not move. With TAA, FSR or motion blur, textures flicker. Fix: teleport the instances (no previous transform). Terrain3D needs Godot 4.5+ and v1.0.2+ for this. [`terrain_3d_mesher.cpp:397`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_mesher.cpp#L397)

- Solves: Shimmer that looks like a texture aliasing fault.
- Check: Toggle TAA while walking.

### Autoshaded points ignore painted angle and scale

For an auto vertex the shader replaces the whole control word with base, overlay and blend, so painted angle and scale become 0. The editor also refuses to paint them while the auto bit is set. The painting guide in the same commit says you can paint angle and scale on top of the autoshader: the code says no. [`auto_shader.glsl:26`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/auto_shader.glsl#L26)

- Solves: Painting has no visible effect and looks like a bug.
- Check: Paint angle on an autoshaded area, then on a manual one.

### Terrain3D skips 4-point blending only at 16 vertices per pixel

The shader does the 4-corner blend while log2(metres per pixel x vertex density) &lt; 4, so it drops to one control point only when a pixel covers 16 vertices or more. Its comment and design page say the switch is at about one pixel per grid cell (mip 0). Past the switch it does 2 to 4 material samples instead of up to 16. [`main.glsl:462`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/shaders/main.glsl#L462)

- Solves: Cost estimates from the document are too low at middle distance.
- Check: Show bilerp as a colour and measure where it turns off.

### Exported R16 range always includes zero

R16 export scales with the terrain-wide min and max. That range is reset to (0, 0) and then widened by each region, so terrain entirely above 0 is exported with min = 0. Reimport with the range the console printed, not with the image's own min and max. [`terrain_3d_data.cpp:920`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d_data.cpp#L920)

- Solves: Round trip through an image editor shifts or rescales the land.
- Check: Export, reimport with printed range, diff heights.

### Ray march on the terrain data has fixed 1 m steps

The CPU ray mode steps one world unit, at most 4000 times, and returns a max vector on a miss. Thin ridges can be stepped over and long rays miss silently. The other mode renders one pixel of depth and answers one frame late. [`terrain_3d.cpp:984`](https://github.com/TokisanGames/Terrain3D/blob/2d1bf6272afee3fc11f05051eb8289544d6cf922/src/terrain_3d.cpp#L984)

- Solves: Picking and line of sight wrong at distance.
- Check: Cast a grazing ray over a knife ridge.

## What nobody has read

- src/terrain_3d_editor.cpp (most), overlays/debug/editor shaders, editor UI scripts, C# bindings, doc/api: editor tools, UI and generated reference
- src/terrain_3d.cpp, terrain_3d_material.cpp, assets, mesh_asset, texture_asset (large parts): property plumbing; only key functions read
- minimum.gdshader, ocean_shader.gdshader, hex_grid include: budget; ocean is outside this packet
