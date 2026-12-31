# EddizEge/nobody: skin, eyes, hair and passes

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Very strong techniques with numbers, but heavily fitted to one invented face and written in Turkish.

| | |
|---|---|
| Repository | [EddizEge/nobody](https://github.com/EddizEge/nobody), commit `285b40c797` |
| Licence | MIT (third-party notices: LTC code BSD-style with citation, pcg3d and Inigo Quilez parts MIT) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 20 %: 1009 of 4953 KB of text, on 2026-12-31 |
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
  n20["Pore and line nodes"]
  n21["Wrinkle and spot curves"]
  n22["Map bake passes"]
  n23["Age paint"]
  n24["Age relief layer"]
  n25["Eye surround relief"]
  n26["Screen-space water"]
  n27["Drops on skin"]
  n28["Sweat bead shading"]
  n29["Snow drawing"]
  n30["Breath fog"]
  n31["Iris generator"]
  n32["Gaze, blink, pupil"]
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
  n20 -->|feeds| n22
  n21 -->|feeds| n22
  n23 -->|configures| n22
  n24 -->|feeds| n23
  n22 -->|feeds| n25
  n22 -->|feeds| n28
  n26 -->|calls| n27
  n32 -->|configures| n31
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
- **Pore and line nodes**: directional blue noise, Gabriel net (`src/doku/uret.wgsl`)
- **Wrinkle and spot curves**: face lines as polylines with depth (`src/doku/kirisik.ts`)
- **Map bake passes**: height, moments, melanin and blood maps (`src/doku/harita.wgsl`)
- **Age paint**: per-age tiles, spots, line appear ages (`src/doku/yasboya.ts`)
- **Age relief layer**: bakes ages in time slices (`src/doku/yaskatman.ts`)
- **Eye surround relief**: plates, scratches, lid creases (`src/goz/cevre.wgsl`)
- **Screen-space water**: ellipsoids, filter, shade, streaks (`src/su/cizim.wgsl`)
- **Drops on skin**: height-field drops with fitted caustic (`src/su/cizim.wgsl`)
- **Sweat bead shading**: beads solved in the skin pixel (`src/alet/ter/ciz.wgsl`)
- **Snow drawing**: per-flake blur, trail, light (`src/alet/kar/ciz.wgsl`)
- **Breath fog**: saturation table and puff paths (`src/alet/bugu/parca.ts`)
- **Iris generator**: polar colour and height (`src/goz/iris.ts`)
- **Gaze, blink, pupil**: eye controller (`src/goz/bakis.ts`)

## What we took from it

### Frame-time ladder that trades frame rate before sharpness

Order of cuts: cheaper shading (checkerboard skin, light maps every 2nd frame), then internal scale down to 0.81, then one more display refresh per frame and re-pick scale, then scale to the floor, then interval up to 50 ms. Scales 1,1,.9,.81,.73,.65,.57,.5 carry relative costs 1,.91,.83,.76,.69,.62,.55,.49. GPU budget is 0.87 of the interval; go up only if the prediction fits 0.9 of it (0.96 across intervals). The interval is always a whole number of refreshes. [`kademe.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/sayfa/kademe.ts#L2)

- Solves: For a slowly moving portrait, sharpness at 41 fps reads better than 55 fps blurred, and uneven pacing looks worse than a steady longer frame.
- Check: Force a slow GPU (bigger canvas) and log tier, scale and interval. They must settle without oscillating.

### Fit studio lights to target pictures by non-negative least squares

At every sample point of ten pictures compute shadowed transfer for 400 light directions plus one bounce, then solve non-negative least squares for direction, size and power of three lamps. Fix main lamp yaw and width from the eye catchlight. Refit from the real renderer's linear per-lamp images against photo lightness (4100 points): L* RMS 8.1 to 6.3; a second rim source later took it from 5.7 to 4.7. [`studyo.ts:20`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/cizici/studyo.ts#L20)

- Solves: Matching materials under guessed lights makes the material numbers absorb the lighting error.
- Check: Render at the fitted lights and report L* RMS against the photo before and after.

### Wrinkle profile and how crossing grooves combine

A groove is drawn as distance x to a polyline, width w, exponent p: 0.78*exp(-(sqrt(x^2+0.0036w^2)*3/w)^p) + 0.22*exp(-x^2/(0.8w^2)), so the bottom is sharp and the shoulder soft. Each side gets a raised bulge of 0.12*depth, centred 1.25w out: 0.12*depth*exp(-((x-1.25w)/(0.6w))^2). Grooves combine as a remaining-height product, carp *= 1 - min(0.95, d*profile/Dmax) with Dmax 1.7 mm, then height = -Dmax*(1-carp)+bulge. Segments with one id count once, at the nearest point. The lookup position is jittered by 0.13 mm and 0.05 mm noise. [`harita.wgsl:27`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L27)

- Solves: Additive grooves dig double pits where lines cross, and analytic polylines look ruled.
- Check: Cross two 1 mm grooves of equal depth: the crossing is less than twice as deep, and no seam shows at polyline joints.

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

### A long wrinkle is a chain of broken, overlapping pieces

A long furrow is cut into pieces of 25 to 53 mm. Each next piece starts 4 to 8 mm before the last ends and is shifted sideways 0.7 to 1.9 mm, alternating sides. Each piece gets depth times 0.85 to 1.15, resamples at most every 0.4 mm, tapers its ends with a smoothstep, and may wander up to 0.38 mm. Short branches leave at 0.22 to 0.47 rad from the middle part of the line. [`kirisik.ts:142`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/kirisik.ts#L142)

- Solves: One continuous spline reads as a scratch drawn on the face.
- Check: View the forehead under grazing light: no groove runs unbroken for more than about 5 cm.

### Fine lines of one direction with phasor noise

Secondary wrinkles come from phasor noise (Tricard 2019) with the wave across the skin line direction: grid 2.6 mm, 3 kernels per cell, window exp(-0.3*pi*d^2), each kernel turned up to +-0.35 rad and its frequency scaled by exp(0.95*(u-0.5)). The phase atan2 is turned into thin troughs with exp(-(phase distance/width)^2), width 0.075*spacing+0.09 mm. Depth comes from a separate slow mask, and it fades where the phasor amplitude is under 0.12 to 0.6. [`harita.wgsl:35`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L35)

- Solves: Gives lines that run on and fork now and then, without drawing each one.
- Check: Render the field alone: ridges keep one direction, fork, and do not break at cell borders.

### Pores placed by directional blue noise, seen pores by local maximum

On a GPU grid, nodes are dart-thrown in 16 phases with a distance that sees sqrt(a) times farther along the skin line (x^2/a + y^2*a); minimum spacing is 0.78 of the local line spacing L. Early rounds accept only 12, 25 and 50 percent so phases do not form a lattice. A visible pore is a node whose random number beats all neighbours within radius R = min(1.45, 1/sqrt(pi*density)) mm, with R varied 0.5 to 1.5 times; density is multiplied by 0.35 to 1.8 noise. Diameter is log-normal, clamp(mean*exp(0.53*n + noise), 0.085, 0.66) mm. [`uret.wgsl:31`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/uret.wgsl#L31)

- Solves: Even pore grids read as print; real pores cluster, line up with tension and vary in size.
- Check: Histogram pore diameters and nearest-neighbour distance per region; no lattice peak in the 2D spectrum.

### Skin micro-relief as anisotropic cell nets at three sizes

A second fine layer uses Voronoi borders: seeds on a fixed lattice, only the distance metric turns and stretches (by sqrt(uz), uz = 1+1.3*directionality), so direction changes do not bend the texture. Each shared edge has its own strength 0.08+0.92*r^2, groove = that*exp(-b^2/(0.012..0.028)) with b the border distance, plus a per-cell top height. Three cell sizes 0.7, 1.15 and 1.95 mm are mixed by region with weights normalised to unit length. [`harita.wgsl:221`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L221)

- Solves: Plain Voronoi looks like reptile scales because every edge is equal.
- Check: Some cells must merge; no region shows identical polygons.

### Ages have their own paint, not a delta on one base

Maps baked for age 58 are never re-baked. Ages 8, 24 and 90 have their own paint: a 176x124 tile (2.27 mm) of absolute ln melanin, ln blood and oxygen, mixed with the 58 map's 4.7 mm average, plus their own individually drawn spots and a light tile (ln specular, ln grazing, ln roughness, oil) of 4.5 mm. Only the two neighbouring ages are mixed. Spots appear strongest first, so no half-transparent ghost shows between ages. Moles and lip lines persist at all ages. [`yasboya.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/yasboya.ts#L2)

- Solves: A delta on an old base leaves the old person's spots ghosting on a child.
- Check: Step the age slider through 8, 16, 24, 41, 58: identity moles stay, other spots never show at half strength.

### Each face region gets its own age at which lines appear

Line appearance age by region: forehead 31, between brows 26, under-eye 32, crow's feet 29, nose bridge 42, cheek bone 44, cheek 46, nasolabial 34, upper lip 50, lips 12, chin 44, neck 44, temple 44. Single lines spread +-8 years around it, not below 16. A crossed paper-like crease strength is set per region too (mouth, chin 1.0, nose tip 0.05). These are the author's choices, not measured data. [`yasboya.ts:45`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/yasboya.ts#L45)

- Solves: One global wrinkle slider ages every region at once and looks like a mask.
- Check: Render ages 28, 35, 45: brow and crow's feet appear before cheek and neck.

### Freeform drop on skin: distorted contact line and a tilted cap

A resting drop is a height field, ray-marched in its own box (6 steps, 4 bisections). Radius is divided by 1 + amp*d*min(1,r^2), where d sums harmonics 2, 3, 5, 7 with weights 0.50, 0.45, 0.18, 0.08 and seeded phases, so the edge wobbles but the top stays smooth. The upper side is narrowed and the lower widened by the sag value. Height is (sqrt(1.21755-r^(2+1.6*flat))-0.46644)/0.63698*(1+sag*x), a 65 degree cap that turns into a flat pool. [`cizim.wgsl:246`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L246)

- Solves: Circular spherical caps look like beads of glue; real drops pin on pores.
- Check: Zoom a face with 20 drops: no two outlines equal, lower edge steeper than upper.

### Light pattern under a drop as a fitted closed form

Instead of tracing, the skin under and around a drop is multiplied by a fit to a ray trace (author reports error about 0.07). With u along the light's skin direction and T the light tilt: outside, a soft shadow 1-0.72T*exp(-(r-1)/max(0.2, 0.76T-0.2)); inside, 1+0.18T + 0.62T*gauss at u = 0.68T-0.14 (crescent on the far side) - 0.82T dark rim on the far side - 0.12T. Small drops lose the crescent. [`cizim.wgsl:251`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L251)

- Solves: Shadow, bright crescent and dark rim are what make a drop read as water.
- Check: Turn the key light: the crescent stays opposite it and the shadow moves with it.

### A small drop must lose its own normal and keep only glint

Symptom: drops of 1 to 2 px radius show dark rings bigger than themselves and read as black dots in shadow; random per-pixel normals let one pixel whiten a whole drop. Fix: blend the drop normal toward the skin normal by mix(0.1,1,smoothstep(2,6,radius_px)); compute normal and glint analytically in the drop pass, not from neighbour pixels; never let the ring be darker than 0.63 of skin. [`cizim.wgsl:200`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L200)

- Solves: Screen-space water breaks exactly at normal viewing distance.
- Check: View sweat or spray at portrait distance in the shadow side: no black pepper, no white blobs.

### Drawn sweat beads are flatter than the simulated ones

The sweat renderer rebuilds each bead from its volume with a drawing angle: 17 to 30 degrees when small, 23 to 35 where skin is oily, up to 45 as volume goes from 0.25 to 1.8 mm3, and 42 to 55 for sparse leader beads so each catches a lamp somewhere. The outline is stretched 1.0 to 1.37 and has a 3-lobe wobble of 7 to 15 percent. The edge sinks into the film so there is no outline. The guide's 65 degrees is not what is drawn. [`ciz.wgsl:21`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/ciz.wgsl#L21)

- Solves: 65 degree caps on wet skin look like applied pearls.
- Check: Side view of forehead sweat: beads change the highlight into lumps and are nearly invisible elsewhere.

### Breath fog from saturation physics

Visible fog is the water the mixed air cannot hold. Exhale is 34 C at 95 percent, room air C at 75 percent; for mix share p solve w - L = saturation(T + 2L) by 30 bisections (condensing warms the air), with Magnus saturation 216.7*6.112*exp(17.62T/(243.12+T))/(273.15+T) g/m3, tabled at 32 shares. Fade below share 0.05 to 0.16 and above 0.7 to 0.95, so the warm core and thin edge stay clear. Above 11 C nothing runs. [`parca.ts:20`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/bugu/parca.ts#L20)

- Solves: A puff sprite ignores temperature and is densest at the mouth.
- Check: At 11 C and above no fog; colder gives longer plumes with a clear gap at the lips.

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

### Micro-line net from a Gabriel graph of the same nodes

Micro grooves are the edges of the Gabriel graph of all scattered nodes, not only the visible pores (no third node inside the circle on edge AB, measured with the local direction metric read at the edge midpoint so both ends agree). Each groove is two Gaussians, 0.65 at sigma 0.045L and 0.35 at 0.12L. A 16-byte cell record keeps the 7 strongest edges (14 bits each) and 4 largest pores (7 bits each), so the shader never searches. [`uret.wgsl:38`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/uret.wgsl#L38)

- Solves: A connected polygon net that follows pores, with fixed cost per pixel.
- Check: Debug-draw edges: they join at pores and never cross.

### Uniform skin texture fails blind tests

Symptom: bumps of one size and strength everywhere look like sand; cut with hard borders they look like glued scales. Fix in the source: strength 0.42 to 1.22 from noise of 9 and 3.8 mm, size mix from 10 mm noise, elongation into fine lines from 7 mm noise, and a 1 cm flat/rough patch factor. Regularly spaced parallel under-eye lines read as worms; spacing, slope and depth must be scattered. [`harita.wgsl:64`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L64)

- Solves: Procedural detail is judged by its repetition, not by its grain.
- Check: Blind A/B a cheek crop against a photo; autocorrelation should show no period.

### Keep wrinkle slope variance per axis for the far view

For each moment texel the wrinkle height slope is sampled 4x4 times and E[px^2], E[py^2], E[px*py] are stored in 8-bit channels as half the square roots plus a correlation. Colour channels stored as square roots are mipped by averaging squares. [`harita.wgsl:280`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L280)

- Solves: Far wrinkles then widen the highlight along the right axis instead of only making it blurrier.
- Check: Compare a distant render with a supersampled one under a moving lamp.

### Neck skin: warped waves at four spacings, then tone them together

Neck creases are signed oriented noise at spacings 0.9, 1.35 and 2.15 mm (weights 0.7, 0.8, 0.42) along the measured skin direction, on a cylinder unwrap (65 mm radius), warped by noise of 8.5 mm (1.7 mm) and 2.1 mm (0.12 mm). Sum v, soft-limit v/(1+0.7|v|), then o = v - 0.45|v| + 0.09 so crests are wide and troughs narrow. Height is 0.125 mm x o, plus 0.15 mm x an unshaped 3.6 mm wave. The same signed value tints troughs redder and darker and crests paler. Crossing wave families looked like notches; parallel ones did not. [`harita.wgsl:122`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/doku/harita.wgsl#L122)

- Solves: Neck skin is crepe, not forehead wrinkles, and one spacing looks ruled.
- Check: Side-lit neck crop: flowing folds, no even spacing, colour follows relief.

### Softbox reflections in drops with energy-kept core

The lamp image in a drop is supersampled 2x2, or 4x4 when the drop is under 12 px. The box has a soft part plus a narrow flash-tube core; when the core is thinner than the sample spacing fu it is widened to s^2 = 0.04+fu^2 and scaled by 0.04/s^2, so sub-pixel glints stay steady. The result is compressed by c/(1+max/limit), with the limit lower on dark skin. [`cizim.wgsl:193`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L193)

- Solves: Sub-pixel highlights flicker or turn drops into white beads.
- Check: Move the camera slowly: glints neither blink nor grow.

### Splash surface: ellipsoids from neighbours plus a narrow-range filter

Each particle becomes an ellipsoid from the weighted covariance of neighbours (weight 1-t^3, Yu and Turk): 4 Jacobi sweeps, axes 1.28*sqrt(diagonal) clamped to 0.42 to 1.5 particle spacings, centre moved 85 percent to the weighted mean; under 5 neighbours it is a small sphere, and under 9 it counts as a single drop. Depth is then smoothed by a separable narrow-range filter (Truong and Yuksel) with world radius 0.3 to 1.1 mm by class, clamped to 1..14 px, weight exp(-2.2k^2/R^2), run only on 16 px tiles that hold water. [`cizim.wgsl:21`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L21)

- Solves: Spheres give lumpy water; plain blur melts silhouettes.
- Check: Thin sheets stay thin and flat; single drops stay round.

### Flying drops get their own analytic streaks

A free drop that travels more than 1.1 mm during the shutter (2.6 mm for small clumps) leaves the fluid mass and screen blur and is drawn as its own quad: body outline at about 6 to 40 percent opacity and two thin glint lines (front reflection of the key, focused back light), with exposure weight 0.72*smoothstep(-0.62,0.62,t)+0.28*smoothstep(-0.2,0.2,t) so ends taper. Screen blur of the mass uses 24 px tile maxima, 12 to 96 samples, weight fading to the ends. [`cizim.wgsl:212`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/su/cizim.wgsl#L212)

- Solves: Tile motion blur averaged neighbouring streaks into one flat grey box.
- Check: Freeze a splash frame: each streak is as wide as its drop and pointed.

### Bead optics solved in the skin pixel, no extra mesh

Beads live in a UV texture (1 bead per texel, packed volume and subpixel position). The skin pixel reads 4x4 texels (0.39 mm) plus a coarse 256^2 leader grid, keeps up to 4, refracts the view ray through the cap with n 1.334, and reads skin once at the shifted UV (clamped to 1.5e-3). It scales scattered light: a little darker on the light side, a focus spot on the far side, a dark rim outside it. F0 is 0.0205. [`ciz.wgsl:47`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/ciz.wgsl#L47)

- Solves: Thousands of beads with no geometry and no second pass.
- Check: Bead rim and focus flip when the key light moves to the other side.

### A sweat trail is a wide faint wet band, not a line

Symptom: a thin dark line left by a running drop reads as a hair or crack; a bright continuous one reads as a white worm. Fix: a 3 to 4 mm soft band darkening at most about 3 L* (factor 1-0.085), plus broken glints on a 1 mm path that fade in about 2.5 s, broken by noise. [`ciz.wgsl:50`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/ciz.wgsl#L50)

- Solves: Drop trails are the usual place where sweat starts to look like drawing.
- Check: Ask viewers what the mark on the forehead is.

### Breath plume numbers

Three paths (two nostrils forward and down, one mouth forward), 20 puffs per path, a new one every 72 ms, life 1.4 s, exit speed 1.35 m/s, extinction 3.0 m2/g, optical depth capped at 0.5, single scattering times 2.0. Shape is built along the ray in the puff's own coordinates, rendered at 1/2 to 1/4 size; a 6 mm density grid could not hold the threads. [`parca.ts:24`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/bugu/parca.ts#L24)

- Solves: Gives a start for a cheap but readable cold breath.
- Check: Film one breath at 0 C: plume gone within about 1.4 s.

### Snowflake lens blur, trail and light

Each flake gets its own circle of confusion with energy kept (alpha = min(energy/area,1)) and a motion trail sampled 1 to 16 times with a raised-cosine weight, so ends fade instead of forming pills. Light is sacma(c) = 0.74(0.5-0.5c)+0.22+0.083/(1.36-1.2c)^1.5, c the dot of view and light travel, so backlit flakes glow. Depth test is 4 soft taps; blurred flakes are capped at alpha 0.42. [`ciz.wgsl:9`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/kar/ciz.wgsl#L9)

- Solves: Post depth of field cannot blur small transparent particles correctly.
- Check: Rack focus: a flake that doubles its circle gets about 4 times fainter.

### Procedural iris in polar space

Iris maps are 2048x512 (angle x radius) built once: three layers of 150, 230 and 300 fibres with widths 0.085, 0.050, 0.026 mm and heights 0.010, 0.035, 0.055 mm, 260 fine pupil fibres, a broken collarette ring at rho 0.30 (noise 0.055) of 7 strands, and crypts that push the fibres aside and darken by 30 to 62 percent. At render time radius = pupil + rho*(5.9 - pupil), so dilation compresses the fibres. [`iris.ts:51`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/iris.ts#L51)

- Solves: A painted iris has no depth and stretches badly with the pupil.
- Check: Change pupil 0.9 to 3.9 mm: fibres compress, the collarette moves with them.

### Sclera veins by Murray's law in three depths

Vessels start at 16.5 to 19 mm of arc (78 percent from the two corners) and walk 0.15 mm steps toward the limbus with bounded wander; width times 0.9965 per step, faster near the limbus where they curl and fade. Branches split with d0^3 = d1^3+d2^3 at 25 to 45 degrees. Surface, middle and deep sets are blurred 0, 0.07-0.1 and 0.3-0.4 mm; the deep ones are purple. [`damar.ts:28`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/damar.ts#L28)

- Solves: Noise veins do not branch or thin and make a red ring at the iris.
- Check: Every branch is thinner than its parent; nothing reaches the iris.

### Saccade velocity and pupil reflex shapes

Saccade path follows speed proportional to s^a(1-s)^b with a+b = 2.6 and peak time 0.45 up to 10 degrees, falling to 0.20 at 50 degrees. Pupil diameter uses a Watson-Yellott form in light flux with age. The light reflex waits 0.23 s (0.27 at 90), constricts with time constant 0.25 s at most 4 mm/s, and dilates with 0.36 to 0.6 s (sped up on purpose; real 3 to 4 s). [`bakis.ts:26`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/bakis.ts#L26)

- Solves: Symmetric eased saccades and a fixed pupil look mechanical.
- Check: Plot a 30 degree saccade: speed peaks before the middle.

### Keep particles away from eyes and mouth in close-up

In a portrait, falling flakes are faded near each eye (within 0.7 to 1.5 eye radii when in front) and in front of the mouth, because a defocused flake over the dark open mouth read as a tongue tip or a pill. Half of the flakes live only behind the head, the rest at face depth; few, large, soft ones in front. [`ciz.wgsl:37`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/kar/ciz.wgsl#L37)

- Solves: Random weather spoils the expression at random moments.
- Check: Capture 100 frames: no flake covers a pupil or the mouth gap.

## What nobody has read

- src/hucre (kubbe.wgsl rest, yaskabart, cizgi90, cizgiag): old-age cell domes and line nets; budget
- src/doku/deri.ts beyond the header, ogrencikur/sozluk tables, yas* patch files, yan/renk/kulak maps: wiring and fitted tables
- src/goz goz.wgsl unread half, cevre.ts, age eye tables (cocuk, genc, yasli), kapak*.ts, kirpik: eye shading partly done by the first reader; rest is age tables
- src/su/su.ts from line 120, src/su/deri.wgsl rest: control code; solver covered before
- src/yontu, alet/kar/parca.ts, alet/hava, alet/bugu/parca.ts from line 56, src/kil, src/sayfa, src/agiz/dudakboya.wgsl and yas.wgsl: budget; yontu sculpting was not reached
