# A rigged character for a game: choose the route, clear the rights, then build

How to get a person into a game: MetaHuman, a parametric head from a photo, a scan, a generated mesh or hand work.
Permissions come first. 

## How far to trust it

Nobody ran any tool named here, and we made no character. Licence files and code were read on 2026-12-31. Epic's
pages, the SMPL licence pages and the scan vendors' pages were **not opened**. What we say about them
comes from search excerpts or from copies, and is marked. Read the current terms yourself. This is not legal
advice. Marks: **read** (seen in a file, listed under Sources), **reported** (its author or a second-hand text says
so), **idea** (our reasoning). Nothing here is **measured**.

## Step 0. Permissions

### A real face

If somebody could recognise the person, no software licence covers you. Before you process any picture, have this in
writing (**idea**):

- [ ] An adult, with the age checked by a human. Dated signature.
- [ ] The named game, media, territory and duration.
- [ ] Which changes are allowed: age, body, clothes, damage. What is forbidden: nudity, politics, crime, gore.
- [ ] A separate yes or no for: voice, each cloud provider by name, face matching, model training, advertising.
- [ ] How to withdraw, what happens to copies already sold, when raw files are deleted.
- [ ] The photographer's or scan operator's permission.

Stop and ask a human for a minor, a celebrity, a dead person or a face found online. Keep the signed form outside the
repository. Beside the asset keep only its record number, the allowed uses and the end date.

An actor's movement or video needs the same record (**idea**).

### Every layer has its own licence

Check five layers for every tool: code, weights, body model, training or capture data, and what you get out.

| Layer | Trap seen |
|---|---|
| Code | MPFB's code is GPL v3, but its bundled assets are CC0 and its authors say its output is unrestricted (**read**) |
| Weights | SAM 3D Body uses its own SAM License, with a trade-control clause that names military and weapons uses (**read**) |
| Body model | SMPL and SMPL-X have their own licences. SMPL-X forbids commercial use without a separate commercial licence (**read**, 2026-12-31) |
| Download at run time | Anny's free install "may download non-commercial only assets when needed" (**read**) |
| Data | UniRig's Rig-XL set is mostly picked from Objaverse, where terms differ per object (**read** for the source) |
| Output | MetaHuman DNA Calibration: its characters may be used only with Unreal products (**read**) |

## Decide first

| Your case | Route | What you get | Permission |
|---|---|---|---|
| Unreal, speaking face close to the camera | MetaHuman | Finished face rig, hair, clothes, LODs | Unreal EULA |
| Invented person, any engine | MPFB (MakeHuman for Blender) | Editable rigged human | Bundled assets CC0 (**read**); check the licence of every extra asset pack |
| Your own parametric pipeline | GNM, MHR or Anny | Known topology, shape controls; no finished game character | Apache-2.0 (**read**); Anny has the trap above |
| Consenting adult, medium distance, quick | Photohuman, one photo, then cleanup | GLB with body, hair, 52 face shapes | MIT code, Apache-2.0 model, the person |
| Exact likeness, close camera | Own scan, wrapped to clean topology | True depth and skin | The person, the scan operator |
| Realistic skin, identity does not matter | Stock head scan, wrapped | Detail maps | Vendor licence |
| A mesh from an image generator, or your own sculpt without a rig | UniRig, or rig by hand | Skeleton and skin weights only | Code MIT, except its folder `src/model/michelangelo/`, which is GPL-3.0 (**read**); weights and training data not checked; plus the rights of the image |
| Stylised hero | Sculpt by hand | Exactly your design | Yours |

Choose the engine first. A generated mesh is a poor start for a talking face; a parametric fit keeps one topology, so
rigs and shapes carry over (**idea**).

## What each engine takes

Unreal runs MetaHuman natively and imports FBX or glTF. Unity takes FBX, and GLB through an importer package. Godot and
Three.js take GLB. Outside Unreal, plan to rebuild skin, eye and hair materials. This paragraph is **idea**, not checked
against engine documents. Photohuman's author reports its GLB tried in Blender 4.5, Godot 4.3 and Three.js, not in
Unity or Unreal (**read**).

### MetaHuman outside Unreal: reported as allowed since Unreal 5.6

