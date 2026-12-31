# VAST-AI-Research/UniRig

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Voxel skinning, class naming and several concrete merge traps that change how an agent rigs.

| | |
|---|---|
| Repository | [VAST-AI-Research/UniRig](https://github.com/VAST-AI-Research/UniRig), commit `6793c6640f` |
| Licence | MIT; src/model/michelangelo/ is GPL-3.0 (from the kit) |
| Verdict | **adopt**: use it |
| Read | 25 %: 175 of 700 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Extract"]
  n1["Normalise"]
  n2["Sampler"]
  n3["Shape encoder"]
  n4["Skeleton transformer"]
  n5["Tokenizer"]
  n6["Bone order and names"]
  n7["Voxel skin prior"]
  n8["Skin network"]
  n9["Reskin"]
  n10["FBX exporter"]
  n11["Merge"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n2 -->|feeds| n3
  n3 -->|feeds| n4
  n5 -->|configures| n4
  n6 -->|configures| n5
  n7 -->|feeds| n8
  n2 -->|feeds| n8
  n8 -->|feeds| n9
  n9 -->|feeds| n10
  n10 -->|feeds| n11
```

- **Extract**: bpy import, decimate to 50k faces (`src/data/extract.py`)
- **Normalise**: Box of mesh and joints into [-1,1] (`src/data/augment.py`)
- **Sampler**: Vertices plus surface points (`src/data/sampler.py`)
- **Shape encoder**: Point cloud latent (`src/model/unirig_ar.py`)
- **Skeleton transformer**: Writes bone tokens (`src/model/unirig_ar.py`)
- **Tokenizer**: 256 bins, branch and class tokens (`src/tokenizer/tokenizer_part.py`)
- **Bone order and names**: Class part lists (`src/data/order.py`)
- **Voxel skin prior**: Solid voxels and Dijkstra (`src/data/vertex_group.py`)
- **Skin network**: Attention of points to bones (`src/model/unirig_skin.py`)
- **Reskin**: Median, diffusion, threshold (`src/system/skin.py`)
- **FBX exporter**: Armature and weights (`src/data/exporter.py`)
- **Merge**: Fit orientation, copy weights to the original (`src/inference/merge.py`)

## What we took from it

### Bone names come from a class setting, by position

The shipped inference config forces class articulationxl, so bones come out as bone_0, bone_1... Set assign_cls: vroid and the model is asked for a VRoid skeleton; names are then J_Bip_* (body 22 bones, then hands 30), pasted on by order, not by where the bone is. The tokenizer config says the mixamo class is untrained. [`ar_inference_articulationxl.yaml:13`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/configs/system/ar_inference_articulationxl.yaml#L13)

- Solves: Gives engine-humanoid names for humanoids without hand mapping, which the kit does not mention.
- Check: Set vroid, then assert each named bone's head is where the name says (head above chest, L and R on opposite sides, hand beyond lower arm).

### Skin weights without a network: geodesic voxel binding

Voxelise the mesh solid, build a graph of voxel centres (6 neighbours, cost 3x length), voxels to nearby vertices, mesh edges, and vertex pairs closer than 1e-5 (welds seams). Run Dijkstra from each joint. Weight = 1/(0.5*d + 0.5*d^2)^2, then normalise. Unreached vertices take their 3 nearest joints. UniRig runs it at grid 196 and uses it as the prior of its network. [`vertex_group.py:529`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/data/vertex_group.py#L529)

- Solves: Distance through the body does not jump from an arm to the ribs, unlike nearest-point. It works on meshes with holes.
- Check: Run it on a character with arms near the body and pose-test against Blender heat weights. It starts from joint points, not bone segments: add seed points along long bones (our idea).

### A joint outside the mesh box misaligns merge

Before skinning, the mesh is normalised into [-1,1] using the box of vertices AND joints. merge.py maps back with the box of the target mesh only. If any joint lies outside the mesh box, scale and centre differ. From the code, not run. [`augment.py:586`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/data/augment.py#L586)

- Solves: A repaired skeleton with a root on the floor behind the feet or a long end joint can come back shifted or shrunk.
- Check: Check every joint is inside the mesh bounding box before skinning; after merge compare joint positions with the edited file.

### Parented meshes are transformed twice in weight transfer

For the nearest-point query, merge multiplies the parent chain matrix by each mesh's matrix_world, which already holds the parents. A mesh under a node with rotation or scale (usual in FBX and many GLB files) is queried in the wrong place. [`merge.py:294`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/inference/merge.py#L294)

- Solves: Weights land on wrong bones although the skeleton looks right.
- Check: Before merge, clear parents keeping the transform, apply all transforms, then export. Confirm every mesh has identity world matrix.

### Old extraction is reused for the skeleton step

generate_skeleton.sh runs with force_override false: if tmp/&lt;input path without extension>/raw_data.npz exists, the mesh is not read again. The skin script forces it. Two inputs that differ only in extension share that folder. [`generate_skeleton.sh:5`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/launch/inference/generate_skeleton.sh#L5)

- Solves: After cleaning a mesh under the same name, you get a skeleton for the old mesh.
- Check: Delete tmp, pass --force_override true, or give each version a new file name.

### Solid voxels from six depth renders

Render the mesh double sided with orthographic cameras along the six axis directions. On each axis a voxel is inside if it lies between the front and back depth. Keep it if at least 2 of the 3 axes agree. An Open3D fallback does the same 2-of-3 vote on occupied spans. [`vertex_group.py:380`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/data/vertex_group.py#L380)

- Solves: Fills non-watertight generated meshes without winding numbers or flood fill that leaks through holes.
- Check: Voxelise a sphere with a hole and a U shape; the hole must stay filled and most of the U gap empty.

### Orientation search also accepts mirror images

merge.py tries all 6 axis orders with all 8 sign sets, 48 transforms, and keeps the lowest mean nearest distance on a random 16,384 point sample. Half are mirrors, despite the comment. On a near-symmetric character sampling noise can pick a mirror, which would swap left and right names. From the code, not run. [`merge.py:172`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/inference/merge.py#L172)

- Solves: Retargeting then drives the wrong side.
- Check: After merge assert that Left bones are on the character's left side. In your own matcher allow only determinant +1.

### Skin clean-up after prediction

Network weights are multiplied by (voxel prior, children added to parents) cubed and renormalised. On the full mesh each vertex takes the median of its 7 nearest samples, then one diffusion pass along mesh edges from higher to lower weight with exp(-2*length). Weights under 0.03 are zeroed, then top 4 and renormalise. [`skin.py:256`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/system/skin.py#L256)

- Solves: A ready recipe for cleaning any noisy automatic weights.
- Check: Compare bone count per vertex and a pose test before and after.

### Surface sampling weighted by area squared

UniRig's own sampler picks faces with the squared length of the cross product, with no square root, so the chance grows with area squared. Skin inference uses 32,768 points, of which 8,192 are vertices. [`sampler.py:174`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/data/sampler.py#L174)

- Solves: After decimation, large flat faces take most surface samples and fingers or thin parts get few. The effect on results was not run.
- Check: Sample a mesh with one big and many small faces and compare counts with area. Fix: take the square root.

### Canonical bone order

Depth-first from the root; children of a joint sorted by head height first (world z), then x, then y. Parents always come before children. [`extract.py:137`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/src/data/extract.py#L137)

- Solves: A stable order makes skeletons comparable and diffable between runs and files.
- Check: Export the same rig twice with shuffled bones and compare the ordered lists.

### Generation settings for the skeleton

Beam 15 with sampling, temperature 1.5, top_k 5, top_p 0.95, repetition penalty 3.0, at most 2048 tokens. Coordinates are 256 bins over [-1,1], and a grammar filter allows only valid next tokens. [`ar_inference_articulationxl.yaml:11`](https://github.com/VAST-AI-Research/UniRig/blob/6793c6640ff01c8fb389f3993434124bb43d2933/configs/system/ar_inference_articulationxl.yaml#L11)

- Solves: Lower temperature or more seeds are the knobs when a limb is missing; bins limit joint accuracy to about 1/256 of the box.
- Check: Run several seeds and count chains per limb.

## What nobody has read

- src/model/pointcept, src/model/michelangelo: network backbones (michelangelo is GPL-3.0)
- augment.py beyond affine, asset.py, spec.py, system/ar.py writer, training configs: training and plumbing
