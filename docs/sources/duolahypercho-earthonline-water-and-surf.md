# duolahypercho/earthonline: water and surf

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

The surf, wet sand, bathymetry and underwater methods are worth re-writing; the code is tied to one city and full of switches.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code (renderer licence map); some renderer parts under the Unreal Engine EULA; water ports from tidewater are MIT; map data ODbL |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 344 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Survey bathymetry and elevation"]
  n1["Shore field"]
  n2["Beach slopes"]
  n3["Swell cook"]
  n4["Exposure field"]
  n5["Sea state plan"]
  n6["FFT cascades"]
  n7["Analytic surf"]
  n8["Shallow water window"]
  n9["Water optics"]
  n10["Water pass"]
  n11["Spray"]
  n12["Shore ground"]
  n13["Underwater pass"]
  n14["Surf push"]
  n0 -->|feeds| n2
  n0 -->|feeds| n3
  n1 -->|feeds| n2
  n1 -->|feeds| n4
  n5 -->|configures| n6
  n4 -->|feeds| n10
  n6 -->|feeds| n10
  n1 -->|feeds| n7
  n2 -->|configures| n7
  n3 -->|feeds| n7
  n7 -->|feeds| n10
  n8 -->|feeds| n10
  n8 -->|feeds| n12
  n6 -->|feeds| n11
  n9 -->|feeds| n10
  n9 -->|feeds| n13
  n6 -->|feeds| n13
  n7 -->|checks| n14
