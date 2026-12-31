# Trees, grass and plants that hold near and far

Why game plants look fake, what to change first, and how to keep one plant the same at every distance. For rock,
water and offline scenes see [natural places](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/natural-places.md).
Far levels of a whole district are in [cities and streets](cities-and-streets.md).
Noise, normals and texture checks are in [textures from formulas](textures-from-formulas.md).

**How far to trust it.** We built and ran none of this: all of it was read. The main source is Earth Online, a city game in
Rust and wgpu: its vegetation plan, which audited its own trees against photographs, and its asset scripts and drawing code.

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
0.25 of 5, and its trees still looked computer made when path traced: the fault was the shape (reported).

| Fault | Number found in that game | In photographs or survey (all reported) |
|---|---|---|
| All trees are one tree | variants differed 8 % in height | one block: 3.2 to 14.9 m high |
| Flat cards on a shell | 45 to 49 % of crown edge pixels are hard steps | 4 to 5 % in path traced trees |
| Flat lit crown | 0.93 stops between sun and shade in a crown | 2.67 stops |
| No shade under crowns | ground under a tree got 97 % of the open sky light | a shaded pavement is about 11 times darker than a sunny one |
| Lawn of one green | 0 % straw, blades 11 to 17 mm wide | 14 to 93 % straw blocks, blades 2 to 5 mm |

Blade width depends on species and mowing. Measure your target lawn from a photo with a ruler in it.

**Asset or shader?** Path trace the game's own tree with its leaf constants, sun and sky, from the same camera (read). If it
reads as a photo there, fix the real-time shading. If not, fix the asset.

## Order of work

1. Take matched captures of the fixed cameras and note the frame time.
2. Sky light and shadow under crowns. A good tree on badly lit ground looks false.
3. Far crowns that match near ones.
4. Real sizes, spacing and variety, from a survey if you have one.
5. One good near tree, judged alone.
6. Lawn and ground cover.
7. Wind, then seasons.

## Leaf material

One two-sided leaf model at every distance, grass included: rough dielectric front, diffuse back, light through the leaf,
one shadow term that knows about it. Two leaf shaders make the level switch visible (read, plan).

| Value (linear red, green, blue) | Start | Mark |
|---|---|---|
| Green leaf, reflected | 0.07, 0.11, 0.06 | idea: no measurement opened |
| Green leaf, transmitted | 0.03, 0.09, 0.01 | reported by the plan |
| Dry grass, reflected | 0.44, 0.33, 0.22 | reported by the plan |
| Index of refraction; roughness | 1.4 to 1.5; 0.08 to 0.5 by species | idea |

**Measured spectra** (read): reflectance from an integrating sphere includes the gloss off the wax. Your specular adds it
again, so the leaf looks pale and grey. Subtract it from each linear channel. Leave transmission alone.

```
gloss  = ((n - 1) / (n + 1))^2       0.0307 for index n = 1.425 (computed)
albedo = measured - gloss           (leaf-clip readings need less)
```

- Light that bounces between leaves returns green: the plan estimates about 25 % extra in green against 8 to 11 % in red
  and blue (idea).
- Store per leaf group how much sky it sees and how deep it sits. Carry both into cards, far pictures and ground shade:
  that gives the dark inside and bright top.
- If crowns turn black, fix sky light and transmission before you raise albedo.

## Shape

- Vary height, spread, lean and pruning first. Leaves grow on twigs, not on a crown shell.
- Trunk that swells at the foot, forks, dead stubs, gaps in the crown.
- Bark coordinates in metres along and around the branch, so bark never stretches.
- No leaf without a twig. Join branches into one surface.
- A wide crown needs more lobes (leaf clumps), or they stand apart as balls (read): lobe radius at least 0.2 of the crown's
  half-width, lobe discs adding to 1.6 times the crown's disc, at most 40 lobes. Look from the side for sky gaps.

**Sizes from a city tree list** (read):

- Histogram the trunk diameters first. In one list the commonest, 3 inches, was a placeholder.
- Size such a tree from its planting age in a growth database. Planted over 8 years ago: take the median of at least 3
  measured trees of its species within 100 m.
- Cap borrowed growth curves at the species' published size.

### Is the crown full enough?

```
fill = pixels of leaf and wood / pixels inside the crown outline       gaps under 50 cm closed
```

Render two orthographic side views 90 degrees apart, 2 cm a pixel, leaves cut by alpha. Targets from a 2018 study of
photographed trees, as the source's script quotes it (reported): light crowns 0.76, medium 0.83, dense 0.88, all 0.83. Run it
on every level of detail: the values should stay together.

## Leaf maps and cards

