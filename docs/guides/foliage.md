# Trees, grass and plants that hold near and far

Why game plants look fake, what to change first, and how to keep one plant the same plant at every distance. For rock,
water and offline scenes see [natural places](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/natural-places.md).
Far levels of a whole district are in [cities and streets](cities-and-streets.md).

**How far to trust it.** We built and ran none of this: all of it was read. The main source is Earth Online, a city game in
Rust and wgpu: its vegetation plan, which audited its own trees against photographs, and its impostor and lawn code.

| Mark | Meaning |
|---|---|
| **Read** | a rule we saw in source code or an engine's documentation |
| **Reported** | the author of a source says it measured or counted it |
| **Idea** | a target or starting point that nobody has confirmed |
| **Computed** | our arithmetic on a source's numbers |

## Decide first

| Question | Why |
|---|---|
| How close does the camera get? | Inside 20 m you need real leaves. Beyond it, cards are enough |
| Which levels will exist? | Each switch is a place where shape and brightness can jump. Fewer is easier |
| Does the sun move? | Then far pictures must store colour without sunlight |
| Summer only, or seasons? | Seasons change what you bake. Keep leaf and wood coverage apart from the start |
| Frame time for plants? | Write a number in milliseconds before you add trees |

Short of time: do steps 1 to 3 below, then look.

## Find the fault first

Do not start with colour. In the source project, colour and exposure switches moved the vegetation score by at most
0.25 of 5, and its own trees still looked computer made in an offline path tracer: the fault was the shape of the asset
(reported).

| Fault | Number found in that game | In photographs or survey (all reported) |
|---|---|---|
| All trees are one tree | variants differed 8 % in height | one block: 3.2 to 14.9 m high |
| Flat cards on a shell | 45 to 49 % of crown edge pixels are hard steps | 4 to 5 % in path traced trees |
| Flat lit crown | 0.93 stops between sun and shade in a crown | 2.67 stops |
| No shade under crowns | ground under a tree got 97 % of the open sky light | a shaded pavement is about 11 times darker than a sunny one |
| Lawn of one green | 0 % straw, blades 11 to 17 mm wide | 14 to 93 % straw blocks, blades 2 to 5 mm |

Blade width depends on species and mowing. Measure your target lawn from a photo with a ruler in it.

## Order of work

1. Take matched captures of the fixed cameras and note the frame time.
2. Sky light and shadow under crowns. A good tree on badly lit ground still looks false.
3. Far crowns that match near ones.
4. Real sizes, spacing and variety, from a survey if you have one.
5. One good near tree, judged alone.
6. Lawn and ground cover.
7. Wind, then seasons.

## Leaf material

One two-sided leaf model at every distance, grass included: rough dielectric front, diffuse back, light through the
leaf, and one shadow term that knows about it. Two different leaf shaders make the level switch visible (read, plan).

| Value (linear red, green, blue) | Start | Mark |
|---|---|---|
| Green leaf, reflected | 0.07, 0.11, 0.06 | idea: no measurement opened |
| Green leaf, transmitted | 0.03, 0.09, 0.01 | reported by the plan |
| Dry grass, reflected | 0.44, 0.33, 0.22 | reported by the plan |
| Index of refraction; roughness | 1.4 to 1.5; 0.08 to 0.5 by species | idea |

- Light that bounces between leaves returns green: the plan estimates about 25 % extra in green against 8 to 11 % in red
  and blue (idea).
- Store for each leaf group how much sky it sees and how deep it sits in the crown. Carry the same two values into
  cards, far pictures and ground shade. This gives the dark inside and bright top.
- If crowns turn black, fix sky light and transmission before you raise albedo.

## Shape

- Vary height, spread, lean and pruning first. Grow leaves on twigs, not on a crown shell.
- Trunk that swells at the foot, forks, dead stubs, gaps in the crown.
- Bark coordinates in metres along and around the branch, so bark never stretches.
- No leaf without a twig. Join branches into one surface.

## Levels of detail

| Level | Range for a 15 m tree (idea, from the plan) | Content |
|---|---|---|
| Near | 0 to 20 m | real leaf meshes, opaque, no alpha test |
| Shoot cards | to about 70 m | two or three crossed planes per shoot |
| Branch cards | to about 0.1 of screen height (about 155 m) | one card per branch |
| Impostor | to about 3 pixels across | baked from the near tree |
| Canopy surface | beyond | a height surface over the terrain, not trees |

