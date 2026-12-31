# wgsxm/PartCrafter

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small useful input rules and part-overlap check; the rest is the network.

| | |
|---|---|
| Repository | [wgsxm/PartCrafter](https://github.com/wgsxm/PartCrafter), commit `3d773bf02f` |
| Licence | MIT file; the transformer file also carries the Tencent Hunyuan DiT licence (from the kit) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 25 %: 80 of 317 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Inference script"]
  n1["Image preparation"]
  n2["Part count and style helpers"]
  n3["DINOv2 encode"]
  n4["Part transformer"]
  n5["Field decoder"]
  n6["Hierarchical marching cubes"]
  n7["Part GLBs and manifest"]
  n8["Data preprocess"]
  n9["Part IoU"]
  n0 -->|calls| n1
  n2 -->|configures| n0
  n1 -->|feeds| n3
  n3 -->|feeds| n4
  n4 -->|feeds| n5
  n5 -->|streams| n6
  n6 -->|feeds| n7
  n8 -->|calls| n9
  n8 -->|calls| n1
```

- **Inference script**: Flags, seed, export (`scripts/inference_partcrafter.py`)
- **Image preparation**: Alpha or remover, white, 10 % pad (`src/utils/image_utils.py`)
- **Part count and style helpers**: Optional calls to Gemini (`src/utils/providers/gemini_provider.py`)
- **DINOv2 encode**: Picture to tokens (`src/pipelines/pipeline_partcrafter.py`)
- **Part transformer**: Local and global attention, part embedding (`src/models/transformers/partcrafter_transformer.py`)
- **Field decoder**: Queries the field per part (`src/models/autoencoders/autoencoder_kl_triposg.py`)
- **Hierarchical marching cubes**: 256 then 512 (`src/utils/inference_utils.py`)
- **Part GLBs and manifest**: One file per part (`scripts/inference_partcrafter.py`)
- **Data preprocess**: Render, points, IoU (`datasets/preprocess/preprocess.py`)
- **Part IoU**: Voxel overlap of pairs (`src/utils/metric_utils.py`)

## What we took from it

### Without --rmbg PartCrafter does no preparation at all

With --rmbg the picture is composited on white, cropped to the object and padded by 10 % of its long side on each side. Without it, Image.open goes straight to the DINOv2 processor: no composite, crop or margin, and alpha is not used by this code. The training pictures went through the white, padded form. An RGBA with real alpha takes a path that never calls the remover. [`inference_partcrafter.py:39`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/scripts/inference_partcrafter.py#L39)

- Solves: The kit now says to drop --rmbg for a clean cut-out, which feeds the model a picture unlike its training data.
- Check: Keep --rmbg and set rmbg_net = None with an RGBA cut-out that has at least 1 % of pixels near 0 and 1 % near 255; or build the white 10 %-padded square yourself. Compare both outputs on one seed.

### Alpha test and crop rules of the cut-out path

Alpha is used only if the first and last of 20 histogram bins each hold at least 1 % of pixels; otherwise it is thrown away and the remover runs. The box is every pixel with alpha > 0, so one stray faint pixel widens it. Padding gives an object that fills 1/1.2 of the square. Without alpha: remover mask, Otsu threshold, blobs under 200 px dropped, then only the largest contour sets the box. [`image_utils.py:32`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/utils/image_utils.py#L32)

- Solves: Tells you how to make a cut-out that is accepted as it is.
- Check: Run the histogram test on your PNG before the run.

### Parts share one frame, so assembly is free

Training normalises the whole object so the longest side is 2, then samples each part without moving it. Decoding uses bounds of ±1.005 for every part. So the part files load into one scene already in place, with no pose step. Parts were shuffled in training: the number in part_00 has no meaning. [`mesh_to_point.py:37`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/datasets/preprocess/mesh_to_point.py#L37)

- Solves: An agent can assemble by import alone, but must name parts by position and size, not by index.
- Check: Import all parts at the origin and compare with object.glb; do not apply per-part recentring.

### Part overlap score to screen a split

Voxelise each part at pitch 2/64 in the normalised frame, fill, and take IoU for every pair. Keep the mean and the max. Training kept objects only with both at or below 0.5 (512 tokens) or 0.2 (1024 tokens). [`metric_utils.py:119`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/utils/metric_utils.py#L119)

- Solves: A cheap script check that finds duplicate or nested parts in any split, generated or hand made.
- Check: Run it on your parts folder; flag any pair above 0.2. Thin open shells fill badly, so look at flagged pairs.

### Coarse to fine field decoding

Query a 256-point-per-side grid, upsample by nearest neighbour, then query only the band near the surface, dilated by a 5-voxel kernel below 512 (3 at or above), at 512. Run Lewiner marching cubes at level 0. The band is |2*sigmoid(x)-1| &lt; 1, which depends on the sigmoid saturating in the float type used. [`inference_utils.py:127`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/utils/inference_utils.py#L127)

- Solves: Makes a dense field affordable without an octree library.
- Check: Print the query count per level and compare with a full dense grid on one shape.

### Every decode error becomes an empty part

Decoding sits in a bare except that sets the mesh to None, and the script writes a one-point mesh. Out of memory and the max_num_expanded_coords limit end there too, with no message. [`pipeline_partcrafter.py:341`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/pipelines/pipeline_partcrafter.py#L341)

- Solves: The cause of a missing part may be memory, not the seed.
- Check: Check triangle counts; log the exception before changing seed or part count.

### Object script and scene script have different defaults

The object script allows 1-16 parts and uses 1024 tokens per part. The scene script allows 1-8 and uses 2048. Both use guidance 7.0, and all parts run as one batch with the picture repeated once per part, so memory grows with the part count. [`inference_partcrafter_scene.py:67`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/scripts/inference_partcrafter_scene.py#L67)

- Solves: Using the wrong token count or script with a checkpoint gives weak output; lowering parts is the first memory knob.
- Check: Read the run's arguments and the checkpoint name (nt1024, nt2048 for the scene model) before blaming the seed.

### Set the query cap yourself when calling the pipeline

The pipeline default for max_num_expanded_coords is 1e8; both scripts pass 1e9. Going over the cap raises inside the decoder, which the pipeline turns into an empty part. [`pipeline_partcrafter.py:193`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/pipelines/pipeline_partcrafter.py#L193)

- Solves: A wrapper that calls the pipeline directly can lose large parts that the script would keep.
- Check: Pass 1e9 as the scripts do, and check for one-point meshes.

### Training data rule for part count

The preprocessor keeps part data only for models with 2 to 16 separate meshes in the file; each mesh in the GLB is one part. [`mesh_to_point.py:33`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/datasets/preprocess/mesh_to_point.py#L33)

- Solves: Tells what a 'part' means here: whatever the asset author split into meshes, not an engineering decomposition.
- Check: Count meshes in your reference GLB.

### Guidance at or below 1 halves the model work

Classifier-free guidance is on only while guidance_scale is above 1; the default is 7.0. When on, each step runs a doubled batch. [`pipeline_partcrafter.py:124`](https://github.com/wgsxm/PartCrafter/blob/3d773bf02fad51c7ab31a5615573fec93b287b30/src/pipelines/pipeline_partcrafter.py#L124)

- Solves: A memory and time knob. The quality cost was not tested, and for a flow model at 7 it is likely large.
- Check: Compare peak memory and output at 1 and 7 on one seed.

## What nobody has read

- train_partcrafter.py, attention_processor.py, transformer body, scheduler: training and network internals
- smoothing.py (beyond the header), render_utils.py, briarmbg.py: no import of smoothing seen by grep in scripts; preview and remover code
