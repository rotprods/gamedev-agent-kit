# EddizEge/nobody: skin, eyes, hair and passes

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Very strong techniques with numbers, but heavily fitted to one invented face and written in Turkish.

| | |
|---|---|
| Repository | [EddizEge/nobody](https://github.com/EddizEge/nobody), commit `285b40c797` |
| Licence | MIT (third-party notices: LTC code BSD-style with citation, pcg3d and Inigo Quilez parts MIT) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 12 %: 612 of 4953 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Quality controller"]
  n1["Renderer pass order"]
  n2["Shadow atlas"]
  n3["UV-space lighting"]
  n4["Skin shading"]
  n5["TAA"]
  n6["Compute hair"]
  n7["Eye"]
  n8["Caustic table"]
  n9["Flying water"]
  n10["Water on skin"]
  n11["Sweat"]
  n12["Snow"]
  n13["Breath fog"]
  n14["Air field"]
  n15["Torch"]
  n16["Temperature signals"]
  n17["Wet hair patch"]
  n18["Shader patching"]
  n19["Fitted studio"]
  n0 -->|configures| n1
  n2 -->|feeds| n3
  n3 -->|feeds| n4
  n19 -->|configures| n4
  n1 -->|calls| n5
  n5 -->|feeds| n6
  n8 -->|feeds| n7
  n9 -->|feeds| n10
  n10 -->|feeds| n9
  n11 -->|feeds| n10
  n12 -->|feeds| n10
  n14 -->|streams| n12
  n14 -->|streams| n10
  n14 -->|streams| n13
  n16 -->|configures| n11
  n16 -->|configures| n13
  n10 -->|feeds| n17
  n18 -->|configures| n6
  n15 -->|draws| n4
```

- **Quality controller**: picks tier and frame interval (`src/sayfa/kademe.ts`)
- **Renderer pass order**: shadow views, UV maps, skin, eyes, TAA, hair, DoF, camera (`src/cizici/cizici.ts`)
- **Shadow atlas**: 32 depth views per frame (`src/cizici/golge.wgsl`)
- **UV-space lighting**: visibility, bounce, irradiance, blur (`src/cizici/sekme.wgsl`)
- **Skin shading**: two lobes, scattering, film, fuzz (`src/cizici/yuzey.wgsl`)
- **TAA**: variance clip resolve (`src/cizici/taa.wgsl`)
- **Compute hair**: rasterise, 3 layers, composite (`src/kil/kil.wgsl`)
- **Eye**: analytic cornea, iris, lids (`src/goz/goz.wgsl`)
- **Caustic table**: cornea light on iris (`src/goz/kostik.ts`)
- **Flying water**: position based fluid (`src/su/cozucu.wgsl`)
- **Water on skin**: film and drops in UV (`src/su/deri.wgsl`)
- **Sweat**: beads from pores (`src/alet/ter/ter.wgsl`)
- **Snow**: fall, land, melt (`src/alet/kar/kar.wgsl`)
- **Breath fog**: puffs, ray march (`src/alet/bugu/bugu.wgsl`)
- **Air field**: jet grid for dryer (`src/alet/hava/alan.wgsl`)
- **Torch**: cone, soft shadow (`src/alet/fener/fener.wgsl`)
- **Temperature signals**: slow body responses (`src/alet/isi/isi.ts`)
- **Wet hair patch**: clumps and darkens strands (`src/alet/yama/islak.ts`)
- **Shader patching**: add-ons edit hair shader text before compile (`src/alet/yama.ts`)
- **Fitted studio**: lamps solved from pictures (`src/cizici/studyo.ts`)

## What we took from it

### Frame-time ladder that trades frame rate before sharpness

Order of cuts: cheaper shading (checkerboard skin, light maps every 2nd frame), then internal scale down to 0.81, then one more display refresh per frame and re-pick scale, then scale to the floor, then interval up to 50 ms. Scales 1,1,.9,.81,.73,.65,.57,.5 carry relative costs 1,.91,.83,.76,.69,.62,.55,.49. GPU budget is 0.87 of the interval; go up only if the prediction fits 0.9 of it (0.96 across intervals). The interval is always a whole number of refreshes. [`kademe.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/sayfa/kademe.ts#L2)

- Solves: For a slowly moving portrait, sharpness at 41 fps reads better than 55 fps blurred, and uneven pacing looks worse than a steady longer frame.
- Check: Force a slow GPU (bigger canvas) and log tier, scale and interval. They must settle without oscillating.

### Fit studio lights to target pictures by non-negative least squares

At every sample point of ten pictures compute shadowed transfer for 400 light directions plus one bounce, then solve non-negative least squares for direction, size and power of three lamps. Fix main lamp yaw and width from the eye catchlight. Refit from the real renderer's linear per-lamp images against photo lightness (4100 points): L* RMS 8.1 to 6.3; a second rim source later took it from 5.7 to 4.7. [`studyo.ts:20`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/studyo.ts#L20)

- Solves: Matching materials under guessed lights makes the material numbers absorb the lighting error.
- Check: Render at the fitted lights and report L* RMS against the photo before and after.

### Underloaded GPU looks slow: probe upward, revert, double the wait

A GPU with little work lowers its clock, so measured frame time is longer than the work needs. A controller then never climbs back. Cure: when the card is very idle, try the next tier up; if it does not hold, return and double the wait before the next try. Drop fast and climb slowly with separate up and down thresholds. [`kademe.ts:9`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/sayfa/kademe.ts#L9)

- Solves: A controller that trusts idle timings stays at low quality for ever.
- Check: Start at the lowest tier on a fast GPU. It must reach the top within a few seconds.

### Firefox reports GPU completion only every 100 ms

The author records that Firefox (up to at least 163) reports that submitted GPU work finished only every 100 ms or at the next submit. Frame time then equals the frame interval, so every GPU fell to the lowest tier and 20 fps. Any controller built on onSubmittedWorkDone needs a guard for this. [`sahne_isci.ts:87`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/sayfa/sahne_isci.ts#L87)

- Solves: Silent worst-case quality in one browser.
- Check: In Firefox log raw onSubmittedWorkDone durations; look for quantisation near 100 ms.

### Background GPU jobs must not be timed as frame cost

Load-time jobs (building maps and tables on the GPU) were charged to the frame they ran beside, so the quality tier dropped in the first minute and first-time visitors saw a blurred face. Fix: send one or two job chunks in 3 of 4 frames when budget allows, else every 2nd frame, at most 3 in flight; the tier controller reads only frames with no chunk before them. [`arka.ts:3`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/ortak/arka.ts#L3)

- Solves: First impression is the one that gets degraded.
- Check: Cold load with cache off; the tier must not drop while jobs run.

### TAA resample offset sign: history must undo jitter, not double it

In the jittered projection the pixel shows position plus jitter. A minus sign here doubled the jitter: the whole image moved 0.1 to 0.2 px each frame and looked soft, which reads as a weak filter, not a bug. Resolve uses YCoCg variance clipping 1.5 (2.5 slow, 8 on a still silhouette), blend 0.2 falling to 0.035 when still. [`taa.wgsl:8`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/taa.wgsl#L8)

- Solves: Common, hard to see, and people tune sharpness instead.
- Check: Freeze camera and scene, difference two output frames; only noise should remain.

### Exact strip-pixel coverage for thin strands without jitter

A square pixel projected across a line is a trapezoid: two boxes of widths c=max(|dx|,|dy|) and s=min convolved. With F its integral, coverage = F(d+r) - F(d-r), d distance to the axis, r half width. At the ends multiply by the share of the pixel column inside the segment, so consecutive segments add exactly and the total area is 2·r·length. [`kapsama.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/kil/kapsama.ts#L2)

- Solves: Stable sub-pixel hair with no MSAA and no flicker.
- Check: Sum coverage over an image of one segment; it must equal 2·r·length.

### Strand LOD that keeps count times width constant

Each strand has a rank ro in 0..1 and each distance a fraction f. Below f a strand is full, above 1.6f absent, between it thins. Survivors are widened by dividing by the sum of what was let in (a polynomial fit), so strand count times diameter is the same at every distance. [`kil.wgsl:160`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/kil/kil.wgsl#L160)

- Solves: No density or darkness pop as the camera moves away.
- Check: Dolly out and plot mean hair coverage; it must stay flat.

### Three strand layers per pixel by atomicMax, rest keeps mean colour

Each pixel holds 3 packed depth+strand words filled by an atomicMax insertion chain (nearest wins, no locks), plus total coverage as atomicAdd times 4096. Coverage beyond the three layers takes the coverage-weighted mean brightness. Using the third strand's colour instead made neighbours jump colour and hair looked beaded and spiky. Two pieces of one strand add, not multiply. [`kil.wgsl:287`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/kil/kil.wgsl#L287)

- Solves: Order-independent hair in compute with bounded memory.
- Check: Look at a dense hair patch at 1:1; no bead or spike noise.

### Precomputed cornea caustic table for the iris

Trace 300×300 rays of a parallel beam through the cornea (IOR 1.336) to the iris at 16 angles from 0 to 88 degrees. Store a 64×64 grid over ±6.4 mm: irradiance relative to flat = 1 and the mean entry point, 3×3 tent filtered. Use rotational symmetry. At run time look up by light direction and test lid shadow at the stored entry point. [`kostik.ts:6`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/kostik.ts#L6)

- Solves: Gives the bright crescent opposite the light, which makes an eye look wet and deep.
- Check: Light from the side: the iris side away from the lamp must be brighter.

### Skin colour maps by inverse rendering, not from the photo

Divide the photo by your own render light from the same camera, invert through the skin model, and store log multipliers of melanin and blood on a 48×48 UV grid, 6 bits each (±31 is ×3.9 or ÷3.9). No pixels of the picture are copied, so lighting is not baked in twice. [`renkharita.ts:1`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/renkharita.ts#L1)

- Solves: Albedo stays valid under new light.
- Check: Relight: colour blotches must not move with the lamp.

### One bounce on skin from 16 stored hit points per texel

Each UV texel stores 16 ray hit places (stratified cosine hemisphere). One is retraced per frame; all 16 radiances are read again every frame from the current outgoing map, so lighting changes show at once. A miss gives room light. Bounce and subsurface blur alternate frames. [`sekme.wgsl:1`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/sekme.wgsl#L1)

- Solves: Dynamic indirect light on a deforming face without denoising.
- Check: Move a lamp: bounce in the nose fold must follow within a couple of frames.

### Water film on skin follows pore relief until it is thick

A film up to 120 µm (140 µm left after water passes, draining in seconds) follows the 0.3 to 1.5 mm skin relief, so the highlight stays broken. A flat film looked like a white vaseline plate. It bridges folds wider than 2 mm; about 200 µm flattens in 1 to 4 mm patches. Film F0 0.020, and keep most of the skin's own gloss. [`yuzey.wgsl:97`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/yuzey.wgsl#L97)

- Solves: The usual wet shader (flatten normal, drop roughness) is wrong for skin.
- Check: Wet a cheek under a key light: highlight must stay grainy.

### Skin water = UV film grid plus spherical-cap drops

A 1024² integer-volume film in UV plus drops that move in UV. Drops are caps with contact angle 65 degrees (V = 1.136·r³). A drop slides when weight along the surface beats pinning 0.072·2r·Δcos (Furmidge); wet tracks lower the threshold, hair raises it (×(1+1.6·hair)). Bare skin holds 0.014 mm film, hair adds 0.17 mm. Film volume is kept and accounted. [`deri.wgsl:3`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/deri.wgsl#L3)

- Solves: Believable beads, rivulets and drips without simulating 3D water on the skin.
- Check: Sum film + drop + fallen volume; it must stay equal to what was poured.

### Neighbour list overflow must be sampled, not truncated

In position based fluids with a fixed neighbour cap, keeping the first K found biases pressure to one side and the water collapsed. Use reservoir sampling: once full, replace a random slot with probability K/(n+1), seeded by particle id so runs repeat. [`cozucu.wgsl:157`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cozucu.wgsl#L157)

- Solves: A silent bias that looks like a tuning problem.
- Check: Fill a container with a small K; the surface must stay level.

### Keep frames alive during long CPU build chains

Chains of setTimeout(0) steps of 4 to 12 ms still starved rendering: 0.4 to 1.2 s passed between frames. A shared clock fixes it: if 24 ms have passed since the last frame, all jobs wait for the next requestAnimationFrame, at most 34 ms (100 ms was too high); after more than 5 missed frames (background tab) continue on a 500 ms timer. [`kare_ara.ts:5`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/ortak/kare_ara.ts#L5)

- Solves: A page that builds its assets in code must not freeze while doing so.
- Check: Record rAF gaps during load.

### Draw strands after TAA and filter only what they added

Hair is drawn without jitter after TAA to stay sharp. Box coverage then aliases 1.3 to 1.7 times harder than a reference, so only the difference (with hair minus before hair) gets a pixel filter of sigma 0.5 px. It keeps its own history, blend 0.35 moving to 0.03 still; hair over background takes motion from the head's rigid transform. [`kiltaa.wgsl:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/kiltaa.wgsl#L2)

- Solves: Keeps sharp strands without smearing the skin under them.
- Check: Still shot at 1:1: strand edges must not stair-step; skin detail unchanged with the filter on.

### Tear film waves break the ruler-straight catchlight

Perturb only the reflection normal with three noise octaves: slopes 0.026, 0.011 and 0.004 at 0.95, 2.7 and 7.5 cycles per mm, with patchy roughness about 0.036 to 0.078. Without it a light box edge is drawn as a straight line on the eye. [`goz.wgsl:275`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/goz.wgsl#L275)

- Solves: Cheap, and removes the glass-marble look.
- Check: Zoom the catchlight; its edge should waver slightly.

### Control-variate trick: accumulated visibility without noisy specular

Each frame samples only part of the light views. Diffuse uses visibility V accumulated over frames times unshadowed analytic irradiance. The frame's own visibility estimate minus V is kept as a difference and applied to specular and fuzz as a correction. Same mean, penumbra does not shimmer. [`yuzey.wgsl:149`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/yuzey.wgsl#L149)

- Solves: Soft shadows from area lights at a fraction of the samples.
- Check: Still scene: per-pixel variance in penumbra with and without the term.

### Offset light-sample jitter by a quarter step per row

Light sample points jitter every frame to fill penumbrae. If all pixels step together, the upper-lip shadow moved as one block every three frames. Shifting the phase a quarter step row by row (Kensler 2013) removes the pulse. [`cizici.ts:269`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/cizici.ts#L269)

- Solves: A temporal artefact that looks like geometry flicker.
- Check: Watch a soft shadow edge in a still shot; no periodic breathing.

### Zero weights cost GPU time unless compiled out

Shader branches for other character ages never ran but still cost register share: 1.2 ms at age 58. The author writes weights known to be zero into the shader text as constants and builds per-case pipelines, with identical output. [`cizici.ts:141`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/cizici.ts#L141)

- Solves: One uber shader is not free even when branches are dead at run time.
- Check: Time the pass with uniform zero versus const zero.

### Ear transmission needs its own fit, not the skin formula

Ear (skin, cartilage, skin) transmitted colour is (0.22, 0.085, 0.060)·exp(-(0.32, 0.95, 1.05)·s), s in mm, at least 1.5, faded out between 5 and 7 mm. Lip and fold interiors get a separate dark red fill so cavities never go black (targets L* 2.4 to 7.8, a* 6 to 18). [`golge.wgsl:14`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/golge.wgsl#L14)

- Solves: The general skin thickness formula in the kit makes ears die too fast.
- Check: Back-light the head; the ear rim glows, the skull does not.

### Narrow specular lobe share was far too low in a blind test

The shipped two-lobe skin uses narrow roughness 0.92·sqrt(ax·ay)·(0.92-0.27·oil), wide = min(a+0.16, 0.7), and narrow share mix(0.34+0.3·oiliness, 0.8, oil film), rising toward 0.95 with a film. The author reports that a share of 0.15 to 0.4 looked waxy in a blind test. [`yuzey.wgsl:197`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/yuzey.wgsl#L197)

- Solves: The kit table gives narrow share 0.15 to 0.40 by region; the code no longer renders that.
- Check: A/B renders at share 0.2 and 0.55 judged blind.

### Film run-off speed goes with thickness squared

Excess film flows downhill at g·h²/(3ν): 33 mm/s at 0.1 mm, 130 mm/s at 0.2 mm. Multiply by a noise factor 0.35 to 1.65 so pores and lines hold in places, and add sideways wander where hair is, so water splits into streaks and gathers in brows. Cap a step at 0.6 texel share and work only on 16×16 tiles that are wet. [`deri.wgsl:175`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/deri.wgsl#L175)

- Solves: Gives streaking for free and costs nothing on a dry face.
- Check: Time a drop front down a tilted plane at 0.1 mm.

### Snow size, speed and melt numbers

Flake size 0.6 to 3.2 mm (0.6+2.6·u^1.15): 65% clumps, 20% stars, 8% plates, 7% needles. Fall speed 0.92·(D/1.7)^-0.32 m/s, ×0.85 flat, clamped 0.5 to 1.4, velocity lag 0.07 s, plus three sine vortex scales (70, 25, 13 cm) and a spiral wobble of 0.13 to 0.24 m/s. A melted flake leaves max(0.073·D^1.4, 0.055) mm³ of water. [`kar.wgsl:50`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/kar/kar.wgsl#L50)

- Solves: Ready values for close-up snow that reads as snow.
- Check: Track one flake for a second; speed within 0.5 to 1.4 m/s.

### Land particles with the scene depth buffer, then stick in surface space

Test a falling flake against depth at 5 points along its step (a fast one moves 15 mm while a round face comes 4 cm forward). On crossing, read the triangle id buffer, confirm the point is within 1.2 mm of that triangle, and store UV for skin or head space for hair so it rides with the animation. Lifetimes: skin melts at once, shoulder 10 to 30 s, hair 20 to 60 s. [`kar.wgsl:53`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/kar/kar.wgsl#L53)

- Solves: Accurate landing on a deforming character with no collision mesh.
- Check: Turn the head with snow on it; flakes must not slide off or float.

### Hair dryer as an analytic free jet on a coarse grid

A 64×80×64 grid of 6.25 mm cells: axis speed U0·min(1, 6D/x) with D 4.5 cm and U0 29 m/s, half width max(D/2, 0.17x), Gaussian across. Surface triangles are splatted into the grid every 4th frame; near walls the flow turns sideways (about 1.36·u·r/(1+r²)) and a ray march shadows behind ears and nose. Water, snow, hair and breath read the same texture. [`jet.ts:5`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/hava/jet.ts#L5)

- Solves: One cheap wind field drives every system, and a real solver could replace one pass.
- Check: Sample speed on the axis at 0.27 m and 0.54 m: it halves.

### Environment temperature as body signals with onset, delay and two time constants

One table per signal: start °C, full °C, delay, rise tau, fall tau. E.g. shiver 9 to -12, 1.5 s, tau 1.2/3; sweat 28 to 42, 1.6 s, 1.1/1; flush 21 to 40, 0.5 s, 11/10.5; fog breath 11 to -2. Delay is the min (or max) of the target over the last N seconds, so rises wait and falls act at once. Age scales each gain. [`isi.ts:13`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/isi/isi.ts#L13)

- Solves: Makes a character react like a body, not a switch, with pure testable code.
- Check: Step the input and plot each signal.

### Seam-crossing map for UV-space blur and water

For each texel outside a UV island, precompute the UV across the nearest seam (16 texel margin). UV-space blur, film flow and drops then cross seams by one lookup. [`dikis.ts:1`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/dikis.ts#L1)

- Solves: Subsurface blur and running water then do not stop at seams.
- Check: Run a blur across a seam and look for a line.

### Fitting to target pictures breeds special-case code

The skin shader holds per-age vectors, UV circles for one forehead corner, 19 hand-traced temple creases with polynomial coefficients and a satin lobe solved for two frames. It matches the targets but does not transfer to another face, and the measuring scripts are not in the repository. [`yuzey.wgsl:54`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/yuzey.wgsl#L54)

- Solves: An agent copying this approach should demand general terms first and keep fit scripts.
- Check: Count constants tied to a UV position; try a second identity.

## What nobody has read

- src/su/cizim.wgsl, src/su/su.ts body, rest of cozucu.wgsl (contact, splashes): budget; water drawing not covered
- src/doku/harita.wgsl, kirisik.ts, deri.ts, age files; src/hucre tables and most of kubbe.wgsl: mostly fitted tables and relief detail
- src/yontu (only file heads), sweat drawing, breath parca.ts, snow ciz/parca, air leke/ag, torch eye/hair files, rest of goz.wgsl and cizici.ts: budget; lower expected value
