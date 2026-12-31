# A believable person, drawn in real time

For a face that holds up close. Hands, arms and body modelling are in [first person and
characters](first-person-and-characters.md). Likeness to a photo, age, soft tissue, cloth, wet skin, idle life and hair
strands are in [likeness and soft parts](likeness-and-soft-parts.md).

**How far to trust it.** We built and drew no person. Nothing here was seen on a screen. Most numbers come from
reading one source, [nobody](https://github.com/EddizEge/nobody): one man of 58, one studio, tuned largely by eye.
The frame rate results come from a script that runs its formulas, not its program. Speech, the clamp pass and the second
set of blink numbers come from [Photohuman](https://github.com/super3/photohuman), read in small part and not run.

| Mark | Meaning |
|---|---|
| **Read** | we saw it in the source. Short names such as `bakis.ts` are its files |
| **Computed** | our own calculation from a formula. Measured on numbers, not on pixels |
| **Reported** | a source or its author says so |
| **Idea** | a starting point that nobody here has tried |

Order: fixed views, proportions in grey, skin, eyes and lids, mouth and hair, then motion.

## Decide first

| Need | Do this |
|---|---|
| Crowd or distant person | licensed mesh, one skin material, painted eyes, hair cards. Skip this guide |
| Character in dialogue | licensed mesh with a face rig, then eyes, lids, blink, breath |
| One face in close-up | everything here, in order |
| Face made from nothing in code | a study, not a shortcut |
| A real person can be recognised | written consent first (idea; not legal advice). See [game characters](game-characters.md) |

## Scale, views and light

Work in millimetres.

**Proportions by region (idea).** Name every region before you judge it: brow, under-eye, nose wing, upper lip and so
on (the source names 23, `sozlesme/kafa.ts:5`, read). On your reference, measure each region's width and height as a
share of the distance between the eye centres (63 mm in the source, `bakis.ts:23`, read).
Compare front and profile. Then compare each region's lightness and redness in Lab. Fix the worst one first.

Fixed views (idea): front, 30°, 60°, profile, from below, eye and mouth crops; also grey, side-lit and back-lit.

Lights of the source's studio (read, `studyo.ts:26`): key 44° to one side and 43° up, strength 1; fill from the other
side, large and low, 0.13; rim 129° round and 27° up, narrow, 0.14. Use an 85 mm equivalent lens at 1 to 1.5 m (idea).
The source later added a second rim lamp (read; we do not have its values). To fit lamps to a target picture instead, see
[likeness and soft parts](likeness-and-soft-parts.md).

## Skin

**Layers.** The source computes colour from two layers over 31 wavelengths (`renk.ts:22`, read): a thin top layer
with melanin (thickness value 0.06, read by us as mm) over a deep layer with blood. It stores melanin, blood and
oxygen per point. With only a colour texture, keep the regional differences and paint no light into it.

**Values by region (read, `renk.ts:59`).** The roughness here is **GGX alpha**, not the roughness slider.
Filament and Three.js square the slider to get alpha, so type the square root (computed).

| Region | Melanin % | Blood % | Alpha narrow / wide | Slider narrow / wide | Narrow share |
|---|---|---|---|---|---|
| Forehead | 3.0 | 2.3 | 0.22 / 0.42 | 0.47 / 0.65 | 0.35 |
| Nose tip | 2.1 | 4.4 | 0.20 / 0.40 | 0.45 / 0.63 | 0.40 |
| Cheek | 2.0 | 2.3 | 0.32 / 0.52 | 0.57 / 0.72 | 0.20 |
| Lips | 2.1 | 9.0 | 0.24 / 0.50 | 0.49 / 0.71 | 0.30 |
| Ear | 1.4 | 4.4 | 0.32 / 0.52 | 0.57 / 0.72 | 0.20 |
| Neck | 3.5 | 3.0 | 0.34 / 0.54 | 0.58 / 0.73 | 0.15 |

**Do not use the narrow share column as it stands.** The shader that the source ships no longer renders it (read). The
share there is a mix from `0.34 + 0.3·oiliness` towards 0.8 by the amount of oil film (both 0 to 1), and rises towards
0.95 with a film. Its author reports that 0.15 to 0.4 looked waxy in a blind test. Compare 0.2 and 0.55 yourself,
without labels.

- **Face-on reflection 2.8 %, index 1.4.** Read in the source and in Filament's table. Three.js uses 4 % unless you
  give an `ior` on the physical material (read).
- **Two normals.** Diffuse light uses relief smoothed by about 0.25 mm; gloss keeps the detail (read).
- **Pores and bumps.** Small bumps of 0.3 to 0.8 mm break the highlight (read). Fade them before one is under a
  pixel, and add the lost slope variance to alpha² (read, `deri_yer.wgsl:17`; the same rule as in [water](water.md)).
- **Light under the skin.** Burley distance at 2 % blood: red 0.36, green 0.128, blue 0.096 mm (read,
  `temel.wgsl:46`). The source sums blurs of 0, 0.12, 0.25, 0.5, 1, 2 and 4 mm (`yuzey.wgsl:5`). A Burley distance
  is not a blur radius.
- **Thickness.** Light through thin parts such as the nose wing: `(0.47, 0.74, 0.40) · exp(-(0.89, 2.27, 3.0) · s)`
  for red, green, blue, with `s` in mm, never below 1, gone from 7 to 9 mm (read, `golge.wgsl:12`).
- **The ear has its own fit** (skin, cartilage, skin): `(0.22, 0.085, 0.060) · exp(-(0.32, 0.95, 1.05) · s)`, `s` at
  least 1.5, faded out from 5 to 7 mm (read). With the formula above the ear dies too fast: at 3 mm it lets through 0.033
  of the red instead of 0.084 (computed).
- **Cavities.** Lips and folds inside get their own dark red fill, so that they never go black (read).
- **One bounce,** for the fold beside the nose (read): each texel keeps 16 hit points of rays, re-traces one per frame and
  reads the light of all 16 again, so a moved lamp shows at once. A ray that misses takes the light of the room.

## Eyes

| Part | Value (read, `olcu.ts:9` unless said) |
|---|---|
| Eyeball radius | 11.6 mm |
| Cornea: radius of curvature, apex from eye centre | 7.8 mm, 12.6 mm |
| Refraction index | 1.336 |
| Iris radius; vertical ÷ horizontal | 5.9 mm; 0.96 |
| Iris depth behind the apex, at its rim | 3.1 mm, sunk further towards the pupil |
| Pupil radius range | 0.9 to 3.9 mm (`bakis.ts`) |
| Visual axis against optical axis | 5.5° out, 1.5° down (`bakis.ts:22`) |

- Bend the view ray once at the cornea, then march to the iris. A parallax offset is the cheap version.
- **Shade under the upper lid.** At distance `d` mm below the lid edge multiply the colour by
  `(1 - (0.24, 0.31, 0.36)·e^(-d/1.9)) · (1 - (0.42, 0.54, 0.60)·e^(-(d/1.25)²))` (read, `goz.wgsl:153`). At the edge
  that leaves 0.44, 0.32 and 0.26 of red, green and blue (computed). Lashes also cut the lamp.
- **Wet line.** A thin curved strip between lid edge and eyeball, 0.25 mm high, lower on top (read, `kapak.ts:56`).
  At 3 pixels per mm that is under one pixel (computed): draw it as brightness, not as geometry.
- **One highlight.** The key light's reflection on the cornea, shaped like the lamp. Roughen the cornea normal
  slightly so the edge is not ruler straight. Lid and lashes must cut it (read). Both eyes show it on the same side.
- **Numbers for that roughening** (read): bend only the reflection normal with three layers of noise, slopes 0.026,
  0.011 and 0.004 at 0.95, 2.7 and 7.5 waves per mm, with patchy roughness about 0.036 to 0.078.
- **Bright crescent in the iris, opposite the lamp** (read). The cornea focuses the light. Before running, trace a grid of
  parallel rays (300 × 300) through it at 16 angles from 0 to 88°. Store brightness against a flat iris (= 1) and the mean
  entry point on a 64 × 64 grid over ±6.4 mm. Look it up by light direction and test the lid shadow at the entry point.
  Check with side light.

## Lids

How the source moves them (read, `kapak_oynat.ts`). Each skin point near the eye is stored around the eye centre as
longitude, latitude and height above the eyeball. So a lid **slides over the ball** instead of cutting through it.

| Rule | Value |
|---|---|
| Upper lid travel to closed | 9.3 mm |
| Lower lid in a blink | 1.5 mm up, 2.4 mm sideways |
| Closed line | one shallow curve through the two corners; the upper edge overlaps by 6 to 9 % and comes forward 0.55 mm |
| Stretch of the upper skin | little in the first 2 mm (stiff plate), most from 2 to 8 mm, none past 25 mm |
| Crease when closed | 5.4 mm above the edge (8 mm at other ages) |
| Eyeball during a full blink | sinks 0.7 mm |
| Lids follow the gaze | upper 0.19 mm per degree down, 0.17 up; lower 0.09 down, 0.025 up; smoothed 12 ms (`bakis.ts`) |
| Squint | both lids 2.4 mm closer, 1 mm towards the nose |

In a rig (idea): add a half-closed shape, or a straight blend passes through the cornea.

To build the closed upper lid, the source solves the skin from edge to brow as a thin bent plate: fixed at the edge,
continuing the still skin above, pushed out of the eyeball in 5 rounds (read). A local curve fit left a ridge of 1.2 to
4 mm.

## Blink and gaze (read, `bakis.ts`)

| Signal | Value |
|---|---|
| Blink close, hold | 134 ms, 4 ms |
| Blink open | `(1 + 0.5·t/64ms)·e^(-t/64ms)`: 90 % open about 0.21 s after closed (computed). Some are up to 26 % slower |
| Partial and double blinks | 12 % reach 62 to 82 %; 13 % come in pairs, 0.56 to 0.74 s apart |
| Interval | log-normal, mean 7.4 s, sigma 0.6, never under 0.9 s. Behaviour adds more, to 10 to 15 per minute |
| Blink with a large gaze shift | 60 % of shifts above 20°, if the last is older than 2.5 s |
| Fixation on a face | eye, eye, mouth, 0.22 to 0.82 s each |
| Micro-saccade | every 0.45 to 0.95 s, 0.2 to 0.6° |
| Look at the camera, then away | 6.5 ± 2 s, then 0.5 to 1.3 s away by 6 to 13° |
| Saccade | 30 ms + 2.4 ms per degree, at most 80. Above 4° lands 5 to 8 % short, corrected 0.15 s later |
| Reaction to a new target | 0.2 s |
| Eye comfort and limit, sideways | 10° and 18° (`canli.ts:24`) |

**The two sources disagree, so take these as ranges** (read, Photohuman): close 75 ms, hold 30 ms, open 235 ms; interval
`exp(1.2 + 0.5·g)` s with `g` a standard normal number, kept from 1.3 to 9 s (median 3.3 s, computed); 10 % doubles. On a
viewer the gaze hops between eyes and mouth, and after 3.6 to 9.4 s looks away 7 to 21° for 0.5 to 1.9 s. Saccade
22 ms + 2.2 ms per degree, reaction 45 ms.

## Head and breath (read, `canli.ts`, `huy.ts`, `mizac.ts`)

- Eyes first. The head takes 0.17 to 0.34 of a small turn, 0.64 beyond 18°, and arrives in about 0.6 s. Eyes turn
  back as it comes, so the gaze point holds. The chest takes 0.18 of the head turn.
- Breath: in 1.6 s, out 2.2 s, pause 0.5 s, changing each time. Exhale starts fast, ends slowly. Shoulders rise
  4.4 mm, chest 3.5 mm, head 0.6 mm and 0.18°.
- **Move, then hold.** Change posture every 5 to 14 s, all axes together, over 1.4 to 2.1 s; a third as much close up.

## Mouth and hair

- Teeth are not white: linear colour 0.64, 0.56, 0.44, darker near the gum; older teeth go orange. The last 1.5 mm
  of a front tooth is translucent: grey-blue (read, `agiz.wgsl`).
- Enamel: face-on 5.6 %, saliva film alpha about 0.074 (read, `agiz.wgsl:68`).
- Darkness inside: `0.03 + 0.97·exp(-(depth/24 mm)^1.6)`, about a third at 24 mm (read).
- Upper teeth move with the skull, lower teeth and tongue with the jaw.
- Hair: index 1.55, scale tilt 2.5°, lengthwise roughness 0.18 (read, `kil.wgsl:42`).
- Lashes of that man: about 124 upper roots, 7 to 8.6 mm long, 54 lower, 4.6 to 5.6 mm; 0.05 to 0.06 mm thick
  (read, `kirpik_olcu.ts:13`).

## Speech (read, Photohuman)

**Lips that close.** A plain blend of mouth shapes leaves the lips open on p and b.

1. Each sound pulls 10 mouth channels towards its shape. Outside a flat middle part its weight falls as
   `exp(-1.5 · d^1.35)`. Our reading: `d` is the distance in time from that part, scaled by the lead or lag.
2. The mouth starts 45 to 115 ms early (115 for rounded lips) and stays 50 to 75 ms late.
3. At 100 steps per second, sum weight × shape and divide by the sum of weights + 0.06.
4. **Then force:** lips sealed for p, b, m (60 ms to get there), lower lip on teeth for f, v. Damp channels that fight it.
5. Show the picture 35 ms ahead of the sound clock.

With only word times from the voice tool, align the sounds inside each word, widened by 240 ms before and 170 ms after.
Check: say "Bob puts five pens" and step through the frames.

**One order for the face, each frame:** feeling (smoothed by springs), laughter, speech, idle life, requested gestures,
video capture (crossfaded), direct sliders, body, eyes solved in the head frame, blink, clamp. Speech lowers each feeling
shape by its own factor. A nod is split 0.42 neck, 0.58 head.

**The clamp comes last.** Soft limit on any weight above 0.95; a pucker lowers smile and stretch by up to 75 %; no lip
press with an open jaw; widening plus jaw capped at 1.2; eye closing solved from the lid gap measured on this mesh, and
overlapping lips pushed apart. Check: force every layer to the maximum; no gap goes negative.

**Face capture from video.** Many calm faces read above zero. Follow a resting level for each signal (rises over 9 s,
falls over 0.7 s, 0.15 s during the first 25 frames), subtract 50 to 90 % of it, apply gain and a dead zone, then a one
euro filter (cutoff 2.2, beta 5). Freeze the gaze during blinks. In ARKit names `eyeLookInLeft` is the left eye looking to
its right, `eyeLookInRight` the right eye looking left, and `Out` the reverse.

## Sweat (read, `alet/ter/`, `alet/isi/`)

| Item | Value |
|---|---|
| Where | most on forehead, nose tip and wings; also brow, temple, cheek, upper lip, chin, neck. None on lips, lids, ears |
| Glands per cm² used | forehead 155, temple 120, chin 90, cheek 60, upper lip 30 |
| Order | forehead first; upper lip at 1 s; nose tip and brow at 1.5 s; temple 3 s; cheek 5 s; neck 6 s (sped up) |
| Bead | simulated as a 65° cap, volume 1.136 × r³ (r = radius where it touches); **drawn** flatter, 17 to 55° ([a person up close](people-up-close.md)) |
| Film bare skin holds | 0.014 mm; hair 0.18 mm |
| Cooling | flow stops in about 1 s; film and beads dry in 20 to 25 s |

Build it (idea) as a rising gloss, then uneven bead clusters with much matt skin, then a few drops that stick and slide.
Water film, running drops and wet cloth: [likeness and soft parts](likeness-and-soft-parts.md).

## Frame rate: 30, 60, 144

"Filter" is a spring that pulls a value towards a target; 32 and 60 are its speed. **Computed** with the source's blink curve
(it closes as `u²(1.95 - 0.95u)`, with u = t / 134 ms) and filter formula, random phase, 20,000 blinks.

| | 30 fps | 60 fps | 144 fps |
|---|---|---|---|
| Lowest closure that the worst blink shows | 88 % | 95 % | 98 to 99 % |
| Blinks that never show 98 % closed | 72 to 80 % | 46 to 58 % | none |
| Frames at 90 % closed or more, average | 0.9 | 1.7 | 4.1 |
| Filter at 32 per second, one step per frame | **blows up** | close to exact | close to exact |
| Filter at 60 per second, one step per frame | **blows up** | **blows up** | close to exact |

- A short hold does not guarantee a closed frame. A fixed 120 Hz step does not either. Latch it: once a full blink
  passes its lowest point, draw at least one frame at 100 % (idea).
- Step behaviour at a fixed 1/120 s and blend the two last states (read, `canli.ts:33`). The blend adds one step of
  delay.
- The filter is `v += h·(w²(target - x) - 2wv)`, then `x += h·v`. Or use its exact solution.
- The author reports smooth running on an RTX 4060 Ti (reported); no frame time is published.

## When it looks wrong

| What you see | Likely cause and fix |
|---|---|
| Wax or plastic | one roughness, or alpha typed into the slider: two lobes, square root |
| Parts right, face wrong | middle face proportions: grey views, region by region |
| Dead eyes | add lid shade and one highlight; dim the white |
| Lid cuts through the eye | straight blend: slide the lid on the ball |
| Half-closed blinks | frame sampling: latch the closed frame |
| Explosion at low frame rate | filter stepped per frame: fixed step |
| Frightened look looking down | lids must follow the gaze |
| Turret head, floating body | eyes first; move and hold |
| Lips open on p, b, m | force the closure after blending |
| Neutral face frowns under capture | subtract the resting level of each signal |

## How to check it

1. Same views and crops after each change. Use [game-visual-qa](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/game-visual-qa/SKILL.md).
2. Grey views pass before any paint.
3. Force a blink at exact times 0, 67, 134 and 300 ms and capture each. At 134 ms no eye white shows.
4. Log lid closure per drawn frame at 30, 60 and 144 for 100 blinks. Every full blink reaches 100 %.
5. Plot head yaw and gaze for a 30° turn at the three rates. The curves overlap.
6. Film 20 s with one layer off and show pairs without labels. Ask people.

## Not done

- No face was built or filmed, no cost measured, no timing compared with people, no other skin tone tried.
- Speech was not heard or seen by us. The first source has none; the rules above are from the second.
- The largest shaders were read in part. The author's web write-up did not open.

## Sources

| Source | Commit | Licence, opened 30 December 2026 |
|---|---|---|
| [EddizEge/nobody](https://github.com/EddizEge/nobody) | `285b40c7` | MIT. Notices for area light, hash and noise code |
| [google/filament](https://github.com/google/filament) `Materials.md.html` | `4ba9a347` | Apache 2.0 |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) physical material shaders | `88a99efe` | MIT |
| Photohuman (linked above), a small part of it | `ad94dd9fba` | MIT; its models are Apache-2.0 |

The first one's code licence does not settle rights in its **face**: its README says the tables were measured on
unpublished generated portraits. Do not ship its data tables or its face without a rights review. The few skin
values above are starting points from the same source. We saw no mesh, texture or
font file from others
in it: it uses system fonts. This is not legal advice.

[Sources, one by one](../sources/README.md)
