# Ground and wear

Ground that holds up near and far, and wear on props, walls and vehicles that looks caused.

**How far to trust it.** Our own tests are on one box, with AI judges, not people. They are the **measured** rows. Most
of the wear results are negative. The rest comes from reading source code on 30 and 31 December 2026; none of that
code was run. We did not run any ground test.

| Mark | Meaning |
|---|---|
| **Measured** | we have our own number |
| **Read** | we saw it in the source |
| **Reported** | the author or another person says so, and we did not check it |
| **Idea** | a starting point that nobody here has tried |

## Decide first

| Job | Choose | Why |
|---|---|---|
| Small ground, up to 4 materials | one mesh, one mask texture or vertex colour, height blend | idea |
| Large heightfield, many materials | two layer numbers and a blend value per point | read: Terrain3D |
| Many roads and decals over a large world | compose them once into a cached ground texture | reported: Unreal RVT |
| Steep cliffs | another projection on steep pixels only | read: Terrain3D |
| Wear on a prop seen near and far | small chips with strong contrast on every visible face | measured |
| Wear on a prop seen only near | less damage, gathered near its causes | measured, weak |
| Far wear | replace each fine mark by its mean, zone by zone | measured for tone |
| Car dents | move the drawn mesh with a coarse cage | read |

## Part 1. Ground

### Order of work

1. Put a 1.8 m figure on the ground. Set each texture's size in metres: gravel or grass 2 m, rock 4 m (idea).
2. View base colour alone. Layers must differ in brightness or roughness, not only in hue.
3. Take rock from slope and snow or sand from height. Paint only the exceptions: paths, worn places.
4. Blend by height.
5. Break repetition. Then add macro variation.
6. Add roads, decals and contact dirt. Add water last.
7. After each step, capture from fixed cameras: eye level (1.7 m), high, and far.

### A mask of few channels, blended by height

With more than about four layers, do not store one weight for every layer. **Read:** Terrain3D lets each terrain point hold a base texture number
(5 bits), an overlay number (5 bits) and a blend value (8 bits). It blends the four points around a pixel. Its document
counts 5 to 20 texture lookups per pixel by distance, for up to 32 textures (`doc/docs/shader_design.md:118-124`).

Each layer needs a greyscale height (Terrain3D keeps it in the alpha of the colour texture). For each layer at a pixel:

```
w = area_weight * (area_weight + painted_weight + height) ^ k
then divide every w by their sum, and use the same weights for colour, normal, roughness and occlusion
```

**Read:** `area_weight` is the bilinear weight of the point. `k = 4 + 60 * blend_sharpness`, so 34 by default
(`main.glsl:308, 395`). Start there and lower it for soft soil (idea).

### Breaking repetition

| Method | Lookups per map | Notes |
|---|---|---|
| Macro variation | 1 or 2 shared noise reads | read: Terrain3D multiplies colour by two noises, less on slopes |
| Random turn and shift per tile cell | 1 | read: Terrain3D `detiling`. Rotate the normal and the gradients too |
| Two offset copies chosen by noise | 2 | reported. Pass explicit gradients |
| Hex tiling | 3 | read: MIT demo, [how to do it](textures-from-formulas.md) |
| A second, larger scale far away | +1 layer | read: Terrain3D blends to it from 100 to 170 m, at 0.3 of the frequency |

- **Read:** the hex tiling demo uses weight exponent 7 and fall-off contrast 0.6 (`hextiling.h:6-7`).
- Do not rotate planks, bricks or ploughed soil. Use decals and macro variation on patterns that must line up (idea).
- **Cliffs.** **Read:** where the normal's Y is 0.707 or less, Terrain3D projects from one side, snapped to 45°. It
  does not take three triplanar samples (`projection.glsl`).

### Roads and kerbs

Give the road its own coordinates: distance across from the centre line, distance along, distance to the kerb. Drive
wear from them, not from world noise (idea). Put layers in the order they happen (idea):

| Layer | Where | Look |
|---|---|---|
| Aged asphalt | everywhere | noise per road segment |
| Patches and utility cuts | rectangles along the road | a sharp edge; old cracks stop at it |
| Cracks | wheel paths, edges, across the road | cut through old paint |
| Wheel paths | two bands per lane | polished; hold water |
| Markings | road coordinates | chipped by the wear mask |
| Traffic marks | oil in the lane centre, tyres before stop lines, dust against the kerb | darker and smoother; dust is rough |
| Water | low places | last |

Composite most cracks after the markings, then repaint a few lines over old cracks. A patch removes what is under it.

**Read**, in Earth Online's street shaders: grime fills a band 0.7 m from the kerb, the kerb edge wears in the first
0.18 m, and chips stay within 35 mm of the edge (`weathering.rs:175, 181`; `weathering.wgsl:198`). The band is modulated
by noise, so it is not a ruled line.

### Sand, puddles and wet ground

- **Sand.** **Read:** the same project switches from a dry to a damp sand texture below sea level plus 1.2 m, with up to
  0.8 m of noise, so the wet line wanders (`cc0.wgsl:1259-1260`).