Since Unreal 5.6 the licence of the engine covers MetaHuman, and exported characters may be used in games made with Unity or
Godot (**reported**: [CG Channel](https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/),
[Digital Production](https://digitalproduction.com/2025/06/05/metahumans-graduate-ready-for-unity-godot-and-the-fab-cash-register/);
[Epic's page](https://www.unrealengine.com/eula/mhc) could not be opened here). Older answers in forums say the opposite. Two
things to check before you ship one:

- which version made the character: each engine version keeps the licence it came with (**reported**);
- whether your company needs paid seats. A copy of the Unreal licence dated 10 December 2026 (**read**, a third party's copy)
  asks for them for work on royalty free products by companies with 10 million USD or more of gross revenue in 12 months.

OpenRigLogic, Epic's library that evaluates the face rig, is MIT (**read**). That licence covers the code, not a
character. Use its `5.8` branch; `main` is experimental (**read**).

For Blender, the Character DNA add-on (GPL v3) lists MetaHumans from Unreal 5.6 to 5.9, on Blender 5.2 and 5.3
(**read**). Do not use Epic's older `MetaHuman-DNA-Calibration` for a game in another engine (table above).

## Order of work

Each step fixes the reference for the next. Going back costs the UVs, bakes and shapes.

| # | Step | Do | Check that can fail |
|---|---|---|---|
| 1 | Lock the source | Record model, commit, licence date, consent number | Another person can trace the asset back |
| 2 | Scale and pose | Real units, A or T pose, apply transforms | Height within 1 cm of the plan |
| 3 | Topology | One final topology per cast. Loops round lids, lips, shoulders, elbows, knees | A donor blink and a 90 degree elbow look right |
| 4 | UV | Seams where nobody looks, even texel density | A checker map shows no stretch or overlap |
| 5 | Textures | Remove photo light from the colour; rebuild eyes, teeth, mouth | Turn the lamp: no shadow stays on the skin |
| 6 | Skeleton | Use the engine's humanoid names. Add fingers if missing | Retarget three test clips with no flipped knee |
| 7 | Skin weights | Start automatic, then paint shoulders, hips, wrists | Crouch, arms up, twist: no collapse or holes |
| 8 | Face shapes | 52 ARKit names if you use face capture; sculpt corrections | Blink, "o", smile plus open jaw, at 50% and 100% |
| 9 | Hair | Cards by default; strands only for close PC shots | No bald gap from top, side and back; no flicker |
| 10 | Levels of detail | Reduce after the rig works. Keep silhouette, lids, lips | Same expressions side by side at each level |
| 11 | Export | GLB or FBX; keep licence notices in the file | Reimport in an empty project: bones, shapes, scale |
| 12 | Cost | Put the largest cast on screen on the target device | Frame time and video memory inside budget |

### Notes per route

**Photohuman** (**read** in its README). The export is one GLB of about 20 to 30 MB with 54 joints, 30 in the fingers,
and 52 ARKit face shapes. It stands in a T pose with no animations. There is no skin under the clothes, so choose them
before you export. A lot of hair means up to 450,000 triangles. The `eyeLook` shapes move only lids: drive the
`LeftEye` and `RightEye` joints too. `eyeLookInLeft` is the left eye looking to its right. Brown and dark skin can come out too light, and older jaws too young. Fix the base
colour and compare with the person in neutral light. To score a likeness, see [likeness and soft parts](likeness-and-soft-parts.md).

- Photo: the original file, front view, soft light, neutral mouth, eyes open, forehead clear (**idea**). Take side
  photos for your own check: one front photo does not fix depth.

**GNM** (**read**). A head of 17,821 vertices with 253 identity components and a small rig for neck, head and eyes. It
needs Python 3.12 or newer. It is a model, not a character: add body, maps, hair and face shapes, or let Photohuman do
it.

**MHR** (**read**). Full body with 45 identity, 72 expression parameters and 7 levels of detail. Assets download
separately. **ICT-FaceKit** (MIT, **read**) is a head of 26,719 vertices with 100 identity modes and ARKit-style shape
names with `_L` and `_R`; rename them and join split pairs for ARKit tools. It makes a good wrap target.

**MPFB** needs Blender 4.2 or newer (**read**). To build, dress and export with it by script, see [clothes and rigs](clothes-and-rigs.md).

**Scan.** Never ship the raw scan. Wrap your topology onto it, exclude hair, eyes and inner mouth from the fit, then
bake normals and displacement (**idea**). Record a neutral face and separate expressions, or everybody inherits the
donor's smile. Stock vendors differ: one sells a commercial licence per project and forbids sharing the files; another
allows games but not easy extraction, which a web build makes hard (**reported**, pages not opened). Ask each vendor to
confirm in writing that a model release exists.

**Generated or sculpted mesh with UniRig** (**read**). It predicts a skeleton and skin weights, not face shapes. It
needs an NVIDIA GPU; the README states at least 8 GB of video memory for generation. The inference script reduces the
mesh to 50,000 faces for prediction, and a separate merge script puts the result on your file. The published checkpoint
was trained on Articulation-XL2.0; the full model of the paper (Rig-XL) is listed as not released. Read the terms of
the weights and of that dataset before you sell the result. For the mesh itself, see [from a generated mesh to a game asset](ai-meshes.md):
some generator licences exclude whole countries.

## Numbers to start with

| Item | Value | Mark and source |
|---|---|---|
| MetaHuman head vertices, LOD 0 to 5 | 24,000, 12,000, 6,000, 2,500, 1,300, 560 | **reported**, Epic's LOD page |
| MetaHuman head joints, LOD 0 to 5 | 713, 529, 397, 283, 84, 70 | **reported**, same |
| MetaHuman head blendshapes | 669 at LOD 0, none below | **reported**, same |
| MetaHuman best level on phones | LOD 3, hair cards, 2048 px | **reported**, same |
| Close PC character after cleanup | 60,000 to 100,000 triangles, 2048 px | **idea** |
| Web or third-person lead | 25,000 to 50,000 triangles, 1024 to 2048 px | **idea** |
| Background person | 5,000 to 15,000 triangles, 512 to 1024 px | **idea** |

Plan a scene, not a character: one speaker at full detail, others two or more levels down (**idea**).

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Neutral face looks angry or amused | Expression kept from the photo | Reset brows and mouth before adding shapes |
| Front is right, side is wrong | One view gives no depth | Correct with a profile photo |
| Same shadow under every lamp | Light left in the colour map | Remove it before painting repairs |
| Eyes stare while the face moves | Only lid shapes move | Drive the eye joints |
| Lids cut through the eye | Eyeball placed after the lid shapes | Fit the ball first, then redo the shapes |
| Smile with open jaw breaks | Corrective shapes lost in baking | Add combination shapes |

## How to check it

Do this in the engine, in neutral light, at the real camera distance.

1. Still: front, three quarter, side. Neutral face shows no mood.
2. Face: blink, "p b m" closed lips, wide open mouth, gaze left and right with both eyes on one point.
3. Body: walk, crouch, both arms up, twist, sit.
4. Every level of detail, then the full cast, with frame time and memory written down.
5. Rights file: source, commit, licence and its date, attributions owed, consent number.

## Not done

- No tool was installed or run. No export, import, render or frame rate.
- Epic's, SMPL's and the scan vendors' pages were not opened. SMPL, SMPL-X and AMASS terms need your own reading.
- Weight and dataset licences on model hosting sites were not opened.
- Image and performer rights by country.

## Sources

Read 2026-12-31, at the commit shown, with the licence named in its own file.

- Apache-2.0: [google/GNM](https://github.com/google/GNM) `aa3c115`,
  [facebookresearch/MHR](https://github.com/facebookresearch/MHR) `f03a9bf`,
  [naver/anny](https://github.com/naver/anny) `8f35dc2`
- MIT: [super3/photohuman](https://github.com/super3/photohuman) `34cb7cf` (data: CREDITS.md in its docs folder),
  [VAST-AI-Research/UniRig](https://github.com/VAST-AI-Research/UniRig) `6793c66` (one folder is GPL-3.0),
  [ICT-VGL/ICT-FaceKit](https://github.com/ICT-VGL/ICT-FaceKit) `da5f95a`,
  [EpicGames/OpenRigLogic](https://github.com/EpicGames/OpenRigLogic) `994deb4`
- [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2) `894957c`: GPL v3 code, CC0 assets
- [facebookresearch/sam-3d-body](https://github.com/facebookresearch/sam-3d-body) `b5c765a`: SAM License
- [poly-hammer/character-dna-addon](https://github.com/poly-hammer/character-dna-addon) `4f58e7e`: GPL v3
- [EpicGames/MetaHuman-DNA-Calibration](https://github.com/EpicGames/MetaHuman-DNA-Calibration) `8297ff1`: own licence
- [Third party copy of the Unreal EULA](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/public/licenses/Unreal-Engine.txt)

Not opened: `unrealengine.com/eula/unreal`, MetaHuman pages on `dev.epicgames.com`,
`smpl-x.is.tue.mpg.de/modellicense.html`, scan vendors' terms.
