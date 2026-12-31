# Light and materials in real time

**How far to trust it.** Marks: **measured** (run in our tests), **read** (seen in the source), **reported** (its author
says so), **idea** (a start to tune). Nothing here was rendered or timed for this guide. "Read" is not "tried". Source
versions: Three.js r188, Godot 4.8. What to look at is in
[Make it look real](make-it-look-real.md). Water is in [Water](water.md).

## Decide first

| You see | Step |
|---|---|
| White or oddly coloured highlights | 1 |
| Sky, shading and reflections disagree; flat or black shadows | 2, 3 |
| Objects float | 3, 4 |
| Plastic, clean or repeated surfaces | 2, 5, 6 |
| A flat mirror or calm pool looks wrong | 7 |
| Skin or leaves look like painted stone | 8 |

Work from step 1 to 11, one change at a time. Keep three camera views and note GPU milliseconds. At 60 fps a frame has
16.7 ms.

## 1. Exposure and tone curve

Set this first. It changes how all later steps look.

- **Read:** Three.js starts with no tone mapping. Its ACES divides exposure by 0.6; Godot multiplies by 1.8. So match a
  grey ball before you compare curves.
- **Read:** Godot recommends a white value of 6 to 8. On its Mobile renderer keep it at 2.0 or lower, or the picture is dark. AgX has
  its own: 16.29.
- **Read:** with lux, exposure is `1 / (1.2 * 2^EV100)` (Filament). A sunny day is about EV100 15; for other hours see
  [sky, light and weather](sky-light-and-weather.md). **Calculated:** an 18%
  grey card facing 130,000 lux then lands near 0.19 linear, middle grey.
- If exposure adapts, make it slow. One game uses rates of 3.0 and 1.1 per second (**read**, earthonline).
- **Cost:** one full-screen pass.
- **Check:** a bright lamp keeps a gradient. A red and a skin patch keep their hue 3 stops over. Tone mapped once.

## 2. Sky light (HDRI)

One image gives the background, the soft light and the reflections.

1. Load an HDR panorama with equirectangular mapping. Set it as `scene.environment` and `scene.background`.
2. **Read:** Three.js keeps rotation and intensity apart: `environmentRotation` and `backgroundRotation`,
   `environmentIntensity` and `backgroundIntensity`. Set each pair in one function, or they will drift.
3. **Read:** it filters the panorama for roughness by itself (PMREM). The cube side comes from the image width / 4,
   rounded down to a power of two. So a 4096 px wide image gives 1024 px faces.
4. Put the sun light where the sun is in the image. **Idea:** if the image holds the sun and you also add a sun light,
   it counts twice. Paint the sun out of the image, or clamp its brightness.
5. Indoors, do not reflect the outdoor sky. Use a local reflection probe or an indoor environment.

**Numbers (reported,** Filament, clear day in March, California): sun 105,000 lux and sky 25,000 lux at noon, 81,000 and
9,000 at 17:30. So about 4 to 1 and 9 to 1. Without physical units, keep the ratio.

**Cost:** one filter at load, and again at each sky update.

**Check:** place a mid-grey rough ball and a mirror ball. The bright spot in the mirror, the lit side of the grey ball
and the shadow direction agree. Turn the sun light off: what is left is the sky.

## 3. Sun and soft shadows

1. **Fit the shadow area to what the player sees.** **Calculated:** 40 m over 2048 texels is 2 cm per texel. 400 m over
   the same map is 20 cm, and a chair leg has no shadow.
2. For large scenes use cascades. **Read**, Three.js has two ways:
   - `CSM` addon: 3 cascades, 2048 px, `fade` off, `maxFar` 100000. Set `maxFar`, turn on `fade`, and call
     `setupMaterial` for each material.
   - `SunLight` addon: 2 cascades, 1024 px, blended over 10% of each. Its authors say it is a poor fit for one room.
3. Bias: raise normal bias first. **Read:** Godot says so, because plain bias detaches shadows. Three.js starts at 512 px
   with both biases 0.
4. Softness: the sun blurs about 9 mm for each metre from the object (**measured**, see
   [sun shadows](car-paint-and-sun-shadows.md)). **Read:** Three.js `PCFShadowMap` takes 5 samples with a fixed
   `radius`, so it never hardens at contact. `PCFSoftShadowMap` was removed. In Godot set Angular Distance to 0.5; the
   documentation warns that this is expensive.
