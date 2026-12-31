# Clothes, skin weights and face shapes on a scripted character

For people built in code: body, clothes, hidden skin, bones, cloth motion, export. Route and permission come first:
[game characters](game-characters.md).

**How far to trust it.** We dressed one invented person by our own code (MakeHuman's CC0 body, a blouse, a skirt, a scarf and
shoes) and made it walk. What that showed is marked **tried**. The rest is **read**: seen in the source of
open projects, not run by us. **Author** marks a number its author measured, **computed** our own arithmetic, **idea**
something nobody tried. Constants from humanoit and Photohuman are hand tuned to one
template: expect to retune. MPFB's code is GPL v3, so this page takes method only. Calling it from your scripts inside Blender
is its normal use (idea; not legal advice).

## Decide first

| Question | Why it matters |
|---|---|
| Parametric body, a mesh made by your own code, or a generated mesh? | Steps 1 to 3 need a parametric body. For a generated mesh, start at [AI meshes](ai-meshes.md) |
| Licensed or drafted garments? | Step 3 or step 4 |
| Must cloth swing on its own? | Then add step 8 on top of skin weights |
| Which engine, and does it need A or T pose? | The rest pose must be set before face shapes are loaded |
| Face capture or speech? | Then plan 52 ARKit shapes or visemes, and keep the helper geometry until they are copied |

Short of time: a preset body, licensed garments, one outfit, no cloth simulation, two check poses (arms up, crouch).

## 1. Build the person by script (MPFB)