- **Puddles need a low place.** **Read:** it cuts shallow dips of up to 6 mm from two noise sizes and fills them as rain
  rises (`street_pbr.rs:780`, `street_pbr.wgsl:733-744`). Wheel lanes fill too.
- **Wet is more than puddles.** **Read:** its water film flattens part of the fine asphalt normal
  (`street_pbr.wgsl:961`).
- Puddle roughness 0.02 to 0.08 with a flat normal (idea). Porous surfaces darken when wet; metal, glass and sealed
  paint hardly do (reported).
- To compute where puddles lie, and how each material darkens, see [rain, snow and old paving](rain-and-old-paving.md).

### Terrain far away

Pixel size on flat ground, eye at 1.7 m, 1080 lines, 60° vertical view (arithmetic):

| Distance | Across the view | Along the view |
|---|---|---|
| 1 m | 2 mm | 2.4 mm |
| 10 m | 1.1 cm | 6.5 cm |
| 100 m | 11 cm | 6.3 m |

- At 100 m a 40 cm stop line is under a tenth of a pixel. A lane line running away is still about one pixel wide.
- Keep patches, wheel paths and gutter tint. They are the far detail.
- Widen thin lines to one pixel and weaken them by the same ratio. Turn lost normal detail into roughness.

## Part 2. Wear on hard surfaces and vehicles

### Every mark has a cause

Write one sentence first: material, place, age, use. If you cannot name what made a mark, remove it.

| Mark, in the order to author them | Cause | Where | Changes | Far away |
|---|---|---|---|---|
| Dust, road film | settling, splash | tops; low, behind wheels | colour and roughness, as a thin cover | keep the cover as its mean |
| Stains, streaks | water moving dirt or rust | below a latch, seam, sill or rust spot | colour, some roughness | keep only if it reads; see below |
| Chips | impact, touch | edges, handles, front and low parts | colour, metalness, roughness, a step | the main thing that reads |
| Scratches, swirls | rubbing, washing | contact and wiped places | **roughness and direction, not colour** | keep the mean roughness |

Composite from the body outwards: metal, primer, paint, sun fade, chips, rust in some chips, streaks, then dirt and dust on top
(idea).

**Read:** Earth Online's car swirls never touch base colour. Along each scratch they raise the clear coat's roughness,
and they tilt its normal across the scratch, so it glints around the sun's reflection (`car_age.wgsl:508-530`). Far
away only the covered share goes into roughness. Deep scratches that reach primer do change colour: treat them as chips.

### Numbers to start with

| Value | Number | Mark and source |
|---|---|---|
| Edge mask, Blender Cycles, `Ambient Occlusion` with Inside, 1 − AO | 0.00 on flat faces, 0.49 to 0.61 on bevels | measured, 1 m cube, 1 to 3 mm bevels |
| Occlusion distance for that mask | 10 to 30 mm for 1 to 3 mm bevels; the value rises with the distance | measured, same cube |
| Chipped paint | about 1 % used, 3 % worn; half the edges whole | reported: 0.7 to 2.8 % on 13 scanned props |
| Bevel on a hand-sized prop | 1 to 3 mm | idea |

Mask thresholds do not travel. Two agents needed different ramp and noise values on the same box (measured). Look at
each mask alone. Bake only what belongs to the object, such as edges and cavities. Compute rain, sun and dust from the
world normal if the object can turn.

### What survives at game distance

**Measured:** judged 200 pixels wide, a box with more small, high-contrast damage on the faces the camera sees won. A
box with large stains, soil and sun fade lost. Big stains made it worse: the lid and front looked too clean and the
streaks looked airbrushed. A wide sun fade can make a face look new.

