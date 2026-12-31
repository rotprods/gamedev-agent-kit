# wojtekpil/Godot-Octahedral-Impostors

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Full baker with parallax and shadow card, but Godot 3 only and no mipmaps

| | |
|---|---|
| Repository | [wojtekpil/Godot-Octahedral-Impostors](https://github.com/wojtekpil/Godot-Octahedral-Impostors), commit `706e9a5550` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | all of it: 115 of 114 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Editor plugin"]
  n1["Baker"]
  n2["Multi view scene"]
  n3["Map bakers"]
  n4["Dilation"]
  n5["Exporter"]
  n6["Draw shader"]
  n7["Shadow shader"]
  n8["LOD node"]
  n0 -->|calls| n1
  n1 -->|calls| n3
  n3 -->|configures| n2
  n2 -->|feeds| n4
  n4 -->|feeds| n5
  n5 -->|configures| n6
  n5 -->|configures| n7
  n8 -->|checks| n6
```

- **Editor plugin**: button and batch window (`addons/octahedral_impostors/octahedral_impostor_plugin.gd`)
- **Baker**: runs the map bakers in order (`addons/octahedral_impostors/scripts/baking/baker.gd`)
- **Multi view scene**: N x N rotated copies, one ortho camera (`addons/octahedral_impostors/scripts/baking/scene_bakers/multi_bake_scene.gd`)
- **Map bakers**: albedo, depth, normal, ORM material swaps (`addons/octahedral_impostors/scripts/baking/map_baker.gd`)
- **Dilation**: grows colour outside the alpha mask (`addons/octahedral_impostors/scripts/baking/dilatate_pipeline.gd`)
- **Exporter**: PNG, material, quad and shadow quad (`addons/octahedral_impostors/scripts/baking/exporter.gd`)
- **Draw shader**: view pick, parallax, blend (`addons/octahedral_impostors/materials/shaders/ImpostorShader.shader`)
- **Shadow shader**: one view from the light (`addons/octahedral_impostors/materials/shaders/ImpostorShaderShadows.shader`)
- **LOD node**: swaps mesh and impostor by distance (`addons/octahedral_impostors/scripts/octa_impostor_node.gd`)

## What we took from it

### This Godot plugin is Godot 3 only

Shaders use hint_color, WORLD_MATRIX and CAMERA_MATRIX, and scripts use yield and tool. None of that compiles in Godot 4 (my knowledge of Godot 4 renames). The README says to clone branch v2.0-new-baker. Plugin version 2.0, MIT. [`ImpostorShader.shader:250`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L250)

- Solves: Do not add it to a Godot 4 project expecting it to work.
- Check: Open it in the target editor; read the shader errors.

### One step parallax from a centred depth map

Depth is baked linearly so that 0.5 is the object's centre plane. At draw: read depth at the card UV, shift uv by viewDirInPlane.xy*(0.5-depth)*depth_scale, clamp to 0..1, then map into the atlas cell. Do this for each of the three views (3 depth taps, then 3 albedo and 3 normal). [`ImpostorShader.shader:352`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L352)

- Solves: Less ghosting between neighbouring views.
- Check: Set depth_scale 0 and 1 while orbiting.

### Bake the whole atlas in one render

Scale the object by 1/N, make N x N copies, rotate each as its view sees it, place them on a grid and render once with one orthographic camera sized to the bounding box diagonal. All maps reuse this with a material swap. It costs N^2 copies of the mesh in one draw. [`multi_bake_scene.gd:69`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/scripts/baking/scene_bakers/multi_bake_scene.gd#L69)

- Solves: Fast baking without N^2 camera moves.
- Check: Compare one cell with a single direct render from the same direction.

### Clamp the camera above the horizon for hemi atlases

Before hemi-octahedral encoding set y = max(y, 0.001) and normalise. From below the card then keeps the nearest horizon view instead of folding to a mirrored top view. [`ImpostorShader.shader:54`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L54)

- Solves: Impostors seen from below or on slopes.
- Check: Look up at a tree from a valley.

### Shadow card: separate mesh, one view, pushed away from the light

A second quad casts shadows only. In the shadow pass the camera is the light, so the same view pick turns it to the light. The visible card is pushed half a radius toward the camera and the shadow card half a radius away, to stop self shadowing. It samples one view, and that is the grid floor corner, not the nearest. [`exporter.gd:106`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/scripts/baking/exporter.gd#L106)

- Solves: Flat impostors shadow themselves and cast wrong shapes.
- Check: Low sun: check the lit side has no bands and the ground shadow matches the mesh.

### No mipmaps: every tap is LOD 0

Albedo, normal, ORM and depth are read with textureLod at level 0. Far away, which is where impostors are used, this shimmers. The texture array variant samples with mips but the exporter cannot build arrays. [`ImpostorShader.shader:314`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L314)

- Solves: Sparkling distant forests.
- Check: Slow dolly back and difference frames.

### Atlas channels and resolutions

Recommended: 16x16 views in 2048 px (128 px a view); 12 is the node default. Albedo RGBA full size, depth one channel (R8), normal and ORM at half size when size optimisation is on. Normals store X and Y; Z = sqrt(1-x^2-y^2). Albedo alpha dilation mask is reused for all maps. [`orm_map.gd:21`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/scripts/baking/maps/orm_map.gd#L21)

- Solves: Memory budget for a baked set.
- Check: Add up texture memory in the engine's monitor.

### LOD switch node is a hard swap with no hysteresis

The helper node checks every 0.25 s and shows the mesh under 50 m and the impostor beyond. There is no fade and no hysteresis, so it flickers at the border. [`octa_impostor_node.gd:57`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/scripts/octa_impostor_node.gd#L57)

- Solves: Visible popping.
- Check: Move back and forth across 50 m.

### Virtual plane projection treats the camera as far away

Because the atlas is orthographic, the camera vector in object space is multiplied by 10 before the ray-plane maths. The authors note it is only good in ortho or at distance. Do not use these impostors close up. [`ImpostorShader.shader:254`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L254)

- Solves: Explains distortion near the camera.
- Check: Compare at 2 radii and 20 radii.

### normalmap_depth parameter does nothing

The shader declares normalmap_depth and the README says it changes how light acts on the impostor, but no line reads it. Do not tune it. [`ImpostorShader.shader:19`](https://github.com/wojtekpil/Godot-Octahedral-Impostors/blob/706e9a5550e77844815c8608879514e702d77e84/addons/octahedral_impostors/materials/shaders/ImpostorShader.shader#L19)

- Solves: Wasted tuning time.
- Check: Search the shader for a second use.

## What nobody has read

- scenes, .material bakers, dilation shader inside scene files: skipped by the map as binary or media
