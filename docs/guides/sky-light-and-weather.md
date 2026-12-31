# Sky, light and weather

Light from noon to night, shade, sky, clouds, fog and wet ground, and how to tell a light fault from a camera fault.

**How far to trust it.** Unless a line says otherwise it is **read**: seen in the source on 31 December 2026, not run by us.
**Reported** is an author's own measurement, **calculated** is our arithmetic, **idea** is nobody's test.
Most numbers come from one city game, [Earth Online](https://github.com/duolahypercho/earthonline).
Take its method, not its code: parts of it are adapted from Unreal.
Tone curve, HDRI loading and shadow setup are in [Light and materials](light-and-materials.md).

## Decide first

| Question | It fixes |
|---|---|
| Real units (lux), or only ratios? | whether one exposure rule can run from noon to night |
| Fixed time of day, or a moving clock? | painted HDRI and fixed exposure, or a computed sky, lamp switching and adaptation |
| Which photo or light table is the target? | every check below |

**When time is short:** one sun and one sky, a fixed exposure, the source-off test (step 2), sun against shade in a photo
(step 3). Skip volumetric clouds and light shafts.

## 1. Light in real units and exposure

Horizontal illuminance under a clear sky, in lux, by sun altitude. Interpolate in `ln(lux)`.

| Altitude (degrees) | -18 | -12 | -8 | -6 | -4 | -2 | 0 |
|---|---|---|---|---|---|---|---|
| lux | 0.000645 | 0.008 | 0.35 | 3.4 | 30 | 189 | 759 |

| Altitude (degrees) | 5 | 10 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|
| lux | 4,540 | 11,100 | 27,400 | 46,300 | 77,800 | 103,000 | 129,000 |

```
EV100    = log2(E / 2.5)             // E: illuminance in lux on a horizontal plane
exposure = 1 / (1.2 * 2^EV100)       // multiplies scene luminance in cd/m2
L_card   = 0.18 * E / pi             // luminance of a matte 18 % grey card
```

**Calculated:** with these three lines the card always lands at 0.12 linear, 0.6 stops under 0.18. Pick where you want it (the
key) and multiply. One camera that puts middle grey at sRGB 118 takes scene value 0.2215 there, so test the whole output:
feed 0.2215, read 118.

**Script these checks.** The bands are what one game asserts:

| Case | Band |
|---|---|
| Clear noon, horizontal | 60 to 120 klx |
| Open shade | 10 to 25 klx |
| Sun over open shade | 4 to 9 |
| Full moon | 0.05 to 0.3 lx |
| Street average; max over min | 4 to 17 lx; 3 to 20 |
| Grey card under the main light | sRGB 84 to 161 |
| Blue over red, linear: sunlit; open shade | 0.61 to 0.87; 1.1 to 2.8 |

These are open-ground illuminances. Real old walls in one [project's photos](make-it-look-real.md) had shade only 0.7 to 1.8
stops darker (ratio 1.6 to 3.5). Walls also get bounce. Measure your own reference.

## 2. A ledger of light with no source

Fill lights and "shadow rescue" floors pile up until tuning means nothing. Earth Online found, among others, a navy night floor,
a 10 % floor under cloud shadows and a 45 % floor on the dimming of glass reflections.

1. One row per term that adds light, lifts shade or caps darkness: id, kind, file, size, what will replace it, status.
2. Tag each place in the code. A test fails on a tag with no row and a row with no tag.
3. Add one "true dark" switch that turns all of them off. Render with and without it.
4. A sealed box with no lamp must render black. The light terms, rendered apart, must add up to the frame.

To prove that a lamp does something, name the surfaces it should light, turn it off with camera, exposure and materials fixed,
and take the difference ([blender-agent-skills](https://github.com/digitalkeed/blender-agent-skills)). Solo renders by script
are in [Lights as code](texture-light-and-rig-tools.md).

**Units drift.** Units per lux must be the same for the sun and every emitter. One game calibrated day and night apart, and a
100 lux shop spill drew like 80,000 lux by day (reported). Lamps that look right at night then flood the shade at noon.

## 3. Light or grade?

Save the linear scene light beside each still, and compare the same patch ratio before and after the tone curve. In one case
(reported) shaded asphalt over sky was 0.114 in scene light, against 0.108 to 0.146 in photos, but 0.040 on screen. The curve
had eaten 1.5 stops. The light was right and the camera was wrong: adding fill would have broken both.

**Fix material and light before any colour grade.** A grade fitted to colour statistics matched them and turned sunlit paving
cream (reported). Hold known neutral surfaces fixed while you grade, and do not use saturation to hide a pale sky.

## 4. Shade and bounce

- **Physically right sky light can look far too blue.** One game measures the blue to red ratio of shade against sun. A photo
  had 1.42 and the render 2.0 (reported). It removes half the cast, at most 0.35 stops per channel, in shade only. Greying the
  shade instead kills red cars and grass.
- **Contact shade.** A reach of 0.7 m fitted two photos of ground beside parked cars better than 2 m (reported). Take the
  `min()` with screen-space AO, and dim only indirect light. Road under a car keeps 1 to 3 % of open road.
- **Do not count ground bounce twice.** A ground light, a sky probe with a lit lower half and a baked bounce can all add the
  same sunlit ground. Over an open field the extra term must change nothing. Albedo: asphalt 0.15, concrete 0.25 to 0.40.
- **Sunlit walls light the shade.** The sun shadow map already knows the lit patches. Sample wall texels and add, for each:

```
dE = albedo * E_sun * a * cos_patch * cos_receiver / (pi * d^2)
     // E_sun: lux facing the sun; a: texel area facing the sun, m2; d: distance, m
```

  A reach of 64 m raised shaded street light 23 % over 32 m at noon; 128 m added 4 % more (reported).
- **Shadow edges under decks.** Size the blur ([sun shadows](car-paint-and-sun-shadows.md)) from the **nearest** caster, not the
  mean of the casters: the mean bends straight edges.

## 5. Sky and air

For a still time of day use an HDRI (step 9). For a moving sun, compute the atmosphere. Three traps. Checks: more haze makes
the horizon paler, and the noon zenith is near 0.25 : 0.46 : 1 in linear red, green, blue.

| Trap | Fix |
|---|---|
| Aerosol extinction used as absorption greys the horizon | scattering 3.996e-3, extinction 4.440e-3 per km: albedo 0.9 |
| A tall aerosol layer turns the golden sky khaki by the sea | try a scale height near 0.4 km, not 1.2 |
| Three wavelengths (680, 550, 440 nm) oversaturate the sky | `c = L + 0.8 * (c - L)`, `L` its luminance, on sky and sun |

The ground albedo in the sky light follows the land near the camera: sea 0.06, trees 0.05, grass 0.06, city about 0.15.

## 6. Clouds and overcast

- **Heights:** fair cumulus 900 to 2,100 m, fog stratus 60 to 300, drizzle 450 to 1,150, rain 400 to 1,500, storm 350 to 2,200.
- Extinction near 0.045 per metre in cumulus, 0.025 in stratus. A slab only 280 m thick made each cumulus a flat cut-out.
- **Cover.** Rank-equalise the tiling noise, so a threshold of `1 - c` covers the share `c`. Mipmaps need their own thresholds.
  Thresholded value noise gave stacked boxes; use gradient noise.
- **Cheap multiple scattering:** sum four octaves, each with 0.42 of the energy, 0.3 of the extinction and 0.5 of the forward
  bias of the one before. A thin edge toward a low sun must glow and the thick core stay dark.
- **Overcast removes the sun.** Under a full deck multiply the beam by `exp(-tau / max(sin(alt), sin(2 deg)))`, `tau` at least
  5, blended in between 6/8 and 7/8 cover. Keep the sky light. Hard shadows at overcast noon are a fault.

## 7. Fog and light shafts

**Fog and lamps.** `V` is the visibility in metres, `d` a distance in metres, `g` the forward bias: 0.9 in fog, 0.75 in haze.

```
sigma  = 3.912 / V                               // extinction per metre
HG(k)  = (1 - k^2) / (4*pi * (1 + k^2 - 2*k*cos_angle)^1.5)
tau    = sigma * (d_lamp_to_point + d_point_to_eye)
phase  = e^-tau * HG(g) + tau * e^-tau * HG(g^2) + (1 - e^-tau - tau * e^-tau) * HG(g^3)
T_lamp = exp(-sigma * d_lamp_to_point * (1 - g)) // weaker than full extinction
```

The cosine is of the angle between the way the light travels and the way it leaves towards the eye: 1 is straight on, looking at the lamp. With the
opposite sign there is no halo. The halo widens as fog thickens. Plain single scattering gives weak, tight halos.

**Shafts without a fog grid** ([three-good-godrays](https://github.com/Ameobea/three-good-godrays), Three.js):

1. Cut each camera ray to the volume of the light's shadow map and to the scene depth. Rays that miss cost nothing.
2. March at half resolution, 60 steps. `ray` is the clipped length in metres, `d` the distance to the light, `far` the
   shadow far distance:

```
sum += lit * ray * density * (1 - d / far)^2     // lit: 0 or 1 from the shadow map; density 1/128
out  = min(1 - exp(-sum / steps), 0.5)
```

3. Vary the step count per pixel with fixed noise (60 to 70) against bands.
4. Upsample with a depth weight, or pillars get halos.

Doubling the steps must not change mean brightness. In your own shader, a `PCFShadowMap` depth texture cannot be read as plain
depth: copy it. The library declares Three.js below r188. Other routes: [Light and materials](light-and-materials.md), step 9.

## 8. Wet ground and night

**Wet.** Where water lies and how puddles form is in [Ground and wear](ground-and-wear.md). Look at the wetness mask alone
first: road crowns and raised stones are drier. Starting values for the film:

| Surface | Albedo, times dry | Roughness |
|---|---|---|
| Asphalt | 0.45 | 0.17 |
| Concrete | 0.55 | 0.26 |

Water reflects 2 % head on. A damp street keeps about 30 % film on its dry patches. Lamps need long streaks: stretch the
highlight along the view (GGX alpha 0.14 along, 0.02 across; puddle 0.006). **Calculated:** a lamp 9 m up and 150 m from an eye
2.5 m high mirrors about 33 m from the eye. The streak should peak there.

**Lamps switch one by one, on a light level**, not one dimmer for all. Photocells turn on at 10.8 to 21.5 lux, off at 1.5 times
that. Give each post a fixed seed: output 0.8 to 1.2, colour 3000 K plus or minus 175, 2 % dead. The same project has a
second rule that switches at 189 to 1,090 lux, marked as inferred: pick one. No lamp is on with the sun at +6 degrees; all are
on by -6.

**Night exposure.** Do not push unlit ground up to grey, or the scene looks the same with every lamp off. Meter a lit road, then
darken by a key that falls with the light:

```
L = 0.18 * 9 / pi                                     // grey card on a road lit at 9 lux, cd/m2
a = clamp(1.03 - 2 / (2 + log10(L + 1)), 0.05, 0.18)  // 0.113, 0.67 stops under 0.18
```

Give unlit city ground about 0.8 lux against 30 lux in a lamp pool. Check with all lamps off: much darker. Without global
illumination, a weak light under each lamp can stand in for the pool's bounce (0.5 to 3 lux on a wall 6 m away). Ledger it.

## 9. An HDRI world by script (Blender)

Method as in [Gaffer](https://github.com/gregzaal/Gaffer), in our words. Gaffer is GPL: copy no code. Sky rotation and lamp
scaling are in [Lights as code](texture-light-and-rig-tools.md).

1. Work with the 1k file.
2. Make two Background shaders, backdrop and lighting, and mix them by `Light Path > Is Camera Ray`. Now the backdrop can be
   darker or turned without changing the light on the model.
3. To make reflections follow the backdrop, use as factor: `Is Camera Ray` + `Is Glossy Ray` greater than 0.5.
4. **Tame the sun** on the lighting branch only: convert to HSV, limit V, keep H and S. Use this when a sun lamp is added.
5. Set strength in stops: `2 ** ev`. A backdrop JPG saved at -4 stops needs times 16. Gaffer uses 20, 0.32 stops bright
   (calculated).
6. With a computed sky and a sun lamp, set the sky's sun direction from the lamp's local +Z in world space. Rotate the lamp:
   sky disc and shadows move together.
7. Before saving an image converted from HDR, set the view transform to Standard, or the curve is baked in.

## Not done

Falling rain and snow cover are in [rain, snow and old paving](rain-and-old-paving.md), lightning as an effect in
[effects](effects.md). Stars, probes and global illumination are not covered.

[Sources, one by one](../sources/README.md)