5. Add short **contact shadows** for feet, kerbs and sills. **Read:** earthonline marches 0.85 m toward the sun, bias
   of at least 0.022 m (it grows with distance), assumed thickness 0.5 m, strength 0.72, faded out from 45 to 80 m, in half-resolution depth.

A city game (**read**, earthonline): 3 cascades, 3072 px, 160 m, boxes snapped to whole texels. Where to end the near ones,
bias from texel size and far shadows that are rarely redrawn: [steady and cheap pictures](steady-and-cheap-pictures.md).

**Cost:** each cascade draws its casters again. **Idea:** start with 2 or 3, and let only objects that matter cast.

**Check:** low sun: no stripes. No gap under feet. Walk forward: no visible line, and edges do not swim.

## 4. Ambient occlusion

AO dims **indirect** light only. Never multiply the final picture. **Read:** Godot `ssao_light_affect` is 0 by default.
With a baked AO map and screen AO, take the minimum, not the product (**reported**, Filament, after Lagarde).

**Read, Three.js r188 change:** the WebGL passes `GTAOPass`, `SSAOPass`, `SAOPass` and `SSRPass` exist in r187 and are
not in r188. Old tutorials will not import. The AO left in r188 is the node version for `WebGPURenderer`.

| `GTAONode` setting | Default | Official example |
|---|---|---|
| `radius` (world units) | 0.25 | 0.4 |
| `samples` | 16 | 16 |
| `thickness` | 1 | 1 |
| `resolutionScale` | 1 | 0.5 |
| `useTemporalFiltering` | false | true, with TRAA |

- Feed it to the ambient term with `builtinAOContext`, as the example does.
- Godot starts at radius 1.0 and intensity 2.0 (**read**). Never copy a radius between engines.
- **Cost (reported,** XeGTAO, High preset at 1920x1080): 0.56 ms on an RTX 2060, 2.39 ms on a laptop's integrated chip.
  Another engine: order of size only.
- **Check:** show the AO buffer alone. An open floor is white. A thin pole before a far wall leaves no dark halo.

## 5. Roughness and noise at three scales

- Give each material its own mean roughness first. Then vary it.
- **Read:** base colour 50 to 240 sRGB for non-metals (30 at the very lowest), 170 to 255 for metals. Metallic 0 or
  near it, or metal. Reflectance 4% by default, water 2%, skin 2.8% (Filament).
- **Read:** Three.js holds roughness at 0.045 or more, and raises it where the **mesh** normal turns fast. A fine
  **normal map** gets no such help: it needs mipmaps.

| Scale | Size | Changes | Amount (idea) |
|---|---|---|---|
| Large | 2 to 20 m | tone, breaks tiling | colour ±5%, roughness ±0.05 |
| Medium | 10 to 50 cm | patches, damp, polish | roughness ±0.1 to 0.2 |
| Fine | 2 to 10 mm | grain | roughness ±0.05, small normal |

1. Read noise in world or object position, never screen position.
2. Noise made in the shader has no mipmaps. Fade each scale before its wave is 2 pixels wide (use `fwidth`).
3. Join a base and a detail normal with reoriented normal mapping, or the cheaper UDN formula in real time
   (**reported**, Filament). Do not average them.

**Cost:** each noise layer is paid on every painted pixel. Bake to textures what does not move (**idea**). Mipmaps
against flake sparkle were **measured**: [car paint](car-paint-and-sun-shadows.md).

**Check:** move the camera slowly for 5 seconds: no sparkle, no swimming. From far away, no tile grid.

## 6. Surface imperfections

Each mark needs a cause. Without one it reads as dirt on the lens.

