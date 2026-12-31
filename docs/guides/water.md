# Water that the camera can cross

Sea, lake or harbour water that holds from above, from below and with the lens half under it. For waves that break on a
beach, the swash and wet sand, see [Surf and shore](surf-and-shore.md).

**How far to trust it.** We built most of this once, in Three.js r188 on an Apple M1 at 1080p, with gentle waves: the
largest has 50 cm from crest to trough. Each part says one of these:

| Mark | Meaning |
|---|---|
| **Measured** | we have a number of our own from that build |
| **Built** | it is in our build and looked right, but has no number apart |
| **Read** | a rule from the source code of [Earth Online](https://github.com/duolahypercho/earthonline) or [Crest](https://github.com/wave-harmonic/crest). We did not try it |

**Our sum** is a calculation of ours, not a test in a game. Parts of Earth Online are under the Unreal Engine licence: take the
method and write your own code.

No other engine, phone or WebGPU was tried. The numbers show that the program follows the formulas, not that it matches a
real sea.

**A short version of these steps did not help an agent.** We gave it as a skill to one of two agents with the same job, once.
Four of four judges, who did not know what the test was, chose the water of the agent without it. So the skill is not here.
Nobody has tried the whole guide in that way. The judges marked these faults, so look for them in your own water:

- A thin black line at the lens looks like a cut.
- With the camera on the surface, a floating object is cut in two by a band.
- From 5 m down the rocks disappear, and the player gets lost.

## Decide first

| Question | Why |
|---|---|
| Open sea, coast, bay or river? | It fixes colour, visibility and fog together |
| Lowest and highest eye? | It fixes the mesh, the filtering and whether repetition shows |
| Does the camera touch the water? | If not, the `Water` addon of Three.js costs about 1 ms and may be enough. It is a flat plane: it draws nothing when the camera is below it (measured) |
| Is the bottom visible? | Then you need a real seabed and the depth of the scene |

A pixel near the horizon is centimetres wide and many metres long. Filter each direction by its own size.

**When time is short:** do steps 1, 2, 3 and 5.

## The passes, in order

### 1. Wave shape: measured

- One list of waves and one clock, for the shader and for the CPU. Five Gerstner waves, total steepness under 1.
- If they also move sideways, search back for the point that moved over the camera. Error against the drawn mesh over
  2,341 points, less than 15 m from the camera: 5.1 mm at worst, 0.7 mm on average.
- Mesh dense near the camera and past the horizon. Fewer sectors (160 for 256) saved no time and raised the error to 6.3 mm.
- **Fails:** from 20 m up, five waves and one ripple tile show a regular weave in the path of the sun. Use more waves.

#### Open ocean around a moving camera: read, not built

Use this when the sea is large and the eye goes from a swimmer to an aircraft.

1. **Rings.** Square patches around the camera, each ring double the size. In the vertex shader:

```
d = max(abs(dx), abs(dz))                 distance from the ring centre, metres
morph = d / ringScale - 1                 then remap: clamp((morph - 0.15) / 0.70, 0, 1)
```

   Snap the mesh origin to 2 grid steps. In each cell of 4 grid steps, where the vertex offset in the cell is under 0.375, add
   `offset x morph x 4 grid steps`. **Check** in wireframe
   while you fly and climb: no cracks, no pops.
2. **Scale with height.** Camera height above water, minus 4 m, clamped between 8 and 1.99 x 256, rounded down to a power of
   two. The fraction left over fades the finest shape out and the coarsest normals in. Add the largest wave height so detail
   stays when waves are near the lens, smooth the water height (0.05 per frame) and snap it on teleport.
3. **Keep data still.** Each level of data (shape, foam, ripples) moves only in whole texels of its own, and last frame is read
   by world position. Each level holds one band of wavelengths, at least 4 texels long. **Check:** freeze time, move the camera:
   the height at a fixed world point must not change.
4. **Far from the origin.** Shift the origin only in steps of wave resolution x largest wavelength (16 x 256 = 4096 m in Crest's
   example), and shift the simulation textures with it. Any other step changes every wave phase at once.

**If you use wave spectra (FFT):**

- Give each cascade (one repeating tile) its own band. Crest uses 16 tiles that double from 0.5 m, and keeps in each only the
  cells whose larger frequency index is 4 to 7: one octave, nothing counted twice. Seed by cell and round frequencies to a loop
  period, so the sea is the same on every run.
- Feed energy only to the wave that travels downwind. If `h0(k)` and `conj(h0(-k))` both get the energy of `k`, half the waves
  run upwind and the variance doubles. **Check:** the pattern moves downwind and its height variance matches the spectrum.
- Physical spectra look calm and are hard to direct. Crest sets power per octave by hand, then removes long waves that the wind
  cannot make: `x exp(-0.74 * (g / (U * w))^4)` (`U` = wind in m/s, `w` = wave frequency in rad/s).

### 2. Light on the surface: built

- Reflection of 2 % looking straight down, rising towards the horizon.
- When a pixel outgrows a wave, take that wave out of the normal and **add its slope variance to the roughness** (to `alpha` squared, not
  to the slider that a material calls roughness). If you
  only delete it, the far sea turns into a mirror.
- Draw small ripples once per frame into a repeating slope map of 512 px, with the squared slope in a third channel. The
  variance that a pixel lost is the mipmap of the squared slope minus the square of the mipmap of the slope. The slope map cut the added cost at 200 m from 5.8 to 4.2 ms (measured).
- Look at it from 2 m: the far sea must be darker than the sky just above it.
- **Thin crests glow against the sun** (read, Crest): `saturate(0.6 - 0.12 * J)` (`J` of step 7) times a power of the view
  towards the sun.
- **Dark patches on steep waves** (read): folds fool the front face flag. With the eye over 2 m above the water, shade as from
  above; over 2 m below, as from below.

### 3. Colour from what is in the water: built

Do not paint the sea. Choose the water, and take colour, visibility and fog from the same data.

- `Kd` is the loss of daylight going down. `c` is the loss of a sharp image along the view, and is larger. With one number
  for both, the water is too clear for images or too dark for light.
- Loss per metre, red / green / blue, calculated by us from the water types of Earth Online with the sun at 30 degrees from
  the vertical. The two `c` with a star are a guess of ours, used in the build: the source does not give them.

| Water | `Kd` | `c` | Look |
|---|---|---|---|
| Open ocean | 0.29 / 0.073 / 0.033 | 0.29 / 0.11 / 0.08 | deep blue |
| Clear coast | 0.32 / 0.10 / 0.11 | 0.52 / 0.37 / 0.44 * | blue green |
| Lake | 0.30 / 0.087 / 0.079 | 0.35 / 0.18 / 0.20 | dark blue green |
| Turbid bay | 0.45 / 0.26 / 0.44 | 1.9 / 1.9 / 2.3 * | grey green |
| Silty river | 1.2 / 1.4 / 3.6 | 6.8 / 7.2 / 9.5 | brown |

- Use data for your place if you have them.
- To mix two waters, mix what is in them and then compute the colour. Do not mix the final colours.

**The formulas** (read). For red, green and blue, choose in 1/m: `a` (absorption), `b` (all scattering), `bb` (its backward part).

```
u   = bb / (a + bb)
r   = 0.0949*u + 0.0794*u^2
Rrs = 0.52*r / (1 - 1.7*r)                              light leaving the water = Rrs x daylight falling on it
Kd  = 1.15*a + 4.18 * (1 - 0.52*exp(-10.8*a)) * bb      1/m; 1.15 is for the sun at 30 degrees from the vertical
c   = a + b                                             1/m, loss along the view (not a + b + bb)
```

These give `c` from the data, with no guess like the starred values above. **Check:** open ocean gives blue
over green over red, a pond is highest in green, a silty river in red.

### 4. Bottom and depth: built, measured in part

- Bottom seen = its colour x exp(-`Kd` x depth - `c` x path through the water). The depth is vertical. The path is the
  slanted way from the bottom to the surface, or to the eye if the camera is under water. The air does not count.
- The water also adds its own light along that path. Without it, deep water is black.
- Put a white post with a mark each metre. Red goes first. From under water, the daylight on ours fell as `Kd` says, within 0.3 %
  on the coast and 0.14 % in the bay. That checks the program and not the view from above.
- **Behind a wave there may be sky, or land higher than the water.** Treat both as deep water. Without this, a strip of sky
  covered 16 to 21 % of the water pixels at the line, and our numeric checks did not see it.
- If you shift the read of the scene with the normal, reject a read that lands on something in front of the water
  (built).

#### Caustics: read, not built

Light patterns from direct sun on the bed. They must keep the mean brightness, blur with depth, and vanish in shadow.

- **Cheap, from a texture** (Crest): multiply the bed by `1 + strength * (sample - mean grey)`, two scrolling samples at two
  scales bent by the normal map, with a coarser mip far from a chosen focus depth.
- **From the real waves** (Earth Online):

```
entry point = bed point xz + sunDir.xz * depth / sunDir.y          sunDir points to the sun
H = 2x2 matrix of second derivatives of the water height there (1/m); n = 1.333
brightness = clamp(1 / max(abs(det(I + depth * (1 - 1/n) * H)), 0.3), 0.45, 2.5)
```

  A flat surface gives exactly 1. To blur, scale the curvature of each wave band by `s^2 / (s^2 + spread^2)`, with `s` the size
  of that band's waves and `spread = slant depth * (0.00465 + 0.25 * RMS slope)`, both in metres.
- Measure depth from the water height above the point, not from flat sea level. **Check:** the mean brightness of a large patch
  of bed is the same with caustics on and off.

### 5. From below: measured in part

- Beyond 48.6 degrees from the vertical all light reflects, so the sky fits in a circle about 97 degrees wide. Ours was
  97.1 from 1, 5 and 15 m deep, with flat water. Outside it, show the colour of the water, and the bottom reflected if it is near (we did not do that part).
- Looking up is bright and looking down is darkest. One flat fog colour fails this (built).
- Without caustics, particles or a change of exposure, 5 m down looks dark and empty. That part is missing in our build.

**Exposure under water** (read, Earth Online). A plain auto exposure turns everything into a grey noon.

```
meter = exp(0.25*ln(Lup) + 0.5*ln(Lmid) + 0.25*ln(Ldown))     computed radiance ahead, and 0.35 higher and lower
                                                              (vertical part of the view direction)
gain  = clamp((0.12 / pi / meter)^0.85, 1, 32)                at most 5 stops
white = clamp(sqrt(level / light), 0.6, 2)                    per channel: removes only half the colour cast
```

- `0.12 / pi` is in the radiance units of that renderer, so set your own target. `light` is one channel of the light at that
  depth, and `level` its overall brightness. Keep the air exposure fixed while the eye is under.
- **The picture breathes as crests pass:** use depth under the wave near the surface and blend to still water depth with
  `smoothstep(0.08, 1.5, depth)`. **Check:** 3 m down with a still camera, mean brightness holds.

**Particles** (read). Without near motion there is no scale: drift specks of 0.4 to 6 mm with the water, within 4 m of the eye.

### 6. The waterline: measured

- Test each pixel of the near plane against the plane of the wave at the camera. It differed from the exact wave in 0.10 %
  of the pixels.
- Rising 1 cm per frame, the largest change was 21 % of the screen level and 17 % rolled 45 degrees. We checked 25 frames
  and did not watch it as a video.
- With short, steep waves the plane can fail. Crest draws the surface into a mask instead (read): +1 where the top side shows,
  -1 for the under side, after filling below the horizon. It drops near plane pixels and fills one-pixel holes where 4 straight
  or 4 diagonal neighbours agree. It costs a second draw of the water. **Check:** half under a choppy sea, step through frames
  and look for sparkles on the line.
- **A thin black line reads as a cut** (read). Sample the mask 1, 2 and 3 steps across the line and multiply by 0.9 for each one
  that differs from the pixel. The darkest value is then about 0.73.

### 7. Foam: read, not built

- **Each patch of foam has a cause:** a squeezed crest, old foam that drifts, the last wave on the shore, a rock or a hull. A line
  at constant depth looks false. Light foam like matt ground, or it glows at dusk.
- Sand below the last wave is darker and smoother, and dries late: [Surf and shore](surf-and-shore.md).
- **Birth and age** (Crest). Keep foam in its own texture, updated 30 times a second:

```
F = F_last(position - dt*flow) * max(0, 1 - 0.8*dt)
J = (1 + dDx/dx) * (1 + dDz/dz) - (dDx/dz) * (dDz/dx)      D = sideways wave displacement; 1 = flat, low = squeezed
F = F + 5 * dt * strength * saturate(0.55 - J + 0.7*m)     m = variance of waves too small for this level of detail
```

  `dt` is in seconds. Without `m`, far foam vanishes. **Check** the raw texture: patches trail behind crests, and near and far
  levels match.
- **Amount from wind** (Earth Online), with no hand tuned threshold:

```
W = 3.84e-6 * U^3.41                          fraction of the sea that is white, U = wind in m/s, trails included
sigma = chop * amplitude * sqrt(mean square slope)          spread of J (amplitude = a scale factor on the waves)
foam born where J < 1 - 0.95 * sigma * q      q: a standard normal value exceeds q with probability "share"
```

  `share` is the part of `W` for that cascade (split by steepness), divided by how much its trails multiply the cover (4.5, 5.2
  and 3.7 at a foam life of 3.3 s). Counting trails twice gave its author 2.5 times too much foam. Our sum: `W` is 0.17 % at
  6 m/s and 3.9 % at 15 m/s. **Check** by counting white pixels at two winds.
- **Draw it by eroding, not fading:** `cover = smoothstep(1 - F, 1 - F + feather, foamTexture)`. Little foam shows only bright
  specks, much foam fills in. Faded foam looks like milk.

### 8. Floating objects and wakes: read, not built

**Ask the height in the right place.** With sideways waves, search for the point that moved there, as in step 1 (Crest: 4 times).
Use one function for speed, chop and depth damping in CPU and shader, or [boats leave the water](rivers-roads-and-boats.md).

- Drop waves much shorter than the hull: for a smallest length `L`, use a level with cells of `L / 4`. Never read the coarsest
  level, which only fades waves in and out.
- **GPU waves, CPU physics:** send all points in one compute pass and read them back a few frames later, without a stall. Crest
  allows 7 reads in flight (4 was not enough on Linux) and keeps each request 10 frames, because physics may skip frames.
  Normals come from 3 points 0.1 m apart, velocity from the last two reads. **Check:** 50 Hz physics at a high frame rate: no
  stutter, no drop to sea level.
- **Buoyancy with a few probes.** For each probe under water, push up with `area x weight / total weight x 1000 x g x depth`
  (newtons, with `area` in m2 and `depth` in metres; Crest calls the first factor a multiplier). Drag against the velocity
  relative to the water: up 3, sideways 2, forward 1. **Check:** on flat water the boat settles; on swell it does not buzz.

**Wakes and ripples.** A height field per level of detail, 60 steps a second:

| Guard | Value |
|---|---|
| Wave speed | `sqrt(g * L / (2*pi))` with `L` = 2 texels, at most `0.7 * texel / dt` |
| Damping | velocity x `1 - min(1, 0.05 * dt)` |
| Land | depth 0 or less gives zero, so ripples bounce |
| Bad values | reset any NaN or infinity to zero: they appeared after about an hour |
| Range | not stable past about 10 km from the origin |

- Each object pushes by its velocity relative to the water. The push fades as `exp(-(0.5 * depth / r)^2)` under water (`r` =
  radius). Skip levels whose texel is larger than `r`, reject teleports and clamp the speed.
- **Fixed step, fast screen:** on a frame with no step, still move the texture to the new camera position, or ripples and foam
  jump. Soak for two hours and scan for NaN.

## Cost

GPU milliseconds that the full water adds, 1080p, Apple M1, median of 25 batches in random order, without antialiasing. The limit that we
had written before was 4:

| Camera | Added |
|---|---|
| 2 m | 3.4 |
| 20 m | 3.8 |
| 200 m | **4.2, over the limit** |
| At the line | 1.8 |
| 1 m below | 2.3 |

Leaving out the copy of the scene saved nothing that we could measure.

## When it looks wrong

| You see | Cause | Do this |
|---|---|---|
| A mirror at the horizon | small waves deleted by the filter | add their variance to the roughness |
| Sparkling noise far away | waves smaller than a pixel | fade each one by the size of the pixel |
| Swimming pool colour | painted colour | choose a type of water |
| Clear water and a black bottom | one loss for light and image | separate `Kd` and `c` |
| A strip of sky inside the sea | nothing behind the wave | treat it as deep water |
| Sky everywhere from below | no total reflection | use the critical angle |
| The line and the sea do not meet | two wave lists or two clocks | use one of each |

## Not done

We built none of these: transparent objects, shadows, foam, caustics, shafts of light, breaking waves, wakes, floating physics,
steep waves, or any engine but Three.js.

## Sources

Read in part, as code: Earth Online at commits `0293a06` and `cef5689` (Apache-2.0 for its own code; other parts have other
licences) and Crest at commit `03cad68` (MIT). The text and the build are our own. For Unreal, start with the water tools of the
engine. [Sources, one by one](../sources/README.md)