- **Turn every leaf before you bake a spray to a card** (read). Flat leaves read as one stamp. The source rolls each about
  its midrib up to 55 degrees, tips it out of the plane, varies tone 20 % either way, yellows one in 7, drops one in 12, and
  draws cards at 0.7 size, twice as many. Orbit: leaves should catch light one by one.
- **Cup a flat leaf** (read). Solve `laplacian(h) = -1` inside the outline, `h = 0` on the edge, coarse to fine (32, 64,
  128 px), then scale the peak to 1 and make the normal map from it. Light it at a grazing angle.
- **Details under a texel: keep the mean, not the size** (read).

```
half_drawn = max(half, 0.6 px)      vein strength x min(1, half / half_drawn)
d_drawn    = max(d, 3 px)           dot strength  x (d / d_drawn)^2
alpha_new  = sqrt(alpha^2 + v)      v = blurred slope variance of the lost bumps
half = true half width of a vein, d = true width of a dot, alpha = specular roughness (often the slider squared)
```

  Compare mean colour and roughness between bake sizes.

## Levels of detail

| Level | Range for a 15 m tree (idea, from the plan) | Content |
|---|---|---|
| Near | 0 to 20 m | real leaf meshes, opaque, no alpha test |
| Shoot cards | to about 70 m | two or three crossed planes per shoot |
| Branch cards | to about 0.1 of screen height (about 155 m) | one card per branch |
| Impostor | to about 3 pixels across | baked from the near tree |
| Canopy surface | beyond | a height surface over the terrain, not trees |

- Near leaf meshes, triangles per leaf: about 30 up to 6 m, 12 from 6 to 12 m, 6 from 12 to 20 m (idea).
- Switch by size on screen, not by distance, with a dithered cross fade. A crown is never half one level. The plan's one
  exception: near leaves give way to shoot cards at 20 m by distance.

### Keep the area when you drop leaves

Keep a share `q` of the leaves and scale each one that stays by `1 / sqrt(q)` in width and length. Stop at 1.41 times,
or leaves look like plates (idea, plan).

### Why far crowns go thin, and three fixes

| Cause | Fix |
|---|---|
| Smaller mipmaps lose alpha coverage | For each view and level, scale alpha until the share of texels that pass the test matches level 0 (read) |
| An impostor blends views and then tests the blend at 0.5 | See below |
| Leaves are dropped and the rest do not grow | Keep the area (above) |

The second is subtle: where two views disagree, the blended alpha often fails the test. The source plan reports that only 41
to 60 % of the outline survived. The code has two answers (read):

- **Default:** the blend weights are squared and normalised, so the nearest view leads the outline. The pixel is still
  one test on the blended alpha.
- **Optional switch, off by default:** test each view alone, then pass the pixel with a dithered probability equal to the
  weighted share of views that passed. It keeps the mean coverage over an area, adds no noise where all views agree and no
  pixel outside every view. It needs temporal anti-aliasing or distance to hide the dither. We saw no picture of it.

The same code also pushes coverage up from mip 1 on, towards 85 % of the crown's footprint at the smallest level, because a
real distant crown reads as solid (read). This is a look choice: compare with your photos.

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

64 px suits about 200 m: a 10 m tree is then about 58 px high at 1080p with a 50 degree view (computed). Where the camera
approaches or circles, use larger views or switch farther out.

**Check the switch** from eight directions at three heights: area within 3 %, Oklab lightness within 0.02, outline overlap
at least 0.9 (idea, plan).

**We tried those limits on one street tree (measured,** 16 directions, 256 px, Cycles):

| Far level | Area | Oklab lightness | Overlap at 0°, 45°... | Overlap half-way between | To the eye |
|---|---|---|---|---|---|
| Half the leaves, 1.41 times larger | +2 to +4 % | up to +0.006 | 0.88 to 0.90 | 0.88 to 0.90 | the same tree |
| Four crossed planes, baked colour, no normals | +2 to +7 % | -0.07 to +0.05 | 0.93 to 0.94 | 0.83 to 0.86 | flat dark planes |

So measure half-way between the angles of the cards too, and do not let the overlap decide alone: at the angles of the cards it
preferred the bad level. Lightness told them apart.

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

The Three.js library (0.0.1) has no parallax or depth write. The Godot plugin is for Godot 3, not 4 (our knowledge).

## Trees far away

- **Who gets a card:** decide by size, not name: any plant still over 8 pixels on screen where its mesh stops, its card's
  alpha matched to the mesh's coverage per view and mip (read).
- **A wood hides little** (read, nanolize): a level sight line stops after `1 / (density * width)` m on average
  (trunks per m², trunk width in m): 60 m at 0.048 and 0.35 (computed). Back a shallow wood with something dark.

