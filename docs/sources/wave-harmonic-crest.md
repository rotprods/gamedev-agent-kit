# wave-harmonic/crest

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

MIT, shipped ocean code with working constants for LOD, foam, shallows, queries and waterline; built for Unity built-in pipeline, no WebGL.

| | |
|---|---|
| Repository | [wave-harmonic/crest](https://github.com/wave-harmonic/crest), commit `03cad68375` |
| Licence | MIT |
| Verdict | **adopt**: use it |
| Read | 54 %: 911 of 1677 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["OceanRenderer"]
  n1["OceanBuilder"]
  n2["LodTransform"]
  n3["Wave spectrum"]
  n4["FFT compute"]
  n5["Gerstner compute"]
  n6["Shape input shader"]
  n7["Sea floor depth LOD"]
  n8["Depth cache"]
  n9["Shape combine"]
  n10["Ripple sim"]
  n11["Sphere interaction"]
  n12["Foam sim"]
  n13["Shadow sim"]
  n14["Ocean vertex"]
  n15["Ocean shader"]
  n16["GPU queries"]
  n17["Buoyancy"]
  n18["Underwater mask"]
  n19["Underwater effect"]
  n20["Spline ribbon mesh"]
  n21["Ocean input registry"]
  n22["Base water height"]
  n23["Flow texture"]
  n24["Clip surface mask"]
  n25["Wave shape component"]
  n26["Spectrum asset"]
  n27["Batched Gerstner"]
  n28["Planar reflection camera"]
  n29["Shifting origin"]
  n0 -->|configures| n2
  n0 -->|configures| n1
  n3 -->|feeds| n4
  n3 -->|feeds| n5
  n4 -->|feeds| n6
  n5 -->|feeds| n6
  n8 -->|draws| n7
  n7 -->|feeds| n6
  n6 -->|feeds| n9
  n11 -->|draws| n10
  n10 -->|feeds| n9
  n7 -->|feeds| n10
  n9 -->|feeds| n12
  n7 -->|feeds| n12
  n9 -->|feeds| n13
  n1 -->|feeds| n14
  n2 -->|configures| n14
  n9 -->|streams| n14
  n14 -->|feeds| n15
  n12 -->|streams| n15
  n13 -->|streams| n15
  n9 -->|streams| n16
  n16 -->|feeds| n17
  n14 -->|draws| n18
  n18 -->|feeds| n19
  n20 -->|feeds| n21
  n20 -->|feeds| n25
  n21 -->|draws| n22
  n21 -->|draws| n23
  n21 -->|draws| n24
  n26 -->|configures| n25
  n26 -->|configures| n27
  n23 -->|feeds| n9
  n25 -->|feeds| n9
  n29 -->|configures| n27
```

- **OceanRenderer**: Sets centre, scale and per-LOD data each frame (`crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs`)
- **OceanBuilder**: Builds ring patches with skirts (`crest/Assets/Crest/Crest/Scripts/OceanBuilder.cs`)
- **LodTransform**: Snaps each LOD to its texel (`crest/Assets/Crest/Crest/Scripts/LodData/LodTransform.cs`)
- **Wave spectrum**: Octave power sliders plus wind cut (`crest/Assets/Crest/Crest/Scripts/Shapes/OceanWaveSpectrum.cs`)
- **FFT compute**: Spectrum per cascade, then inverse FFT (`crest/Assets/Crest/Crest/Shaders/Resources/FFT/FFTSpectrum.compute`)
- **Gerstner compute**: Tiled Gerstner waves per cascade (`crest/Assets/Crest/Crest/Shaders/Resources/Gerstner.compute`)
- **Shape input shader**: Writes waves into LODs, shallow damping and direction (`crest/Assets/Crest/Crest/Shaders/OceanInputs/AnimWavesSpectrum.shader`)
- **Sea floor depth LOD**: Water depth per LOD (`crest/Assets/Crest/Crest/Scripts/LodData/LodDataMgrSeaFloorDepth.cs`)
- **Depth cache**: Top-down terrain depth render (`crest/Assets/Crest/Crest/Scripts/LodData/OceanDepthCache.cs`)
- **Shape combine**: Adds coarse to fine, mixes ripples and flow (`crest/Assets/Crest/Crest/Shaders/ShapeCombine.compute`)
- **Ripple sim**: Height and velocity field (`crest/Assets/Crest/Crest/Shaders/Resources/UpdateDynWaves.compute`)
- **Sphere interaction**: Writes wake forces (`crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/DynWavesSphereWaterInteraction.shader`)
- **Foam sim**: Births and ages foam (`crest/Assets/Crest/Crest/Shaders/Resources/UpdateFoam.compute`)
- **Shadow sim**: Accumulates sun shadow in world space (`crest/Assets/Crest/Crest/Shaders/ShaderLibrary/UpdateShadow.hlsl`)
- **Ocean vertex**: Morphs, snaps and displaces patches (`crest/Assets/Crest/Crest/Shaders/OceanVertHelpers.hlsl`)
- **Ocean shader**: Normals, foam, scattering, reflection (`crest/Assets/Crest/Crest/Shaders/Ocean.shader`)
- **GPU queries**: Height, normal, velocity for physics (`crest/Assets/Crest/Crest/Shaders/Resources/QueryDisplacements.compute`)
- **Buoyancy**: Probe forces and drag (`crest/Assets/Crest/Crest/Scripts/Interaction/BoatProbes.cs`)
- **Underwater mask**: Marks pixels above or below the surface (`crest/Assets/Crest/Crest/Shaders/Underwater/UnderwaterMaskShared.hlsl`)
- **Underwater effect**: Fog, meniscus, caustics (`crest/Assets/Crest/Crest/Shaders/Underwater/UnderwaterEffectShared.hlsl`)
- **Spline ribbon mesh**: turns control points into a mesh with flow axis and per-point data (`crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerSplineHandling.cs`)
- **Ocean input registry**: sorts and draws inputs into each level's textures (`crest/Assets/Crest/Crest/Scripts/LodData/RegisterLodDataInput.cs`)
- **Base water height**: per-xz sea level offset for rivers and lakes (`crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/DepthSetBaseWaterHeightUsingGeometry.shader`)
- **Flow texture**: velocity in m/s per level (`crest/Assets/Crest/Crest/Scripts/LodData/LodDataMgrFlow.cs`)
- **Clip surface mask**: 0-1 mask, water cut over 0.5 (`crest/Assets/Crest/Crest/Scripts/LodData/LodDataMgrClipSurface.cs`)
- **Wave shape component**: draws wave textures globally, on a mesh or on a spline (`crest/Assets/Crest/Crest/Scripts/Shapes/ShapeWaves.cs`)
- **Spectrum asset**: octave powers, chop, spread (`crest/Assets/Crest/Crest/Scripts/Shapes/OceanWaveSpectrum.cs`)
- **Batched Gerstner**: 32-wave batches per level, plus CPU queries (`crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerBatched.cs`)
- **Planar reflection camera**: mirrored render read by the ocean shader (`crest/Assets/Crest/Crest/Scripts/Reflection/OceanPlanarReflection.cs`)
- **Shifting origin**: moves the world and rebases water (`crest/Assets/Crest/Crest/Scripts/Helpers/ShiftingOrigin.cs`)

## What we took from it

### Camera-centred ocean LODs: square-distance morph, then snap in two steps

Each LOD is a ring of square patches around the camera, and each ring doubles the size. In the vertex shader take the taxicab-max distance max(|dx|,|dz|) from the centre; lodAlpha = that / lodScale - 1, remapped with black point 0.15 and white point 0.85. Snap the object origin to 2x the grid size, then slide vertices inside each 4x-grid cell (only where |offset|&lt;0.375) by offset*lodAlpha*4 grid, so a ring edge matches the next coarser ring exactly. Add a second term to lodAlpha when the whole system changes scale. [`OceanVertHelpers.hlsl:17`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanVertHelpers.hlsl#L17)

- Solves: Seamless levels with no stitching meshes and no swimming vertices; the remap still works at mesh density 16.
- Check: Draw wireframe, fly and change altitude: ring borders must show no cracks and no vertex pop.

### Foam birth from the Jacobian, stored and aged in its own texture

Run at 30 Hz. Read last frame's foam at position - dt*flow (next coarser LOD if outside), multiply by max(0, 1 - 0.8*dt), then take the determinant of the horizontal displacement Jacobian by finite difference over one texel and add 5*dt*strength*saturate(0.55 - det + missingVariance*0.7). The last term stands in for waves too small for this LOD, so far foam does not vanish. An option reads a coarser wave slice to stop tiny waves foaming near the camera. [`UpdateFoam.compute:102`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/UpdateFoam.compute#L102)

- Solves: Foam appears where crests pinch and then drifts and fades, instead of blinking with the wave.
- Check: Debug-draw the foam texture: patches must trail behind crests and match in density across LODs.

### Shallow water: damp each wavelength by depth over half wavelength

A wave band keeps weight saturate(2*depth/wavelength), so it starts to feel the bottom when depth is under half its length; the reduction applied is 0.95 by default. An optional maximum depth blends the weight back to 1 by that depth. Let the seabed fall to about half the longest wavelength (500 m for 500 m waves) around islands, or a step and a foam line appear. Clear the depth texture to 'very deep', never zero. [`AnimWavesSpectrum.shader:50`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/AnimWavesSpectrum.shader#L50)

- Solves: Cheap, stable shoaling with no solver; a zero-cleared depth map would flatten the open sea.
- Check: Plot wave height along a ramp beach for two wavelengths; long waves must die first.

### Water inside a hull: keep the hole only where the surface is inside the volume

Render the closed hull from above into a 0-1 clip mask, one channel, in two passes: back faces first, then front faces. Each fragment above the wave surface is discarded. Back faces write 1 and front faces write 0, so 1 survives only where the bottom is under water and the top is not. The ocean shader cuts where the mask is over 0.5. A swamped hull therefore shows water again by itself. [`ClipSurfaceConvexHull.shader:73`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/ClipSurfaceConvexHull.shader#L73)

- Solves: Water drawn inside boats and hulls, without a per-object stencil.
- Check: Sink the boat slowly: the hole stays while the deck is dry and closes when the deck goes under.

### CPU wave queries drift from the drawn sea when formulas are written twice

In the batched Gerstner path the shader uses ocean gravity x spectrum gravity scale x per-octave scale, a per-octave chop scale, and depth attenuation. The CPU height code uses fixed g = 9.81 and only the global chop, with no attenuation. Any non-default value makes boats float off the water, and the gravity error grows with time. Fix: one function for speed and chop, fed the same values. [`ShapeGerstnerBatched.cs:591`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerBatched.cs#L591)

- Solves: Buoyancy that is right with defaults and wrong after art tuning.
- Check: Set gravity scale 0.5 and chop scale 2, then compare queried height with a raycast on the drawn mesh after 60 s.

### Keep simulation textures still: snap each LOD to its own texel

Every LOD data texture follows the camera but its centre is moved down to a multiple of its own texel width (pos - repeat(pos, texel)). Old-frame data is then read by world position, so foam, ripples and shadows do not crawl. Each LOD also owns one wavelength band: the maximum wavelength is tied to 4 texels, so no level holds waves it cannot sample. [`LodTransform.cs:102`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/LodData/LodTransform.cs#L102)

- Solves: Without texel snapping every camera move resamples the field and it shimmers or blurs.
- Check: Freeze time, move the camera slowly: the height at a fixed world point must not change.

### Queries must invert horizontal displacement and skip the transition level

To get water height at a world (x,z), iterate 4 times: guess an undisplaced point, sample displacement there, subtract the horizontal part from the target. Choose the LOD from the caller's minimum spatial length (min grid = a quarter of it) so small waves do not shake big hulls. Never sample the last, coarsest slice: it only cross-fades waves in and out, and objects would bob on waves that are not drawn. [`QueryDisplacements.compute:64`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/QueryDisplacements.compute#L64)

- Solves: Chopped waves move points sideways, so reading height at (x,z) directly is wrong.
- Check: Put markers at queried heights on a steep sea; they must sit on the rendered surface.

### GPU water queries through async readback: ring, ages and velocities

Each caller registers points under an owner id; all points go into one compute dispatch and come back by async readback, a few frames late. Up to 7 requests can be in flight (4 was not enough on Linux), at most 4096 points. A registration lives 10 frames, because physics steps may skip render frames. Normals come from 3 queries 0.1 m apart; velocity is the difference of the last two readbacks over their time gap. Callers poll until the status says success. [`QueryBase.cs:121`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Collision/QueryBase.cs#L121)

- Solves: Gives physics the exact GPU surface without stalling the CPU.
- Check: Run at high frame rate with physics at 50 Hz: floating objects must not stutter or drop to sea level.

### Shore foam from water depth at the displaced point

In the same pass add strength(2) * dt * saturate(1 - depth/0.65 m), where depth is measured from the displaced water surface down to the seabed. On load or teleport use a large dt (1/fade for shore foam) so the foam is there on the first frame. [`UpdateFoam.compute:113`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/UpdateFoam.compute#L113)

- Solves: The shoreline line moves with each wave and needs no decal.
- Check: Teleport to a beach: foam must be present at once and move with the swell.

### Draw foam by eroding the texture, not by fading alpha

Coverage = smoothstep(1-foam, 1-foam+feather, foamTexture): little foam shows only the brightest specks, much foam fills in. Add a bubble layer sampled at mip 3 with parallax under the surface, feather the foam near the waterline by scene depth minus pixel depth, and build a foam normal from finite differences of the same texture. With flow maps blend two samples half a 1 s period apart. [`OceanFoam.hlsl:42`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanFoam.hlsl#L42)

- Solves: Alpha-faded foam looks like milk; eroded foam keeps hard lacy edges at every amount.
- Check: Ramp foam from 0 to 1 on a flat plane and look at it.

### Depth cache: render the terrain once from above at forced full detail

Make an orthographic top-down render (resolution 512, height relative to the cache object) of the terrain layers and reuse it, or bake it. During that render force LOD bias to infinity, maximum LOD level 0, terrain pixel error 0 and shadow distance 0, then restore. Move cache and terrain together. Keep X and Z scale equal, Y scale 1 and no X or Z rotation. [`OceanDepthCache.cs:363`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/LodData/OceanDepthCache.cs#L363)

- Solves: The game's camera LOD settings otherwise bake a coarse seabed: jagged shore foam and waves clipping through beaches.
- Check: Draw the cached depth as a quad and compare it with the terrain at the waterline; a script can check scale and rotation.

### FFT cascades must not share wavelengths

Use 16 cascades whose tile size doubles (0.5 m x 2^i). Each cascade keeps only the frequency cells whose largest axis index lies in [4,8), so it holds one octave and nothing is counted twice; the rest of the texture is zero. Seeds are a hash of cascade and cell, so the sea is the same on every run, and frequencies are rounded so the animation loops after a set period. [`FFTSpectrum.compute:136`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/FFT/FFTSpectrum.compute#L136)

- Solves: Overlapping cascades add the same energy twice and show tiling; a looping, seeded sea can be baked and networked.
- Check: Show each cascade alone: no two may hold the same crest spacing; frame t and t+period must be identical.

### Ripple simulation: clamp wave speed by the grid, damp, kill NaN

Each LOD stores height and velocity and steps at a fixed 60 Hz. Wave speed is sqrt(lambda*g/2pi) with lambda = 2 texels, clamped to 0.7*texel/dt; velocity is multiplied by 1-min(1, 0.05*dt); depth &lt;= 0 gives zero so ripples bounce off land; a 0.1 UV border is faded. Any non-finite value is reset to zero, because bad values appeared after about an hour of running. Not stable past about 10 km from the origin. [`UpdateDynWaves.compute:70`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/UpdateDynWaves.compute#L70)

- Solves: These four guards are what make a long-running height-field sim safe.
- Check: Soak for two hours with objects moving; scan the texture for NaN.

### Waterline: draw a front/back mask, then patch its holes

Render the ocean mesh again into a one-channel mask (+1 top side, -1 under side), first filling the screen below the horizon from the far plane. Discard near-plane pixels to stop an MSAA edge outline, and fill one-pixel holes when 4 straight or 4 diagonal neighbours agree. The underwater pass then only fogs where the mask says under. Use 16-bit float, 32-bit on Intel, without MSAA. Costs a second draw of the water. [`UnderwaterMaskShared.hlsl:128`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Underwater/UnderwaterMaskShared.hlsl#L128)

- Solves: A plane test against the wave fails on short steep waves; the mask follows the real surface.
- Check: Hold the camera half under a choppy sea and step through frames for sparkles along the line.

### Meniscus line: darken by up to three 10% steps, never black

In the underwater pass sample the mask 1, 2 and 3 steps along the horizon normal; each sample that differs from this pixel multiplies the colour by 0.9, so the line is a soft gradient whose darkest value is 0.73. [`UnderwaterEffectShared.hlsl:90`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Underwater/UnderwaterEffectShared.hlsl#L90)

- Solves: Fixes a thin black waterline that reads as a cut in the image.
- Check: Screenshot the waterline against a bright sky and measure the darkest pixel against its neighbour.

### Test the hole shape at the displaced surface height, with 4 search steps

The clip mask is read at the displaced position, so the shape that writes it must be tested at the wave height there. For each texel, find the surface point that displaced to this xz (4 iterations by default), add the sea level offset, and test that 3D point. For a sphere or box write value = 1 - distance in unit-shape space; combine with max to cut and min to un-cut, then cut over 0.5. [`ClipSurfaceSignedDistance.shader:84`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/ClipSurfaceSignedDistance.shader#L84)

- Solves: A hole that does not match the hull when waves are large or choppy.
- Check: In large choppy waves compare 1 and 4 iterations: the rim of the hole stops drifting.

### Push the water under a hull with min blending

A second way for hulls: draw the back faces of the hull into the wave displacement texture with blend op Min. Write the hull height relative to sea level in Y and 10000 in X and Z, so only height is limited. It must go into every level of detail. The surface stays closed, so there is no hole or edge to sort. Inference: the clamp ignores the sideways motion of choppy waves, so use it for calm water or low hulls. [`AnimWavesRemoveGeometry.shader:64`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/AnimWavesRemoveGeometry.shader#L64)

- Solves: Water inside a hull when no clip feature is wanted.
- Check: Look into the hull while waves pass: water stays at or below the hull bottom.

### Spline to river ribbon: cubic curve, offset, fix folds, smooth

Control points make a cubic Bezier: tangent = mean of the two neighbour chords, normalised, scaled by 0.39 times the segment chord (a diamond of points then gives nearly a circle). Sample every 16 / 2^(subdivisions+1) m (4 m at 1). Offset both sides by half the radius (one-sided: the whole radius) times a per-point multiplier blended with smoothstep. On each edge, a point that steps backwards against the spline tangent is replaced by the last good one. Then run 5 passes of p[i] = (p[i-1]+p[i+1])/2. Vertex data: cross-river axis, 1-to-0 across the ribbon (for feathering), and per-point speed or weight. [`ShapeGerstnerSplineHandling.cs:210`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerSplineHandling.cs#L210)

- Solves: One mesh that drives waves, flow, foam and water height along a river or shore.
- Check: Draw a tight bend in wireframe: no flipped or crossing triangles.

### River level is its own input: set base height, add waves on top

A river or lake above sea level writes (geometry y - global sea level) into a second channel of the sea depth data, with no blending and only that channel written. Every wave, depth attenuation and clip test then adds this offset. It needs the option for a varying water level. The same spline ribbon feeds it, and it follows horizontal wave motion so it stays put. [`DepthSetBaseWaterHeightUsingGeometry.shader:57`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/DepthSetBaseWaterHeightUsingGeometry.shader#L57)

- Solves: Rivers and lakes at many heights inside one ocean system.
- Check: Put a river 20 m up: waves ride on it and boats float at 20 m.

### Wavelength, direction and phase drawn in the same strata are correlated

For n waves per octave (14 octaves from 0.0625 m), wave i takes its wavelength from bin i, its angle as (i+rand)/n mapped to plus or minus the spread, and its phase from bin i too. So in every octave the shortest wave always points most to one side and the longest most to the other. Fix: shuffle the angle and phase bins with independent permutations, seeded. [`OceanWaveSpectrum.cs:245`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/OceanWaveSpectrum.cs#L245)

- Solves: A sea that looks skewed or too regular although every variable is stratified.
- Check: Print (wavelength, angle) for one octave: the angle must not rise with the wavelength.

### Numbers for a default sea: spread, chop, octave powers, swell preset

Crest defaults: chop (sideways scale) 1.6; direction spread 90 degrees each side; log10 power for octaves starting at 0.0625 m and doubling: -5.71, -5.03, -4.54, -3.88, -3.28, -2.32, -1.78, -1.21, -0.54, 0.28, 0.54, 1.03, 1.44, off. Gerstner amplitude = random(0..1) x sqrt(2 x P x delta omega) x 5, where 5 undoes a division of P by 25. Swell preset: only waves of 16 m and longer, spread 15 degrees. The uniform random factor leaves on average one third of the spectrum's variance. [`OceanWaveSpectrum.cs:64`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/OceanWaveSpectrum.cs#L64)

- Solves: A starting table instead of guessed amplitudes.
- Check: Sum the variance of the generated waves and compare with the sum of P x delta omega.

### Rebase analytic waves by shifting their phases

On an origin shift by vector O, add k x dot(O, direction) to each wave's phase and wrap to 2 pi. The sea is unchanged for any shift size, so summed waves need no power-of-two threshold, unlike tiled textures. Also bound the time term: send repeat(phase + k c t, 2 pi) to the GPU each frame for 16 bit precision. [`ShapeGerstnerBatched.cs:241`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerBatched.cs#L241)

- Solves: Waves that jump on a floating origin shift, and jitter after long play.
- Check: Shift by 1234.5 m with time frozen: the height at a fixed world point is equal before and after.

### Planar reflection recipe

Each refresh: plane at sea level with offset 0.07; view matrix = main view x mirror matrix; projection = oblique matrix whose near plane is the water plane; hide the water itself; invert face culling; turn off extra lights (and shadows if wanted); render to a 256 px HDR texture, far 1000 m with per-layer spherical culling. Several cameras can refresh every N frames on different offsets. In the shader, shift the lookup by normal xz x strength x max(1, distance x factor), and blend by intensity x alpha. [`OceanPlanarReflection.cs:265`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Reflection/OceanPlanarReflection.cs#L265)

- Solves: Reflections of shores and ships that a sky cube cannot give.
- Check: Put a post on the waterline: the reflection starts exactly at its foot and nothing under water appears.

### Ocean scale follows camera height in powers of two

Camera height above water, minus 4 m and clamped at zero, is clamped between Min Scale (default 8) and 1.99x Max Scale (256) and rounded down to a power of two; the fraction left over is an alpha that fades the finest LOD shape out and the coarsest normals in. Add the largest wave height to the camera height (weighted) so detail is not dropped while waves are near the lens. Smooth the water height used for this with lerp 0.05 per frame, and snap on teleport. [`OceanRenderer.cs:1298`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs#L1298)

- Solves: One mesh serves a swimmer and an aircraft with a fixed vertex budget.
- Check: Climb from 1 m to 1 km and watch for popping; print the scale, it must only step by 2x.

### Headless servers need a baked wave loop, with three limits

For a server with no GPU, bake the looping FFT waves to half floats: frames = time resolution x loop period, first stored LOD = round(log2(smallest wavelength x FFT resolution)). Sample with jobs on the CPU. The bake covers one FFT shape, ignores depth attenuation and assumes one sea level, so a game using it should turn depth caches off on clients too. Interaction ripples are never synchronised. [`collision-shape-and-buoyancy-physics.rst:84`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/docs/user/collision-shape-and-buoyancy-physics.rst#L84)

- Solves: Otherwise server physics and client picture disagree near shores, lakes and rivers.
- Check: Compare CPU and GPU height at the same points and time on a test grid.

### Artist spectrum in octaves, then a physical wind cut

Waves are set as power per octave (14 octaves from 1/16 m), multiplied by the Pierson-Moskowitz wind factor exp(-1.291*(0.87*g/U / w)^4) so light wind removes long waves whatever the sliders say. Per-wave amplitude is sqrt(2*S*dw) times a visual fudge of 5 in the Gerstner path (1.5 in the FFT path); default chop is 1.6. Wavelength and angle are stratified random inside each octave. [`OceanWaveSpectrum.cs:201`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/OceanWaveSpectrum.cs#L201)

- Solves: Physical spectra alone look too calm and are hard to art-direct.
- Check: Measure wave height RMS at two wind speeds.

### Vary wave direction over the map with two rotated samples

To bend waves toward a shore or around an island, paint a 2D direction. Quantise the heading into 18-degree steps, sample the wave texture rotated to the two nearest steps and blend them by the fraction; the vector length scales amplitude. [`AnimWavesSpectrum.shader:136`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/AnimWavesSpectrum.shader#L136)

- Solves: Rotating UVs continuously by a varying angle tears the pattern into swirls.
- Check: Paint a circular direction field and look for swirl smears.

### Persistent sims: fixed step, but still move data on frames with no step

Run floor(elapsed*frequency) substeps. When that is zero, still run a pass with dt=0 that only reprojects the old texture to the new camera position. When the LOD scale changes, read the neighbouring slice on the first substep. Add inputs only on real steps, and prewarm after a teleport. [`LodDataMgrPersistent.cs:119`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/LodData/LodDataMgrPersistent.cs#L119)

- Solves: Skipping the pass makes foam and ripples jump with the camera at high frame rates.
- Check: Cap the sim at 30 Hz, render at 144 Hz, strafe the camera: patterns must stay fixed in the world.

### Wake force from a moving sphere that is band-limited per LOD

Each object writes a push into the ripple sim from its velocity relative to the flow. Radial shape is ax/(1+ax^2*ax^4) with a = 1.67 divided by the smallest wavelength (1.43 for horizontal), a quad 4x the radius, skipped in LODs whose texel is larger than the radius. Weight falls as exp(-(0.5*depth/r)^2) when submerged and sqrt(1-h/r) above water; teleport speeds are rejected and top speed clamped. [`DynWavesSphereWaterInteraction.shader:94`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/DynWavesSphereWaterInteraction.shader#L94)

- Solves: Wakes look the same from any distance and a teleport does not make a tsunami.
- Check: Drag one sphere while changing camera altitude; the wake size must stay the same.

### Buoyancy by probe points, with drag relative to the water

A hull is a few weighted probes; each submerged one gets multiplier*weight*1000*g*depth/totalWeight upward. Drag is separate for up (3), sideways (2) and forward (1), and uses velocity relative to the water surface velocity plus flow. Set the minimum spatial length of the query to the boat width, and raise it if the boat jitters on small waves. The simple float uses force = 3 x depth cubed. [`BoatProbes.cs:216`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Interaction/BoatProbes.cs#L216)

- Solves: Gives pitch and roll without mesh integration.
- Check: Drop the boat on a flat sea: it must settle; on swell it must not buzz.

### Wave self-intersections flip the front-face test

Steep choppy waves fold over, and the hardware front-face flag then draws patches as if seen from below (inverted underwater patches). When the camera is more than 2 m above the water force the surface to 'seen from above', and more than 2 m below force 'from below'; trust the flag only near the surface. [`OceanRenderer.cs:1198`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs#L1198)

- Solves: The artefact looks like a shader or sorting bug and is hard to trace.
- Check: Raise chop to the maximum and look from 10 m up for dark or mirrored patches.

### World-space shadow cascades accumulated over frames

Sample the sun shadow map at the water surface (displaced, so shores are right) with a jittered offset and blend into a world-aligned texture per LOD: soft shadow 15 m jitter diameter with weight 0.03 per 60 Hz frame, hard shadow 0.6 m with weight 0.15. Update only texels inside the view frustum and keep history elsewhere; reject jittered taps that land in terrain. [`SimSettingsShadow.cs:25`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/LodData/Shadows/SimSettingsShadow.cs#L25)

- Solves: One noisy tap per frame gives both a soft body-colour shadow and a sharper sun-glint shadow.
- Check: Stand a tall object in the water: the soft shadow must be wide and stable after about a second.

### Glow in wave crests from the same pinch measure

Scattering strength is saturate(0.6 - 0.12*det) from the displacement determinant, so squeezed crests transmit more light; multiply by a view-towards-sun power and by (1-v^2). Refraction offset is scaled by the water thickness behind the pixel and dropped when the refracted sample is in front of the water. [`Ocean.shader:620`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Ocean.shader#L620)

- Solves: Thin crests lit from behind are what make open water read as water.
- Check: Look toward a low sun: crests should glow, troughs should not.

### Caustics that keep mean brightness and blur with depth

Multiply the seen bottom by 1 + strength*(sample - grey level) from two scrolling caustic samples at different scales, distorted by the normal map; pick the mip as log2(max(sceneZ,1)) + |depth - focalDepth|/depthOfField, and multiply strength by the sun shadow. Measure depth from the water height above that point, not from flat sea level. [`OceanEmission.hlsl:86`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanEmission.hlsl#L86)

- Solves: Adds pattern without brightening the floor, and stays in focus at one depth.
- Check: Average the bottom luminance with caustics on and off; it should match.

### Flow along a spline is the ribbon's cross axis turned 90 degrees

Flow is a two-channel velocity texture in m/s, default 2 m/s per spline point, negative to reverse. The fragment writes weight x speed x (cross axis rotated 90 degrees), faded near both edges by edge distance / feather width. Blending is additive, so overlapping ribbons add their speeds; Crest's history lists a double flow fix in its lakes and rivers scene. [`FlowSplineGeometry.shader:96`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/Resources/FlowSplineGeometry.shader#L96)

- Solves: Rivers and currents without painting a flow map.
- Check: Show the flow as colour: no bright double-speed patch where splines join.

### Two-phase flow for wave shape, period 3 texels and at least 1 s

Sample the wave texture twice at position - offset x flow, with offsets half a period apart and triangle weights that sum to 1. Period = max(3 x texel width, 1) seconds, so each level of detail resets at its own rate; detail normals use a fixed 2 s period with offsets centred on zero. Crest added the lower limit because short periods gave visible phasing in rivers. [`ShapeCombine.compute:32`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/ShapeCombine.compute#L32)

- Solves: Waves and ripples that move with a current without stretching.
- Check: Run a 2 m/s river for a minute: no smear and no fast pulsing in the fine level.

### Closed splines misalign per-point data

Position is sampled over (point count + 1) segments for a closed spline, but radius, speed and weight are sampled over point count - 1. So on a loop the per-point values slide away from their points, more and more round the loop. Cause: two different segment counts for the same t. Fix: use one count and wrap the next index. [`ShapeGerstnerSplineHandling.cs:101`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstnerSplineHandling.cs#L101)

- Solves: Wide or fast parts of a looped river appear in the wrong place.
- Check: On a closed spline set one point to 3x radius: the bulge must be at that point.

### Waves in pairs, the reverse one weaker

Each generated wave has a twin that travels the other way, with its own random phase and amplitude = random x amplitude x 0.5 (0 for swell). This gives the standing-wave look of a real wind sea that one-way sums lack, at little extra cost because both share the wave number. Note: the bounds that Crest reports count only the forward set. [`ShapeGerstner.cs:444`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Shapes/ShapeGerstner.cs#L444)

- Solves: One-way Gerstner sums look like a sliding sheet.
- Check: Compare weight 0 and 0.5 from above: crests change shape as they move instead of only sliding.

### Directing waves at a point: the weight piles up across the loop

The batch shader keeps one weight vector outside its loop and multiplies it inside by max((1 + D.towardPoint)/2, 0.1) for each group of 4 waves. The factors compound, so later waves in a batch almost vanish, and the order of waves changes the sea. Fix: a fresh local weight each pass = depth weight x direction factor. The idea itself is good: fade the preference in with smoothstep between two radii. [`GerstnerShared.hlsl:64`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/GerstnerShared.hlsl#L64)

- Solves: Waves aimed at an island come out far weaker than set.
- Check: Turn the option on for a point straight downwind: the sea height must not drop.

### Skip work the fog makes invisible: tiles under water, pass above water

When the eye is more than 5 m under, do not draw water tiles whose nearest point is farther than -ln(limit)/min(fog density), with limit 0.001. With only a full-screen underwater pass, skip that pass when the eye is more than 2 m above the water. Both use water height, so they work on waves. [`OceanRenderer.cs:1407`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs#L1407)

- Solves: Free GPU time in the two cases where nothing can be seen.
- Check: Toggle the culling while 10 m down: no visible change, fewer draw calls.

### Simplest boat: one sample, cubic buoyancy, align to the water normal

Sample height and normal once, filtered to the boat width. With depth d > 0 push up with 1.5 x d^3 as an acceleration, drag against velocity relative to water plus flow (up 3, side 2, forward 1) at a point 0.3 m below the mass centre, and apply torque 8 x cross(boat up, water normal). A second sample at boat length gives a separate pitch normal. [`BoatAlignNormal.cs:141`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest-Examples/BoatDev/Scripts/BoatAlignNormal.cs#L141)

- Solves: Good floating for many cheap objects.
- Check: Drop it from 3 m: it settles without bouncing higher than the drop.

### Missing parentheses make the last cascade lose long waves

The cascade band test reads 'not last AND too short OR too long' with no brackets, so the 'too long' half also applies to the last cascade, although the comment says the last one gets all wavelengths. Symptom: the longest swell is weaker than the sliders say. Fix: put brackets around the two range tests if the comment states the intent. Read from code, not run. [`FFTSpectrum.compute:144`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/Resources/FFT/FFTSpectrum.compute#L144)

- Solves: An easy bug to copy when porting the band split.
- Check: Feed a spectrum with energy only above the largest band and see whether the sea stays flat.

### Grid snapping fails when the camera sits on round numbers

If the camera x or z is within 0.001 of a multiple of 1/60, patches can fall on different sides of a snap boundary through float error. Nudge the ocean centre by 0.002. Also pad patch bounds by 3 grid steps for the vertex snapping, and widen the tile skirt factor with distance from the origin (1.0 to 1.01 over 100 km). [`OceanRenderer.cs:1273`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs#L1273)

- Solves: Shows up as rare cracks or missing tiles at exact positions such as the spawn point.
- Check: Place the camera at integer coordinates and look for gaps.

### Open worlds: origin shift distance that does not pop waves

Shift the floating origin only in steps of wave resolution x largest wavelength (16 x 256 = 4096 m in the example) so the periodic waves line up after the move, and shift the simulation textures with it. [`open-worlds.rst:25`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/docs/user/open-worlds.rst#L25)

- Solves: Any other shift distance changes the wave phase everywhere at once.
- Check: Trigger a shift while filming a buoy; its height must not jump.

### One clip mask per xz: stacked inputs need a height gate

The mask has one value per xz, so shapes above one another can cancel (a bridge or a second hull over a hole). Crest's option turns an input off when its bounds are more than 1 m from the water height under it. Its own tooltip calls this imperfect. A second switch sets the default to all clipped, and then each water body adds its area back. [`RegisterClipSurfaceInput.cs:236`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/LodData/RegisterClipSurfaceInput.cs#L236)

- Solves: Holes that appear or vanish because of an unrelated object above or below.
- Check: Move a clipping object 5 m above a floating boat: the boat's hole must not change.

### Whirlpool as a formula: swirl plus pull, fading outwards

With r in 0-1 from the centre and p = 1 - (r - eye)/(1 - eye), velocity = maxSpeed x p x normalize(0.6 p x tangent + 0.4 (1 - p) x inward), zero inside the eye and outside radius 1. The swirl dominates near the eye and the pull dominates at the rim. [`FlowWhirlpool.shader:58`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest-Examples/Whirlpool/Shaders/Resources/FlowWhirlpool.shader#L58)

- Solves: A believable vortex current from a few numbers.
- Check: Drop floating objects at the rim: they spiral in and speed up.

### Origin shift checklist, and a floor() overshoot on the negative side

Shift when |x|, y or z passes a power-of-two threshold (default 16384, minimum 2048), at most once a frame. Move root transforms, world-space particles, the water's simulation origin, a shader offset and wave phases; set rigidbodies beyond 1000 m to sleep. Trap seen in the code: floor(pos/threshold) x threshold moves -T-1 by -2T and lands near +T, which invites a second shift. Truncate toward zero or round instead. [`ShiftingOrigin.cs:163`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Helpers/ShiftingOrigin.cs#L163)

- Solves: Forgotten systems that pop after a shift.
- Check: Walk just past -T with logging on: one shift, landing near zero.

### Local edits of the sea through blend modes

Any shape drawn top-down into the water data edits it: multiply (blend Zero SrcColor) by 0-1 to calm a harbour, lerp(1, scale, edge feather); additive (1 - r2)^2 x amplitude for one smooth wave bump; overwrite height only with a mesh. Inputs first subtract the wave's horizontal displacement at their own position, so they land where they were placed. [`ScaleByFactor.shader:33`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Shaders/OceanInputs/ScaleByFactor.shader#L33)

- Solves: Calm zones, swells and set pieces without new simulation code.
- Check: Place a calm plane: waves fade inside it and it does not slide with the waves.

### Checks an agent can run on a water setup

Crest validates: the water object has no rotation or scale; grid cells per ring tile = data resolution x 0.25 / geometry down-sample, under 8 is an error (gaps) and under 16 a warning (visible transitions); each feature switch on the component matches the shader keyword on the material, in both directions; a sun that is not directional; reflection probes that make tiles visible. [`OceanRenderer.cs:1761`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/OceanRenderer.cs#L1761)

- Solves: Silent setups where a feature runs but never shows, or shows gaps.
- Check: Script it: compare toggles with material keywords and compute the density.

### Water hidden for the reflection pass is not restored after an error

The reflection pass disables the water root, renders inside try/finally, but enables the root again after the finally block. If the render throws, the sea stays gone. Fix: restore every global you changed, water visibility included, inside finally. [`OceanPlanarReflection.cs:306`](https://github.com/wave-harmonic/crest/blob/03cad6837584918bfcc9c8cb54b8888b987178cc/crest/Assets/Crest/Crest/Scripts/Reflection/OceanPlanarReflection.cs#L306)

- Solves: The ocean vanishes after one rendering error.
- Check: Make the reflection render throw once: the water must still draw next frame.

## What nobody has read

- Ocean.shader lines 27-299: material properties only; not opened
- OceanRenderer.cs, parts (about 1-139, 543-599, 1640-1699, 2000-end): setup and editor code
- UnderwaterRenderer.cs 280-519 and other parts: read in part by the first reader
- history.rst outside lines 540-730: changelog; only grep hits seen
- ShapeGerstnerBatched.cs outside 150-760, ShapeGerstner.cs 200-420 (first reader): editor and query plumbing
- Spline.cs, SplinePoint.cs, FFTBakedData.cs, Helpers, OceanValidation.cs, examples, editor code: UI and plumbing
