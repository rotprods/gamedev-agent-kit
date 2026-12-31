# microsoft/TRELLIS.2

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Useful o-voxel converter and bake recipe; the export path depends on a research-only rasteriser.

| | |
|---|---|
| Repository | [microsoft/TRELLIS.2](https://github.com/microsoft/TRELLIS.2), commit `75fbf01830` |
| Licence | MIT (from the kit, licence file not reopened; export imports nvdiffrast, research-only licence) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 17 %: 178 of 1039 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Picture preprocess"]
  n1["Background remover"]
  n2["Sparse structure flow"]
  n3["Shape latent flow"]
  n4["Material latent flow"]
  n5["Dual grid decoder"]
  n6["Dual grid to mesh"]
  n7["Mesh to dual grid"]
  n8["PBR voxeliser"]
  n9["Hole fill"]
  n10["GLB export"]
  n11["Texturing pipeline"]
  n12["Data toolkit"]
  n1 -->|feeds| n0
  n0 -->|feeds| n2
  n2 -->|feeds| n3
  n3 -->|configures| n4
  n3 -->|feeds| n5
  n5 -->|calls| n6
  n6 -->|feeds| n9
  n4 -->|feeds| n10
  n9 -->|feeds| n10
  n7 -->|feeds| n11
  n11 -->|calls| n4
  n12 -->|calls| n7
  n12 -->|calls| n8
```

- **Picture preprocess**: Alpha or remover, crop, black composite (`trellis2/pipelines/trellis2_image_to_3d.py`)
- **Background remover**: BiRefNet wrapper (`trellis2/pipelines/rembg/BiRefNet.py`)
- **Sparse structure flow**: Occupied coarse voxels (`trellis2/pipelines/trellis2_image_to_3d.py`)
- **Shape latent flow**: Cascade 512 then 1024/1536 (`trellis2/pipelines/trellis2_image_to_3d.py`)
- **Material latent flow**: PBR latent on the shape voxels (`trellis2/pipelines/trellis2_image_to_3d.py`)
- **Dual grid decoder**: Vertices, edge flags, split weights (`trellis2/models/sc_vaes/fdg_vae.py`)
- **Dual grid to mesh**: Quads from flagged edges (`o-voxel/o_voxel/convert/flexible_dual_grid.py`)
- **Mesh to dual grid**: QEF voxeliser, CPU (`o-voxel/src/convert/flexible_dual_grid.cpp`)
- **PBR voxeliser**: Samples materials into voxels (`o-voxel/src/convert/volumetic_attr.cpp`)
- **Hole fill**: Closes small loops (`trellis2/representations/mesh/base.py`)
- **GLB export**: Remesh, simplify, UV, bake (`o-voxel/o_voxel/postprocess.py`)
- **Texturing pipeline**: Materials for a given mesh (`trellis2/pipelines/trellis2_texturing.py`)
- **Data toolkit**: Dump, voxelise, encode, filter (`data_toolkit/README.md`)

## What we took from it

### Bake textures onto a new mesh by closest point

Rasterise the new mesh in UV space and interpolate a 3D position for every texel. Move each position to the closest point on the ORIGINAL dense surface (BVH, barycentric weights), then sample the source attributes there. Fill empty texels with Telea inpaint: radius 3 px for base colour, 1 px for metallic, roughness and alpha. Rasterise in blocks of 100,000 faces to save memory. [`postprocess.py:254`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/o_voxel/postprocess.py#L254)

- Solves: After decimation or remeshing the new surface does not lie on the old one. Sampling at the new position picks wrong or empty values.
- Check: Bake a checker colour from a dense mesh to a 20x lighter copy, with and without the projection step. Compare against the dense render.

### Mesh to dual-grid with sharp corners and open borders

Per voxel, add the plane error of each crossing triangle (QEF). Add a line-distance term for border edges (edges used once), and a pull to the mean crossing point, weighted by the crossing count (data tool: face 1.0, border 0.2, regularise 0.01). If the solution leaves the voxel, solve again on its faces, edges and corners and keep the lowest error; do not just clamp. It needs no inside/outside, so open sheets work. [`flexible_dual_grid.cpp:589`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/src/convert/flexible_dual_grid.cpp#L589)

- Solves: Keeps corners and open rims that an SDF with marching cubes rounds off or closes.
- Check: Convert a box and an open sheet at 64 and measure the Hausdorff distance to the source, also at the rim.

### Texture your own mesh, then restore its size

The texturing pipeline recentres the mesh and scales it to 0.99999 of a unit cube, and returns that normalised mesh. It swaps the axes back but never restores centre or scale. [`trellis2_texturing.py:114`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/trellis2/pipelines/trellis2_texturing.py#L114)

- Solves: A part modelled to real size comes back about 1 unit big and moved.
- Check: Save centre and max extent before the run. After it, apply p*extent/0.99999+centre, then compare bounding boxes.

### Texture-only route for a mesh you built

example_texturing.py takes a mesh and a picture. The mesh is encoded as a shape latent, only materials are generated, and they are baked into the mesh's own UVs, or into new ones if it has none. Your topology stays. UVs must not overlap and must lie in 0..1, because the bake is one rasterisation in UV space (our reading). Default texture 2048. [`trellis2_texturing.py:299`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/trellis2/pipelines/trellis2_texturing.py#L299)

- Solves: Lets an agent model exact geometry by script and use the model only for PBR colour.
- Check: Texture a scripted prop; check vertex and face counts are unchanged and UV islands are filled.

### What TRELLIS.2 does to the input picture

Long side shrunk to 1024. If alpha is not all 255 it is trusted. The crop box is the pixels with alpha above 0.8*255, made square with no margin. Colour is multiplied by alpha, so the background becomes black. [`trellis2_image_to_3d.py:152`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/trellis2/pipelines/trellis2_image_to_3d.py#L152)

- Solves: Faint hair, glass or thin tips below 80 % alpha do not count for the box and can be cut off. A dark object on the black composite loses its outline.
- Check: Write the same preprocessing in 10 lines of PIL, save the result and look at it before spending GPU time.

### Unwelded meshes read as all border

Border edges are found by vertex index: an edge counted once is a border. A mesh with vertices split at UV seams or hard edges therefore gets a border term along every seam. The data tools import with merge_vertices=True, but the texturing pipeline takes the trimesh object as it is (process=False). [`flexible_dual_grid.cpp:541`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/src/convert/flexible_dual_grid.cpp#L541)

- Solves: Split vertices pull dual vertices to seams and change the encoded shape. The effect on output was not run.
- Check: Count edges used once before and after merging by position. A closed model must give 0.

### Network-free dual grid always splits quads on one diagonal

When split_weight is None, the extractor compares two diagonals. The first 'alignment' uses one triangle twice, and the second uses a triangle with two equal corners, so it is 0. Split 1 wins for every non-flat quad: 10,000 of 10,000 random quads in our own numeric check of the index lists. The C++ helper quad_to_2tri compares the two diagonals correctly. [`flexible_dual_grid.py:254`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/o_voxel/convert/flexible_dual_grid.py#L254)

- Solves: The documented minimum-angle split does nothing on the o-voxel round trip used without a network, so curved areas can show a sawtooth.
- Check: Extract with split_weight=None and count which diagonal each quad got. Fix: take the two real triangles of each split (columns 0-2 and 3-5).

### Cascade can lower the resolution on its own

In cascade mode the token count is checked against max_num_tokens (49,152). While it is over, the resolution drops by 128 (1536, 1408, ... 1024). At 1024 it stops even if still over. Only a print tells you. [`trellis2_image_to_3d.py:335`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/trellis2/pipelines/trellis2_image_to_3d.py#L335)

- Solves: A '1536' run can silently be 1152 or 1024, and detail tests between seeds then compare different things.
- Check: Read the log line or the returned res, and store it beside the asset.

### Background remover runs remote model code

The BiRefNet wrapper loads with trust_remote_code=True, so Python from the model repository runs on your machine. This wrapper passes no revision. [`BiRefNet.py:11`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/trellis2/pipelines/rembg/BiRefNet.py#L11)

- Solves: The usual 'safe licence' replacement is still unpinned code.
- Check: Grep the pipeline for trust_remote_code; pin a revision and read the files.

### Remeshed export is single sided

to_glb sets doubleSided to True only when remesh is False. The example and the web app both use remesh=True. [`postprocess.py:303`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/o_voxel/postprocess.py#L303)

- Solves: Cloth, leaves and other open sheets can vanish from one side in the engine if the remesh left them single.
- Check: Orbit the GLB with back-face culling on. Set the material double sided for sheets.

### Export remesh settings differ from the function defaults

to_glb defaults are remesh=False, band 1 voxel, project 0.9. The example and app use remesh=True, band 1, project 0 (no snap back to the source surface). UV charts use a cone half angle of 90 degrees, 1 global pass and 0 refine passes. The holes pass closes loops up to perimeter 0.03 of a unit cube. [`postprocess.py:27`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/o-voxel/o_voxel/postprocess.py#L27)

- Solves: A script that calls to_glb with defaults gets a different pipeline from the demo. A wide cone gives few big charts and fewer seams.
- Check: Export once with project 0 and once with 0.9 and compare surface distance to the dense mesh.

### Sampler settings of the demo

12 Euler steps for all three stages. Guidance 7.5 / 7.5 / 1.0 (structure, shape, texture), guidance rescale 0.7 / 0.5 / 0, rescale_t 5 / 3 / 3. Time is warped as t' = r*t/(1+(r-1)t). Guidance 1 runs the model once per step instead of twice. [`app.py:542`](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/app.py#L542)

- Solves: Gives a known start point and the cheapest knob for time (steps, guidance interval).
- Check: Change one value with a fixed seed and compare eight grey views.

## What nobody has read

- CuMesh (remesh_narrow_band_dc, simplify, uv_unwrap, fill_holes) and FlexGEMM: separate repositories, not in the maps; whether remeshing at project 0 gives a double shell is open
- trellis2 networks, attention, trainers, renderers: neural or preview code
- o-voxel rasterize, serialize, io, hash; Blender dump and render scripts (mostly): storage and data plumbing
- pipeline.json and weights on Hugging Face: not reachable through the map
