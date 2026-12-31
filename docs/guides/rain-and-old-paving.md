# Rain, snow and old paving

Wet ground, puddles where water would collect, rain, snow cover and paving with a history. Film roughness, lamp streaks and
fog are in [Sky, light and weather](sky-light-and-weather.md). Road layers and wear are in
[Ground and wear](ground-and-wear.md), wet sand in [Surf and shore](surf-and-shore.md).

**How far to trust it.** Unless a line says otherwise it is **read**: seen in the source on 31 December 2026, not run by us.
**Calculated** is our arithmetic, **idea** nobody's test. The wet ground, rain and paving numbers are design choices of
[nanolize](https://github.com/NVlabs/nanolize) (Blender); the weather and cover numbers are from an Unreal plugin,
[Unreal_mcp](https://github.com/ChiR24/Unreal_mcp). Neither was checked here against real streets.

## Decide first

| Question | It fixes |
|---|---|
| Rain falling now, or wet after rain? | rings and drops, or only film and puddles |
| Does the ground have heights to a few millimetres? | whether puddles can be computed. A flat plane needs ruts and dips first |
| What is under a roof? | a cover test before any water or snow |

**When time is short:** steps 3, 4 and 5 (material table, uneven mask, computed puddles), and the crack table. Skip falling rain.

## 1. One weather state drives everything

One state sets sun, sky, fog, wetness, rain and snow.

| State | Sun, share of clear | Sky light share | Fog density (Unreal height fog) |
|---|---|---|---|
| Clear | 1 | 1 | 0.01 |
| Overcast | 0.25 | 0.7 | 0.02 |
| Rain | 0.1 | 0.5 | 0.04 |
| Storm | 0.03 | 0.3 | 0.06 |
| Fog | 0.3 | 0.6 | 0.25 |
| Snow | 0.2 | 0.8 | 0.05 |

- Cut the day into 3 h segments. Each keeps the last state with probability 0.6, else steps to a neighbour: clear, overcast, rain,
  storm in a chain; fog and snow next to overcast. Blend over 1 h with smoothstep at each boundary, midnight too. Seed it.
- [Sky, light and weather](sky-light-and-weather.md) dims the sun under cloud by optical depth instead. Use one method.
- **Unreal:** key the day on one looping sequence with linear keys for intensities (cubic ones can dip below zero), and a key
  on each side of sunrise and sunset. **Check** that no light jumps and that the end of the loop meets its start.

## 2. What stays dry

Without a cover test you get puddles and snow under roofs.

1. Make sample sites on every surface: 50 cm apart, cut finer, down to 6 cm, where exposure inside one piece varies by more than
   0.2.
2. From each site shoot 192 directions in a cone against the fall: half-angle 15 degrees for snow (flakes fall at 1 m/s), 3
   degrees for rain (6.5 m/s), both tilted by the wind.
3. Count a direction only if the ray down from the sky **and** the ray up from the site are both clear. A one-sided mesh stops a
   ray only on its face, so a ceiling with no roof is caught only by the upward ray.
4. `exposure = counted / 192`. Do not scale water or snow by it. The source scales by `catch`: the sum of `dot(normal, dir)`
   over counted directions, divided by the sum of `dir.z` over all 192. Skip directions with `dot(normal, dir) <= 0`.

- **Fails:** a sky dome with collision blocks every upward ray, and the whole level reads as covered. Leave it out of the test.
- **Check:** a single downward-facing plane above a floor keeps the floor under it dry.

## 3. Wet materials darken first and shine later

Porous materials drink before a film forms. One slider for all looks like varnish.

| Material | Colour x | Saturation x | Pores full at wetness `p` |
|---|---|---|---|
| Asphalt | 0.42 | 1.10 | 0.50 |
| Concrete | 0.55 | 1.12 | 0.60 |
| Stone | 0.60 | 1.20 | 0.35 |
| Brick | 0.55 | 1.20 | 0.75 |
| Soil | 0.40 | 1.15 | 0.55 |
| Wood | 0.50 | 1.25 | 0.70 |
| Cloth | 0.50 | 1.10 | 0.95 |
| Metal | 0.97 | 1.00 | no pores |
| Paint | 0.95 | 1.05 | no pores |

```
w      = wetness at this point, 0 dry (step 4)
dark   = smoothstep(0, p, w)                  // p from the table; no pores: smoothstep(0, 0.3, w)
colour = dry colour * lerp(1, colour_x, dark), and saturation likewise
film   = s * smoothstep(p, min(p + 0.3, 1), w)   // clear coat weight: IOR 1.33, roughness 0.025. Porous materials only
                                              // s: asphalt, stone, soil 1; concrete 0.9; brick, wood 0.6; cloth 0.25
```

The sky guide, from another project, starts from a rougher film: asphalt 0.45 and roughness 0.17, concrete 0.55 and 0.26.
Tune against one photo.

**Check:** sweep wetness from 0 to 1. Asphalt darkens before it shines. Painted metal hardly darkens.

## 4. Wetness is never uniform

```
w = amount + 1.6*u*(n1 - 0.5) + 0.8*u*(n2 - 0.5) + 0.6*c*(pit - 0.5) + 0.35*hold
w = w * (1 - 0.35*(1 - up)) * clamp(4*nz + 1.2, 0, 1)

amount   overall wetness            u = 0.35
n1, n2   noise 0..1 at 0.35 and 3.1 cycles per metre
pit      0 on a stone head, 1 at the bottom of a joint or pit
c        strength of the pits; the source's default is 0.5
hold     0..1 where ruts and silt keep water
up, nz   up = max(nz, 0); nz is the up part of the shading normal (only the slope fade below uses the true mesh normal)
```

- Add splash near the ground, and in wheel bands add `near^2 * 0.3` (`near`: closeness to the wheel line, 0..1).
- **Water in pits:** `fill = smoothstep(max(0, p - 0.15), 1, w)` (`p`: pores, step 3), then on porous paving with a pit map
  `stand = clamp((pit - (1 - fill)) / 0.12 + 0.5, 0, 1) * smoothstep(0, 0.15, fill)`,
  `film = s * max(stand, smoothstep(0.92, 1, w))`. This replaces step 3's film. Stone heads stay dull until flooded.
- **No mirror film on slopes** steeper than 9 to 17 degrees: fade it out as `nz` falls from 0.988 to 0.956.
- **Fails:** a kerb edge one mesh cell wide mirrors the sky as a white line.
- **Check** the mask alone, then a wet kerb at a grazing angle: pits shine, heads do not, no white rim.

## 5. Puddles from the ground's own heights

Painted puddle masks sit on slopes and ignore ruts. Compute them on a height grid fine enough for ruts (idea: 2 to 5 cm).

1. **Priority flood.** Put the border and drain cells in a queue ordered by height, `fill = z`. Pop the lowest. Each unseen
   neighbour gets `fill = max(z, fill of the popped cell)`, remembers it as its parent, and joins the queue. Keep the pop order.
2. **Catchment.** Give each cell its area. Walk the pop order backwards and add each **dry** cell's total (`fill = z`) to its
   parent. A wet cell passes nothing on.
3. A **hollow** is a connected patch with `fill > z` and one `fill` level. Its catchment is the sum of the totals of its cells.
4. `want = amount_mm * 0.001 * catchment_m2` (m3). Bisect the water level 40 times until the volume under it equals `want`.
   Never go above the brim (`fill`).
5. Drop puddles whose water is under 3 mm deep or covers under 4 cells.

The source's scale for `amount_mm`: 1 after a shower, 3 an hour of rain, 10 all the ground holds. **Check** from above:
each shore follows a height contour, and no water stands above the lowest exit.

## 6. Falling rain

`R` is the rain rate in mm/h, `d` a drop diameter in mm.

```
L = 4.1 * R^-0.21                      // per mm
N(>d) = 8000 / L * exp(-L * d)         // drops per m3 of air larger than d
v(d)  = 9.65 - 10.3 * exp(-0.6 * d)    // fall speed, m/s; never below 0.3 m/s
```

**Rings on standing water**

| Ring class | Drops | Life | Wavelength | Crest (author's estimate) | Layers |
|---|---|---|---|---|---|
| Small | 1 to 2 mm | 0.28 s | 10 mm | 0.25 mm | 2 |
| Big | over 2 mm | 0.85 s | 20 mm | 1 mm | 4 |

Each layer is a Voronoi pattern with `cell = sqrt(layers / (rate * life))` metres (`rate`: drops of that class
per m2 per second), one ring per cell and period, reaching 0.42 of a cell. Height falls as
`sqrt(wavelength / radius)`. Fade rings on water thinner than 1 to 3 mm. **Check:** at 8 mm/h about 1,200 rings per m2 per
second, about 100 big (calculated: 1,076 and 107). Rings sloping less than 1 in 50 vanish in the render.

**Drops in the air**

- Near drops live in a box that follows the camera, half side 6 m, positions wrapped, at most 60,000.
- The smallest is 1 mm. If the box holds more (`n` drops over 1 mm, limit `max`), add `ln(n / max) / L` to it. Calculated: at 8
  mm/h the box holds 366,000 drops over 1 mm, so only drops over 1.7 mm are drawn.
- Each drop is a stick as long as its motion **relative to the camera** during the shutter. Opacity is the share of the streak the
  drop fills, so it is very faint. Light it 0.35 translucent against diffuse.
- **Far veil:** 5 emissive sheets out to 450 m in the colour of the horizon sky.
- **Check:** at 25 m/s rain comes almost level at the lens, and the count stays the same.

## 7. Snow cover

The cover test's plugin does build depth: snow cm = rate (mm/h of water) x hours x `catch` x 100 / density (kg/m3), defaults
2 mm/h, 2 h, 100. Snow on slopes over 50 degrees then slides down, and steps between neighbours level out. Rain wetness is
`clamp((rate x catch - 0.2 drying) x hours, 0, 0.5) / 0.5`. `catch` is in step 2. Lay the map over the materials.

- **Overlay route** (read for Unreal 5.1 and up; the formulas carry over). Bake per mesh: R = snow depth / scale, G = wetness.
  No sRGB, no mipmaps. Draw a translucent lit overlay with per-pixel surface lighting, or it has no highlight.

```
cover   = saturate(R * scale / 1 cm)            // R * scale is the snow depth
opacity = lerp(0.45 * G, 1, cover)
colour  = lerp((0.01, 0.012, 0.015), (0.86, 0.9, 0.95), cover)      // wet to snow, linear
rough   = lerp(0.06, 0.85, cover)
```

- It wets and whitens any mesh without editing its materials, but darkens metal as much as stone. Where that shows, use step 3.
- **Snow lies on the tops of stones first.** When blending by height, multiply the snow layer's height by the up part of the
  normal of the layer below, clamped to 0..1, detail normal included ([Terrain3D](https://github.com/TokisanGames/Terrain3D)).

## 8. Paving with a history

Give the ground two coordinates: `s`, metres along, and `d`, metres from the centre line. Keep history as **one list of
features**, in a fixed order: cracks, patches, seams, paint, marks, deposits, edges. Seed each rule (seed plus a number per
layer) and let you place items by hand. Draw the list into 2 cm maps over `(s, d)` (calculated: 7 x 500 m is 8.75 million texels),
add finer detail in the material, and feed the **same list** to the loose things and the physics ground. Newer patches cover
paint and old cracks. **Check:** turn one layer off; only its marks go.

**Cracks have causes.** Random ones read as dried mud.

| Family | Where | Numbers |
|---|---|---|
| Longitudinal | wheel tracks | lognormal length, median 9 m; 40 % branch off at 0.5 to 1.2 rad |
| Cross | across the road | every 15 m x (0.6 to 1.4); 55 % full width |
| Edge crescents | 0.2 to 0.5 m inside the edge | 2 to 8 m long, shaped `sin^0.6` |
| Alligator | failed areas | patches median 2.5 m long, 0.5 to 0.95 m wide, cells 8 to 16 cm |
| Block | old surfaces | rectangles of 1.1 to 2.6 m, never square |

Width: lognormal, median 4 mm, clamped 1.5 to 16. A line wanders `amp` at 2.2 m scale, plus `0.35 amp` at 0.35 m, plus `0.2 amp`
per point, points 4 cm apart (`amp`: in the source 6 cm along wheel tracks, 5 cm across,
under 2 cm at joints, 7 to 15 cm for block cracks).

**Thin cracks in a coarse map** break into dots if you store a distance. Store the vector from each cell centre to the nearest
point of the line, and the half width: filtering still crosses zero. Cut its length with a 1.2 mm ramp.

**Repairs**, as shares of repairs counted per 100 m:

| Share | Kind | Numbers |
|---|---|---|
| 22 % | hand-filled round hole | 0.35 to 0.9 m |
| 40 % | in a wheel track | 0.7 to 1.4 m wide |
| 23 % | along an edge | |
| 15 % | half width | |

- Length: lognormal, median 2.2 m, clamped 0.6 to 14. Half are 1 to 4 overlapping blobs of different age with no straight edge.
  Rectangles stand 3 to 10 mm proud or sink 3 to 12 mm. 35 % get a tar band.
- Potholes: 0.3 to 0.9 m, 3 to 8 cm deep, 60 % inside alligator areas, with 25 to 60 broken stones around.

## 9. Loose things

Scatter from the same maps.

| Thing | Density |
|---|---|
| Gravel stones | 420 per m2, size 6 mm + 11 mm x gravel amount (0..1), lognormal spread 0.45 |
| Gravel road between tracks | 320 stones per m2 |
| Mud clods, leaves, needles | 60, 30, 140 per m2 |
| Along each edge, per metre and side | 22 x `grass` tufts, in runs on a 2.5 m wave; 30 x `stones` stones (both 0.5 by default) |
| Verge | 110 x `grass` tufts per m2, evenly; grass also in cracks of 4 mm and wider |

- Keep a stone only where `random > wear`, so tracks stay clean. Sink it so its lift is `0.12 x size`.
- **Check:** tracks are clean, edges and centre carry debris.

## Not done

Run-off on walls (see [facades](cities-and-streets.md#facades-one-cause-for-each-mark)), snow that drifts, drops on glass and cost per frame are not covered.

[Sources, one by one](../sources/README.md)
