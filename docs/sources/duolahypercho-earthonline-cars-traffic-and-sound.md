# duolahypercho/earthonline: cars, traffic and sound

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Real constants for driving, crashes, traffic, sound and camera; Rust and engine-specific code.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code; Unreal EULA for marked UE-derived parts (car files read carry no such mark) |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 459 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Input"]
  n1["Character controller"]
  n2["Camera"]
  n3["Vehicle body"]
  n4["Tyre solver"]
  n5["Car records"]
  n6["Crumple"]
  n7["Damage record"]
  n8["Dent maths"]
  n9["Dent stream"]
  n10["Tyre marks"]
  n11["Car glass"]
  n12["Traffic sim"]
  n13["Traffic lab"]
  n14["City sound"]
  n15["Mixer"]
  n16["Crash audio"]
  n17["NPC voice"]
  n0 -->|feeds| n1
  n0 -->|feeds| n3
  n5 -->|configures| n3
  n3 -->|calls| n4
  n4 -->|feeds| n10
  n6 -->|configures| n3
  n3 -->|feeds| n7
  n7 -->|feeds| n8
  n8 -->|feeds| n9
  n7 -->|feeds| n16
  n7 -->|feeds| n2
  n1 -->|feeds| n2
  n12 -->|feeds| n14
  n14 -->|calls| n15
  n16 -->|streams| n15
  n17 -->|streams| n15
  n13 -->|checks| n12
  n11 -->|draws| n9
