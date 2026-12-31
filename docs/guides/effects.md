# Real-time effects by formula: fire, smoke, lightning, blasts and trails

Hits, spells and explosions in games and web scenes, drawn with code.

**How far to trust it.** Unless a line says otherwise it is **read**: seen in source code, not run by us. **Computed** is our
arithmetic. Most numbers come from one Three.js effect library, [img2threejs](https://github.com/img2threejs/img2threejs), tuned
for a weapon-sized scene. It reports no GPU frame times. Lengths without a unit are its scene units.

## Decide first

Which frame is contact? Which object must stay visible? Which is the weakest device? Must it replay exactly (then no stepped
simulation)? Engine particles (step 11) or own shaders (steps 4 to 9)?

**Short of time:** one windup cue, then at contact a flash, one burst, dust, a sound and a short hit-stop. Then hide each layer
once to prove that it draws (step 10).

## 1. One clock: the effect is a function of time

Draw every effect from a list of cues and one `action time`. A cue is live while `0 <= age < duration`.

- Random values come from a hash of seed and index, never from a generator that advances each frame.
- Particles use closed forms of drag and gravity. Trails sample the weapon at **absolute past times**.
- So seek, replay and capture match.

**Hit-stop** (the freeze at impact) is a flat piece of the clock, not a changed `dt`:

```
host(a) = a + sum of hold_i for every contact_i < a          // a: action time, host: time of the game, seconds
action(h) = contact_k                    if h is inside hold k (from contact_k + earlier holds, for hold_k)
          = h - sum of the holds ended   otherwise
```

Source holds run 0.032 to 0.12 s, with a cap of 0.25 s. Contact sounds are **not** delayed.
**Check:** pause before, inside and after a hold, resume, and compare with the formula (error under 1e-6 s).

## 2. Time the hit

Plan in beats before any shader: **anticipation, commitment, contact, consequence, aftermath**, each at least 1/30 s. A script
refuses a plan unless (feed it everything on one frame: it must fail):

- the windup has a visible cue;
- on every tier an effect with a cost starts at contact or is live across it;
- from contact on, they do not all start in one 30 Hz frame;
- the last hit is stronger than every earlier one;
- hit-stop starts at contact and ends by the consequence.

One heavy hit from the source, seconds from contact (duration in brackets):

- **-1.5** charge glow and lifting dust (1.39). **-0.8** bolts closing in (0.56). **-0.26** weapon trail (0.47), air sound.
- **0** hit-stop 0.07; bolt (0.50), shockwave (0.71), camera kick (0.43), sparks (1.5), rocks (2.85), smoke (2.73), sound.
- **+0.05** small fire burst (0.38). **+0.15** low dust (1.54). **+0.5** light cracks on the floor (1.0). **+3.0** settling dust.

## 3. Layers and budgets

Give each tier a cap. Admit whole layers in order of meaning; a layer that would pass the cap is dropped completely.

```
lightning, broken ground, weapon trail, wind, shockwave, spirit glow, fire, energy, sparks, smoke, fog, camera
```

| Tier | Particles | Lights | Debris |
|---|---|---|---|
| Phone | 2,000 | 2 | 30 |
| Desktop | 15,000 | 4 | 150 |
| Cinematic | 50,000 | 8 | 500 |

These limit resources, not frame time. Cost is mostly overdraw:
[particles](light-and-materials.md#10-particles) and [performance](performance.md).

**Drop a tier from frame times:** count +1 for a frame of 25 ms or more, -2 for 19 ms or less, -0.25 between, never below 0.
At 4, build the lower tier, dispose the old one, and do not go back up during the action. **Check:** forced 45 ms frames drop
once; steady 20 ms frames do not.

## 4. Fire and explosion

Use **4, 7 or 11 quads** (by tier) stacked in depth, turned to the camera around the fire's axis, all sampling one warped 3D
noise. No textures. Alpha gain `4.7 / slices * intensity`, capped near 0.9.

- **Plume:** the noise scrolls upward (**computed** from the shader: about 0.85 flame heights per second). Hot base, torn tips.
- **Burst:** age and heat come from the **distance to the blast point**, not from height. Erosion grows with that distance.
- Colour from heat `h` (0 to 1), linear light, three mixes in a row:

```
c = (0.037, 0.0016, 0.00045)
c = mix(c, (0.96, 0.043, 0.003), smoothstep(0.09, 0.54, h))
c = mix(c, (1.00, 0.37,  0.041), smoothstep(0.49, 0.82, h))
c = mix(c, (1.00, 0.93,  0.70),  smoothstep(0.78, 1.03, h))
```

Below `h` near 0.3 blend to dark soot. Luminance rises steadily along the ramp (computed). Orange-to-yellow lerps look like
paint.

## 5. Smoke

Each puff is one quad treated as a sphere (38, 96 or 168 puffs):

```
thickness = sqrt(1 - r^2)                                   // r: distance from the quad's middle, 0 to 1
body      = smoothstep(0.23, 0.94, thickness + 1.52*(n1 - 0.55) + 0.78*(n2 - 0.55))   // n1 coarse, n2 fine noise, 0..1
alpha     = 1 - exp(-1.66 * body * thickness * density)
shade     = exp(-max(0, n3 - 0.12) * (1.3 + 2.9*thickness))  // n3: one more noise sample toward the lamp
travel    = reach * (1 - exp(-k*t))                          // t: puff age in seconds, k: 4.6 to 8.4 per second
opacity   = density * (1 - t/life)^1.83                      // life: seconds; reach: distance; density: 0 to 1
```

The normal (quad position plus noise) gives diffuse light; `shade` gives self shadow. Fade near the floor by height. **Check:**
move the lamp: the lit side of the cloud moves.

**Soft particles** read depth from an **earlier opaque pass**. Sampling the depth you draw into gives black or missing smoke.

## 6. Shockwave

A perfect ring looks like a UI ripple. `t` runs 0 to 1, radius is a share of the final radius, `d` is the direction,
noise is 0 to 1.

```
travel(t) = 0.04 + 0.91*(1 - (1 - t)^3.85)                   // half of the radius is covered by t = 0.17 (computed)
ridge     = travel(t) * (0.79 + 0.23*noise(4d) + 0.14*noise(9d))
tip       = exp(-abs(r - ridge) * 224)                       // thin bright edge, torn by noise
```

Add a soft wake behind the tip. The ring lives only to `t` 0.17 (seen near contact). Dust puffs (24, 57 or 96) sit
**inside** the front, start up to 0.045 late and live to the end. **Check** from above: ragged front.

## 7. Lightning

Plain midpoint displacement makes loops. Instead:

1. Cut the path into segments of random length (0.55 to 1.45 of a mean), 36 to 88 per trunk, 16 to 56 per twig.
2. Split recursively at 34 to 66 % of a range. Add the push as a **sideways slope** to both halves, never along the axis.
   Multiply its size by 0.84 per octave.
3. Soft clamp each slope with `0.72*tanh(s/0.72)`, limit the change between neighbours to 0.80, then subtract the
   length-weighted mean slope so that the path ends on its target.

**Check** over many seeds: every segment advances along the axis, no turn above 0.8 rad.

**A strike is timed, not faded.** `u` is the share of the cue's duration:

```
u < 0.22 : brightness = 0.42 * sin(pi*u/0.44)                // dim leader growing
u = 0.22 : return stroke, 1.34 * exp(-15*(u - 0.22))
later    : re-strike n (1..3) at u_n, 0.14 to 0.23 after the last: (0.84 - 0.13*n) * exp(-13*(u - u_n)), new path
```

To hit at time `T`, start at `T - 0.22*duration`. **Flash risk (computed):** three re-strikes inside a 0.5 s cue make
8 up and down changes, which trips the flash meter of step 10 if the flash lights much of the screen. Keep two there.

A cooling bolt should break into pieces, not fade: compare noise along its length with a rising decay value and thin the weak
parts to 0.22 of the width.

## 8. Broken ground and debris

**Floor.** Break it into Voronoi cells: they share every seam. Independent random shards overlap and leave holes.

**Rocks without a physics engine:**

```
height = v*t - g*t^2/2        then up to two more arcs with v := 0.28*v
stop   = 2*v/g * (1 + 0.28 + 0.28^2)                          // seconds until it rests
x(t)   = start + reach*(1 - exp(-drag*min(t, stop)))          // drag per second: 1.85 hero rocks, 2.6 to 3.6 others
```

`v`: launch speed; the source uses `g` = 24 units/s². Each frame, rotate the rock's hull points and lift it by the **lowest**
one: a bounding sphere leaves small rocks floating. Force big rocks to rest at least `0.2*radius + 5*size` away, or they hide
the contact point (`radius`: of the break; `size`: of the rock). **Check:** seek to the end: all rocks touch the floor and a low
camera still sees the hit.

## 9. Camera kick and sound

**Camera.** Shake by [trauma](vehicles-and-traffic.md) or by [noise](walking-and-crowds.md#8-camera-shake-that-reads-as-a-hand).
Apply the kick, render, then **take it off** before controls or raycasts read the camera, or it drifts. Reduced motion removes
rotation and zoom. Test (method from [Unreal MCP](https://github.com/ChiR24/Unreal_mcp)): step 3 s with a fixed seed. It moves
over 0.05 degrees, finishes, its last 0.1 s is at most half the peak, and at scale 0.25 it peaks at a quarter.

**Sound.** One hit is layers: a 41 ms click, the body 9 to 10 ms later, a low sweep (98 to 29 Hz) at 21 ms, then debris. For
ringing, damped sines (485, 841, 1637, 2879 Hz). Render offline: peak 0.025 to 0.95, heavy hit onset under
9 ms and peak under 45 ms, same seed same bytes. Measure again through a 230 Hz high pass, a stand-in for a phone.
Files and loops: [sound](game-audio.md).

## 10. Prove that it is there, repeats and does not pop

A state test passes with a broken shader. Use pixels, with the noise floor of
[prove visual work](prove-visual-work.md).

| Check | How | Pass |
|---|---|---|
| Each layer draws | render, hide that layer, render | over 0.4 % of pixels change (red plus green difference over 16) |
| Exact replay | seek to a time; play to it; a second instance | equal hashes; another seed differs |
| No residue or leak | end frame, and after clearing | equals the empty scene; GPU geometry and texture counts return |
| No popping | follow each piece by id at 60 Hz | none vanishes at alpha over 0.2; no size jump of 1.2 times |
| Full pools | run more cues than slots | pieces to be dropped fade first |
| Object survives | effects, effect lights and post off, then on; same camera | a person names what is visible at contact |
| Other units | scale effect parent and camera by 0.1 and 10 | under 1 % of pixels differ from scale 1 |
| No hitch | count shader programs before and during the first play | the count does not grow |

**Flashes.** Capture at 24 Hz or more, in up to 24×24 blocks. A change is 55/255 in a channel or 0.10 relative luminance from
the last turning point. Flag 7 opposing changes within 1 s over 60 % of the area together or 25 % separately, white over 18 %
of pixels, and over 2 % left changed at the end. A 4 Hz flash must flag and one strike must not. Not a medical
clearance.

## 11. Engine traps

**Three.js and WebGL**

- A code-placed transparent mesh sorts by a sphere measured on its **first** frame, so a seek can blend differently. Set a fixed
  sphere (centre 0, infinite radius) and `frustumCulled = false`.
- Keep idle effect lights in the scene at zero intensity. Toggling `visible` recompiles every lit material, at contact.
- `gl_PointSize` is in device pixels: multiply by the pixel ratio.
- GLSL leaves `smoothstep` undefined when edge0 is not below edge1, and `pow` for a negative base. Lint shaders for both.

**Unreal Niagara** (from the notes of Unreal MCP)

- A GPU emitter is culled by a fixed box, 2 m wide by default. Set `FixedBounds`, or rain and sparks vanish as you turn.
- Parameter setters accept any name, so a typo "succeeds". Check the exposed `User.` names first.
- Compile and save after each stack edit. A force module appended after the solver does nothing or errors.
- Give each system an Effect Type with distance culling and instance caps.

## Not done

No GPU time was measured. Fluid simulation, decals and Unity's effect tools are not covered.

[Sources, one by one](../sources/README.md)
