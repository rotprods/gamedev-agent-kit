# makehumancommunity/mpfb2

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Scriptable people with CC0 output; link and call it, do not copy its code.

| | |
|---|---|
| Repository | [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2), commit `894957c400` |
| Licence | GPL-3.0 code; bundled assets CC0 |
| Verdict | **adopt**: use it |
| Read | 7 %: 428 of 6170 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Your script"]
  n1["human_info dict"]
  n2["HumanService"]
  n3["Base mesh + helpers"]
  n4["TargetService"]
  n5["AssetService"]
  n6["Mhclo"]
  n7["ClothesService"]
  n8["Rig + RigService"]
  n9["Skin materials"]
  n10["FaceService"]
  n11["ExportService"]
  n12["Hair cards and bake"]
  n13["RandomizationService"]
  n0 -->|feeds| n1
  n13 -->|feeds| n1
  n1 -->|configures| n2
  n2 -->|calls| n3
  n2 -->|calls| n4
  n4 -->|feeds| n3
  n2 -->|calls| n5
  n5 -->|feeds| n6
  n6 -->|feeds| n7
  n3 -->|feeds| n7
  n2 -->|calls| n8
  n3 -->|feeds| n8
  n8 -->|feeds| n7
  n2 -->|calls| n9
  n10 -->|feeds| n3
  n6 -->|feeds| n10
  n10 -->|feeds| n11
  n11 -->|calls| n3
  n12 -->|draws| n3