```

- **Survey bathymetry and elevation**: depth and ground height from public data (`native/eo-water/src/bathymetry.rs`)
- **Shore field**: signed distance to shore and beach weight (`native/eo-water/src/field.rs`)
- **Beach slopes**: foreshore slope per beach from transects (`native/eo-water/src/beaches.rs`)
- **Swell cook**: arrival time and refraction coefficient texture (`native/eo-water/src/bathymetry.rs`)
- **Exposure field**: swell share, wind ratio and fetch per 100 m (`native/eo-water/src/exposure.rs`)
- **Sea state plan**: spectrum systems and foam thresholds from weather (`native/eo-water/src/waves.rs`)
- **FFT cascades**: displacement, slopes and foam on GPU (`native/eo-render/src/water_fft.wgsl`)
- **Analytic surf**: breaking profile and foam by shore distance (`native/eo-render/src/water_surf.wgsl`)
- **Shallow water window**: run-up, wet memory near the camera (`native/eo-render/src/liquid_sim.wgsl`)
- **Water optics**: absorption and scattering to colour and loss (`native/eo-water/src/profiles.rs`)
- **Water pass**: surface displacement and shading (`native/eo-render/src/water.wgsl`)
- **Spray**: stateless puffs on fresh foam (`native/eo-render/src/water_spray.wgsl`)
- **Shore ground**: wet, film and damp bands on sand (`native/eo-render/src/shore_surface.wgsl`)
- **Underwater pass**: volume, window, shafts, motes, exposure (`native/eo-render/src/underwater.wgsl`)
- **Surf push**: CPU twin of the surf for swimmers (`native/eo-water/src/beach_surf.rs`)

## What we took from it

### Analytic breaking surf from a closed-form arrival time

Surf needs no simulation. Model the beach as depth = 0.12 + s/55 (s metres offshore, capped at 12 m). Shallow-water travel time then has a closed form: t(s) = 2(sqrt(s*k+0.12) - sqrt(0.12)) / (k*sqrt(g)), k = 1/55, plus flat-bottom time past the cap. Phase = t(s)/T + time/T + along-shore wobble (T = 11 s); the integer part is the wave number m, the fraction u in -0.5..0.5 is the position in that wave. [`water_surf.wgsl:183`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_surf.wgsl#L183)

- Solves: Waves slow, bunch up and arrive on the sand, with no state, so CPU and GPU agree and any time can be rendered.
- Check: Plot crests at one instant: spacing shrinks toward shore. Scrub time backwards and forwards: same frame each time.

### Closed-form breaking depth, shoaling and bore

For amplitude a: breaking depth Db = (3.556*a/0.78)^0.8, breaking state b = (Db-d)/(0.13*Db), shoaled amplitude a*(10/clamp(d,0.35,10))^0.25 (Green's law from 10 m). Turn into a bore with smoothstep(0.85,1.35,b); bore height min(0.6*H, 0.75*d). The constant 3.556 is what solves 2a(10/d)^0.25 = 0.78d. [`water_surf.wgsl:74`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_surf.wgsl#L74)

- Solves: Each wave breaks where the depth says, so bigger waves break farther out.
- Check: Raise the amplitude: the break line must move seaward as a^0.8.

### Swell over measured bathymetry, cooked once into crests and energy

On a 6 m grid: wave speed from linear dispersion at the swell period (Fenton-McKee wavelength), arrival time by fast marching on |grad T| = 1/c, then energy flux E*cg carried down grad T in arrival order; refraction coefficient = sqrt(flux ratio), capped at 3. Shoals over 4 m deep cap the flux at Hs = 0.78h. Average 5 directions with Gaussian weights, blur 24 m for diffraction. Store depth, Kr, T/period and distance to land in one RGBA16F. [`bathymetry.rs:213`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/bathymetry.rs#L213)

- Solves: Crests bend round headlands and bars and sheltered coves calm down, at runtime cost of one texture read.
- Check: Draw iso-lines of T over the bathymetry: they turn parallel to the shore.

### Underwater camera meter

With the eye below water, take modelled radiance in the view centre and 0.35 (vertical cosine) above and below, log mean with weights 0.25/0.5/0.25; gain = clamp((0.12/pi / meter)^0.85, 1, 32), at most 5 stops; white balance = clamp(sqrt(level/light), 0.6, 2), so only half the cast is removed. Hold the air exposure fixed while submerged. [`underwater_meter.wgsl:14`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/underwater_meter.wgsl#L14)

- Solves: 5 m down reads dark and empty without it; full auto exposure turns everything grey noon.
- Check: Dive 1, 5 and 15 m: blue-green stays, deep view stays darker.

### Water colour from absorption and backscatter, with formulas

u = bb/(a+bb); r = 0.0949u + 0.0794u^2; Rrs = 0.52r/(1-1.7r) (times downwelling irradiance = light leaving the water). Kd = 1.15a + 4.18(1 - 0.52e^(-10.8a))bb (Lee 2005). Beam loss is a+b, not a+b+bb. Seen bed = albedo * exp(-Kd*depth - (a+b)*path). Mix waters by mixing a, b, bb and then solving again. [`profiles.rs:158`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/profiles.rs#L158)

- Solves: One input set gives deep colour, daylight loss and visibility; no guessed view attenuation.
- Check: Ocean set must give blue>green>red, pond green highest, silty river red highest.

### One wave cross-section from swell to bore

Before breaking: y = 2a(c^p - mean)*peak, c = (cos(2*pi*phi)+1)/2, phi = u - skew*(1-cos 2 pi u)/(2 pi), skew 0..0.55, p from 1 to 3 as it shoals, mean = 1/sqrt((p+0.25)*pi) so the mean level stays put. After breaking: the front is a face over the last 9% of the period, the back falls as exp(-7u). [`water_surf.wgsl:122`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_surf.wgsl#L122)

- Solves: A sine wave never looks like surf; this gives sharp crest, lean, steep face and long back.
- Check: Draw a side section at d = 6, 3 and 1 m.

### Make no two waves or crest metres equal

Wave height is multiplied by a set envelope abs(sin(m*pi/7))*0.6+0.55, a per-wave hash of +-10%, along-shore sines that shift with m, and a sandbar with rip channels that cuts height 20%. Crest timing gets lobes 15-90 m long (0.02-0.045 period) different per wave. Amplitude is blended with the neighbour wave for |u| > 0.25 so no seam shows. [`water_surf.wgsl:47`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_surf.wgsl#L47)

- Solves: Removes the ruled parallel bands of procedural surf.
- Check: Top view: no two crests parallel for long; sets arrive about every 7 waves; no line where m changes.

### Swash is a water level, not a height over the ground

Near the waterline set water height = max(sea height, runup), runup = a*(0.9*cusp*smoothstep(0,0.2,u)*(1-smoothstep(0.2,0.98,u))^1.4 - 0.08), a capped at 0.7 m, cusps along shore. Fast rise, slow drain; the small negative offset uncovers sand between waves. Since it is a level, it meets whatever ground is drawn. [`water.wgsl:1019`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water.wgsl#L1019)

- Solves: Gives a moving, scalloped waterline without fitting a mesh to the beach.
- Check: From above the edge must advance in 20% of the period and retreat in the rest.

### Wet sand look: numbers

Wet albedo = dry x (0.47, 0.48, 0.50), saturation x1.18 about its luminance, mixed at 0.9; roughness 0.46 to 0.22-0.24. A standing film on the freshly covered band: normal blended 0.5-0.86 toward vertical, roughness 0.03-0.11, albedo a further 0.9. Damp fades between 0.65 and 0.3 m above sea level, film between 0.42 and 0.12 m, patchy with noise. Keep the damp fringe apart from the mirror film. [`shore_surface.wgsl:191`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/shore_surface.wgsl#L191)

- Solves: Darker alone reads as a grey slab; a mirror band everywhere reads as plastic.
- Check: Low sun: a thin band near the water reflects the sky; above it sand is dark but matt.

### Trap: a wet band keyed to terrain triangle height is a sawtooth

On a near-flat foreshore the height contours follow the terrain grid diagonals, so a band edge keyed to vertex height is a saw. Build the foreshore height analytically: max(shore_distance,0)*beach_slope plus 0.12 m and 0.07 m noise, and key the bands to that. Key them to sea level, not to a scaled terrain height. [`shore_surface.wgsl:282`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/shore_surface.wgsl#L282)

- Solves: Jagged wet-sand edge on coarse DEMs.
- Check: Aerial view of a flat beach; the edge must wander, not zigzag.

### Wet memory: wetness, film, foam and strand line decay separately

Per cell keep four values. Wetness: full when covered, decays with tau 15-24 s (hashed per patch). Mirror film: tau 6.5 s flat to 3.2 s steep. Foam: advected back along velocity plus 2.5% of wind, tau 2.8 s dry to 6.2 s wet. Strand line: added only while water retreats, tau 7.5 s, washed off by the next advance. [`liquid_sim.wgsl:621`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/liquid_sim.wgsl#L621)

- Solves: The sand remembers the last wave; the shine leaves before the darkness.
- Check: Freeze the waves: the shine must vanish within seconds, the dark patch in tens of seconds.

### Small shallow-water window that runs up a real beach

A 256x256 grid of 0.75 m cells follows the camera: MUSCL minmod, Audusse hydrostatic reconstruction with a Rusanov flux (a lake at rest stays at rest), depth under 0.05 mm set dry, u = q*h/(h*h+0.0005), implicit Manning drag 1+dt*(cf*|u|/h^1.333 + 0.12), speed capped at 4.5 m/s, 1-4 mm/s infiltration on receding thin sheets. [`liquid_sim.wgsl:497`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/liquid_sim.wgsl#L497)

- Solves: Real run-up, backwash and flow round rocks near the player; the far sea stays analytic or FFT.
- Check: Stop the forcing: still water must stay flat with no currents along the shore.

### Break table along a shore-normal profile

Per metre from offshore to sand and per 16 input heights: shoal by flux conservation H = sqrt(F/cg); break at H >= 0.78h; after that F -= 0.1/h*(F - F_stable)*dx with stable H = 0.5h (Dally); stop breaking when H &lt; 0.35h past 20 m, so it can break again on the inner bar. Spilling or plunging from slope/sqrt(H/L0). Note: in this repo the strip mesh that uses it is off by default. [`surf_strip.rs:367`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/surf_strip.rs#L367)

- Solves: Outer-bar break, reform in the trough, second break at the shore.
- Check: Unit test: H never exceeds 0.78h; a 2 m wave breaks by the inner bar.

### Push of a broken wave on a swimmer or prop

Water speed behind a bore of height H into depth d: c = sqrt(g(d+H)(2d+H)/(2d)), u = c*H/(d+H). Pulse it: rise over the last 4% of the period before the crest, decay exp(-t/1.5 s) after. No seaward push at the surface (undertow runs near the bed). Recompute breaking on the real depth under the body, not the model beach. [`beach_surf.rs:212`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/beach_surf.rs#L212)

- Solves: Floating things move with the surf that is drawn.
- Check: A float in the surf zone steps shoreward with each bore only.

### Trap: a passing crest pumps the underwater exposure

If exposure uses depth under the instantaneous wave, every crest changes the whole frame. Blend from wave depth to still-water depth with smoothstep(0.08, 1.5, depth). [`underwater.wgsl:110`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/underwater.wgsl#L110)

- Solves: Breathing brightness while the camera holds still.
- Check: Hold the camera 3 m down under waves and record mean luminance.

### Surf zone sand makes shore water opaque; thin water stays clear

Inside the surf zone mix the water toward a = (0.42,0.34,0.55), b = 1.5, bb = 0.03 per metre, gone past 450 m, scaled by smoothstep(0.05,0.35,column) so under 5-35 cm the sand shows, reduced 75% on the rising face of a wave (clearer water drawn from outside), and a fifth as strong on sheltered beaches. [`water.wgsl:4099`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water.wgsl#L4099)

- Solves: Ocean surf is grey-green to tan, not tropical blue, and shallows must not look like brown glass.
- Check: Compare face, foam trough and ankle-deep edge.

### Caustics from wave curvature, without tile repeat

Enter point = receiver + sun_dir_xz*depth/sun_y. With H the surface Hessian there, brightness = clamp(1/max(|det(I + depth*(1-1/n)*H)|, 0.3), 0.45, 2.5). One 9.7 m ripple tile repeats visibly: add a second read turned 63 degrees (scaled by 0.707) plus the next coarser cascade. To blur with depth keep b^2/(b^2+spread^2) of each cascade's curvature, spread = slant depth*(0.00465 + 0.25*slope_rms). [`water.wgsl:1891`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water.wgsl#L1891)

- Solves: Caustics that match the waves above, keep mean light and fade correctly.
- Check: A flat surface gives exactly 1; mean over a large patch stays near 1.

### Foam amount from wind, as a Jacobian threshold

Target whitecap cover W = 3.84e-6*U^3.41 (already includes the trails). Split it over the breaking cascades by steepness, divide by each cascade's trail factor (4.5, 5.2, 3.7 at 3.3 s foam life), then threshold = 1 - sigma_J*0.95*upper_quantile(share), sigma_J = chop*amplitude*sqrt(mean square slope). Softness 0.12*sigma_J. Foam life 5 s calm, 11 s storm. [`waves.rs:506`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/waves.rs#L506)

- Solves: Foam follows the wind without hand-tuned thresholds; counting the trails twice gave 2.5 times too much.
- Check: Count pixels with foam over 0.3 at 6 and 15 m/s and compare with the formula.

### Trap: giving both spectrum draws the energy of k doubles the sea

Feeding h0(k) and conj(h0(-k)) with the spectrum of direction k makes half the waves run upwind: a standing sea with twice the variance asked for. Give only the travelling term the energy and set the other to zero. [`waves.rs:26`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/waves.rs#L26)

- Solves: Wind waves that slosh in place and are too high.
- Check: Measure height variance of the output against the spectrum integral; watch the pattern move downwind.

### Spray with no state and no buffers

Each instanced quad is a slot: per lifetime (1.7 s +-25%) a hash picks a point in an 80 m disc ahead of the camera and keeps it only if wind > 9 m/s (full at 17) and foam there is fresh. It rises 0.25+1.6t(1-0.45t) m from the crest height, drifts 0.22*U downwind, grows 0.6 to 2.8 m, fades (1-t)^2. [`water_spray.wgsl:72`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_spray.wgsl#L72)

- Solves: Spindrift on the breaking crests for the cost of a few quads.
- Check: Calm weather draws none; puffs appear only on white crests.

### Trap: foam age reset draws a hard line along the crest

If foam age is fract(phase)*period it drops to zero at phase 0, also in gaps where there is no new roller, and a hard line appears along the whole crest. Blend from the previous wave's age to the new one over u in -0.09..0 (the face). [`water_surf.wgsl:160`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water_surf.wgsl#L160)

- Solves: Visible seam in any phase-driven foam.
- Check: Look straight down at a gap between breaking sections when a crest passes.

### Trap: coarse beach vertices make the swash a sawtooth

Water grid cells over about 2 m cannot carry 30-60 m swash cusps; dark right-angled water triangles poke through the sand. Fade the inland swash lift to a flat 5 cm as vertex spacing goes from 1.8 to 9 m. In the same way the surf displacement is faded out between 1 and 2.5 m spacing and becomes shading and foam only. [`water.wgsl:1507`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/water.wgsl#L1507)

- Solves: Saw teeth on the shore from high cameras.
- Check: Fly to 100 m over the beach and look at the waterline.

### Stable substeps for that solver

c_max = sqrt(9.81*max_depth) + 4.5, max depth clamped 2-16 m; dt_cfl = 0.42*dx/(2*c_max); substeps = ceil(frame_dt/dt_cfl), rounded to even (ping-pong textures), clamped 2-8. Frame dt is clamped to 1/240..1/30. The window is re-initialised if the camera jumps 64 cells; otherwise only new strips of bed are uploaded. [`liquid.rs:919`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/liquid.rs#L919)

- Solves: Explicit solvers blow up over deep water or on a slow frame.
- Check: Run at 30 fps over the deepest cell: no NaN, no checkerboard.

### Feed the simulated window by relaxing to the analytic wave

Offshore and in a 10-cell border, move h and u toward a sum of three oblique wave trains by relax = clamp(dt*4.2*weight, 0, 0.85). A hard boundary value is not used. The same function initialises new cells entering the window. [`liquid_sim.wgsl:523`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/liquid_sim.wgsl#L523)

- Solves: Waves enter the window without reflections and without a visible square.
- Check: Walk along the beach: no edge or pop where the window moves.

### Trap: rays over raw survey bathymetry focus into stripes

A fine survey holds sand waves 30-220 m long; ray methods assume depth changes slowly over a wavelength, so energy gathers into bands. Smooth the bed by sigma 50 m for the rays only, never below half the true depth, and average several directions. [`bathymetry.rs:416`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/bathymetry.rs#L416)

- Solves: False bright and dead stripes of surf.
- Check: Plot Kr: no thin streaks along the travel direction.

### Carry water values onto land before filtering

A texture of arrival time or energy read bilinearly at the waterline blends with empty land cells and steps to zero. Grow known values into unknown cells, up to 24 passes of 4-neighbour means, before upload. [`bathymetry.rs:503`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/bathymetry.rs#L503)

- Solves: Wrong phase and height exactly at the shore.
- Check: Sample along a transect across the waterline: values continuous.

### Measure each beach's own slope from the elevation data

At every waterline cell of a beach polygon, run a transect along the shore-distance gradient, fit a least-squares line to samples between mean lower low and mean higher high water, take the median per beach, and accept only 1:100 to 1:4 (else the transect hit a seawall). The author reports 1:10 (Crissy), 1:17-19 (Baker), 1:42-46 (Ocean Beach) against one assumed 1:55; an 8 m grid reads steep faces too gentle. [`beaches.rs:145`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-water/src/beaches.rs#L145)

- Solves: Surf zone width and wet band follow the real beach.
- Check: A synthetic 1:12 profile must come back as 1:12.

### Antialias the rim of Snell's window

A pixel at the critical angle covers both sky and total reflection. Half-width = sqrt((1-c^2)*(cone^2 + 1.5*slope_variance)); integrate 1-Fresnel over the part facing air with two Gauss points (0.2113, 0.7887), use their weighted direction for the one sky lookup. [`underwater.wgsl:356`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/underwater.wgsl#L356)

- Solves: Sparkle and hard jumps on the window edge under waves.
- Check: Look up in choppy water and compare two consecutive frames.

### Suspended grains in two near-lens layers

Walk a world lattice along each view ray: fine motes 0.4-1.2 mm in 14 cm cells within 0.7 m, coarse 1.5-6 mm in 30 cm cells to min(4/c, 4 m). Anchor the lattice to the water and drift it with current and swell sway. Keep area when a mote is under a pixel. Bright against the dark below, dark against the bright surface. Densities (1.4 and 0.09 per litre) are the author's guess. [`underwater.wgsl:471`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/underwater.wgsl#L471)

- Solves: Without near parallax, underwater has no scale or motion.
- Check: Strafe with a still scene: specks stream past; no shimmer at distance.

## What nobody has read

- most of native/eo-render/src/water.wgsl (surface shading, foam lace, reflections, rain) and water.rs: budget; shading is long and partly covered by the kit
- eo-water optics.rs, dive.rs, shoreline.rs, field.rs, near_water.rs, sea.rs, climate.rs, current.rs, transport.rs, spectrum.rs, obstacles.rs: budget; optics formulas read through profiles.rs
- surf.wgsl fragment shading, underwater.wgsl fragment main, inland and micro-ripple parts of liquid_sim.wgsl: budget; strip is off by default, inland is not coast
- native/eo-render/src/ocean_life, seabed (only start of intertidal.rs), farshore: packet says skim; fish, kelp and reef not opened
- all tests of rendering output: nothing was run