| Cause | Where | Colour | Roughness |
|---|---|---|---|
| Rubbing | handles, step noses, corners | base shows | lower |
| Dust | flat tops, inner corners | grey-brown | higher (idea; a source's scanned props did not have rougher tops) |
| Rain runs | under sills and edges | darker streaks | changes |
| Splash | lowest 0.5 m of walls | darker | lower while wet |

All **idea**. Drive colour, roughness and metallic from **one mask**.

**Cost:** one mask texture. Decals that overlap cost pixels.

**Check:** in flat light you can say what made each mark.

## 7. Planar reflections

For one flat mirror, a polished floor or a calm pool. It **draws the scene again** from a mirrored camera.

- **Read:** Three.js `Reflector` defaults to 512 x 512 with 4 MSAA samples. It skips drawing when you are behind it. It
  does not update shadow maps again. It works with `WebGLRenderer`.
- Hide small objects from it: take `mirror.getReflectionCamera(camera).layers` and disable the layer you put them on
  (**read**: that camera is a clone of yours; not tried).
- Turn it off beyond a set distance or out of view. **Idea:** half the screen resolution is a good start.
- Blend by view angle. A floor is not a mirror when you look straight down.

**Cost:** nearly a second pass of draw calls and triangles. Less resolution saves pixels only.

**Check:** walk up to it: feet meet their reflection, and no edge of the reflection is missing.

## 8. Light through skin, wax and leaves

Two different things:

- **Back light through thin parts** (ears, leaves, curtains). **Read:** Three.js `MeshSSSNodeMaterial` (WebGPU) needs
  `thicknessColorNode`. Defaults: distortion 0.1, ambient 0, attenuation 0.1, power 2, scale 10. Paint a thickness map.
- **Soft skin**, where light moves sideways under the surface. Godot has subsurface scattering in Forward+ only
  (**read**). The back-light material above does not do this.
- Naming trap: in Three.js, `SSSNode` is screen-space **shadows**, not subsurface scattering (**read**).
- Burley's profile has two fits for a scale `s` (**read**, appleseed; A is albedo). The width is `d = l / s`, so a larger `s`
  scatters less. Use `s = 1.85 - A + 7*|A - 0.8|^3` when `l` is the mean free path, and `s = 3.5 + 100*(A - 0.33)^4` when `l` is
  the diffuse mean free path. Do not mix them. Keep the absolute value.

**Cost:** back light is cheap. Screen-space skin adds blur passes (**idea**).

**Check:** light an ear from behind: it glows, the skull does not. Scale the head and world unit together: same picture.

## 9. Volumetric light

Use it where a beam says something. For plain distance, use height fog.

| | Read from |
|---|---|
| Godot: length 64 m, anisotropy 0.2 | engine source |
| Three.js `GodraysNode`: 60 steps, half resolution, density 0.7, `maxDensity` 0.5. Needs a light with shadows | addon |
| Three.js `VolumeNodeMaterial`: 25 steps; the example uses 12, with Bayer dither and a Gaussian blur of 0.6 | source |

- Shorten the range before you add steps or cells.
- Dither the ray start to hide bands, then blur or reproject.
- With reprojection, fast lights leave trails (**reported**, Godot docs). Keep muzzle flashes out of the fog.

**Cost:** pixels x steps. **Calculated:** half resolution with 12 steps is 3 steps per screen pixel; full with 60 is 60.

**Check:** turn quickly: no trail, no bands. The thing the player must see still reads through the fog.

## 10. Particles

Fire, smoke, lightning and blasts by formula: [effects](effects.md).

- Born at the exact contact point and frame. Direction follows the force, colour follows the surface.
- **Read:** Three.js `softParticles` (nodes; `distance` 1, `contrast` 2) fades a sprite where it meets geometry.
- **Read,** Godot: `Preprocess` starts a system already full. Low `Fixed FPS` with `Interpolate` saves work. Set the
  `Visibility AABB`, or the system can vanish.
- **Idea:** dust 0.3 to 0.8 s, sparks 0.2 to 0.5 s. Fade out.

**Cost:** overdraw, not count. **Calculated:** 200 sprites, each 10% of a 1080p screen, shade 41 million pixels, 20
full screens. Fewer and smaller wins.

**Check:** pause at an impact: you still see what was hit. No straight line where a sprite cuts the ground.

## 11. Motion blur, then colour grading

**Motion blur.** Only if the game is fast, and always with an off switch. It runs on HDR colour, before bloom and tone
mapping. A 180 degree shutter means a streak of **half** the movement of one frame.

- **Read:** Three.js `motionBlur` takes 16 samples along the velocity you give it, with no depth test. Its velocity is in
  clip units (-1 to 1) and y up; texture coordinates are 0 to 1 and y down. So by our reading, passing it raw gives a
  streak of **2 frames**. For 180 degrees pass `velocity.mul(vec2(0.25, -0.25))`. **Not run.** The official example
  passes it raw, times a slider.
- A game (**read**, earthonline) uses 9 or 13 depth-aware samples, at most 20 px at 1080p, off on camera cuts.
  A later reading found up to 14 taps a side ([steady pictures](steady-and-cheap-pictures.md)).
- **Cost:** samples x pixels.
- **Check:** pan so a point moves 100 px in a frame: its streak is 50 px. A still scene is sharp. Try a diagonal move.

**Grading.** Order: exposure, white balance, contrast, colour. **Read:** Godot adjustments and the Three.js LUT example
(`LUTPass` after `OutputPass`) both work after tone mapping. Do not repair light here. Film grain: one game uses 0.6% of
the signal at middle grey (**read**). Keep one hue for gameplay signals.

- **Cost:** one pass, or none if you join it with tone mapping.
- **Check:** in greyscale the player and the goal still stand out. The grey ball is still grey.

## When is a custom shader worth it?

Write one only if all are true:

1. You can name the fault, and standard parameters, maps and layers (coat, sheen, transmission) cannot fix it.
2. It depends on something a texture cannot hold: position, time, depth, view angle.
3. You can test it on a flat plane and a ball, and time it on the target device.

Good cases: wetness line, blend by height, wind, water. Poor cases: a colour change, dirt that never moves.

**Read:** in Three.js, the newer effects above are nodes for `WebGPURenderer`, and its common renderer never calls
`onBeforeCompile`. Choose the renderer before you write shaders.

## When it looks wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| Stripes on lit surfaces | wide shadow area, no bias | step 3 |
| Shadow starts away from the foot | plain bias too high | lower it, contact shadow |
| Dirty corners in full sun | AO on direct light | indirect only |
| A highlight from nowhere | sun in the HDRI, or rotations differ | step 2 |
| Sparkle in motion | detail smaller than a pixel | mipmaps, fade, more roughness |
| Blur streak far too long | raw velocity | step 11 |
| Sprites cut in a line | no depth fade | soft particles |
| Sunlit red never pales | per-channel curve (**reported**, earthonline) | try AgX or Neutral |

## How to check it all

Same three views before and after, at the same exposure. Milliseconds for each effect, on minus off, on the target
device. A 10 second camera move with no sparkle, trails or jumps. Write down what was not run.

## Not done

- Nothing was rendered or timed. Measured values come only from the linked car paint and shadow tests.
- Not covered: baked lightmaps, probes, global illumination, Unreal, Unity.
- The motion blur scale is from reading the code. Test it before you depend on it.

## Sources

| Source | Version | Licence file seen (31 December 2026) |
|---|---|---|
| [Three.js](https://github.com/mrdoob/three.js/tree/r188) | r188, `ef8cc64` | MIT |
| [Filament](https://github.com/google/filament/tree/4ba9a34739acd325f3fad13cbd5fde3ca8b33eac), document `Filament.md.html` | `4ba9a34` | Apache-2.0 |
| [Godot docs](https://github.com/godotengine/godot-docs/tree/c8f2332886da21343019345a29ba1c574d434576/tutorials/3d) | `c8f2332` | CC BY 3.0 |
| [Godot](https://github.com/godotengine/godot/tree/4.8-stable) source | 4.8-stable, `6b1d992` | not opened |
| [earthonline](https://github.com/duolahypercho/earthonline/tree/0293a06310fa418cc82f98e9513ccd3db8329dc8) | `0293a06` | Apache-2.0 |
| [appleseed](https://github.com/appleseedhq/appleseed/blob/c4ba82893febd711befb194f905e955d3ee143a3/src/appleseed/renderer/modeling/bssrdf/sss.cpp) | `c4ba828` | not opened now |
| [XeGTAO](https://github.com/GameTechDev/XeGTAO) | `a5b1686` | not opened now |

Godot docs are CC BY 3.0 (`LICENSE.txt`). No code was copied. This is not legal advice.