[MPFB](https://github.com/makehumancommunity/mpfb2) is MakeHuman for Blender.

1. **Import.** An installed extension has a prefixed module name, so `import mpfb.services` fails. Enable the add-on, find the
   module in `sys.modules` whose name ends with `mpfb`, then take each service from its
   `MPFB_CONTEXTUAL_INFORMATION['SERVICES']`.
2. **Keep this build order:** body with macros at scale 0.1 (metres), extra targets, feet back on the ground, rig, eyes and other
   face parts and hair, expressions, body proxy, clothes, skin, eye material. Proxy before clothes, so it gets
   the delete masks. `deserialize_from_dict` does all of it from one dictionary.
3. **Start a preset from the full default dictionary.** Many keys are read without a default. A hand-written one without
   `skin_mhmat` fails.
4. **Set the macros.** All run from 0 to 1, default 0.5.

| Macro | Meaning |
|---|---|
| `gender` | 0 female, 1 male |
| `age` | 0 baby, 0.1875 child, 0.5 young, 0.75 middle age, 1.0 old |
| `height`, `proportions` | 0.49 to 0.51 adds nothing for height. Not centimetres: measure the mesh |
| `muscle`, `weight`, `cupsize`, `firmness` | relative |
| `asian`, `caucasian`, `african` | plain multipliers, **not** rescaled to sum 1. Pass all three, divided by their sum |

Three weights of 1.0 apply about three times the shape.

5. **Check that every part arrived.** A missing asset only logs a warning, and two files with one name resolve by folder or
   by first match. For each part, assert that its child object and `asset_source` match.

## 2. Know the helper geometry

The base mesh has 19,158 vertices. Only indices 0 to 13379 are the visible body. After them sit invisible cages for tongue,
joints, eyes, lashes, teeth, genitals, tights, skirt and hair, hidden by a mask.

- Measure height and bounds on the first 13,380 vertices only.
- **Do every body change and every refit first. Delete helpers last, on a copy.** A vertex bound to a missing one
  is skipped without an error and stays where its file put it. Before a refit, count vertices that point past the
  end of the body: the count must be zero.
- After a macro change call `HumanService.refit`. It refits the assets, then moves the bones to the new joints. Check knees and elbows.
- Fit on the unposed body and let skin weights make the pose. Stored offsets are scaled but never turned with the surface,
  so a sleeve fitted after a pose change drifts off the arm.

## 3. Bind and refit clothes

**MPFB garments (`.mhclo`).** Each garment vertex stores three body vertices, three weights and an offset:

```
p      = w1*v1 + w2*v2 + w3*v3 + offset * size        (per axis)
size   = abs(difference of two named body vertices along that axis) / the number stored for that axis
file offset (x, y up, z)  ->  Blender (x, -z, y)
```

Read `v1..v3` from the body **with morphs applied**. To bind a garment you modelled, give its vertex groups the same names as
body groups. For each garment vertex take the nearest body triangle and its barycentric weights; the offset is the vertex minus
that point (tried: a refit onto the same body moved the blouse 0.14 mm, and on a body 3.5 % taller its middle gap went from 7.0 to
7.2 mm). Then check thin parts (fingers, ears): the last matching step ignores which side a face points to.

**Onto a different body.** [humanoit](https://github.com/azakhary/humanoit) moves cloth by a patch of skin, not one point:

1. Take source skin within `r = 1.4 * d_near + 3 cm` (`d_near` = distance to the nearest skin).
2. Weight each skin vertex by `(1 - (d/r)^2)^2 * area * (s^2 + 0.0001)`. `d` = its distance, `area` = the skin area it stands
   for, `s` = share of skin weights it has in common with the cloth vertex.
3. Find the best rigid turn of the patch from source to target (Horn's quaternion method). Turn the cloth offset from the
   patch centre by it, and add the new patch centre.
4. Down-weight skin more than 6 bones away from the vertex's own joints, so an arm does not drag the shirt.
5. Loose hems have no useful skin. Set `t = smoothstep` from 1 at 10 cm or less from the skin of its own part to 0 at
   about 27 cm, the end of the source's search, and use
   `t * patch result + (1 - t) * mean shift of its joints`.

Then repair, in this order:

- **Cloth that was outside and is now inside:** move the hidden skin that drives the fit, not the cloth, and refit. That keeps
  layers and seams together. It caps the height to regain at 3 mm and the total skin move at 1 cm, in up to 5 rounds.
- **A fold more than 12 mm deep in the skin:** lift the whole patch (4 cm radius) by one offset before moving single
  vertices, or the folds collapse.
- **"Is it inside?"** The sign from the closest face lies near open edges and between limbs. Count a point as buried only if
  rays both ways in depth first hit a face that points outward.

Check: a refit onto the source body moves nothing. On a larger body the skin gap stays close to the old one.

## 4. Or draft the garment from body girths

A shirt that follows the body, as [humanoit](https://github.com/azakhary/humanoit) makes it.

1. **Measure the unposed body.** Girth = perimeter of the convex hull of the vertices within 9 mm of a cut plane.
   Leave the arms out by their weights, or the chest is measured with them.
2. **Draft the torso.** Each panel takes a quarter of the girth plus ease (the extra room a garment has over the body).

| Measure | Rule |
|---|---|
| Collar | smallest of 5 neck slices (20 to 60 % of the way from neck joint to head joint) x 1.04 |
| Chest height | shoulder height minus (0.42 x upper arm girth + 30 mm) |
| Waist, seat | waist at least 0.84 x chest, seat at least the waist |

3. **Solve the sleeve cap.** The cap is the top of the sleeve that joins the armhole. Keep the sleeve width
   fixed and search for the cap height:

```
w      = (upper arm girth + ease) / 2                       half width of the flat sleeve, mm
target = (front half + back half of the armhole seam)/2 + 3   length of half a cap, mm
curve  = an S of two quadratic Beziers from the underarm (0, 0) through about (0.5 w, 0.44 h) to the top (w, h)
h      = bisect 24 times between 30 and 230 mm until length(curve) = target
```

   Half a cap serves the front half of the armhole, its mirror the back half. If the two halves differ, half of the
   difference is left over in each seam (computed). If `target` is outside the lengths at 30 and 230 mm,
   stop with an error.
4. **Mesh each panel.** Ear clip the outline, add a triangular lattice, drop points closer than 0.56 x spacing to the outline,
   flip to Delaunay. Both sides of a seam get `round(longer length / spacing)` stitches by arc length. A panel without holes
   has `2V - 2 - B` triangles (`V` vertices, `B` on the edge). Refuse it otherwise: the outline overlaps or is broken.
5. **Start the drape untangled.** Slice the posed body every 18 mm without the arms, lay the panels on the convex outlines
   of the slices, offset by the layer, then push out to 4 mm clearance. On a solver-only copy of the skin, open 14 mm
   between arm and ribs at the armpit. Carry one "up" direction from chest to cuff, or the sleeve twists at the elbow.

## 5. Hide the skin under clothes, without holes

**Simple and safe (MPFB).** For each face that touches the delete list but has a vertex outside it, drop all of that face's
vertices from the list. The mask shrinks by one ring, so no hole opens at neck or cuff if the list was drawn by hand for that garment. A list made with rays
needs more: hide no vertex within 3 cm of an open edge of the garment (tried: without it, a dark gap showed at the collar).
Keep one mask per garment.

**Posed characters (humanoit).**

1. A vertex may be hidden if a ray from it meets the garment within 6 cm outward or 4 cm inward, the two normals have a dot
   product of at least 0.3, and it is at least 1 cm from uncovered skin. Shoot no inward rays from the face: they leave
   through the mouth and the eyes and meet a scarf or a collar (tried).
2. In every check pose, sample 7 points per body triangle (centre, near each corner, near each edge middle) from 24 views:
   8 azimuths at elevations -25, 0 and 40 degrees.
3. Score area times view cosine: **plus** where hiding opens a hole, **minus** where shown skin draws a patch over the cloth.
4. Show again the vertex with the largest positive gain, and repeat until none is left.

A hidden point is no hole if the garment's inner face is within 4 cm behind it, or shown skin within 1.2 cm.

**Check.** Render the dressed body over a bright colour in each pose, from several sides. Count background pixels inside the
outline, and skin pixels over cloth. [img2threejs](https://github.com/img2threejs/img2threejs) flood fills the background from
the image border; what it cannot reach is a hole. It fails when the largest is over 4 px and holes exceed 0.01 of the figure.
It also fails when the figure was not separated from the background: a gradient once passed as a perfect figure (author).

## 6. Bones and weights

**Sort parts by whether they cross a joint**, not by hard or soft ([img2threejs](https://github.com/img2threejs/img2threejs)):

| Part | Examples | Weights |
|---|---|---|
| Inside one bone's region | watch, cuff, button | 1 on the nearest bone, over any falloff, or a cuff squashes at the wrist |
| Shell across a joint | sleeve, loose cloth 1 to 2 cm off the skin | same function of position as the skin |

Check: sweep the poses; single-bone parts keep their shape.

- **Clothes take their weights from the binding:** for each bone, `sum(w_k * body weight of v_k) / sum(w_k)`. No surface
  transfer is needed, so cloth and body bend alike.
- **A skirt too** (tried): with the weights of the binding no leg came through in a walk; with weights made by height and side, 73 faces
  did. It still parts like trousers in a crouch, so a skirt that must sit needs cloth or its own bones.
- **Weld before weighting.** Open-edge vertices closer than 0.05 mm get the mean weights of their group, or seams crack.
- **No binding: walk through the solid.** Voxelise the mesh, run shortest paths from each bone through solid
  voxels, keep the top 4. The distance then cannot jump from arm to ribs. img2threejs uses `1/d^3`;
  [UniRig](https://github.com/VAST-AI-Research/UniRig) uses `1/(0.5*d + 0.5*d^2)^2` from joints as a prior for its network.
  In one test a far chest vertex took 8.6 % of the arm at power 2, 2.8 % at 3 and 0.9 % at 4 (author). Clamp `d` above zero.
- **Keep hair, decals and panels rigid**, on one bone. A path from the neck runs through the skull, so hair took 8.1 % neck
  weight and stretched (author).
- **Clean noisy weights:** drop weights under 0.03, keep 4, normalise.
- **A vertex with no weight** (outside every envelope) falls to the first bone in Three.js and makes a spike. Count them and
  give each weight 1 on the nearest bone.
- **Overlapping parts** crack at the shoulders, and welding does not help. To each vertex's weights add `w_q * (1 - d/R)^2`
  for every vertex of another part within `R` = 0.006 of body height; keep 4, normalise, write after all reads. Holes fell from
  974 to 287 pixels; dark creases rose 16 % (author).
- **Give joints something to bend:** at least 3 separate edge rings within 0.35 of the bone length around each joint.

## 7. Skin a mesh your own code made (Three.js)

A wrong order looks plausible and deforms wrongly.

1. Create bones parent first, each at `joint - parent joint`. Keep pose pivots at zero.
2. `updateMatrixWorld(true)`, **then** `new Skeleton(bones)`.
3. Bake each mesh's world matrix into its geometry. Put the mesh at identity under the root.
4. `bind(skeleton, new Matrix4())`. Pose only after this. Mark the mesh so that the bake cannot run twice.
5. Set `frustumCulled = false` or update bounds. The bounding sphere is from the rest pose, so a raised limb can make the
   whole mesh vanish at the screen edge.

Check: at rest every vertex matches the unskinned mesh. Turn one bone 90 degrees and compare one vertex with a hand calculation.
For clips: every track must move its bone (a wrong name plays as stillness), and a planted foot slides at most 0.01 of height.

## 8. Let the cloth move: store only its offset from the skinned pose

Skinning alone stays the fallback. Method from [Photohuman](https://github.com/super3/photohuman):
simulate a coarse sheet, and keep for each of its vertices only how far it is from where the skeleton puts it.

```
offset[i] = inverse(R[i]) * (sim[i] - skinned[i])                        kept in the rest pose, metres
drawn[j]  = skinned_render[j] + R[j] * sum over i of (w[j][i] * offset[i])

i = sheet vertex, j = drawn vertex, R = its rotation from skinning, w = binding weight
```

- With a still body the picture equals the resting drape. Sleep the solver after 1.9 s under 0.015 m/s, wake it over
  0.025 m/s, and fade the offsets out over 0.25 s to switch it off.
- **Smooth the sheet's skin weights first** (8 rounds of neighbour averaging, factor 0.6, not near the collar), or the
  armpit shows a jagged edge with the arm up.

**Guards against jumps and tunnelling** (cloth ending on the wrong side of a limb):

| When | Do |
|---|---|
| A limb moves more than 3.5 cm in one solver step | add substeps, up to 10 |
| The body moves more than `max(4 cm, 5 m/s x dt)` in one frame (`dt` in s) | reset to the drape: it was a teleport |
| One frame takes over 0.15 s | fade the offsets out |
| Body shape changes | fade out, rebuild when the body is quiet |

**Two contact planes per cloth vertex, for arm against trunk:** from the nearest body vertex of its own part (arm or trunk)
and of the other part. Update both by walking at most two mesh edges a step, with no new search.

- The other part may push at most 4 mm per step, and never straight against the own plane.
- A vertex deep behind the skin keeps its old contact. A new search walks round to the far side of the arm.

Check: teleport the character, pause, drag a body slider, then raise and lower both arms many times. No sleeve sticks.
To drape once and keep it still, see [likeness and soft parts](likeness-and-soft-parts.md).

## 9. Export face shapes

On a copy, in order:

1. Set the rest pose (for example T) **first**. Applying a pose as rest removes the shape keys of the body.
2. Bake the body shape, then load visemes and the 52 ARKit shapes.
3. Copy them to lashes, teeth, tongue and clothes through the binding: `child delta = w1*d1 + w2*d2 + w3*d3` of the body
   deltas, keeping moves over 0.0001. This needs the helpers.
4. Only now apply masks and subdivision, and delete helpers.
5. Use the `GAMEENGINE` skin and clothes materials (colour with alpha, normal map, one roughness). The richer skins are Blender
   node groups that do not export.

Check after reimport: shape count per mesh, and `jawOpen` and `eyeBlink` present on lashes and teeth where they should be.

## 10. Check the dressed person by number

The kit's
[check_clothes.py](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/make-a-game-person/scripts/check_clothes.py),
of the skill make-a-game-person, reads a `.blend` (with the `bpy` module, or inside Blender):

```
python3 check_clothes.py person.blend --body Body --garment Shirt Trousers --poses poses.json
```

`poses.json` holds degrees about each bone's own axes, from the rest pose:
`{"crouch": {"thigh.L": [90, 0, 0]}, "arms up": {"upper_arm.L": [0, 0, 90]}}`. `--frames` and `--action` check animation.

- It reports skin through cloth, holes where skin was hidden, cloth too far from the body (over 8 cm, or a gap that grows
  by over 5 cm in a pose), bad weights, and leftovers such as visible helper vertices or hidden objects.
- Give a loose garment its own limit: `--max-gap 0.08 Skirt=0.25`. One wide limit for all also passed a cuff pulled 12 cm away (tried).
- Name shoes, hats and stiff scarves after `--rigid`: they follow one bone on purpose.
- **Expect false reports on a real person** (tried): the skin inside a shoe, the neckline, the eye sockets, and thin gaps at the
  waistband. The line `near` counts them by bone. Render each place once. If nothing shows, give its vertex group with
  `--open-group`, or keep the first list and look only at what is new. Our walking person never reached exit code 0.
- Exit code 0 = no fault found, 1 = faults, 2 = it could not check. With no pose given it checks the rest pose only.
- It does not check looks, folds, garment through garment, cloth simulation or the engine's import. Read the full list at the
  top of the file, and still look at renders.

## 11. Import faults

| What you see | Cause and fix |
|---|---|
| Retargeted arms bent and low | MPFB's `game_engine` rig rests with arms lowered and bent. Apply its T pose file first. A pose made for another rig applies nothing, silently |
| Joints fuller in Blender than in engine | Preserve Volume does not travel in FBX or glTF. Judge with it off (idea) |
| A fur or hair shell stays still | Surface Deform does not export. Copy body weights to it and add an Armature modifier. |
| White hair in Godot | colour is in `COLOR_0`: set `vertex_color_use_as_albedo` (seen with Godot 4.7.2) |
| Thin hair cards with masked alpha | start the cutoff at 0.24 for cards, 0.47 for a hair volume, not 0.5 |
| Relief inverted in Unreal | flip the green channel of the normal map; sRGB on for base colour only |
| Fit slightly wrong everywhere | garment made for another body: compare joint positions first (humanoit refuses over 2 mm) |

## Licences

MPFB's bundled assets are CC0, and it claims nothing over your renders and exports. **Community asset packs are not covered.**
MPFB guesses a licence by looking for text in a comment: a correct `AGPL3` line is reported as CC0. Read the raw `# license`
lines of every garment, material and mesh file you use.

## Not done

- Distance limits are the authors' settings. Cloth frame cost is not known.
- Hair, outfit swaps, gathers and pleats: not covered.

[Sources, one by one](../sources/README.md)
