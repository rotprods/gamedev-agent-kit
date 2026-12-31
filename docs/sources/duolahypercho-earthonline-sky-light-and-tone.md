# duolahypercho/earthonline: sky, light and tone

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Sourced light numbers with tests; code is tied to one city and many switches.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code (eo-sky, eo-look); parts of eo-render (Nanite, Lumen, foliage) are under the Unreal Engine EULA |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 418 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Sun and moon position"]
  n1["Atmosphere tables"]
  n2["Physical daylight"]
  n3["Weather state"]
  n4["Cloud decks"]
  n5["Volumetric clouds and cirrus"]
  n6["Night and exposure"]
  n7["Lamp records"]
  n8["Night photometry"]
  n9["Lit fog"]
  n10["Cascades and penumbra"]
  n11["Contact visibility"]
  n12["Bounce light"]
  n13["Tone and camera"]
  n14["Cinematic camera"]
  n15["Light ledger"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n3 -->|configures| n2
  n3 -->|configures| n4
  n4 -->|streams| n5
  n3 -->|configures| n6
  n6 -->|configures| n7
  n7 -->|feeds| n8
  n8 -->|configures| n13
  n2 -->|feeds| n13
  n7 -->|feeds| n9
  n2 -->|feeds| n12
  n10 -->|feeds| n12
  n11 -->|feeds| n12
  n13 -->|feeds| n14
  n15 -->|checks| n14
  n15 -->|checks| n12
```

- **Sun and moon position**: NOAA sun and low-precision moon (`native/eo-look/src/sun.rs`)
- **Atmosphere tables**: transmittance, multiple scattering, sky radiance (`native/eo-look/src/atmosphere.rs`)
- **Physical daylight**: sun key, sky SH9, ground albedo, EV100 (`native/eo-look/src/phys.rs`)
- **Weather state**: profiles, severity, ground water (`native/eo-sky/src/weather.rs`)
- **Cloud decks**: baked sheet, heights, drift, cirrus (`native/eo-sky/src/clouds.rs`)
- **Volumetric clouds and cirrus**: march, multiple-scatter octaves (`native/eo-render/src/sky_volume.wgsl`)
- **Night and exposure**: photocell, night solve, deck beam (`native/eo-sky/src/night.rs`)
- **Lamp records**: placement, colour, units, faults (`native/eo-sky/src/lights.rs`)
- **Night photometry**: meter and gain for practicals (`native/eo-sky/src/night_photometry.rs`)
- **Lit fog**: lamp glow and sun shafts (`native/eo-sky/src/lit_fog.rs`)
- **Cascades and penumbra**: stable CSM, contact-hardening (`native/eo-look/src/shadow.rs`)
- **Contact visibility**: near-field traced sky share (`native/eo-look/src/contact.rs`)
- **Bounce light**: ground, walls, sun RSM, screen GI (`native/eo-look/src/sun_bounce.rs`)
- **Tone and camera**: curve, white balance, LUT (`native/eo-look/src/tone.rs`)
- **Cinematic camera**: meter, adaptation, bloom, shade balance (`native/eo-render/src/cine_post.rs`)
- **Light ledger**: unsourced light terms and switches (`native/eo-look/data/light-ledger.json`)

## What we took from it

### Light ledger: list every unsourced light and give it a switch

Keep one JSON row per term that adds light with no source, lifts shade or caps darkness: id, class (fill, floor, cap, camera, stand-in emitter, units), file, size in the code's own numbers, what replaces it, status (open, deviation, retired). Mark each place in the code with a comment tag, and let a test fail on a tag with no row or a row with no tag. One 'true dark' switch turns all gated rows off, so you see the frame made only of sourced light. Found rows include a navy night floor, a 10 % floor under cloud shadows and a 45 % floor on glass reflection occlusion. [`light-ledger.json:2`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/data/light-ledger.json#L2)

- Solves: Fill lights and 'shadow rescue' constants pile up until light tuning means nothing.
- Check: grep the tags and compare with the rows; render with the switch on and off.

### Two light scales drift apart: check lux per unit of each emitter

Day was calibrated at 90,000 lx for clear noon. The night rig assumed its darkest unlit fill stands for 4 lx. The same lamp unit then meant 799 times more by day (1599 with a 2x night gain), so a 100 lx shop spill drew like 80,000 lx of daylight and was 15 to 36 % of the light on shaded columns at a 6.5 deg sun. The fix (opt-in in the code, ledger row still open) uses the day scale while the sun is up and blends geometrically to the night scale: day_k^(1-t) * night_k^t, t = lamps-on share. [`light-ledger.json:184`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/data/light-ledger.json#L184)

- Solves: Lamps and windows that are right at night flood the shade by day.
- Check: Compute units per lux for the sun and for each emitter; the ratio must be about 1. Turn emitters off at low sun and compare the shade.

### Night exposure: meter the lit street, then darken by an adapted key

Meter an 18 % card at 9 lx (IES RP-8 major road), luminance 0.18*9/pi = 0.52 cd/m2. Choose the key with Krawczyk 2005: a = 1.03 - 2/(2 + log10(L+1)), clamped to 0.05..0.18. That gives 0.113, 0.67 EV under middle grey. Give unlit city ground 0.8 lx against 30 lx pool peaks, so lamps, windows and signs carry the frame. Exposing the unlit ground to a fixed grey instead makes a night that looks almost the same with all lamps off. [`night_photometry.rs:69`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/night_photometry.rs#L69)

- Solves: Day-for-night look and faint lamp pools.
- Check: Render with all practical lights off: the frame must get much darker. Meter card shows at sRGB 118 divided by the key.

### Clear-sky global illuminance by sun altitude

Horizontal lux by sun altitude in degrees: -18 0.000645, -12 0.008, -8 0.348, -6 3.41, -4 29.9, -2 189, 0 759, 5 4540, 10 11100, 20 27400, 30 46300, 45 77800, 60 103000, 90 129000. Interpolate linearly in ln(lux). Add the lit street as 2.5*2^4.3 = 49 lx times the lamps-on share, then EV100 = log2(E/2.5) for one camera from noon to night. [`photo.rs:89`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/photo.rs#L89)

- Solves: One continuous number drives exposure, ISO, lamp switching and sky brightness.
- Check: EV100 at 60 deg is 15.3; at -6 deg without lamps about 0.4.

### Penumbra from the nearest caster, not the mean blocker

Full penumbra width = d * tan(0.5334 deg) = 0.0093 d, d measured along the sunbeam. Search a disc (12 taps) for casters and take the nearest one above 0.2 m over the receiver plane, not the mean as in common PCSS. Filter 16 Vogel-disc taps at half that width, at most 0.3 m each side and 48 texels; below 1 texel use the normal 3x3 tent. The shadow map stores the sun-facing surface, so over a thick caster the mean overstates the distance, unequally on the two sides, and bends a straight edge. [`penumbra.rs:20`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/penumbra.rs#L20)

- Solves: Contact-hardening shadows that are bent or smeared under decks and tall blocks.
- Check: A deck 10 m up at a 6.6 deg sun gives a 0.81 m band; the edge stays straight.

### Three-channel sky is over-saturated: pull chroma to 0.8

With one wavelength per channel (680, 550, 440 nm) a Rayleigh sky under a 5800 K sun gives 0.175 : 0.41 : 1 in linear sRGB, where the full spectrum through the CIE observer gives 0.25 : 0.47 : 1. Move the result 0.8 of the way from its luminance to itself: c = L + (c - L)*0.8. Apply it to sky radiance, sky irradiance and sun transmittance alike. [`atmosphere.rs:625`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/atmosphere.rs#L625)

- Solves: Too blue sky and too red low sun in Bruneton/Hillaire style atmospheres, without spectral rendering.
- Check: Zenith ratio at noon reads about 0.25 : 0.46 : 1.

### Aerosol extinction pasted in as absorption greys the horizon

Hillaire's reference uses Mie scattering 3.996e-3 /km and extinction 4.440e-3 /km, so absorption is 0.444e-3 and albedo 0.9. A shader that used 4.40e-3 as absorption had albedo 0.48 (soot, not sea salt): more haze darkened and greyed the horizon instead of whitening it. A marine layer also wants an aerosol scale height near 0.4 km: at 1.2 km the golden-hour sky went khaki. [`photo.rs:45`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/photo.rs#L45)

- Solves: Grey or muddy horizon when haze is raised.
- Check: Compute scat/(scat+abs); clean or marine air is 0.9 to 0.98. Raise density: the horizon must get paler.

### Ground bounce counted twice with a sky SH

Three terms can each add sunlit ground: a rig ground lobe, an environment SH with a lit lower hemisphere, and a baked bounce volume. Split the lower hemisphere: remove the sun part of the existing lobe from the whole hemisphere (down_sun = ground_down * beam/(beam + sky_up)), then add the sun exitance back only over the share of open ground the bake sees. Exitance = key * max(sun_y,0) * albedo; albedo 0.20 for a street (asphalt 0.15, concrete 0.25 to 0.40). [`bounce.rs:24`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/bounce.rs#L24)

- Solves: Undersides and walls too bright under open sky, or blue under decks.
- Check: Over an open field the change is zero; facing up it is zero; under a deck only the sky part stays.

### Sunlit-wall bounce from the sun shadow map

Treat each texel of a far orthographic sun depth map as a lit patch: dE = albedo * E_n * a * cos_x * cos_p / (pi d^2), a = texel cross-section. Take only walls (normal y &lt;= 0.7), minus what the fill already stands for. 24 samples (12 with history) on a golden-angle spiral, radius R*u^2, each standing for 4 pi r^1.5 R^0.5 / N, with d^2 at least that area. Weight samples nearer than the 4 m screen-space radius by d^2/16. A 64 m reach raised shaded street light 23 % over 32 m at noon; 128 m added only 4 %. [`sun_bounce.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/sun_bounce.rs#L15)

- Solves: A shaded street facing a sunlit facade gets no warm light.
- Check: Across from a sunlit pastel front the shade takes its tint; the mean of many jitters matches a brute-force sum.

### Contact shade: fit the reach to photos, join with the lesser

Trace cosine-weighted rays for near-field sky visibility with a 0.7 m reach, fitted to the ground beside parked cars in two photos (RMS 0.050; a 2 m reach misses by 0.196). Under a body let downward-facing hits hide the ray out to 2 m (weight clamp(-normal_y,0,1)). Join with screen-space AO by min(), never multiply, and scale only sky, ambient and bounce. Beside a tall wall the open share is 1 - (a - sin a cos a)/pi with a = acos(d/reach). [`contact.rs:51`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/contact.rs#L51)

- Solves: Over-dark dirty halos, or cars that float because screen AO cannot see under them.
- Check: Road under a car keeps 1 to 3 % of open road; 0.2 m from the flank about 0.65.

### Traced AO stripes come from the surface hitting its own proxy

The traced scene is not the drawn one: LODs, coarse square columns round a drawn 16-sided one, walkers in other poses. Do not count static back faces (the ray is leaving the receiver's own copy), coplanar layers within 0.2 m, the receiver's own instance, people or foliage proxies, and for vehicle and prop proxies any hit under 12 mm or a back face under 0.12 m. [`contact.rs:26`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/contact.rs#L26)

- Solves: Black stripes on round columns and dirty patches under characters.
- Check: A round column inside its square far copy must keep visibility 1.0 at every angle.

### Lamps switch one by one, on a light level

Each lamp is on or off, from illuminance, not one dimmer on sun angle. ANSI C136.10 photocell: on at 1 to 2 fc (10.8 to 21.5 lx) spread across units, off at 1.5 times that. Twilight lux = 490*(2.65/490)^(-alt/6), times the weather's light ratio. Give each unit a stable seed from its post position: output 0.8 to 1.2, colour +-175 K round 3000 K, 2 % failed. A second module in the same repo instead switches between 189 and 1090 lx (sun -2 to +1 deg), labelled inferred; pick one. [`night.rs:29`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/night.rs#L29)

- Solves: Every lamp glowing at 9 % in golden hour, and perfect dotted lines from the air.
- Check: No lamp on at +6 deg sun; all on by the end of civil twilight; mean output stays 1.

### Fog glow round lamps: broaden the lobe with optical depth

Koschmieder sigma = 3.912/V. Droplet Henyey-Greenstein g = 0.9 (haze 0.75). With tau = sigma*(lamp to point + point to eye), mix the lobes as e^-tau HG(g) + tau e^-tau HG(g^2) + rest HG(g^3). Attenuate the lamp's path by exp(-sigma d (1-g)), not by full extinction. A street luminaire sends nothing above horizontal. [`lit_fog.rs:106`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/lit_fog.rs#L106)

- Solves: Single scattering with full extinction gives weak tight halos in thick fog.
- Check: At 200 m visibility a lamp 30 m off is a crisp source with halo; at 100 m a wide glow.

### Cloud amount by quantile, and a cut per mip

Rank-equalise the tiling cloud noise at bake, so threshold 1 - c covers exactly c of the sky. Box-filtered mips squeeze values toward the middle, so one threshold covers the wrong share far away: store a cut table per mip (1 to 4) and per eighth of cover, from the sorted values of each mip. Use gradient noise, not value noise: thresholded value noise gave stacked rectangles. [`clouds.rs:173`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/clouds.rs#L173)

- Solves: Cover that changes with distance and does not match the weather report.
- Check: Count covered pixels at each mip for 2/8 and 6/8.

### Wet ground: darken, gloss, and stretched lamp streaks

Wet albedo x0.45 asphalt, x0.55 concrete; film roughness 0.17 and 0.26; F0 0.02. Lamp streaks use anisotropic GGX alpha 0.14 along the view direction on the ground and 0.02 across; puddle 0.006. Widen alpha by source_radius/(2 distance) and clamp to the source's luminance. Give each lamp at least 35 % of nadir intensity toward the reflection, since the lens glows even past the cut-off. Damp street: dry patches keep 30 % film. [`cine_wet.rs:30`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/cine_wet.rs#L30)

- Solves: Wet roads that look only darker, or mirror-flat.
- Check: A lamp 150 m off, 9 m up, eye 2.5 m draws a long narrow streak peaking at 33 m.

### Bright colours: keep the hue, borrow only the whitening

Put the brightest channel on the neutral tone curve and keep channel ratios. Then move toward white by as much as a per-channel curve would lift the smallest channel, with that channel counted as at least 5 % of the largest (sensor crosstalk). Move the middle channel 35 % of the way to its per-channel value. Greys are unchanged, so exposure keeps its meaning. With hue fully held, warm evening walls read salmon; per-channel turned a cream wall from 24 to 31 deg. [`tone.rs:185`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/tone.rs#L185)

- Solves: Per-channel ACES turns orange yellow and clips sodium lamps to one hue.
- Check: A primary at +10 EV goes near white; a 0.18 grey lands exactly as before.

### Shade colour balance: remove half the blue cast, in shade only

Measure mean chromaticity of shaded surfaces (-6.5..-2.2 EV round grey) and sunlit ones (-2..+2.5 EV), no sky or strong colours. The cast is half their log blue/red difference; take off 0.5 of it, at most 0.35 log2 a channel, per pixel fading between -3 and -1.6 EV, keeping luminance. A photo had shade blue/red 1.42 times the sunlit asphalt's; the render had 2.0. [`cine_post.rs:726`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/cine_post.rs#L726)

- Solves: Physically right sky light reads far too blue on screen; desaturating shade kills red cars and grass.
- Check: Compare shade/sun blue-red ratio with a photo.

### Daylight checks a script can make

Clear noon horizontal 60 to 120 klx, open shade 10 to 25 klx, sun over shade 4 to 9. Full moon 0.05 to 0.3 lx. Street average 4 to 17 lx, max/min 3 to 20. Low beam at 25 m 12 to 60 lx. Grey card under the key within sRGB 84 to 161. Sunlit blue/red (linear sRGB) 0.61 to 0.87, open shade 1.1 to 2.8. [`photometry.rs:83`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/photometry.rs#L83)

- Solves: Turns 'looks right' into pass or fail.
- Check: Assert each band on the light values or a grey card render.

### One pool of light for one lamp: a virtual emitter for its bounce

Add one unshadowed Lambertian point source under each street lamp. Intensity = 0.15 * flux/pi, flux being the integral of the lamp's distribution (1 + 1.5 sin^2, cut 75 deg). Put it below the ground by the half-flux radius (in mounting heights) so irradiance at ground level matches a disc. Range 4 pool radii. The ground takes none; walls, undersides and car sides take it by cosine: about 1 lx on a facade 6 m from a 30 lx pool. [`lamp_bounce.rs:17`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/lamp_bounce.rs#L17)

- Solves: Black walls and undersides beside bright pools, with no GI.
- Check: Wall 6 m from the pole at 1 m height gets 0.5 to 3 lx; a face turned away gets 0.

### Cloud light without real multiple scattering

Sum four octaves: each has 0.42 of the energy, 0.3 of the extinction and 0.5 of the anisotropy of the one before. The first octave uses a droplet phase 0.2 HG(0.97) + 0.8 (0.85 HG(0.76) + 0.15 HG(-0.25)) for the silver lining. With weaker falloffs (0.6, 0.35) a backlit core stayed nearly as bright as its rim. [`sky_volume.wgsl:1194`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/sky_volume.wgsl#L1194)

- Solves: Flat grey or cream cloud cores, no silver lining.
- Check: Toward a low sun the thin edge glows and the thick core is dark.

### Real heights and extinction for cloud decks

Fair cumulus 900 to 2100 m, fog stratus 60 to 300 m, drizzle 450 to 1150, rain 400 to 1500, storm 350 to 2200. Extinction sigma = 3 LWC/(2 rho r_e): 0.045 /m cumulus, 0.025 stratus. Cirrus at 9.5 km with peak optical depth 0.3. Low drift 7 m/s, high 18 m/s. A thin 280 m slab made every cumulus a flat cut-out from the side. [`clouds.rs:257`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/clouds.rs#L257)

- Solves: Invented cloud numbers look like stickers.
- Check: Fly beside a cumulus: it is about as tall as wide.

### Overcast must remove the direct sun, not only dim it

Under a full deck the beam is exp(-tau/max(sin alt, sin 2deg)), tau at least 5, blended in from 6/8 to 7/8 cover. Broken cloud keeps a mean factor with sunlit gaps. Diffuse sky light is left as is. [`night.rs:272`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sky/src/night.rs#L272)

- Solves: Hard sun shadows under overcast.
- Check: At overcast noon shadows are gone; at 5/8 they remain in gaps.

### A camera's middle grey is sRGB 118 at scene 0.22, not cinema ACES

ISO 12232 output sensitivity with meter q 0.65, K 12.5: scene value 0.18/0.8125 = 0.2215 shows at sRGB 118. ACES 2.0 alone puts 0.18 at display 0.10, so solve a gain by bisection (about half a stop). Bake to a 65^3 LUT over a log2 shaper -14..+10 stops: mean error 0.13 of 255, max 2.8; 33^3 gave 0.47 and 8.9. On saturated chart patches ACES 2.0 kept 0.80 of colorimetric chroma, a known open failure. [`camera.rs:54`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/tone/camera.rs#L54)

- Solves: Dark frames after swapping in an ACES output transform; LUT banding.
- Check: Feed 0.2215 grey and read 118; compare LUT with exact on random colours.

### Sky ground albedo from land cover around the eye

The SH's lower hemisphere takes the area mean albedo of land cover within 2 km of the camera (100 m steps): sea 0.06, trees 0.05, grass 0.06, city (0.165, 0.150, 0.130). The air's multiple scattering takes a 20 km mean. Over water a shaded wall gets under half the ground light, and sun/shade contrast rises by more than 1.2 times. [`phys.rs:122`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/phys.rs#L122)

- Solves: One ground colour lights a waterfront like a downtown.
- Check: Compare a north wall over sea and over city.

### Screen-space GI with thickness bitmasks across a street

32 equal cosine-weighted sectors per slice as bits; each sample hides only the sectors between its front and back, thickness max(0.75 + 0.04*eye_dist, 0.3*point_dist). One slice, 12 steps a side at t^2, reach 12 m and at most half the frame height; history weight 0.1; 5x5 plane filter exp(-off/(0.05+0.01 z)). Cap sample radiance at a 0.8 albedo surface under full light to stop glint fireflies. [`screen_gi.rs:68`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-look/src/screen_gi.rs#L68)

- Solves: Horizon AO makes a thin pole hide the whole wall and sky behind it.
- Check: A rail 5 m off hides 1 to 4 sectors, not 10.

## What nobody has read

- eo-render shaders look_light, sky_light, sky_clouds, sky_resolve, most of sky_volume and cine_post: too large; read only chosen parts
- eo-look aces2, golden, spectral, aerial, probe, season, features, ephemeris; most of shadow, sky, rig: ports of the browser game or ACES reference; budget
- eo-sky cine_lamps, frame, shops, night_sky, urban_sky; most of weather, night, clouds, lights: budget; weather wetness and ground water only seen in the header