```

- **Your script**: calls HumanService in Blender (``)
- **human_info dict**: macros, targets, parts, rig, skin (`src/mpfb/services/humanservice.py`)
- **HumanService**: orchestrates the build (`src/mpfb/services/humanservice.py`)
- **Base mesh + helpers**: 19158-vertex hm08 with joint cubes and cages (`src/mpfb/services/objectservice.py`)
- **TargetService**: macro values to weighted shape keys (`src/mpfb/services/targetservice.py`)
- **AssetService**: finds files by name in data roots (`src/mpfb/services/assetservice.py`)
- **Mhclo**: binding of a child mesh to body vertices (`src/mpfb/entities/clothes/mhclo.py`)
- **ClothesService**: fit, delete masks, weights (`src/mpfb/services/clothesservice.py`)
- **Rig + RigService**: fit skeleton, weights, poses (`src/mpfb/entities/rig.py`)
- **Skin materials**: game, MakeSkin, enhanced, layered (`src/mpfb/entities/material/enhancedskinmaterial.py`)
- **FaceService**: visemes and ARKit keys, interpolation (`src/mpfb/services/faceservice.py`)
- **ExportService**: copy, bake modifiers, remove helpers (`src/mpfb/services/exportservice.py`)
- **Hair cards and bake**: cards from strand clusters, ray-portal bake (`src/mpfb/services/haircardservice.py`)
- **RandomizationService**: seeded characters (`src/mpfb/services/randomizationservice.py`)

## What we took from it

### Scripted build order of a whole person

HumanService builds in this order: create_human(macros, scale=0.1) ; extra targets ; put feet on ground again ; rig ; eyes, lashes, brows, tongue, teeth, hair ; expressions ; body proxy ; clothes ; skin ; eye material. Keep this order: the proxy goes before clothes so each garment's delete mask is copied to it. deserialize_from_dict does it all from one dict. [`humanservice.py:1221`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/humanservice.py#L1221)

- Solves: A script that adds parts in another order gets bad fits or a proxy that shows through clothes.
- Check: Build from a preset, count the child meshes and modifiers against the dict.

### Order for a game export copy

MPFB's export operator does this on a copy: bake the body shape keys ; load face targets (visemes, 52 ARKit) ; interpolate them to lashes, teeth, tongue and clothes through the mhclo binding ; only then apply masks and subdivision and delete helpers. Child shape keys use w1*d1+w2*d2+w3*d3 of the body deltas, and only moves above 0.0001 are kept. Interpolation needs helpers, so it must come before deletion. [`createexportcopy.py:79`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/ui/operations/exportops/operators/createexportcopy.py#L79)

- Solves: Gives a character whose lashes and teeth follow the face in the engine.
- Check: Reimport: child meshes must have jawOpen or eyeBlink keys where they should.

### Importing the services from a script

MPFB 2 is a Blender extension, so its module name has a prefix. Do not write a fixed import path. Find the loaded module in sys.modules whose name ends with 'mpfb', then read MPFB_CONTEXTUAL_INFORMATION['SERVICES'][name]. The add-on must be enabled first, because register() fills that dict. [`__init__.py:50`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/test/tests/__init__.py#L50)

- Solves: Scripts copied from docs that say 'import mpfb.services' fail on an installed extension.
- Check: Run blender --background with a script that prints the package name.

### Macro values and what they mean

Macros are 0 to 1, default 0.5: gender (0 female, 1 male), age, muscle, weight, proportions, height, cupsize, firmness. Age anchors: 0 baby, 0.1875 child, 0.5 young, 0.75 middle age, 1.0 old. Height and proportions add no target in a dead band (height 0.49 to 0.51). Scale 0.1 gives metres. Height is not in centimetres: measure the mesh after building. [`randomizationservice.py:179`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/randomizationservice.py#L179)

- Solves: Without the anchors an agent guesses that age 0.3 is 30 years.
- Check: Build at each anchor and measure height.

### Ancestry weights are not normalised

The three race weights (asian, caucasian, african) are plain multipliers on the race-gender-age targets. The code does not rescale them to sum 1; defaults are 0.33 each. A script that sets all three to 1.0 applies about three times the shape. Divide by the sum before you pass them. A partial race dict is not safe: pass all three keys. [`targetservice.py:1068`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/targetservice.py#L1068)

- Solves: Distorted faces from scripted character mixes.
- Check: Set weights 1,1,1 and compare with 0.33 each.

### Helper geometry layout

The base mesh has 19158 vertices. The visible body is indices 0 to 13379. After it sit invisible helpers: tongue, joint cubes, eyes, eyelashes, teeth, genitals, tights 15328-18001, skirt 18002-18721, hair 18722-19149. A MASK modifier on group 'body' hides them. Garments, lashes, teeth and rig joints are bound to helpers. Code that measures height must use only the first 13380 vertices. [`objectservice.py:927`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/objectservice.py#L927)

- Solves: Scripts that take the whole bounding box or export the raw mesh include a skirt cage and cubes.
- Check: Count vertices; compare bounding boxes with and without the mask.

### Clothes fitting formula (mhclo)

Each garment vertex stores three body vertices, three weights and an offset. New position = w1*v1 + w2*v2 + w3*v3 + offset*size. size per axis = current distance between two named body vertices / the number stored in x_scale, y_scale, z_scale. File offsets are (x, y up, z) and map to Blender (x, -z, y). Body positions are read from a temporary from-mix shape key, so morphs are included. [`clothesservice.py:214`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/clothesservice.py#L214)

- Solves: Lets a script refit any garment or write its own fitter for an engine.
- Check: Refit after a weight change; an exact line (one index) must land on that body vertex.

### Deleting helpers breaks refitting silently

The fitter skips any garment vertex whose body index is beyond the body's vertex count. No error is raised: the vertex stays where the OBJ file put it. After helpers are deleted, many indices are beyond the count, so hair, skirts, lashes and teeth do not move. Finish every macro change and every refit first, delete helpers last and on a copy. [`clothesservice.py:259`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/clothesservice.py#L259)

- Solves: A garment that half follows the body looks like a bad asset, not a script bug.
- Check: Count skipped vertices: index >= len(body vertices) must be zero before refit.

### mhclo parser traps and wrong licence reading

MPFB never reads a licence value. It looks for substrings in the licence comment: 'by' gives CC-BY, the misspelled 'apgl' gives AGPL, anything else stays CC0. So a correct '# license AGPL3' is reported as CC0. Also: delete_verts needs a blank line before it, and '100-150' without spaces is silently dropped. Read the licence line of each third-party asset yourself. [`mhclo.py:92`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/entities/clothes/mhclo.py#L92)

- Solves: An agent that trusts the parsed licence can ship AGPL or non-commercial art.
- Check: Grep the raw '# license' lines of every equipped mhclo, mhmat and obj.

### Missing or duplicate assets fail quietly

Assets are searched by file name in all data roots. With several matches the parent folder name decides, and if none fits the first match is used. A preset asset that is not found only logs a warning and the build goes on. After a build, assert that each named part exists as a child and that its asset_source equals folder/file asked for. [`assetservice.py:521`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/assetservice.py#L521)

- Solves: A headless batch can produce naked or wrongly dressed characters and report success.
- Check: Compare the dict's parts with the asset_source property of each child.

### Applying a T pose as rest destroys shape keys

apply_pose_as_rest_pose bakes all targets on the base mesh, removing its shape keys, and applies the armature modifier on each child. Set the rest pose before you load ARKit or viseme keys, never after. Children that already have shape keys cannot take modifier_apply. [`rigservice.py:146`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/rigservice.py#L146)

- Solves: Losing 52 face shapes at the last step of an export.
- Check: Count shape keys before and after.

### Rig is fitted to the body by joint strategies

A rig file stores, for each bone end, how to find it: CUBE (centre of a joint cube), VERTEX, MEAN of vertices, or XYZ (one vertex per axis), plus a scaled offset and a fallback point. Positions come from the morphed mesh. After any macro change call HumanService.refit: it refits assets first, then the rig. For a new mesh, a bone end within 1 mm of a vertex is taken as exact. [`rig.py:305`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/entities/rig.py#L305)

- Solves: One skeleton definition fits every body; bones stay where the joints are.
- Check: Change height, refit, check knee and elbow bone ends.

### Clothes skin weights from the same binding

No nearest-surface transfer is used. A garment vertex weight for a bone = sum(body weight of v_k * w_k) / sum(w), kept if above 0.001. Optional &lt;asset>.mhw files then replace groups. The toes of a toe rig fold into one toe bone on a rig without toes. [`clothesservice.py:593`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/clothesservice.py#L593)

- Solves: Weights agree with the fit, so clothes and body bend alike.
- Check: Bend a knee with and without the mask.

### Hair bake by ray portal

To turn strand hair into card textures, give the card a Ray Portal material: the ray starts at position + normal*depth and goes along -normal, so the camera bake sees through the card to the strands. Limit reach by mixing hair materials to transparent when Light Path 'Ray Length' exceeds a range, or a temple card captures the far side of the head. A holdout material on the body keeps only hair. [`hairbakeservice.py:95`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/hairbakeservice.py#L95)

- Solves: A way to bake groom to cards inside Blender with correct shading.
- Check: Bake one temple card and look for hair from the other side.

### Hair cards from strand clusters

Group strands by root with k-means (k-means++ start, 12 iterations, seeded). For each cluster take PCA of all its points: largest axis = card length (flip to point root to tip), middle = width, smallest = normal. Size the quad by the projected min and max. U runs across, V along. A ribbon variant averages member strands resampled on 0..1. [`haircardservice.py:1370`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/haircardservice.py#L1370)

- Solves: A short, deterministic way to make hair LODs from curves.
- Check: Cards cover the groom silhouette from front and side.

### Seeded random crowd

RandomizationService.randomize_macro_info_dict(spec, rng) is pure: it returns a macro dict for create_human. Shapes: flat, pyramid, bell (sigma = max deviation/3), peak (Laplace, scale = deviation/4), all clamped. Race is three uniform draws divided by their sum, so about half of results have no race above 0.5 (computed). Use discrete_race for a clear single ancestry. Breast values are random only for female-side, adult-enough characters. [`randomizationservice.py:1230`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/randomizationservice.py#L1230)

- Solves: Repeatable varied casts without the interface.
- Check: Same seed twice gives the same dict.

### Offsets do not turn with the surface

The stored offset is in object axes and is only scaled, never rotated into the triangle's frame. Fitting therefore follows changes of size and shape, but not a surface that has been rotated, such as a body fitted after posing into the rest shape. Fit clothes on the unposed body and let skin weights do the pose. The loose layers with large offsets suffer most. [`mhclo.py:134`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/entities/clothes/mhclo.py#L134)

- Solves: Explains sleeves that drift off the arm after a pose change.
- Check: Raise an arm in the rest mesh, refit, and look at a thick cuff.

### Conservative delete mask under clothes

Garments list body vertices to hide. Before making the mask, MPFB finds every face that touches the list but has a vertex outside it, and removes all of that face's vertices from the list. So the mask shrinks by one ring and no hole opens at the neckline or cuff. Each garment gets its own vertex group 'Delete.&lt;file>' and MASK modifier, so it can be taken off again. [`clothesservice.py:325`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/clothesservice.py#L325)

- Solves: Stops skin poking through without visible gaps.
- Check: Orbit the collar and cuffs with the mask on; toggle one garment's modifier.

### Preset dict needs its keys

deserialize_from_dict reads many keys without a default. _set_skin reads human_info['skin_mhmat'] before it checks that the key exists, so a hand-written dict without it fails. Start from the full default: phenotype, rig, eyes, eyebrows, eyelashes, tongue, teeth, hair, proxy, targets, clothes, skin_mhmat, skin_material_type 'NONE', eyes_material_type. Settings need scale, subdiv_levels, load_clothes, material_instances and the helper flags. [`humanservice.py:965`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/humanservice.py#L965)

- Solves: Saves a debugging loop when an agent writes presets.
- Check: Call with a minimal dict and with the default one.

### The game engine rig rests in an A pose

Rig 'game_engine' uses Unreal-style bone names (clavicle_l, upperarm_l, lowerarm_l, thigh_l). Its shipped T pose turns upperarm Z by 0.559 rad (32 deg), clavicle by 0.262 (15 deg) and lowerarm X by -0.611 (35 deg). So the rest pose has lowered, bent arms. Apply the T pose file when a retargeter expects a T pose. A pose made for another rig applies nothing: missing bones are skipped without error. [`t-pose.json:43`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/data/poses/game_engine_fk/t-pose.json#L43)

- Solves: Retargeted animation shows bent elbows and dropped arms.
- Check: Apply t-pose.json and measure the arm angle.

### Game material versus Blender shaders

For export pass override_skin_model and override_clothes_model 'GAMEENGINE'. That material is only Principled BSDF with diffuse map, its alpha, and normal map (Non-Color). Roughness comes from the mhmat, or 1 - shininess (shininess above 0.92 is treated as 0.3). The enhanced and layered skins are Blender node groups with procedural pores that do not export. [`abstractmaterialwrapper.py:51`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/entities/nodemodel/v2/materials/abstractmaterialwrapper.py#L51)

- Solves: An exported character with the default preset material arrives grey or flat.
- Check: Export glTF and reimport in an empty scene.

### Surface Deform needs rest pose and does not export

A hair or fur shell cut from the body is bound with Surface Deform, which silently refuses to bind while the armature is posed, so set pose_position to REST first and check is_bound. Surface Deform does not export: copy the body's vertex groups to the shell and give it an Armature modifier so engines can skin it. [`haircardservice.py:1605`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/haircardservice.py#L1605)

- Solves: A shell that stays still in the game or never followed the body.
- Check: Check follow.is_bound and pose the rig.

### Binding your own garment to the body

To make an mhclo from a modelled garment, each garment vertex group must have the same name as a body group. Match per vertex: exact if a body vertex is within 0.001; else a 3-vertex group; else the nearest face by median if all its vertices are in the group; else nearest of 20 group faces. The angle test in that last step is not written (angle is always 0), so check thin parts such as fingers and ears for matches on the wrong side. [`vertexmatch.py:345`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/entities/clothes/vertexmatch.py#L345)

- Solves: Lets an agent prepare clothes that then follow every body shape.
- Check: Change weight and height and look for spikes.

### Small blend products are dropped

Each macro blends two anchor targets linearly. Target weight is the product of the component weights (gender, age, muscle, weight, plus one of height, cup/firmness or proportions). Products not above 0.01 are dropped. Some combinations have no file and are excluded (baby proportions, average cup with average firmness). [`targetservice.py:1026`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/targetservice.py#L1026)

- Solves: Explains why a tiny slider change can do nothing and why sums are not exactly 1.
- Check: List $md shape keys and their values after a build.

### Preserve-volume skinning does not leave Blender

If a mesh has the group mhmask-preserve-volume, MPFB adds a second Armature modifier with Preserve Volume (dual quaternion) limited to that group. FBX and glTF carry weights, not Blender modifier settings, and engines skin linearly by default, so joints can look fuller in Blender than in the game (idea, not tested). [`rigservice.py:248`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/services/rigservice.py#L248)

- Solves: Explains candy-wrapper joints that appear only after import.
- Check: Turn the second modifier off before judging deformation.

### Enhanced skin shader numbers

Enhanced SSS skin: roughness 0.45 (0.35 lips, 0.25 nails), coat 0.1 with roughness 0.3, noise-bump pores scale 2500 (1000 on lips), strength 0.2, SSS weight 0.2 times a mask texture, radius R/G/B 1.0/0.2/0.1 times 0.1 for metre scale (x10 per unit step up). The unit switch is read from the basemesh scale_factor, so rescaling the object by hand breaks scattering. [`enhanced_skin.json:63`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/src/mpfb/data/node_trees/enhanced_skin.json#L63)

- Solves: A tested starting point for skin in Cycles/EEVEE.
- Check: Render an ear against a back light.

### Licence of what you make

Code is GPL v3, bundled assets are CC0, and the project states it claims nothing over exports, renders or script output. Community asset packs are not covered by that statement: check each asset. Do not copy MPFB Python into a closed game; calling it from your build scripts inside Blender is how it is meant to be used. [`LICENSE.md:72`](https://github.com/makehumancommunity/mpfb2/blob/894957c40086d0751655c05fd75554014d186503/LICENSE.md#L72)

- Solves: Settles whether characters can be sold.
- Check: Keep a list of equipped assets with their licence lines.

## What nobody has read

- src/mpfb/entities/nodemodel (skin node wrappers), layered skin, MakeSkin: Blender-only shader graphs; large; only settings and entry points read
- rest of src/mpfb/ui, socket import, animationservice, BVH/Mixamo mapping: interface code or MakeHuman live link; animation retarget is a gap
- rig, weight and target data files, base.obj, asset packs: data; several not in the map
- large parts of rig.py, rigservice.py, haircardservice.py, hairbakeservice.py, faceservice.py, randomizationservice.py: read in part for budget
