# From a generated mesh to a game asset

For AI-made meshes, parts, rigs and motion that have to end up in a game.

**How far to trust it.** We ran none of these models. Everything here comes from reading their code and licence files
on 30 and 31 December 2026. Model cards on Hugging Face were **not opened**. Licence notes are not legal advice.

| Mark | Meaning |
|---|---|
| **Read** | we saw it in the source |
| **Reported** | the author or another person says so |
| **Idea** | a starting point that nobody here has tried |

## Decide first

| Job | Model | What comes out | Watch for |
|---|---|---|---|
| One textured prop from one picture | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | GLB with UVs, colour, metallic, roughness | non-commercial parts |
| Object split in parts (wheels, lid) | [PartCrafter](https://github.com/wgsxm/PartCrafter) | 1 to 16 untextured meshes | territory, see below |
| Skeleton and skin weights | [UniRig](https://github.com/VAST-AI-Research/UniRig) | FBX or GLB with rig | weak skinning |
| Human motion from text | [HY-Motion 1.0](https://github.com/Tencent-Hunyuan/HY-Motion-1.0) | body motion | not licensed in the EU, UK or South Korea |
| Part with exact size, or a moving fit | none of these: model it by script | | see [geometry checks](geometry-checks.md) |

Tripo, Meshy and Hunyuan3D were not studied. The clean-up below still applies.

## Licence first

Check code, weights, every dependency (background remover, rasterizer, encoder) and output. **Read** unless marked.

| Item | What we found |
|---|---|
| TRELLIS.2 code and TRELLIS.2-4B | MIT, by the repository |
| `nvdiffrast` | NVIDIA licence: research or evaluation only. The GLB export imports it (`o_voxel/postprocess.py:10`) |
| `nvdiffrec`, branch `renderutils` | the same limit. `setup.sh` installs it for the PBR preview renderer |
| `CuMesh`, `FlexGEMM` (TRELLIS.2 extensions) | MIT |
| DINOv3 (image encoder, gated) | own licence with trade control and ITAR limits. A person accepts it |
| Background remover of TRELLIS.2 | named by `pipeline.json` on Hugging Face, **not opened**. The Mac ports name RMBG-2.0 |
| RMBG-1.4 and RMBG-2.0 | cards **not opened**. Reported as non-commercial: treat them so until you read them |
| BiRefNet (`ZhengPeng7/BiRefNet`) | MIT on GitHub. It is the code default of TRELLIS.2 and the usual replacement |
| PartCrafter `LICENSE` | MIT |
| PartCrafter transformer file | carries the Tencent Hunyuan DiT licence (see below) |
| UniRig code | MIT. `src/model/michelangelo/` inside it is GPL-3.0 |
| HY-Motion | Tencent community licence: code, weights and outputs |

- **PartCrafter is not plainly MIT.** `src/models/transformers/partcrafter_transformer.py` says that parts are copied or
  adapted from HunyuanDiT and prints that licence. Its territory excludes the European Union (clause 1(l)), and clause
  5(c) covers use of outputs outside it. The file came from TripoSG, whose own `LICENSE` is MIT. The two do not agree.
  Ask a lawyer before you ship from it in the EU.
- **The permissive background remover still runs downloaded code.** The BiRefNet wrapper of TRELLIS.2 loads with
  `trust_remote_code=True` and passes no revision (read). Pin a revision and read the files.
- **HY-Motion:** the territory excludes the European Union, the United Kingdom and South Korea (clause 1(l)). Clause 5(c)
  forbids using or showing the works or their outputs outside it. Clause 5(b) forbids using outputs to improve another
  model. Clause 4 asks for a separate licence above a number of monthly users.
- One non-commercial dependency limits the whole run. Replace it, or only evaluate.
- An agent does not accept a gated licence for a person.

## Hardware

| Model | Stated need | On Apple silicon |
|---|---|---|
| TRELLIS.2 | Linux, NVIDIA with 24 GB or more (reported). On an H100: about 3 s at 512³, 17 s at 1024³, 60 s at 1536³ | community ports, below |
| PartCrafter | CUDA with at least 8 GB (reported). The script fixes `device = "cuda"` | pull request 46, open and not merged: 3 parts in 307 s on an M5 Pro with 48 GB (reported) |
| UniRig | CUDA with at least 8 GB (reported), plus `spconv` and `flash_attn` | no path found |
| HY-Motion | 26 GB of GPU memory, 24 GB for Lite (reported) | the README lists macOS; the runtime picks CUDA or CPU (read) |

Mac ports of TRELLIS.2, all reported: [trellis-mac](https://github.com/shivampkumar/trellis-mac) takes about 5 minutes
cold on an M4 Pro with 24 GB at 512, and may leave small holes because it skips one hole filling step.
[trellis-silicon](https://github.com/sanchez-kim/trellis-silicon) takes about 2.4 minutes at 512 and 8 minutes at 1024 on
an M5 with 32 GB, with a peak of 17 to 24 GB. Both download about 15 GB. We did not audit them.

## Order of work

### 0. Before you run anything

1. Get approval to download, install, upload a picture and spend. Use a container or a spare machine.
2. Read the install script. `setup.sh` of TRELLIS.2 calls `sudo apt` and clones extensions, most without a fixed commit
   (read). Pin them and the model revisions.
3. Treat checkpoints as programs. HY-Motion loads with `weights_only=False` (read).
4. `requirements.txt` of HY-Motion adds a second package index (read). Keep secrets off that machine.
5. The UniRig shell scripts build command lines and run them with `eval` (read). Rename inputs to plain letters and digits.
6. In PartCrafter, `--part_suggest` and `--style_transfer` send the picture to Google Gemini. `--num_parts` stays local.

### 1. Input picture

- One whole object, soft light, three-quarter view (**idea**).
- Give a cut-out with real transparency. TRELLIS.2 then skips background removal if the picture is RGBA and its alpha is
  not all 255 (read). It still **loads** the remover at start-up, so replace that entry too.
- TRELLIS.2 shrinks the long side to 1024 px (read).
- Look at what TRELLIS.2 will see before you spend GPU time (read). The crop box holds only pixels with alpha above 80 %,
  made square with no margin, and colour is multiplied by alpha, so the background turns black.
  Faint tips can be cut off and dark objects lose their outline. Try it in PIL.
- PartCrafter downloads and loads RMBG-1.4 at every run, with or without `--rmbg` (read). **Keep `--rmbg`** even for a clean
  cut-out: it is the step that puts the object on white, crops it and adds a 10 % margin on each side, as in training.
  Without the flag the picture goes to the model as it is, and alpha is ignored (read). To avoid RMBG-1.4, in
  `inference_partcrafter.py`, in its folder of scripts, replace lines 98, 101 and 102 with `rmbg_net = None`. Then the cut-out
  must have real alpha: at least 1 % of pixels nearly clear and 1 % nearly solid, or the code wants the remover. Or point
  those lines at another remover.
- The PartCrafter box counts every pixel with alpha above 0, so erase stray faint pixels (read).
- For a character: arms away from the body, legs apart, fingers separate (**idea**). Parts that touch become one surface.

### 2. Generate

**TRELLIS.2** exports with `o_voxel.postprocess.to_glb`:

| Parameter | `example.py` | Web app default (range) |
|---|---|---|
| `decimation_target` | 1,000,000 | 500,000 (100,000 to 1,000,000) |
| `texture_size` | 4096 | 2048 (1024 to 4096) |
| `remesh` | True | True |

Called directly, `to_glb` defaults differ: `remesh=False`, remesh band 1 voxel, projection back to the source 0.9. The
example and web app use `remesh=True` with projection 0 (read). With `remesh=True` the material is **not**
double sided, so cloth and leaves can vanish from one side: orbit with back-face culling on (read).

A run at 1536 can quietly drop as far as 1024 when the shape is over 49,152 tokens. Only a printed line says so (read). Store the returned resolution.

You get a GLB with Y up, UVs, base colour, metallic-roughness (roughness in green, metallic in blue) and vertex normals.
The material is `OPAQUE`. There is **no normal map, occlusion, level of detail, collision or rig** (read). The model is
built to make open surfaces and non-manifold geometry too (reported), so do not expect a closed solid.

**PartCrafter:** `--num_parts` 1 to 16, `--num_tokens` 1024, `--num_inference_steps` 50, `--guidance_scale` 7.0, `--seed`
(read). Ask for as many parts as must move apart. Try three seeds (**idea**). It writes `part_00.glb` and so on,
`object.glb` in random colours and `manifest.json`. The meshes come from marching cubes, with no UVs or textures.
**A part that fails to decode is written as a mesh of one point, without an error** (read). Count the triangles of each.
Out of memory ends the same way: log the exception before you change the seed (read). If you call the
pipeline yourself, pass `max_num_expanded_coords` = 1e9 as the scripts do; its default is 1e8.

- The parts share one frame: load them all at the origin and do not recentre them. Their numbers mean nothing, so name
  them by place and size (read).
- To screen a split, fill voxels (1/64 of the longest side) per part. A pair with intersection over union above 0.2 may be
  duplicate or nested (**idea**, from its training filter).
- The scene script has other defaults than the object script: 1 to 8 parts and 2048 tokens (read). Match it to the checkpoint.

#### Only the texture, on a mesh you built

TRELLIS.2 has `example_texturing.py`: your mesh and a picture go in, only materials are generated, and they are baked into
your UVs, or into new ones if there are none. Your topology stays (read).

- UVs must lie in 0 to 1 and not overlap (our reading of the bake).
- Weld split vertices in a copy first: its converter treats an edge used once as an open border (read; the effect was not run).
- **It returns the mesh centred and scaled into a unit cube** (read). Save centre and largest side first, then apply
  `p_real = p * side / 0.99999 + centre` to every vertex `p`, and compare bounding boxes.

### 3. Clean up, in this order

Keep the export untouched as the detailed source. Work on a copy.

| Step | What to do | Why, or number |
|---|---|---|
| 1. Scale | size in metres, origin at the base, apply transforms | TRELLIS.2 works in a cube of side 1 (read): the size means nothing |
| 2. Loose pieces | delete fragments, keep parts you can name; count on a welded copy | with `remesh=True`, the export does not call its small-piece filter (read) |
| 3. Holes | close them, then recalculate normals | the filling in the code stops at a perimeter of 0.03 units (read) |
| 4. Retopology | decimate a static prop; rebuild loops for anything that bends | small prop 2k-8k triangles, hero prop 15k-40k, character 25k-100k by camera distance (**idea**; see [game characters](game-characters.md)). Far levels and rest pose: [light meshes](light-meshes-from-heavy-ones.md) |
| 5. UV | unwrap the new mesh | the old UVs belong to the old mesh |
| 6. Bake | colour, roughness, metallic, **normal**, occlusion, from source to copy | the export has no normal map |
| 7. Painted light | turn a light round it; shadows that stay are in the colour | repaint or flatten |
| 8. Back and underside | look at them | one picture never showed them |
| 9. Collision | make simple boxes, capsules or convex hulls | never the render mesh (**idea**) |
| 10. Check | run the kit's `check-prop-geometry` | [geometry checks](geometry-checks.md) |

**Counting on a GLB.** glTF splits vertices at UV seams, so raw counts of open or bad edges inflate: 43,462 against 245 on
one generated model, as [img2threejs](https://github.com/img2threejs/img2threejs) reports. Weld by position in a copy and
keep the real UVs. Its limit for a junk island: under 100 vertices and under 0.002 of the largest.

**Baking (step 6).** The new surface does not lie on the old one. For each texel take its 3D point on the light mesh, move it
to the closest point on the dense source, and sample there. TRELLIS.2 does this, then inpaints empty texels: 3 px for colour,
1 px for the other maps (read).

For PartCrafter, also name each part, set its pivot on the hinge or axle, and move it to find overlaps. For glass or
leaves, connect the base colour alpha yourself.

### 4. Skeleton and skin (UniRig)

Inputs: `obj`, `fbx`, `dae`, `glb`, `gltf`, `vrm`. Clean the mesh first: one character, no floor plate.

Before the run (read):

- **Delete `tmp` or use a new file name.** The skeleton script reuses the earlier reading of a file with the same path and name,
  even if only the extension differs. Or pass `--force_override true`.
- **Clear parents, keeping the transform, and apply all transforms.** `merge` applies parent transforms twice, so weights land
  in the wrong place under a rotated or scaled node.
- **Every joint must lie inside the mesh's bounding box**, also the ones you edit. A root on the floor behind the feet can shift
  or shrink the result after `merge`.

```
bash launch/inference/generate_skeleton.sh --input model.glb --output skel.fbx --seed 12345
# look at the skeleton and repair it
bash launch/inference/generate_skin.sh --input skel.fbx --output skin.fbx
bash launch/inference/merge.sh --source skin.fbx --target model.glb --output rigged.glb
```

1. Check the skeleton: a chain for every limb, tail and wing; left and right alike; joints inside the body. Try other seeds.
2. Repair it **before** skinning. A bad skeleton degrades the skin (reported).
3. The public checkpoint is trained on Articulation-XL2.0, not on the data of the paper's main results (reported).
4. The network sees the mesh cut to 50,000 faces (read). `merge` copies weights to your mesh from the **nearest point**,
   at most 4 bones per vertex (read). Fingers, thighs, and an arm against the body can take each other's weights.
5. FBX from `merge` has leaf bones (`add_leaf_bones=True`, read). Delete them, or export GLB.
6. By default the bones are `bone_0`, `bone_1`... For a humanoid, set `assign_cls: vroid` in
   `configs/system/ar_inference_articulationxl.yaml` to ask for a VRoid skeleton with `J_Bip_*` names. Names are given by
   order, not place: assert that the head is above the chest and each hand beyond its lower arm. Still map them,
   and set the rest pose before you retarget.
7. `merge` also tries mirrored orientations. On a near-symmetric body check that left bones are on the character's left.
8. Skin inference samples faces by area squared, so after decimation thin parts such as fingers may get few points (from the
   code). Check them.
9. Pose test (**idea**): arms up, elbows and knees at 120 degrees, head turned 60, a deep crouch. Look for tears, twisted
   wrists and vertices left behind. For weights without a network, seams and clothes, see
[clothes and rigs](clothes-and-rigs.md).

### 5. Motion (HY-Motion, only where its licence applies)

English prompts under 60 words. No animals, several people, objects, seamless loops or in-place clips (reported). The code
smooths the first 22 joints and leaves the fingers (read). Then fix the foot contacts, trim, make the loop and take out
root motion if the game moves the character. The body model has terms of its own, which we did not check.

### 6. Export

- TRELLIS.2 writes WebP textures in its examples (`extension_webp=True`). Set `False` if your engine cannot read them.
- Unreal works in centimetres: check the size next to a 1 m cube. Unity packs smoothness, not roughness: convert the map.
- Save the picture, seed, settings, model revisions and licence list beside the asset.

## When it looks wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| A part is missing or empty | decode failed or out of memory, one-point mesh written | read the log, then new seed or part count |
| Textured mesh comes back about 1 unit big and moved | the texturing route normalises it | restore side and centre |
| New skeleton fits the old mesh | cached reading in `tmp` | delete it |
| Editor crawls | raw marching cubes or a 1M export | decimate and bake |
| Flat, plastic surface | no normal map | bake it from the source |
| Black or missing textures | WebP in the GLB | export PNG |
| Skin follows the wrong bone | nearest-point weight transfer | pose limbs apart, paint weights |
| Out of memory | resolution | TRELLIS.2 at 512; fewer parts |

## How to check it

- Every model and dependency of the run is listed with a licence that you opened.
- Triangles and texture size are inside a budget written before you started.
- Eight views in grey clay, then a moving light.
- In the engine: size, up axis, materials, collision, and the pose test for characters.

## Not done

- No model was run. Times and memory are the authors'.
- Model cards, `pipeline.json` and weight licences on Hugging Face were not opened.
- Training data rights were not studied. Engine import notes come from general practice.
- SkinTokens, a newer UniRig-family model for better skinning, was not studied.

## Sources

[Sources, one by one](../sources/README.md) has more on each.

| Source | Commit read | Licence file |
|---|---|---|
| [PartCrafter](https://github.com/wgsxm/PartCrafter) | `3d773bf` | MIT, plus the notice above |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | `75fbf01` | MIT |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) | `6793c66` | MIT, with a GPL-3.0 folder |
| [HY-Motion 1.0](https://github.com/Tencent-Hunyuan/HY-Motion-1.0) | `c71ea6c` | Tencent HY-MOTION 1.0 community licence |
| [trellis-mac](https://github.com/shivampkumar/trellis-mac), README only | `d58628f` | README says MIT for the port |
| [trellis-silicon](https://github.com/sanchez-kim/trellis-silicon), README only | `9389829` | not opened |

Also opened on 30 December 2026: the licence files of [nvdiffrast](https://github.com/NVlabs/nvdiffrast),
[nvdiffrec renderutils](https://github.com/JeffreyXiang/nvdiffrec/tree/renderutils), [DINOv3](https://github.com/facebookresearch/dinov3),
[CuMesh](https://github.com/JeffreyXiang/CuMesh), [FlexGEMM](https://github.com/JeffreyXiang/FlexGEMM),
[BiRefNet](https://github.com/ZhengPeng7/BiRefNet) and [TripoSG](https://github.com/VAST-AI-Research/TripoSG).
