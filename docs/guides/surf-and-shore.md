# Surf and shore: waves that break, run up and leave wet sand

A beach where waves slow, break, run up the sand and push a swimmer. For the water itself (light, colour, the waterline, the open
sea) see [Water that the camera can cross](water.md).

**How far to trust it.** We have not built any of this. Unless a line says otherwise it was seen in the source code of
[Earth Online](https://github.com/duolahypercho/earthonline) (commit `cef5689`) or [Crest](https://github.com/wave-harmonic/crest)
(commit `03cad68`) and not run by us. **Our sum** means that we calculated it. Some renderer parts of Earth Online are under the
Unreal Engine licence, so take the method and write your own code.

## Decide first

| Question | Why |
|---|---|
| Is the beach a simple slope or a real seabed? | Simple slope: one formula gives the waves (step 2). Real seabed: cook a map once (step 3) |
| Can the player stand in it? | Then the CPU needs the same waves as the GPU (step 8) |
| How high is the highest camera? | Coarse meshes turn the shoreline into saw teeth (step 5) |

**When time is short:** do steps 1, 2 and 5, the damp band of step 6 and the depth foam of step 7. No simulation is needed.

## 1. Know the beach

- A first model: `depth = min(0.12 + s / 55, 12)`, with `s` the metres offshore and depth in metres.
- Real beaches differ a lot. From elevation data: at each point of the waterline, take a line along the distance to shore, fit a
  straight line to the samples between mean lower low water and mean higher high water, and take the median for each beach.
  Accept only slopes from 1:100 to 1:4, because steeper is usually a seawall.
- The author reports 1:10, 1:17 to 1:19 and 1:42 to 1:46 on three beaches, against one assumed 1:55. An 8 m grid reads steep
  faces too gentle.
- **Check:** a made-up profile of 1:12 must come back as 1:12.

## 2. Waves from a formula, with no simulation

The time a wave needs to travel over a straight slope has an exact answer. So each frame is a function of position and time: no
state, the same result on CPU and GPU, and you can scrub time backwards.

```
k = 1/55        g = 9.81 m/s2        s = metres offshore
t(s) = 2 * (sqrt(k*s + 0.12) - sqrt(0.12)) / (k * sqrt(g))          seconds, up to 12 m depth (s = 653 m)
past that:  t(s) = t(653) + (s - 653) / sqrt(g * 12)

P = (t(s) + time) / T + wobble(along the shore)                     T = period, 11 s
m = round(P)        which wave
u = P - m           -0.5 to 0.5: below 0 the crest is coming, above 0 it has passed
```

Our sum: `t(s)` agrees with a numeric integral of `1 / sqrt(g * depth)`.

### Where it breaks

`a` is the amplitude (half the wave height) at 10 m depth. `d` is the local depth.

```
shoaled amplitude   as = a * (10 / clamp(d, 0.35, 10))^0.25          Green's law: waves grow in shallows
breaking depth      Db = (3.556 * a / 0.78)^0.8                      solves 2 * as = 0.78 * d
breaking state      b  = (Db - d) / (0.13 * Db)
bore weight         smoothstep(0.85, 1.35, b)                        0 = swell, 1 = bore (a rolling white front)
bore height         min(0.6 * H, 0.75 * d)                           H = 2 * as
```

| `a` | Breaking depth (our sum) | Distance offshore on the 1:55 slope (our sum) |
|---|---|---|
| 0.25 m | 1.1 m | 54 m |
| 0.6 m | 2.2 m | 116 m |
| 1.2 m | 3.9 m | 208 m |

**Check:** raise the amplitude. The break line must move seaward as `a^0.8`.

### The shape of one wave

A sine never looks like surf.

```
before breaking
  phi = u - skew * (1 - cos(2*pi*u)) / (2*pi)          skew 0 to 0.55, steepens the front
  c   = (cos(2*pi*phi) + 1) / 2
  y   = 2 * as * (c^p - 1 / sqrt((p + 0.25) * pi))     p from 1 to 3 as the wave shoals
```

- The subtracted term is the mean of `c^p`, so the mean water level stays put. Our sum: this holds within 0.01 `as` without skew.
  **With skew 0.55 it does not:** the mean level rises by about 0.1 `as`. If you mind, measure the mean and subtract it.
- After breaking: the front is a face over the last 9 % of the period, and the back falls as `exp(-7 u)`.
- **Check:** draw a side view at 6, 3 and 1 m depth: sharp crest, lean, steep face, long back.

### No two waves alike

Without this the surf is a set of ruled bands.

- Height times `0.55 + 0.6 * abs(sin(m * pi / 7))`: sets arrive about every 7 waves. Add a random ±10 % for each wave.
- Along-shore sines that shift with `m`, and a sandbar with rip channels that cuts the height 20 %.
- Lobes 15 to 90 m long in the timing, 0.02 to 0.045 of a period, different for each wave.
- Where `abs(u) > 0.25`, blend the amplitude with the next wave, so no seam shows where `m` changes.
- **Check** from above: no two crests parallel for long, and no line where `m` changes.

## 3. A real seabed: cook once, read at run time

Crests then bend round headlands and bars, and sheltered coves calm down, for the price of one texture read.

1. Grid of 6 m. Wave speed in each cell from the swell period and the depth, with a close formula for the wavelength
   (Fenton and McKee):

```
L0 = g * T^2 / (2*pi)                                       wavelength in deep water, metres
L  = L0 * tanh(((2*pi/T)^2 * h / g)^0.75)^(2/3)             h = depth, metres
c  = L / T                                                  our sum: within 1.7 % of the exact solution
```

2. Arrival time `T(x, z)` by fast marching on `|grad T| = 1 / c` (a method that fills the grid in order of arrival).
3. Carry the energy flux (energy times group speed) down `grad T` in the same order. Height factor `Kr = sqrt(flux ratio)`, at
   most 3. On shoals deeper than 4 m, cap it so that the wave height stays under 0.78 `h`.
4. Average 5 directions with Gaussian weights, and blur 24 m to imitate diffraction.
5. Store depth, `Kr`, arrival time divided by period, and distance to land in one RGBA16F texture.

Two traps. Rays over a raw fine survey make false bright and dead stripes, because of sand waves 30 to 220 m long: smooth the
bed by sigma 50 m for this step only, never below half the true depth. And empty land cells spoil filtered reads at the shore:
grow known values into them first, up to 24 passes of 4-neighbour means.

**Check:** lines of equal `T` turn parallel to the shore, and `Kr` has no thin streaks.

## 4. Shallow water without the breaking model

For gentle water, lower each wave band by its wavelength and the depth: `weight = saturate(2 * depth / wavelength)`, applied at
0.95 strength. A wave starts to feel the bottom when the depth is under half its length. Long waves die first.

- Around islands, let the seabed fall to about half the longest wavelength, or a step and a line of foam appear.
- Clear the depth texture to "very deep", never zero. When you render depth from the terrain, force full terrain detail, or
  waves cut through the beach.

## 5. Swash: the thin sheet that runs up the sand

Treat it as a **water level**, not a height over the ground. Then it meets whatever ground is drawn.

```
w     = fraction of the period since the last crest reached the waterline (0 to 1)
runup = a * (0.9 * cusp * smoothstep(0, 0.2, w) * (1 - smoothstep(0.2, 0.98, w))^1.4 - 0.08)
water = max(sea level with waves, runup)                 a capped at 0.7 m; cusp varies along the shore
```

The edge advances in 20 % of the period, then drains, and uncovers sand between waves.

- **Saw teeth:** water cells over about 2 m cannot carry 30 to 60 m cusps, and dark triangles poke through the sand. Fade the lift
  on land to a flat 5 cm as vertex spacing goes from 1.8 to 9 m. Fade the surf shape out between 1 and 2.5 m spacing, and keep
  only its shading and foam.

## 6. Wet sand

| What | Value |
|---|---|
| Wet colour | dry x (0.47, 0.48, 0.50), saturation x 1.18, mixed in at 0.9 |
| Wet roughness | from 0.46 dry to 0.22 to 0.24 |
| Film just after the water left | normal blended 0.5 to 0.86 towards vertical, roughness 0.03 to 0.11, colour x 0.9 more |
| Damp band | fades out between 0.3 and 0.65 m above sea level |
| Film band | fades out between 0.12 and 0.42 m, patchy with noise |

Keep the damp fringe apart from the mirror film. Only darker reads as a grey slab. A mirror band everywhere reads as plastic.

**Give the sand a memory** of four values per cell, each with its own decay time:

| Value | Set when | Fades in (time constant) |
|---|---|---|
| Wetness | covered | 15 to 24 s, random for each patch |
| Mirror film | covered | 6.5 s on flat sand, 3.2 s on steep |
| Foam | carried back with the water plus 2.5 % of the wind | 2.8 s dry to 6.2 s wet |
| Strand line | only while water retreats; the next advance washes it off | 7.5 s |

- **Sawtooth trap:** a band edge keyed to terrain vertex height follows the grid diagonals on a flat beach. Compute the foreshore
  height instead: `max(distance to shore, 0) * slope`, plus noise of 0.12 m and 0.07 m, measured from sea level.
- **Check** at low sun: a thin band by the water reflects the sky, and above it the sand is dark but matt. Freeze the waves: the
  shine goes in seconds, the dark patch in tens of seconds.

## 7. Foam and colour in the surf

- **Foam by depth:** add `2 * dt * saturate(1 - depth / 0.65)` each step (`dt` in seconds, `depth` from the moving water surface
  to the bed). The line then moves with each wave. After a teleport, use a large step so the foam is there on the first frame.
- How to store, age and draw foam: see [step 7 of the water guide](water.md).
- **Seam trap:** if foam age is `fraction of the phase x period`, it drops to zero at each new phase, also in gaps with no new
  roller, and draws a hard line along the crest. Blend from the age of the previous wave to the new one over `u` from -0.09 to 0.
- **Sandy water:** in the surf zone, mix the water towards absorption (0.42, 0.34, 0.55) per metre, scattering 1.5 and
  backscatter 0.03 (the terms of step 3 of the water guide). Scale by `smoothstep(0.05, 0.35, water column)`, so under 5 to 35 cm
  the sand shows. Use 75 % less on the rising face of a wave and a fifth on sheltered beaches. It ends by 450 m.
- **Check:** compare the face of a wave, the foam trough and the ankle-deep edge. Surf is grey green to tan, not tropical blue.

## 8. Push swimmers and floating things

```
H = bore height, d = still depth under the body (metres)
c = sqrt(g * (d + H) * (2*d + H) / (2*d))        speed of the front
u = c * H / (d + H)                              speed of the water behind it
```

Pulse it: rise over the last 4 % of the period before the crest, then fall as `exp(-t / 1.5 s)`. Push nothing seaward at the
surface, because the return flow runs near the bed. Compute breaking from the real depth under the body, not from the model slope.
**Check:** a float in the surf zone steps shoreward with each bore and only then. Buoyancy is in the
[water guide](water.md).

## 9. Optional: a small simulation around the player

For real run-up, backwash and flow round rocks. The far sea stays as above.

- A grid of 256 x 256 cells of 0.75 m follows the camera: shallow water equations, MUSCL minmod, Audusse bed correction with a
  Rusanov flux, so still water stays still. Dry under 0.05 mm of depth.
- Speed `u = h*q / (h*h + 0.0005)` (`h` = depth, `q` = depth times speed), at most 4.5 m/s. Friction: divide `q` by
  `1 + dt * (cf * abs(u) / max(h, 0.02)^(4/3) + 0.12)`, with `cf` = g times Manning n squared. Thin draining sheets soak in at 1 to 4 mm/s.
- Time step `0.42 * dx / (2 * cmax)`, `cmax = sqrt(9.81 * depth) + 4.5`, depth clamped to 2 to 16 m; 2 to 8 even substeps.
- Feed it softly: offshore and in a 10-cell border, pull depth and flow towards three oblique wave trains by
  `clamp(dt * 4.2 * weight, 0, 0.85)`. A hard edge value reflects waves.
- **Check:** with no forcing, still water stays flat. At 30 fps over the deepest cell, no NaN and no checkerboard.

[Sources, one by one](../sources/README.md)