## Shadow and shade

- Every plant casts at every distance: near, opaque proxies with half the leaves at 4 triangles each (idea, plan); far, the
  impostor's coverage.
- The sun's disc blurs an edge by about 9 mm per metre of ray (geometry): one fixed radius is too hard at low sun.
- Darken sky light under crowns too, with a coarse crown cover map that ground, walls, grass and people read.
- Let grass take its shadow from the ground at its root. Otherwise blades go black on lit ground.

## Lawn and ground cover

- At 1080p, with a vertical view of about 58 degrees, a pixel covers about 1 mm per metre of distance: a 3 mm blade is
  under a pixel beyond 3 m. Keep true width to about 4 m, then fewer and wider blades, at most four times (done, below).
- The floor shows between blades. The plan calculates about 78 % of pixels 1 m ahead even at 2,000 blades per m². Give
  the floor its own material: thatch, soil, dead blades.
- Clump: shared height, lean and colour per clump, small changes per blade.
- Store the distance to the nearest edge: growth thins and browns by paths and kerbs.
- Bake the far ground material from the same generator, so near and far agree. Take the cover at the angle from which the
  camera sees it: seen from above, tussocks cover too little for a camera at eye height (done).

### Thin the blades without popping

From Earth Online's lawn (read): clumps fixed to the world, and a fixed rank per blade, so the same ones leave first. The
three lines marked "ours" were corrected after making a dry slope of 444,000 blades in Blender.

```
n_d     = N * clamp((4.5 / d) ^ 1.6, 0.25, 1)  blades of the clump that live at distance d (the 0.25 is ours)
grow_i  = clamp(n_d + 1 - i - h, 0, 1)         size factor of blade i (ours)
pixel_m = 2 * d * tan(fov_v / 2) / screen_h    size of one pixel at d, m
width   = max(w0 * N / n_d, 0.85 * pixel_m)    (ours; the source divides by the square root of n_d / N)
d = distance, m; N = blades in a full clump; i = rank, 0 to N-1; h = fixed random 0 to 1 per clump
w0 = true width, m; fov_v = vertical view angle; screen_h = screen height, px
```

- **Width takes the whole share, not its square root.** With the root, 40 % of the area is left at 14 m (computed). On the
  slope, with the pixel floor, cover was 30 % too low there.
- **Never keep less than a quarter of the blades.** Without that limit a blade is 15 to 19 times too wide at 25 m: colour
  and cover pass, but soft tussocks turn into stiff wide leaves. With it, the whole slope from 24 m differed from the full one
  by 0.7 of 255 in mean colour instead of 4.9, with 1.2 million triangles instead of 4.4
  (done, one view, path tracer). A judge who did not know which was which chose it, and called the other "small agaves".
  Farther away, change the whole plant for a card or an impostor (idea).
- Fade blades out from 14 to 21 m into a ground material with the same colour field, but **only for a lawn a few cm high**.
  Tussocks lost 83 % of their cover at 25 m that way.
- Lay a flat thatch layer to 4.5 m, lit at about 0.3 of the blade tops, to fill the dark gaps.
- Take each root's height from the triangle that draws the ground. Keep blades and thatch off paths and kerbs.
- Choose `N` from your own density.

**Check:** move the camera back slowly. Compare mean lawn colour and coverage at 3, 8, 14 and 25 m with the full version,
and look at the shape of one plant: the numbers do not see blades that are too wide.

## Wind

- One wind field for trees, shrubs, grass and litter, with gusts that cross as a front. A random shake per plant looks
  like electricity.
- **Cheap form (read, Godot tutorial "Making trees"):** paint in vertex colour how much each part may move; in the vertex
  shader add sine offsets per axis with slightly different speeds; use world space so copies do not move in step.
- **Better form (idea, plan):** rigid branches, at most four levels, and leaves turning at the stalk. Free vertex offsets
  inflate bounds and spoil cached shadows.
- Far levels must move a little too, down to about 0.1 of screen height (idea). In the source game impostors did not
  move at all.

### Wind from vertex attributes