- Near leaf meshes, triangles per leaf: about 30 up to 6 m, 12 from 6 to 12 m, 6 from 12 to 20 m (idea).
- Switch by size on screen, not by distance, with a dithered cross fade. A crown is never half one level.

### Keep the area when you drop leaves

Keep a share `q` of the leaves and scale each one that stays by `1 / sqrt(q)` in width and length. Stop at 1.41 times,
or leaves look like plates (idea, plan).

### Why far crowns go thin, and three fixes

| Cause | Fix |
|---|---|
| Smaller mipmaps lose alpha coverage | For each view and level, scale alpha until the share of texels that pass the test matches level 0 (read) |
| An impostor blends views and then tests the blend at 0.5 | See below |
| Leaves are dropped and the rest do not grow | Keep the area (above) |

The second cause is the subtle one. Where two views disagree, the blended alpha often fails the test, so the outline
erodes. The source plan reports that 41 to 60 % of the outline survived. The code has two answers (read):

- **Default:** the blend weights are squared and normalised, so the nearest view leads the outline. The pixel is still
  one test on the blended alpha.
- **Optional switch, off by default:** test each view alone, then let the pixel pass with a dithered probability equal to
  the weighted share of views that passed. Over an area this keeps the mean coverage of the views. Where all views agree
  there is no noise. It adds no pixel outside every view. It relies on temporal anti-aliasing or distance to hide the
  dither. Nobody showed us a picture of it.

The same mipmap code does more than keep coverage: from level 1 on it pushes coverage up towards 85 % of the crown's
footprint at the smallest level, because a real distant crown reads as solid (read). This is a look choice. Compare it
with your photos.

### Impostor settings that the source runs with (read)

| Setting | Value |
|---|---|
| Views | 8 x 8 over the upper half (hemi-octahedral) |
| Colour and coverage | 64 px a view, premultiplied, mips down to 8 px |
| Normal, depth, leaf or bark | 32 px a view |
| Views blended per pixel | the 3 nearest, each with one parallax step through its depth |
| Alpha test | 0.5, the same value the bake keeps coverage at |
| Padding | sample clamped half a texel inside each view, so neighbours do not bleed |
| Memory | about 0.41 MB a form with BC7 compression; 44.7 MB for 108 forms (reported) |

64 px suits a tree seen from about 200 m: a 10 m tree is then about 58 px high at 1080p with a 50 degree view (our
arithmetic). For a tree the camera approaches or circles, use larger views or switch farther out.

**Check the switch** from eight directions at three heights: covered area within 3 %, lightness within 0.02 in Oklab,
outline overlap at least 0.9 (idea, plan).

### Build an octahedral impostor