So for a prop: put chips with strong contrast on every visible face, the top too, and leave calm areas between them.
Then render it 200 pixels wide beside a clean one. Large stains and tide lines suit walls: on one old house they showed
from across the road ([facades](cities-and-streets.md#facades-one-cause-for-each-mark)). A thick pale film also shows more than chips: on one dark
car, 235 pixels wide, dust raised the mean lightness from 65 to 96 and the chips by less than 1.

For a streak that does not look painted: start it at something visible, such as rust or a sill; let it wander, widen
and fade; make no two alike (idea; the judges faulted alike and source-less streaks).

### Fine marks become their mean

Fading a mark to zero makes the object cleaner as it moves away. Fade by the size of a pixel on the surface:

```
fw   = max(length(dFdx(pos)), length(dFdy(pos)))       // metres under one pixel
keep = 1 - smoothstep(0.2 * detail_size, 0.6 * detail_size, fw)
mark = mix(mean_of_mark, mark, keep)
hw   = half_width                                      // "half" is a reserved word in GLSL
fw   = max(fw, 1e-5)
line = (1 - smoothstep(hw, hw + fw, d)) * (2 * hw) / (2 * hw + fw)    // same total at every distance
```

**Read:** `weathering.wgsl:22-36`. The last line is ours (**calculated**, not run in a shader): the factor of the source,
`min(1, 2 * hw / fw)`, makes a line up to twice too strong when it is about one pixel wide.

| Mark | Its mean far away |
|---|---|
| Dust, film (a density) | the cover level itself: `level * (1 - grain/2 + grain * mask)` has that mean if the mask averages 0.5 (reported) |
| Chips, spots, dots | covered share × their look, per zone |
| Scratches | covered share added to roughness |
| Grid of joints or gum spots | area of one × number per area (read: `weathering.wgsl:89`) |
| Paint worn to bare metal | average matte and metal apart, below |

- **Use a mean per zone.** One mean for the whole object erases the worn edges (measured).
- **Do not threshold a mipmapped mask.** A threshold on a texture of ranks shows a chosen share only at full size.
  Earth Online's comment says spots covering 25 % up close covered 80 % at 5 m (reported, `car_age.wgsl:485-486`).

**Bare metal breaks the plain mix.** A shader computes matte colour as `colour × (1 − metal)`; three.js does
(`lights_physical_fragment.glsl.js`). Halfway between paint and metal gives a pale matte grey that neither has.
**Measured:** the box was 38 % too bright at 40 m, worse than fading to zero (−9 %). Mipmaps do the same to an ordinary
colour and metalness texture (39 %). With `w` as the worn share:

```
diffuse   = paint * (1 - w)
specular  = mix(0.04, metal, w)
s         = metal_brightness * w
roughness = mix(rough_paint, rough_metal, s / (s + 0.04 * (1 - w)))
```

**Measured**, three.js r188: tone within 0.7 % of a 256-sample reference from 1 to 40 m, and 0.10 ms more per frame than without the fade, at
3840 × 2160 on an Apple M1. Primer is not metal: the plain mix was right for it (within 0.3 %). Dust and rust were not tested (idea: the same). We
have no fix for a plain GLB without a custom shader.

### Dents

| Need | Method |
|---|---|
| Traffic that only bumps | rigid body, scuffs, no shape change |
| Racing or open world | rigid collision; the drawn mesh moved by a cage or morph targets |
| The crash is the game | soft body, few cars |

Cage recipe (**read** in Earth Online's plan and `crash_marks.rs`; not run):

1. Put points at least 0.2 m apart on the convex hull and a 0.3 m grid at least 0.1 m inside: those points stop
   the engine bay from showing through a dent. Leave wheels and mirrors out.
2. Weight each vertex to its 8 nearest points by inverse distance to the power 4. Give wheels zero.
3. Move points only inwards, and all points of one dent **along one direction**. Along the normal of each vertex, close
   rows at a sharp line cross each other (done without a cage: 14 pairs of crossing triangles, and none with one
   direction). Join contacts within about 1 s into one hit.
4. Ignore a hit with less energy than the body takes with no lasting crush (theirs: a 1.12 m/s barrier hit), so kerbs
   never add up.
5. Turn normals with the offset's gradient, and use the same offset in the shadow pass.

Depths to aim for (reported): no lasting damage outside the bumper at 4 km/h; 0.37 to 0.65 m of front crush at
56 km/h. Their own check says their table dents slow hits too deeply. Dents of parking and stones, on one parked car of
ours: 16 to 42 mm deep and 0.25 to 0.75 m wide. Dust hides them, so look at them on a mirror material.

## Limits of our tests

One object. In each test with four judges they were the same model, so their votes are not independent. A box made with our
weathering skill lost to one made without it at game distance: 0 of 2 judges, and 0 of 4 after we corrected the skill.
That is why the kit has no skill for wear.

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Object looks new from far | fine marks faded to zero | fade to the mean of each zone |
| Turns pale or milky far away | colour and metalness averaged | average matte and metal apart |
| Looks only well kept at 200 pixels | damage too small or in one corner | contrasting chips on every visible face |
| Far road sparkles | line and normal aliasing | widen and weaken lines; normal detail to roughness |

## How to check it

1. View each mask alone. None may be a clean outline of the object.
2. Set every mark to zero: it must match the clean material exactly.
3. Render 200 pixels wide beside the clean object.
4. Compare mean brightness near and far with a supersampled reference.
5. Move the camera less than a pixel and difference the frames.
6. On ground, turn off one layer at a time. If no capture changes at 10 m, delete the layer.
7. For judges, show a good copy beside, allow "none", and make the fault at least 5 pixels wide. Ours found 55 of 56 faulty pairs
   and began to doubt at about 2 pixels (measured).

## Not done

- No ground method was run. No crash was run.
- One old car and one old wall were made; no judge compared them with others. No judge saw the fade to the mean.
- The fade was not tried with normal maps, other engines or phones.
- Not opened: articles on texture repetition and wet surfaces, and a talk on a game's terrain.

## Sources

| Source | Commit | Licence file opened, 31 December 2026 |
|---|---|---|
| https://github.com/TokisanGames/Terrain3D | `2d1bf62` | MIT |
| https://github.com/RodZill4/material-maker | `bc8ed14` | MIT |
| https://github.com/mmikk/hextile-demo | `43c3ed7` | MIT |
| https://github.com/mrdoob/three.js | `88a99ef` | MIT |
| https://github.com/duolahypercho/earthonline | `0293a06` | Apache-2.0, but its notices say parts are adapted from Unreal Engine under Epic's licence |

Take the method from Earth Online, not its code. This is not legal advice.
