# duolahypercho/earthonline: plants, animals and car meshes

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong methods with numbers; code is tied to its own data and names.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code; assembly foliage under Unreal EULA; data and assets under other terms (none of the EULA folder read) |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 506 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Animal builder"]
  n1["Animal runner"]
  n2["Vehicle LODs"]
  n3["Wear masks"]
  n4["Crush fit"]
  n5["Dent cages"]
  n6["Leaf generator"]
  n7["Twig cards"]
  n8["Survey forms"]
  n9["Tree sizes"]
  n10["Leaf colours"]
  n11["Shade factor"]
  n12["Path-traced truth"]
  n13["Skin projection"]
  n14["Strand groom"]
  n0 -->|feeds| n1
  n9 -->|feeds| n8
  n8 -->|feeds| n11
  n11 -->|checks| n8
  n12 -->|checks| n8
  n4 -->|configures| n5
  n3 -->|feeds| n2
  n6 -->|feeds| n7
```

- **Animal builder**: Retopologises scanned animals, rigs, bakes, LODs (`scripts/assets/animals/build-animals-v1.py`)
- **Animal runner**: Checks GLB contract, restores AI label, rebuild compare (`scripts/assets/animals/run-animals-v1.py`)
- **Vehicle LODs**: Per-part budgets, far wheels, plates (`scripts/assets/enhance-vehicles/build_lods.py`)
- **Wear masks**: Bakes AO, cavity, edge, dirt (`scripts/assets/enhance-vehicles/bake_masks.py`)
- **Crush fit**: Campbell A and B from NHTSA tests (`scripts/assets/enhance-vehicles/fit_crush.py`)
- **Dent cages**: Control points and weights (`scripts/assets/enhance-vehicles/bake_cages.py`)
- **Leaf generator**: Procedural leaf maps with self checks (`scripts/vegetation/leaf-gen.py`)
- **Twig cards**: Bakes spray cards (`scripts/vegetation/bake-twig-cards.py`)
- **Survey forms**: Tree shapes per species from inventory (`scripts/vegetation/build-survey-forms.py`)
- **Tree sizes**: Trunk sizes and allometry (`scripts/world-data/build-sf-tree-sizes.py`)
- **Leaf colours**: Measured spectra to albedo (`scripts/vegetation/build-leaf-colours.py`)
- **Shade factor**: Measures crown fill (`scripts/vegetation/measure-shade-factor.py`)
- **Path-traced truth**: Cycles render of game trees (`scripts/vegetation/arbor-groundtruth.py`)
- **Skin projection**: Scan to base-mesh UVs (`scripts/blender-humans/project_4k_skins.py`)
- **Strand groom**: Generates strands and stubble (`scripts/blender-humans/original_hair.py`)

## What we took from it

### Game mesh from a rigged scan: voxel, decimate, shrinkwrap, then unskin

Scans of millions of triangles tear under plain collapse decimation. Voxel remesh them posed (1.8 mm dog, 1.4 mm pigeon), drop islands under 0.2 % of the largest, decimate, shrinkwrap back to the voxel skin, transfer weights from the nearest face, keep 4 and normalise. Then solve each vertex's blended skin matrix inversely to get the rest mesh, which is exact for the weights it now carries. [`build-animals-v1.py:318`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/build-animals-v1.py#L318)

- Solves: Makes a skinned game mesh from an AI or photo scan and keeps the rig's clips.
- Check: Re-pose the rest mesh with the same pose and compare with the posed remesh.

### Take the surface mirror off measured leaf spectra before using them as albedo

Integrating-sphere leaf reflectance includes the light mirrored by the wax surface. With refractive index 1.425 at 8 degrees that is 0.0307, flat across the visible. Subtract it so the engine's specular does not add it twice; leaf-clip readings get a smaller, measured correction and transmittance is left alone. [`build-leaf-colours.py:37`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/build-leaf-colours.py#L37)

- Solves: Published leaf colours used raw are too pale and grey as diffuse colour.
- Check: Compare albedo with and without 0.0307 per linear channel under your specular.

### Measure how full a crown is against 11,000 photographed trees

Shade factor is foliage and wood pixels over the pixels of the crown outline, gaps under 50 cm closed. McPherson et al. 2018 measured light 0.76, medium 0.83, dense 0.88, all 0.83. The script measures two side views 90 degrees apart at 2 cm per pixel, cutting leaves by their alpha, for each LOD and reports the spread. [`measure-shade-factor.py:12`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/measure-shade-factor.py#L12)

- Solves: An objective target for leaf count, and proof that LODs keep the same density.
- Check: Render two orthographic silhouettes and compute the ratio.

### Remesh a mouth that must open while it is open, but not if the scan is hollow behind it

Remeshing a closed mouth fuses the lips, so the dog is remeshed with the jaw at the widest frame of its bark clip and then unskinned to rest. The pigeon scan is open behind the beak: with the beak open the voxel fill leaked inside and gave 121k triangles in 2908 pieces instead of one 776k skin, so it is remeshed at rest and the beak stretches. [`build-animals-v1.py:102`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/build-animals-v1.py#L102)

- Solves: Fused lips, or a remesh that loses most of the skin.
- Check: Count islands and triangles after the voxel step.

### Make the smallest LOD from a coarse voxel copy

Collapsing the pigeon's LOD0 down to 200 triangles, held by UV seams and thin feather layers, gave a folded shape with no head. A 4 mm voxel copy of LOD0 decimates to a bird with head, tail and legs; UVs and weights are then copied from LOD0. [`build-animals-v1.py:113`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/build-animals-v1.py#L113)

- Solves: Far LODs of creatures lose their silhouette.
- Check: Render the far LOD's outline next to LOD0.

### Transfer UVs island by island, never per corner

For each new face take the UV island of the old face nearest its centre. Then give every corner the UV of the nearest point inside that one island, by barycentric transform. A plain per-corner transfer lets one face span two islands and smears the atlas. [`build-animals-v1.py:447`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/build-animals-v1.py#L447)

- Solves: Seam smears after remeshing a LOD that shares an atlas.
- Check: Draw UV edges; no face may be long across the atlas.

### A re-export through Blender drops the generator's AI label

The source notes that Tripo's terms (section 3.2) forbid removing an output's AI label and that Blender's re-export drops it. The pipeline rewrites asset.generator and asset.extras in the GLB's JSON chunk, re-pads to 4 bytes, leaves the BIN chunk byte for byte, checks that nothing else changed, and fails the build if the label is missing. [`run-animals-v1.py:26`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/run-animals-v1.py#L26)

- Solves: Licence breach without anyone seeing it.
- Check: Read asset.generator and asset.extras of each shipped GLB.

### Decide the budget per named part, then give the body the rest

For LOD1 (cap 22,000) and LOD2 (cap 6,000) each non-body part gets an explicit triangle cap by name (seal 24, diffuser 120, mirror housing 72). The body keeps at least 8,000 (LOD1) or 1,600 (LOD2). If it cannot, shave trim first at 0.6 per step, silhouette parts only after at 0.8. Both tiers are built fresh from LOD0, never LOD2 from LOD1, and a miss raises an error. [`build_lods.py:1453`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/build_lods.py#L1453)

- Solves: One global decimate ratio ruins the panels while trim keeps its triangles.
- Check: Print triangles per part and body after each build.

### Crush stiffness from public NHTSA barrier tests

Campbell's model is force per width = A + B*C. With b0 = 2.5 mph (no permanent crush) and b1 = extra barrier speed per metre of crush, A = m*b0*b1/L and B = m*b1^2/L. b1 solves b0*b1*S1/10 + b1^2*S2/30 + b0^2/2 = V^2/2, with S1 = C1+2(C2..C5)+C6 over six crush depths. A class takes the median b1 and median mass per width; the deepest measured crush caps the dent. [`fit_crush.py:279`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/fit_crush.py#L279)

- Solves: Gives dents real depths per body type from free government data.
- Check: Predict the low-speed test of the same model from the high-speed one.

### Four wear masks baked from the shipped mesh

One 4096 atlas, Cycles CPU, seed 0: R ambient occlusion within 1.0 m including a road plane; G cavity = 1 - AO within 4 cm; B convex edge = angle between the shading normal and a traced 1 cm bevel normal, smoothstep(0.02, 0.25) of 1-cos, times 1-G; A dirt = 0.5*low(1 - smoothstep(0.12, 0.6, height in m)) + 0.3*faces-down + 0.4*cavity + 0.2*(1-AO) + 0.25*faces-up*AO, clamped 0..1 (down = smoothstep(0.15, 0.85, -nz), up = smoothstep(0.55, 0.95, nz)). The traced bevel also works across split vertices and separate parts. [`bake_masks.py:619`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/bake_masks.py#L619)

- Solves: Wear and dirt that sit where they should, without painting.
- Check: Show each channel alone on the model.

### Test atlas overlap yourself and cut folded faces out

Blender's Select Overlap misses folds where two faces share a corner. The script runs exact separating-axis tests on triangle pairs in a 1024 grid, lays each offending face flat as its own island, repacks, up to 8 rounds, and fails if any overlap remains. It uses a 30 degree smart-project limit because 66 folds more islands. [`bake_masks.py:259`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/bake_masks.py#L259)

- Solves: Overlapped texels give wrong bakes.
- Check: Count overlapping pairs after unwrap; must be 0.

### Dent cage: hull points plus interior points

Control points: convex hull without wheels and stand-off parts (mirrors, antenna), Poisson thinned to 0.2 m, plus a 0.3 m grid at least 0.1 m inside. Each vertex follows the 8 nearest with weight ((R-d)/(R*d))^4, R the 9th distance; wheel vertices weight 0. The interior points stop engine bay and lamp parts showing through a dented panel. [`bake_cages.py:206`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/bake_cages.py#L206)

- Solves: Cheap deformation of a many-part car with no rig.
- Check: Zero cage offsets leave every vertex unchanged; weights sum to 65535.

### Path-trace the game's own tree to split asset fault from shader fault

Export the game's tree geometry, leaf material constants, sun and sky, and render them in Cycles. If the path-traced tree reads as a photo the gap is in real-time shading; if it also looks fake the asset is at fault. Sun irradiance is calibrated by rendering with the sun disc on and off, and exposure is pi/E_h so a flat 18 % grey reads 0.18. [`arbor-groundtruth.py:7`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/arbor-groundtruth.py#L7)

- Solves: Stops weeks of shader work on a bad mesh, or the reverse.
- Check: Put the two renders side by side from the same camera.

### Leaf cards look stamped unless every leaf is turned on its own

A crown of sprays baked with leaves flat to the card read as one pattern stamped over a ball. Version 2 rolls each leaf about its midrib up to 55 degrees and tips it out of plane, varies tone +-20 % (was 9 %), yellows one in 7, drops one in 12, and draws cards at 0.7 size so there are twice as many. [`bake-twig-cards.py:61`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/bake-twig-cards.py#L61)

- Solves: Repetition and flat shading on crowns built from a few cards.
- Check: Orbit the crown; leaves should catch light one by one.

### Cup a flat leaf with a membrane solve

Solve lap(h) = -1 inside the leaf outline with h = 0 on the edge, by Jacobi from 32 to 64 to 128 pixels (600 then 300 iterations), normalise to 1. It follows any outline and is steepest at the margin, so normals read as a cupped leaf with the edge curled down. [`leaf-gen.py:527`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/leaf-gen.py#L527)

- Solves: A cheap believable normal shape for any leaf or petal silhouette.
- Check: Light the card at grazing angle; it must not look flat.

### Keep the mean, not the size, of details smaller than a texel

Veins are drawn at least 0.6 px half-width with amplitude min(1, width/drawn), and dots at least 3 px across with intensity times (true/drawn) squared. Lost bump detail goes into roughness: alpha = sqrt(alpha^2 + blurred slope variance). [`leaf-gen.py:3503`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/leaf-gen.py#L3503)

- Solves: Thin lines and dots break up or darken/brighten the texture at distance.
- Check: Compare mean colour and roughness across bake resolutions.

### Keep body height macro fixed and scale each identity uniformly

The six body identities keep MakeHuman's height macro at 0.50, so all limb joints of one shared skeleton stay within 1.5 cm, and real height comes from a uniform scale. Small asymmetry targets (0.04 to 0.06) on eyes, nose or jaw make faces less identical. [`common.py:358`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/common.py#L358)

- Solves: One animation set fits all characters without knee or elbow drift.
- Check: Measure joint offsets between identities after fitting.

### Replace far wheels by generated dished discs

At LOD2 every non-tyre wheel child is removed and a 20-segment dish is built: lip 4 mm in from the outer face, mid dish 28 mm in at 0.72 of the radius, hub 18 mm in at 0.24, spokes by giving every fourth segment the alloy material and the rest dark. The dish depth still catches light. [`build_lods.py:730`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/build_lods.py#L730)

- Solves: Decimated spokes turn into shards; a flat disc looks dead.
- Check: Look at the car at its LOD2 distance in side light.

### Clamp decimated tyres to the LOD0 rolling radius

Measure each corner's largest tyre radius on LOD0 before anything, about the spin axis. After decimation, pull any vertex outside it back onto it. This keeps wheels from growing or sinking below the road, and handles different front and rear sizes. [`build_lods.py:1641`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/build_lods.py#L1641)

- Solves: Far wheels clip into the ground or look bigger.
- Check: No tyre vertex in any LOD is lower than on LOD0.

### Delete thin rib lattices at LOD1 and protect what sits behind a plate

Grille and intake bar lattices break into shards at the LOD cap, so they are removed and the dark housing behind reads as the opening. A ray finds the mesh behind each number plate; it is never dropped, its vertices within 0.28 m are pinned, and the plate is reseated 3.5 to 7.5 mm proud. [`build_lods.py:950`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/build_lods.py#L950)

- Solves: Stray struts at mid distance; floating or buried plates.
- Check: Ray from each plate must hit within 3 to 9 mm.

### The linear crush fit is stiff at low speed

A straight line through the 40 and 56 km/h tests meets zero crush far above 2.5 mph, so with b0 fixed at 2.5 mph a low-speed hit crushes less than the table says. The script reports the two-speed pairs beside the table as a check. Tests are dropped if maximum crush disagrees with how much shorter the car came out. [`fit_crush.py:28`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/enhance-vehicles/fit_crush.py#L28)

- Solves: Keeps fender benders from being tuned on high-speed data alone.
- Check: Compare predicted and measured crush of the low-speed member of each pair.

### Targets for how strongly veins show against the light

The generator measures 95th percentile over median of transmitted luminance on living blade: target 1.15 to 1.4 for thin leaves and at most 1.15 for thick or felted ones. It also checks chroma floor, edge bleed at mip 3 and normal length after mips. [`leaf-gen.py:3738`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/leaf-gen.py#L3738)

- Solves: Gives a number for over- or under-drawn veins in translucency maps.
- Check: Compute p95/median on your thickness or transmission map.

### A wide crown needs more lobes, not the same few

A shape draws a fixed few hundred cards, so on wide crowns the lobes stood apart as separate balls of leaves. The fix: lobe radius at least 0.2 of the crown half-width, enough lobes that their discs total 1.6 times the crown, capped at 40. [`build-survey-forms.py:274`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/build-survey-forms.py#L274)

- Solves: Broccoli-ball trees.
- Check: View from the side; no sky gaps between lobes.

### The city tree list's trunk size is often a placeholder

In the San Francisco list the commonest trunk diameter (3 inches) is a placeholder, not a measurement. Such trees are sized from planting age (young-tree quartiles from the Urban Tree Database), or from the median of measured same-species neighbours within 100 m (at least 3) when planted over 8 years ago. [`build-sf-tree-sizes.py:201`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/world-data/build-sf-tree-sizes.py#L201)

- Solves: Old streets filled with saplings.
- Check: Histogram DBH; a single huge spike is a placeholder.

### Project a head scan onto your own UVs: align landmarks, shrinkwrap, bake

To move a head scan's colour, bump and specular to your own UVs: scale it by head width and nose-to-crown height, move nose tip onto nose tip, shrinkwrap above the target surface at 2 mm, then bake selected-to-active with 20 mm cage and 35 mm ray. The alpha of the bake target gives the covered area. [`project_4k_skins.py:192`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/project_4k_skins.py#L192)

- Solves: Reuses one scan on any base mesh without retopology by hand.
- Check: Coverage mask must fill face, ears and neck.

### A failed-contract GLB stops the build

The animal runner parses each GLB and refuses it unless there is one mesh, one primitive, one material, exactly the expected attributes, at most 256 joints, the same joint order in every LOD, the named clips only in LOD0, only LINEAR or STEP, and no compression extensions. --check rebuilds in a scratch folder and compares bytes. [`run-animals-v1.py:235`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/animals/run-animals-v1.py#L235)

- Solves: Catches silent exporter changes.
- Check: Plant a second material; the build must fail.

### Hold borrowed growth curves to the species' published maximum

When a species has no record, a stand-in curve grows it past its real size (Monterey pine for cypress: 21.9 m tall at 90 cm trunk). Overrides cap height, crown and the crown/height ratio from cited sources, and are kept apart from the matched equations. [`build-sf-tree-sizes.py:153`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/world-data/build-sf-tree-sizes.py#L153)

- Solves: Wrong giants in the skyline.
- Check: List tallest tree per species against a field guide.

### Sample beard fibres by triangle area with density faded by face region

24,000 candidate roots are drawn on head triangles with probability proportional to area, so dense edge loops do not make stripes. Cheek and moustache regions are height and width rules, and the keep probability falls off near each border. Each fibre takes the skin weights of the nearest corner. [`original_hair.py:746`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/original_hair.py#L746)

- Solves: Stubble without a texture, with soft edges.
- Check: Look for stripes along edge loops and a hard beard line.

## What nobody has read

- scripts/blender-humans build_canonical_base.py, project_4k_skins.py, common.py (mostly), build_wardrobe.py, original.py and other original_*; rest of original_hair.py: byte budget; people pipeline is the biggest gap left
- enhance-vehicles enhance_*.py, common_parts.py, treads and wear builders: byte budget
- vegetation build-measured-leaves, build-bark, leaf-atlas, photoreal-export; rest of leaf-gen, build-leaf-colours, build-sf-ground-plants: byte budget
- world-data build-sf-tree-species.py; animals build-crow and sounds: byte budget