```

- **Input**: stick curve, mouse look, buttons (`native/eo-player/src/input.rs`)
- **Character controller**: capsule walk, jump, coyote (`native/eo-player/src/character.rs`)
- **Camera**: boom, shake, driver head (`native/eo-player/src/camera.rs`)
- **Vehicle body**: chassis, wheels, gears, steering (`native/eo-player/src/vehicle.rs`)
- **Tyre solver**: slip, ellipse, bump stop (`native/eo-player/src/vehicle/tires.rs`)
- **Car records**: sourced parameters, loader checks (`native/eo-player/src/vehicle/settings.rs`)
- **Crumple**: contact hook crush zone (`native/eo-player/src/crumple.rs`)
- **Damage record**: energy from impulses (`native/eo-player/src/damage.rs`)
- **Dent maths**: cage offsets from energy (`native/eo-player/src/crash_marks.rs`)
- **Dent stream**: weights and blocks for the GPU (`native/eo-agents/src/automotive/dent_stream.rs`)
- **Tyre marks**: power-based marks and smoke (`native/eo-player/src/tyre_marks.rs`)
- **Car glass**: pane classes and transmittance (`native/eo-agents/src/automotive/glass.rs`)
- **Traffic sim**: lanes, following, junctions (`native/eo-sim/src/vehicles.rs`)
- **Traffic lab**: headless replay and network audit (`Docs/TRAFFIC-LAB.md`)
- **City sound**: chooses voices and beds (`native/eo-audio/src/city.rs`)
- **Mixer**: virtual voices, spatial mix (`native/eo-audio/src/mixer.rs`)
- **Crash audio**: modal crash synthesis (`native/eo-audio/src/crash.rs`)
- **NPC voice**: speech, 3 voices, ducking (`native/eo-audio/src/npc_voice.rs`)

## What we took from it

### Give a rigid car a crumple zone by moving the contact's allowed gap

In the solver's contact-modification hook, let the two chassis overlap by a crush distance that grows under force: a short elastic spring first, then the Campbell line F = A + B*x fitted from crash tests, two cars in series. The crush per step is found by a 40-step bisection so the energy taken matches the energy left. Collision shapes are not deformed. Push height is the bumper band 0.41-0.51 m. [`crumple.rs:3`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/crumple.rs#L3)

- Solves: A rigid chassis ends a 40 km/h crash in one 60 Hz step, a huge deceleration with no crush time.
- Check: Drive into a wall at 15, 40, 56 km/h: stop time spans many steps and crush depth is near 0.27/0.37/0.47 m at 40/48/56.

### Read crash energy from solver impulses without touching the solver

After each step take the normal impulse P of each pair, with the bodies' state before the step: energy lost = P*u - k*P^2/2, where u is the closing speed at the point and k the inverse effective mass. Gather a pair's contacts in one settle window (1 s), merge hits closer than 0.3 m weighted by energy, cap hits per car. Ignore steps closing slower than 2*g*dt (pushing, not striking). [`damage.rs:12`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/damage.rs#L12)

- Solves: Gives damage, sound and camera shake one physical number, with no change to driving.
- Check: Compare with (1-e^2)u^2/2k: the authors got 0.92-0.99 of it at 4, 15, 50 km/h.

### Pushing adds up to fake damage

Two cars or a car and a wall that press each other lose k*P^2/2 every step, which sums to a crash across a window. Discard energy for steps whose closing speed is not above 2*g*dt, and add a damage threshold from the bumper standard: energy of a 2.5 mph face hit or 1.5 mph corner hit is free. [`damage.rs:108`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/damage.rs#L108)

- Solves: Symptom: a parked car leaned on grows dents.
- Check: Hold the throttle against a wall for 30 s; the damage record must stay empty.

### Kerb faces make a raycast suspension kick 10x

Rapier multiplies spring force by 1/max(cos_tilt,0.1) and zeroes damper speed below 0.1, so a ray hitting a near-vertical kerb face gives a large undamped kick. Below cos 0.60 rescale the impulse to be proportional to cos/0.6^2 instead. Add a bump stop from 0.65 of travel (spring x1.8, damp 4.0, capped at 2.5x max suspension force). [`tires.rs:274`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/vehicle/tires.rs#L274)

- Solves: Symptom: the car launches off kerbs and ramp edges.
- Check: Drive at a 15 cm kerb at 30 km/h at a shallow angle; vertical speed stays small.

### Tyre model in five lines with numbers

One slip state per wheel. Load sensitivity: grip factor = clamp(1 - s*(load/rest - 1), 0.5, 1.2). Lateral force = grip_y*tanh(C*|slip angle|/mu) with C 14.5 front and 16.5 rear (stable rear). Combined demand is scaled down by max(hypot(x/gx, y/gy),1). Past 9-30 degrees side grip fades by smoothstep to 0.8. A brake may stop a wheel but never reverse it. [`tires.rs:65`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/vehicle/tires.rs#L65)

- Solves: Stable, tunable car handling without a full Pacejka fit.
- Check: Skidpad g and braking distance against a published test of the same car (authors use a 10% band).

### Limit steering by lateral acceleration, not by a speed curve

Steer angle limit = atan(a_lat*wheelbase/v^2) with a_lat 7 rising to 8 m/s2 with speed; keys ramp with 0.1 s rise, 0.09 s release, 0.035 s when crossing over to the other side. [`vehicle.rs:664`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/vehicle.rs#L664)

- Solves: Keyboard and pad cars stay drivable at speed for every wheelbase with one rule.
- Check: At 30 and 100 km/h full lock must give about 0.7-0.8 g and no spin.

### Replay determinism: never let a car's body sleep or use f32 libm

Sleep timers cannot be restored from a snapshot, so server and client diverge: set can_sleep(false) on cars. Platform atan2f and tanhf can differ by one bit, so tyre trig runs in f64. Recompute mass properties right after insert or the wheel solve divides by zero mass. Sum wheel water drag before applying it so wheel order cannot bias yaw. [`vehicle.rs:437`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/vehicle.rs#L437)

- Solves: Symptom: rare corrections in online play and replay mismatches.
- Check: Record a route and compare quantized body state every fixed step.

### Validate the car against a published road test

Automate 0-60, 70-0 braking and a skidpad on a level surface with the driver's mass, and compare with a published test of the same model (their sedan reference 8.9 s). Store every parameter with unit, bounds, source or the word estimate, and make the loader fail on any parameter nothing reads. [`settings.rs:283`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/vehicle/settings.rs#L283)

- Solves: Tuning by feel drifts and dead parameters mislead.
- Check: Run the script after each change; a red line if outside 10%.

### Dented meshes need long triangles split and a wheel clearance

A triangle only bends at its corners, so inner panels with long triangles poke through a dented skin: split caged bodies' triangles to 0.30 m, move anything 8-90 mm under paint 1.25x as far as the paint, keep the 4 strongest of 8 cage weights, and push cage offsets clear of the wheels. [`dent_stream.rs:297`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/automotive/dent_stream.rs#L297)

- Solves: Symptom: bumper beam, lamp housings or floor show through a dent.
- Check: Dent front, corner, side at 50 km/h and look for inner parts in the dent face.

### Skid marks and smoke from sliding power per wheel

Power = load*friction*hypot(longitudinal slip, speed*sin(slip angle)). Marks fade in from 6 to 30 kW, tyre smoke starts above 18 kW. A 0.6 g corner at 2 degrees of slip is under 3 kW, so normal driving leaves nothing. Rings of 2048 mark segments and 256 puffs. [`tyre_marks.rs:111`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/tyre_marks.rs#L111)

- Solves: One physical threshold instead of per-event rules; no marks while cornering normally.
- Check: Cruise a bend: no marks. Lock the wheels: marks and smoke.

### Voice manager: mix the 64 most audible of 384, keep the rest virtual

Every 4 steps score each source as level estimate x 4^priority, current voices held by 1.5x, pick 64 with a partial sort; virtual voices keep advancing their playhead and fade over 12 ms. Audio thread never allocates or locks; commands come by a wait-free ring. Looping clips start at a fixed per-id phase offset so nearby cars do not comb-filter. [`mixer.rs:1033`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/mixer.rs#L1033)

- Solves: Keeps important sounds audible with bounded CPU and no clicks.
- Check: 150 loud priority-1 sources plus one quiet priority-7 source: the quiet one must still be heard.

### Crash sound synthesised from impulse

Energy = J*v/2; loudness = (E/full)^0.3 gated by closing speed smooth(0.1,0.8); brightness edge = 1200+4800*(v/14)^1.3 Hz. Layers: knock 7 ms, 4 shell + 12 panel + 6 glass modes with +-8% jitter, crunch noise with rare x5 cracks under the fold envelope, glass 12 ms later at ~150 taps/s. Delay by distance/343. Cap 16 voices, 8 blows, 4 new per frame. [`crash.rs:195`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/crash.rs#L195)

- Solves: One generator covers any speed and material without a sample library.
- Check: Offline-render 5, 20, 50 km/h; loudness and centroid must rise monotonically.

### Camera shake as squared trauma, pure function of time

Trauma 0..1 decays 1.25/s; shake = trauma^2; max yaw and pitch 2.5 deg, roll 3.5 deg, noise at 14 Hz sampled from the clock, so it does not depend on frame rate. Crash trauma comes from speed change beyond 2*g*dt and is full at 40 km/h; a passenger jolt is a quarter of that. [`camera.rs:1476`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/camera.rs#L1476)

- Solves: Frame-rate independent shake that dies cleanly and ignores resting contacts.
- Check: Same shake trace at 30 and 144 fps; zero offset after 0.8 s.

### Target speed is the minimum of sqrt(2*a*d) caps

Each tick an AI car takes the minimum of caps sqrt(2*decel*distance) for the leader (decel 4.2, plus creep 0.4 m/s), crossing conflicts (4.2), keep-clear box (5.2) and people (decel 3.0, stop margin 1.6 m), then limits the change by accel or decel. ABS 9.0 m/s2 is used only if a person is already inside the normal braking distance. [`vehicles.rs:4606`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/vehicles.rs#L4606)

- Solves: Smooth, explainable following and yielding with no teleport stops.
- Check: Log speed; no step change larger than decel*dt, no contact with a pedestrian placed at braking distance.

### Audit the lane network and replay traffic headlessly

Run the real simulation step at 60 Hz without graphics, write a 2D HTML replay sampling every 12th step, flag any car that jumps more than 1 m in a step, and list ways with no lanes, one direction, against the one-way tag, unreachable or dead-end lanes. [`TRAFFIC-LAB.md:325`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/TRAFFIC-LAB.md#L325)

- Solves: Traffic bugs are network bugs as often as AI bugs, and they are invisible from the street.
- Check: Run over every map tile with a fixed seed; the problem list must not grow.

### Flat wall hits: the solver gives one side twice the force

A broad flat wall meets a bumper along a line, but a convex solver keeps up to 3 corners plus a centre point, so one side gets twice the force and the car twists. The fix takes the two ends of the contact strip and pushes only there. Also set solver warm start to 0 while a crash is under way so a network rewind replays the same. [`crumple.rs:349`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/crumple.rs#L349)

- Solves: Symptom: a square hit into a wall yaws the car.
- Check: Hit a wall square at 50 km/h; yaw rate must stay near zero and replays must match.

### Dent depth from energy with mass-scaled stiffness

Depth solves energy = A*x + B*x^2/2 as x = 2*spare/(a + sqrt(a^2 + 4*b*spare)) with a = A and b = B/2, with A,B scaled by vehicle mass, a no-crush energy w*A^2/(2B), energy shared between bodies by 1/(w*B), and falloff (1-(r/R)^2)^2. The minimum hit width is 0.254 m (a pole). [`crash_marks.rs:207`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/crash_marks.rs#L207)

- Solves: Turns one crash energy into a believable dent per car class.
- Check: At 56 km/h front crush lands at 0.37-0.65 m.

### Same clip on many sources comb-filters

Two nearby cars playing one engine loop in phase sound hollow. Start each looping voice at a hashed phase offset from its id (id*0x9E3779B1 >> 16 mod length), and vary pitch per car by +-8%. [`mixer.rs:868`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/mixer.rs#L868)

- Solves: Symptom: phasing or one loud engine where there are two.
- Check: Spawn two cars with the same clip side by side and listen or compare spectra.

### Traffic sound: 14 voices with reach 110 m and keep 130 m

Only the nearest 14 cars get engine and tyre-road voices. A new car needs to be inside 110 m, an existing one stays until 130 m. Engine pitch follows speed, tyre noise grows as (v/15)^1.6 and becomes louder than the engine on fast roads, its low-pass opens with wetness. Voices fade in 0.4 s and out 0.5 s. [`city.rs:672`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/city.rs#L672)

- Solves: Stops voices flickering on and off at the edge of range.
- Check: Drive past a queue; no voice pops at the boundary.

### Engine and road sound from physics state

Firing frequency = rpm/60*cylinders/2; give half orders fixed hashed weights so cylinders differ, add per-firing jitter 1 +- (0.2 - 0.12*load), 14 Hz chop at the limiter, turbo whine at 1500+4300*spool Hz. Wind level 0.55*(v/40)^2.2, road level (v/30)^1.2, squeal near 1130 Hz with 20 ms attack and 90 ms release. [`car.rs:422`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/car.rs#L422)

- Solves: An engine that follows rpm and load without recorded ramps.
- Check: Play a rpm sweep and check the dominant frequency equals firing_hz.

### Frame-exact smoothing: solve the spring, do not integrate it

For camera follow use the exact solution of a critically damped spring toward a linearly moving target. It trails a turn of rate r by 2r/omega and an acceleration a by a/omega^2, so pick omega from the lag you accept (omega 6 settles to 2% in 0.97 s). [`camera.rs:1275`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/camera.rs#L1275)

- Solves: Explicit Euler smoothing changes with frame rate.
- Check: Split a step into many and compare: results must be equal.

### Third-person boom: probe a fan, then raise, then swing

Probe the boom with 5 rays offset by the camera radius plus one sphere sweep; soft hits (foliage, people) shorten less than walls. If too short, try raising the angle in steps, then swinging sideways with a cost per radian, preferring the last side. Do not raise or swing when the player looks up and the only hit is the ground. [`camera.rs:692`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/camera.rs#L692)

- Solves: Stops the camera jamming into walls or flipping sides.
- Check: Walk along a wall and into a narrow alley; the boom must not oscillate.

### Count coyote time and jump buffer in fixed steps

Coyote 0.100 s and jump buffer 0.120 s, converted once to whole fixed steps. Capsule radius 0.35, half height 0.55, step 0.3 m, slope 45 deg, snap 0.15 m; walk 1.6, run 5.6, sprint 7.4, jump 2.7 m/s. Stick deadzone 0.18 radial with power curve 1.8. [`tuning.rs:74`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/tuning.rs#L74)

- Solves: Same jump window on any frame rate and in replays.
- Check: Walk off a ledge and press jump 90 ms later: it works; 110 ms: it does not.

### Window glass: decide front face for two-faced panes

Bodies that model each pane as an outer and inner face pass light twice and look too dark unless the shader treats the face toward the eye as the first surface and the other as the second. Privacy glass is allowed only behind the front doors on multipurpose bodies, so read the B-pillar from the driver door glass mesh rather than from wheelbase rules. [`glass.rs:19`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/automotive/glass.rs#L19)

- Solves: Symptom: cabin invisible through front windows on some cars only.
- Check: Compare transmitted luminance on a one-face and a two-face body.

### Pane transmittance with angle

With F0=((n-1)/(n+1))^2 and T0 at normal incidence: Ti = min(T0/(1-F0)^2,1), cos_t = sqrt(1-(1-nv^2)/n^2), T = (1-F)^2*Ti^(1/cos_t) with Schlick F. Exact per-polarisation Fresnel is needed for reflection, since Schlick is a fifth low at 60 degrees. [`glass.rs:106`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/automotive/glass.rs#L106)

- Solves: Glass darkens toward grazing angles the right way.
- Check: Plot T against angle and compare with the two-polarisation formula.

### Unused shader arrays cost 10 ms

A sticker picker that declared per-slot private arrays (20 u32, 20 f32) in the car shader cost about +10 ms per frame even when skipped at run time; removing the arrays gave -8.5 ms with identical frames. Disabling code by a runtime branch did not help. [`CAR-MATERIALS-PLAN.md:1603`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/CAR-MATERIALS-PLAN.md#L1603)

- Solves: Symptom: a feature that is off, or rarely runs, still costs GPU time.
- Check: A/B with the code compiled out, not only branched over.

### Loop-safe synthesis and loudness targets

Make synthesised loops seamless by running one-pole filters round the buffer as a ring (second pass starting from the first's end) and using whole numbers of tone cycles. Make clips at -3 dBFS and set gain to targets: one-shots -22, loops -24, beds -28 LUFS, gain within +-18 dB, peak under -1 dBFS. [`synth.rs:13`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-audio/src/synth.rs#L13)

- Solves: Clicks at loop seams and uneven loudness between generated clips.
- Check: Measure BS.1770 loudness and the first-to-last sample jump.

## What nobody has read

- native/eo-sim/src/vehicles.rs (6400 lines): only the target-speed and horn blocks read; junction claims, parking, bypass not read
- native/eo-agents/src/vehicles.rs and most of automotive/ (cages, wear, records, decals): budget; only glass and dent_stream heads
- native/eo-audio/src/npc_voice.rs, house.rs, rest of car.rs and mixer.rs: only constants and doc header for voices
- native/eo-player/src/character.rs movement and most of camera.rs: grepped only for movement; budget
- CAR-MATERIALS-PLAN sections 1-6, 8, 11 in part: 1-6 and 11 are paint/crash design partly known to the kit; 7.3+ partial