The tree generator of [nanolize](https://github.com/NVlabs/nanolize) moves trees with noise, so nothing loops (read). It
was written for Blender renders. In a game, sample a repeating noise texture (idea).

Stored per vertex: the branch base; a lever `L` in metres, (distance out along the branch)² / branch length; one phase per
branch; a flutter `f`, 0 on wood and 1 at a leaf tip.

```
a      = S * max(1 + (n1(0.04 * (p - w*s*t)) - 0.5) * 3.2 * G, 0.15)
sway   = a * (0.6*w + 1.6*slow) * r^2 * H * 0.012       trunk lean, metres
bob    = a * L * 0.06 * (n3(0.9*t) * (1,1,1.6) + 0.3*w) branch
leaf   = f * (a + 0.3*S) * (n3(2.2*t) * 0.12 + n3(6*t) * 0.03)
offset = sway + bob + leaf
w = unit wind direction; r = height above the plant's foot / tree height H (m), 0 at every root; t = time, s; p = where the plant stands, m
S = wind strength 0 to 1; G = gust strength 0 to 1; s = gust speed, m/s; slow = horizontal noise vector at time 0.35*t
n1 = noise 0 to 1; n3 = noise colour minus 0.5
```

- The branch phase and base shift the noise lookup of `bob`. `n3` is centred on zero, about -0.5 to 0.5 (read).
- **For grass (done, 48 frames):** 0.12 and 0.03 are metres for the leaves of a tree. Multiply them by the length of the
  blade in metres. Then walk each blade from its root and set every segment back to its length: as written, blades
  stretched 10 % on average and 223 % at worst.
- To loop over `T` seconds, move each noise lookup round a circle whose length is rate x `T`, and give the gust the speed
  wavelength / `T` (done: roots still, no jump).
- Gusts are about 25 m wide, so neighbouring tussocks sway almost together (0.92 correlated); blades of one tussock do not. 0.9, 2.2 and 6 are not hertz. Tilt each copy of a tree about its foot.
- **Check in a clip:** the gust front crosses downwind, trunk feet stay still, neighbours are out of step.
- **Bounds:** build them from the motion's own terms at the largest wind, or shadows of moving blades are clipped (read,
  Earth Online's grass).

## Falling leaves with no state

No particle buffers, and the same clock gives the same frame (read). Each instance has a hashed cycle of 14 to 26 s, picks
a tree, mostly a near one, and shows a leaf only by chance:

```
k      = floor(n * u^2)                       tree, 0 = nearest; n = trees listed, at most 64; u = hashed 0 to 1
odds   = sqrt((k + 1) / n) - sqrt(k / n)      chance that tree k is picked
chance = rate * cycle / (slots * odds)        rate = leaves a second from that tree; cycle in s
```

Computed: each tree then sheds at `rate` for any slot count, as long as `chance` stays at most 1. Release at least 2.4 m up.
Fall 0.8 to 1.5 m/s, drift 0.25 to 2.6 m/s with the wind, rest 6 to 14 s. 55 % flutter, 30 % tumble, 15 % spin.

- **Check:** count leaves per tree per minute. Computed: a 10 m fall plus rest can outlast a 14 s cycle, so watch for
  leaves that vanish, and (idea) for jumps when the list of near trees changes.

## Cost

- No frame cost here is measured: the source says nobody has isolated what its plants cost.
- Its near budget starts at about 96,000 leaves and 1.2 million triangles; three estimates ran from 0.7 to 1.8 million
  (idea). Measure leaf throughput before you model the tree.
- Alpha tested cards and depth writing impostors break hidden surface removal on tile based GPUs: draw them after opaque
  geometry and keep them small (read, plan).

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

- **Godot (read):** `StandardMaterial3D` has Alpha Scissor (documented for foliage) and Alpha Hash, both with alpha
  antialiasing. Visibility ranges give distance levels with a fade mode.
- **Three.js (read):** `LOD.addLevel` takes a distance and a hysteresis; `transition` flags crossfades that materials must
  support. It switches by distance: compute your own for screen size.
- Other engines: not checked.

## Not done

- One dry slope with tussocks and wind was built in Blender from this page. No tree, leaf map, impostor or falling leaf
  was, and nothing here ran in a game engine or was timed.
- The research behind the plan's targets, leaf optics and crown fill values was not opened.
- The source project's own visual verdict is "reject", so its plan is a diagnosis and a proposal, not a proven recipe.

## Sources

| Source | Commit | Licence, read 2026-12-30 and 31 |
|---|---|---|
| [Earth Online](https://github.com/duolahypercho/earthonline) | `0293a06` | Apache-2.0 for its own code. Foliage assembly code from Unreal is under the Unreal EULA. Data and assets have other terms |
| [Godot docs](https://github.com/godotengine/godot-docs) | `c8f2332` | see its `LICENSE.txt` |
| [three.js](https://github.com/mrdoob/three.js) | `88a99ef` | MIT |
| Earth Online again (lawn, leaf maps and colour, cards, crown fill, tree sizes, falling leaves), and nanolize (wind, scatter; read in small part) | `cef5689`, `7971439` | as above; Apache-2.0 |
| The two impostor libraries, by agargaro and wojtekpil | `ca0046a`, `706e9a5` | MIT |

This is not legal advice.

[Sources, one by one](../sources/README.md)