Hemi-octahedral: the view directions of the upper half are laid out on a square grid (read,
[octahedral-impostor](https://github.com/agargaro/octahedral-impostor) for Three.js).

```
encode:  p = d / (|d.x| + |d.y| + |d.z|)
         u = (1 + p.x + p.z) / 2        v = (1 + p.z - p.x) / 2
decode:  gx = i / (N - 1)              gy = j / (N - 1)
         x = gx - gy    z = gx + gy - 1    y = 1 - |x| - |z|      then normalise (x, y, z)
blend:   (a, b) = position inside one grid cell, 0 to 1
         corners (0,0), then (1,0) if a > b else (0,1), then (1,1)
         weights min(1-a, 1-b),  |a-b|,  min(a, b)
d = unit direction from object to camera, y up; N = views per side; i, j = view number, 0 to N-1
```

1. Bake colour without light, normal and depth, orthographic, around the bounding sphere. Bake and draw share one function
   for the camera's axes.
2. Clear to transparent black. At draw, divide blended colour by blended alpha (exact only if baked alpha is 0 or 1).
3. Clamp the lookup half a texel inside each view, or leave a margin. Build mipmaps.
4. At draw, take the camera into object space with `inverse(modelMatrix * instanceMatrix * impostorTransform)`.
5. Before encoding set `d.y = max(d.y, 0.001)` and normalise, or a view from below shows a mirrored top view (read,
   [Godot-Octahedral-Impostors](https://github.com/wojtekpil/Godot-Octahedral-Impostors)).
6. Less ghosting: bake depth with 0.5 at the middle plane and shift each view by
   `uv += view_in_plane.xy * (0.5 - depth) * scale` (read, the Godot plugin). The sign depends on your depth direction.
7. Shadow: a second card that only casts, turned to the light and set half a radius away from it (read, the Godot plugin).

**Check:** orbit a card that you moved 50 m away, turned and scaled. With odd `N` look straight down: the Three.js library
can turn the top view 90 degrees (worked out from code). Colour each view differently and look for bleed from 200 m.

The Three.js library (version 0.0.1) has no parallax or depth write. The Godot plugin is for Godot 3, not 4 (our knowledge).

## Trees far away

- **Who gets a card:** decide by size, not by name. Earth Online: any plant still over 8 pixels on screen where its mesh
  stops, with the card's alpha matched to the mesh's coverage per view and mip (read).
- **A wood hides less than it seems** (read, nanolize): a level sight line stops after `1 / (density * width)` m on average
  (trunks per m², trunk width in m): 60 m at 0.048 and 0.35 (computed). Back a shallow wood with something dark.

## Shadow and shade

- Every plant casts at every distance. The plan's near casters are opaque leaf proxies: half the leaves, 4 triangles each
  (idea). Far casters use the impostor's coverage.
- The sun's disc blurs an edge by about 9 mm per metre along the ray (geometry). One fixed blur radius gives hard
  shade at low sun.
- Darken sky light under crowns, not only the sun. A coarse map of crown cover that ground, walls, grass and people read
  does this.
- Let grass take its shadow from the ground at its root. Otherwise blades go black on lit ground.

## Lawn and ground cover

- At 1080p one pixel covers about 1 mm per metre of distance, so a 3 mm blade is thinner than a pixel beyond 3 m. Keep
  true width to about 4 m, then fewer and wider blades, at most about four times (idea).
- The floor shows between blades. The plan calculates about 78 % of pixels 1 m ahead even at 2,000 blades per m². Give
  the floor its own material: thatch, soil, dead blades.
- Clump: shared height, lean and colour per clump, small changes per blade.
- Store the distance to the nearest edge, so growth thins and browns by paths and kerbs.
- Bake the far ground material from the same generator, so near and far agree.

### Thin the blades without popping

From Earth Online's lawn (read): clumps fixed to the world, and a fixed rank per blade, so the same ones leave first.

```
n_d     = N * min(1, (4.5 / d) ^ 1.6)          blades of the clump that live at distance d
grow_i  = clamp(n_d - i - h, 0, 1)             size factor of blade i (this line is ours)
pixel_m = 2 * d * tan(fov_v / 2) / screen_h    size of one pixel at d, m
width   = max(w0 / sqrt(n_d / N), 0.85 * pixel_m)
d = distance, m; N = blades in a full clump; i = rank, 0 to N-1; h = fixed random 0 to 1 per clump
w0 = true width, m; fov_v = vertical view angle; screen_h = screen height, px
```

Computed: `n_d / N` is 40 % at 8 m and 16 % at 14 m, and the width factor 1.6 and 2.5. Widening by the square root does not
give all the area back (40 % of the coverage is left at 14 m, without the pixel floor). So:

- Fade blades out from 14 to 21 m into a ground material with the same colour field.
- Lay a flat thatch layer to 4.5 m, lit at about 0.3 of the blade tops, to fill the dark gaps.
- Take each root's height from the triangle that draws the ground. Keep blades and thatch off paths and kerbs.
- Choose `N` from your own density.

**Check:** move the camera back slowly. Compare mean lawn colour and coverage at 3, 8, 14 and 25 m.

## Wind

- One wind field for trees, shrubs, grass and litter. A gust crosses the scene as a front. If each plant has its own
  random shake, it looks like electricity.
- **Cheap form (read, Godot tutorial "Making trees"):** paint in vertex colour how much each part may move; in the vertex
  shader add sine offsets per axis with slightly different speeds; use world space so copies do not move in step.
- **Better form (idea, plan):** move branches as rigid parts, at most four levels, and turn each leaf at its stalk. Free
  vertex offsets inflate bounds and spoil cached shadows.
- Far levels must move a little too, down to about 0.1 of screen height (idea). In the source game impostors did not
  move at all.

### Wind from vertex attributes

The tree generator of [nanolize](https://github.com/NVlabs/nanolize) moves trees with noise, so nothing loops (read). It
was written for Blender renders. In a game, sample a repeating noise texture (idea).

Stored per vertex: the branch base; a lever `L` in metres, (distance out along the branch)² / branch length; one phase per
branch; a flutter `f`, 0 on wood and 1 at a leaf tip.

```
sway   = w * (r^2 * H * 0.012)                          trunk lean
bob    = n3(0.9*t) * L * 0.06                           vertical part x 1.6
leaf   = f * (n3(2.2*t) * 0.12 + n3(6*t) * 0.03)        metres
gain   = max(1 + (n1(0.04 * (p - w*s*t)) - 0.5) * 3.2 * G, 0.15)
offset = gain * (sway + bob + leaf)
w = unit wind direction; r = vertex height / tree height H (m); t = time, s; p = position, m; s = gust speed, m/s
G = gust strength (we assume 0 to 1); n1 = noise 0 to 1; n3 = noise vector around zero
```

- Our reading: `gain` multiplies the whole offset and the phase shifts the noise lookup. We assume `n3` runs from -1 to 1.
- Gusts are about 25 m wide. 0.9, 2.2 and 6 are not hertz. Tilt each copy of a tree about its foot.
- **Check in a clip, not a still:** the gust front crosses the stand downwind, trunk feet do not move, neighbours are not in
  step.
- **Bounds:** build them from the same terms as the motion, at the largest wind, or shadows of moving blades are clipped.
  Add every new motion term to both (read, Earth Online's grass).

## Cost

- Nothing here is a measured frame cost. The source says that nobody has isolated what its plants cost.
- Its near budget starts at about 96,000 leaves and 1.2 million triangles; three estimates ran from 0.7 to 1.8 million
  (idea). Measure leaf throughput on your machine before you model the tree.
- Alpha tested cards and depth writing impostors break hidden surface removal on tile based GPUs. Draw them after
  opaque geometry and keep them small (read, plan).

## When it looks wrong

| You see | Cause | Fix |
|---|---|---|
| Lollipop trees | One recipe: pole, sticks, balls | Structure and real size range |
| Cut paper edges | Large cards with a hard alpha test | Real leaves near, coverage kept far |
| Tree floats on bright ground | Sky light not blocked | Crown cover map |
| Crown thins far away | Mips, blended test, lost area | The three fixes |
| Brightness jumps at a switch | Two leaf shaders or no baked crown shade | One model, same baked values |
| Plants shimmer | Alpha test with no motion vectors | Motion vectors, hashed alpha or alpha to coverage |
| Crown goes dense and noisy | Coverage kept twice (mips and hashed test) | Do only one |
| Grass like plastic ribbon | Blades too wide, one green | True width near, straw, clumps |
| Trees on roofs or in water | Placement without masks | Mask with the vectors that draw roads, water, buildings |
| Impostor shows the wrong side | Camera not taken into the object's space | Step 4 of the impostor build |

## Engine notes

- **Godot (read):** `StandardMaterial3D` has Alpha Scissor, documented as the choice for foliage, Alpha Hash, and alpha
  antialiasing for both. Visibility ranges give distance levels with a fade mode.
- **Three.js (read):** `LOD.addLevel` takes a distance and a hysteresis; the class also has a `transition` flag for
  crossfades that materials must support. It switches by distance: compute your own if you want screen size.
- Other engines: not checked.

## Not done

- No tree, lawn, impostor or wind was built or timed by us.
- The research behind the plan's targets and leaf optics was not opened.
- The source project's own visual verdict is "reject", so its plan is a diagnosis and a proposal, not a proven recipe.

## Sources

| Source | Commit | Licence, read 2026-12-30 and 31 |
|---|---|---|
| [Earth Online](https://github.com/duolahypercho/earthonline): `Docs/VEGETATION-PLAN.md`, `native/eo-render/src/impostor_bake.rs`, `tree_impostors.wgsl`, `tree_impostors_common.wgsl`, `native/README.md` | `0293a06` | Apache-2.0 for its own code. Its foliage assembly in `rigid_vegetation/assembly/` is adapted from Unreal and is under the Unreal EULA. Map data and assets have other terms |
| [Godot docs](https://github.com/godotengine/godot-docs): making trees, standard material, visibility ranges | `c8f2332` | see its `LICENSE.txt` |
| [three.js](https://github.com/mrdoob/three.js): `src/objects/LOD.js` | `88a99ef` | MIT |
| Earth Online again (lawn, cards), and nanolize (wind, scatter; read in small part) | `cef5689`, `7971439` | as above; Apache-2.0 |
| The two impostor libraries, by agargaro and wojtekpil | `ca0046a`, `706e9a5` | MIT |

This is not legal advice.

[Sources, one by one](../sources/README.md).
