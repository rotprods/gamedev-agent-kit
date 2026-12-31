# EddizEge/nobody: life, mouth, cloth and sweat

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Methods carry over; the constants and tables belong to one head.

| | |
|---|---|
| Repository | [EddizEge/nobody](https://github.com/EddizEge/nobody), commit `285b40c797` |
| Licence | MIT (README; face tables measured on unpublished generated portraits) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 14 %: 705 of 4953 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Head mesh"]
  n1["Tet tissue builder"]
  n2["Muscle table"]
  n3["Expression fields"]
  n4["VBD solver"]
  n5["CPU reference"]
  n6["Surface pass"]
  n7["Blood map"]
  n8["Lip margin ring"]
  n9["Teeth and tongue"]
  n10["Eyelids"]
  n11["Temperament"]
  n12["Channels"]
  n13["Age system"]
  n14["Body radius map"]
  n15["Drape"]
  n16["Live cloth"]
  n17["Wet cloth"]
  n18["Sweat"]
  n19["Grain sound"]
  n0 -->|feeds| n1
  n1 -->|feeds| n4
  n2 -->|feeds| n3
  n4 -->|calls| n3
  n3 -->|configures| n4
  n5 -->|checks| n4
  n11 -->|feeds| n12
  n12 -->|configures| n3
  n12 -->|configures| n10
  n12 -->|configures| n9
  n4 -->|feeds| n6
  n6 -->|feeds| n7
  n6 -->|feeds| n8
  n13 -->|configures| n6
  n13 -->|configures| n11
  n13 -->|configures| n9
  n6 -->|feeds| n14
  n14 -->|feeds| n15
  n15 -->|feeds| n16
  n14 -->|feeds| n16
  n17 -->|configures| n16
  n18 -->|feeds| n17
  n11 -->|calls| n19
  n12 -->|feeds| n16
```

- **Head mesh**: Quad cage subdivided; age and expression only move points (`src/kafes/ag.ts`)
- **Tet tissue builder**: Makes soft tissue layers inward from the skin (`src/fizik/ag.ts`)
- **Muscle table**: 23 muscles as fibre lines plus attachment springs (`src/fizik/kas.ts`)
- **Expression fields**: Equilibrium displacement per muscle and jaw angle (`src/fizik/kur.ts`)
- **VBD solver**: GPU soft tissue at 480 substeps a second (`src/fizik/coz.wgsl`)
- **CPU reference**: 64-bit twin of the solver used as its test (`src/fizik/basvuru.ts`)
- **Surface pass**: Coarse to draw mesh, strain, wrinkles and folds (`src/fizik/cikis.wgsl`)
- **Blood map**: Blanching, flush and dents from strain and pressure (`src/fizik/harita.wgsl`)
- **Lip margin ring**: Smooths the open mouth edge (`src/agiz/dudak.wgsl`)
- **Teeth and tongue**: Built per person and age, moved by jaw and tongue state (`src/agiz/ek.ts`)
- **Eyelids**: Lid poses and closed-lid membrane (`src/goz/kapak_oynat.ts`)
- **Temperament**: Idle jobs, reactions, breath, blink, gaze (`src/huy/huy.ts`)
- **Channels**: Filtered and speed-capped tracks (`src/huy/kanal.ts`)
- **Age system**: Four keyed heads and scalar tables (`src/yas/yas.ts`)
- **Body radius map**: Collision shape of neck and chest (`src/giysi/beden.ts`)
- **Drape**: Offline fit of the shirt (`src/giysi/oturt.ts`)
- **Live cloth**: Small motion around the draped rest (`src/giysi/kumas.wgsl`)
- **Wet cloth**: Capillary stain on a fabric texture (`src/giysi/islak.wgsl`)
- **Sweat**: Gland beads, film and running drops (`src/alet/ter/ter.wgsl`)
- **Grain sound**: Procedural events and motor sound (`src/ses/calici.ts`)

## What we took from it

### Precompute equilibrium fields for expressions, so the live solver only solves the difference

At load, solve the soft tissue once per muscle and side, and at three jaw angles (10, 20, 30 deg): 400 iterations, load ramped over the first 40%, Chebyshev rho 0.985. Store each displacement field as half floats. At run time add the fields by activation and let the dynamic solver (h=1/480 s) handle only the rest; an untouched face then needs 2 sweeps per substep instead of 4. Solve the 7 most visible muscles and the jaw first, in slices of about 2.5 ms between frames. [`kur.ts:104`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/kur.ts#L104)

- Solves: Expressions become cheap and stable, and cheap sweeps go to touch and contact.
- Check: Drive one muscle to 1 with fields on and off: the settled shapes must match within a fraction of a mm.

### Cap each vertex step so no tetrahedron can drop below J = 0.1

In vertex block descent the volume ratio J of a tet is linear in one vertex position. So the largest safe step is exact: if s&lt;0 and J>floor and J+o*s&lt;floor then o=(floor-J)/s, with floor 0.1. A tet already below the floor gets no limit, else the vertex locks and the solver blows up. Pair it with extra stiffness below J=0.4 (shear up to 10x) and an extra volume term below J=0.3. [`coz.wgsl:103`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/coz.wgsl#L103)

- Solves: Inverted elements are the usual way soft tissue explodes under a hard pinch.
- Check: Push a probe 30 mm into the cheek and log min J over all tets; it must stay positive.

### Keep a 64-bit CPU twin of the GPU solver and use it as the test

The CPU reference runs the same vertex block descent steps in the same order as the compute shader, in double precision. It is the check for the GPU code. The repo does the same for the draw-surface passes and the lip pass. [`basvuru.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/basvuru.ts#L2)

- Solves: A compute shader cannot be debugged by looking at a face.
- Check: Run both for N steps from one state and fail if the max vertex difference passes a set limit.

### Cloth rest state is the draped state; the body is a radius map

Drape offline, then use the draped shape as the live rest shape, so the cloth is exactly still until skin, breath or wind move it. Constraint errors are measured against draped lengths. The body is a spherical map from one point inside the chest (384x192 radius plus normal), so collision is one lookup. Breath adds up to 4.5 mm radius, weighted to the front as 0.35+0.65cos^2. [`kumas.wgsl:53`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/giysi/kumas.wgsl#L53)

- Solves: A live garment that creeps or jitters at rest looks wrong at once, and mesh collision is costly.
- Check: Run 60 s with no input: the cloth vertices must not move.

### Wet stain on cloth: conservative capillary flow on a texture

Water in mm on a 512x256 fabric texture. Cotton jersey holds 0.35 mm, and 0.28 mm stays in the fibre and never moves; conductance rises as (s-residual)^0.7 with noise at 3 and 10 mm, 1.35 along and 0.75 across the yarn; excess drips at 14 mm/s; drying 4e-4 mm/s (about 10x real). Both cells compute each face flux the same way, so no water is lost. Keep substeps at 1/45 s or less, and bank drying until it reaches 2e-3 mm, or a 16-bit texture rounds it away. [`islak.wgsl:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/giysi/islak.wgsl#L2)

- Solves: Gives a patchy stain with a sharp edge that dries from the rim.
- Check: Sum water before and after 100 steps with drying off.

### Give every face channel its own filter with speed limits

Each muscle, jaw, lid and head channel passes a critically damped filter with its own natural frequency and speed cap: muscles 32 rad/s and 6 units/s (about 60 ms lag), jaw 40 rad/s and 260 deg/s, lids 60 rad/s. Behaviour code writes targets as [time,value] tracks eased with u^3(10-15u+6u^2). Each channel's speed is also scaled by 0.7 to 1.3, so no two muscles start or end together. [`kanal.ts:26`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/kanal.ts#L26)

- Solves: No expression can jump in two frames, whatever the logic asks.
- Check: Step every input to 1 and check no channel exceeds its speed cap.

### Release and start expression groups in order: eyes, brows, mouth, jaw, head

When one expression replaces another, groups let go with their own delay and duration scale: eyes 0 s x0.85, brows 0.03 s, lips and cheek 0.07 s x1.2, jaw 0.1 s x1.45, head x2.1. A smile also starts eyes first and ends eyes last. Releasing all together made the face move as one piece. [`huy.ts:45`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/huy.ts#L45)

- Solves: Simultaneous onset and offset reads as a puppet.
- Check: Plot channel values through a transition; no two groups should share a start time.

### Cap the total lid loss from stacked idle actions

Symptom: after a while the eyes look half shut. Cause: small idle actions that each lower the lid or squint add up. Fix: while idle, cap the total loss of opening at 0.75 mm (rest opening about 9.6 mm) with a soft limit, more while smiling; blinks and gaze-follow are counted apart. [`canli.ts:46`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/canli.ts#L46)

- Solves: Layered procedural animation adds up without anyone noticing.
- Check: Log lid opening over 10 idle minutes; apart from blinks it must not fall more than the cap.

### Teeth shown at rest change with age

Mean upper and lower central incisor show with lips relaxed (Vig and Brundo 1978, as cited in the code): under 30 years 3.4 mm upper and 0.5 mm lower; 50 to 59 years 0.5 mm upper and 2.4 mm lower. The code also scales wear 0.1 to 1.5 mm, gum recession 0.05 to 1.7 mm and crowding by age. [`kisi.ts:26`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/agiz/kisi.ts#L26)

- Solves: A young face showing lower teeth, or an old one showing a full upper row, reads as the wrong age.
- Check: Render a rest face per age and measure the visible incisor height.

### Age morph: four keyed heads, linear weights, simulate on one age only

Keys at 8, 24, 58 and 90; shape and every scalar are base plus weighted differences, the same sum on CPU and GPU. Between two keys the weight uses a ramp with zero slope at the ends (soft share 0.16), skewed by interval. Physics, hand and ray picking stay in the age-58 space; the drawn skin adds the age difference and picking rays are mapped back with a fitted affine map. The slider age is remapped because faces read older than labelled between 18 to 21 and 42 to 50. [`yas.ts:3`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/yas/yas.ts#L3)

- Solves: One solver set-up and one table of muscles serve all ages.
- Check: At 58 every pass must give bit-identical output to no age system.

### Wrinkles from strain: deepen the rest-shape groove when skin area shrinks

Per drawn vertex, take the area ratio A from the coarse deformation gradient. The stored detail offset is scaled by 1 + w*(7*clamp(0.97-A, 0, 0.3) - 1.6*clamp(A-1.03, 0, 0.35)). Compressed skin deepens its own groove and stretched skin irons it. Under a pulled grab a further 0.6 is taken away. [`cikis.wgsl:148`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/cikis.wgsl#L148)

- Solves: Dynamic wrinkles with no wrinkle maps and no extra simulation.
- Check: Raise the brows: forehead lines must deepen; pull the cheek: lines must fade.

### Draw creases that a coarse solver cannot make as analytic offsets

A 4 to 6 mm solver mesh spreads cheek motion smoothly, but real skin folds on a line. Nasolabial fold, crow's feet, under-eye rolls and drag ripples are added on the draw vertices as height along the normal: a path plus a cross-section (dip, inner width, outer roll), scaled by muscle activation. The paths were read from smile and laugh target pictures. [`kivrim.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/kivrim.ts#L2)

- Solves: Without the folds a simulated smile looks like stretched rubber.
- Check: Render a full smile under side light with the offsets on and off.

### Drape a garment coarse to fine, with gravity turned down and added worn stretch

Offline CPU position-based drape, seeded, about 0.3 s. Levels are [grid stride, iterations, gravity share, stretch stiffness flag, friction]: [4,120,.3,0,.6], [4,80,.1,0,.6], [2,60,.07,0,.6], [2,90,.05,1,2.5], [1,55,.05,1,2.5]. Full gravity in few iterations looks like stretch. After the cloth settles, add 5% width and 2% length; friction holds the surplus and it forms folds. [`oturt.ts:22`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/giysi/oturt.ts#L22)

- Solves: Gives natural folds without a long simulation.
- Check: Compare edge strain after draping with and without the low gravity share.

### Change behaviour with age, not only shape

Rows for ages 8, 24, 58, 90: movement speed 1.3, 1.12, 1, 0.68; gaze dwell 0.62, 0.92, 1, 1.5; saccade delay 0.75, 0.9, 1, 1.35; blink interval 1, 0.98, 1, 2.16; blink duration 1, 1, 1, 1.15; recovery time constant 1.5, 2.8, 3.5, 6.5 s. At 90 the upper lid lifts 0.18 s later. A blink duration of 1.3 gave 174 ms closing, so the slowness went into the opening. [`yas.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/yas.ts#L2)

- Solves: An aged mesh that moves like an adult still reads as the adult.
- Check: Run each age for 5 minutes and compare blink and saccade statistics to the rows.

### Clamp total compression before it reaches the wrinkle map

Symptom: broken black notches beside the nose and black holes between the brows in a scrunched face. Cause: mesh compression, expression strain and eye-squeeze strain add up and saturate the line map. Fix: take the largest principal compression of the 2D strain and let it approach a limit L as L(1-e^(-x/L)); leave the other direction unchanged. Set L per region. [`cikis.wgsl:139`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/cikis.wgsl#L139)

- Solves: Strain-driven detail has no natural ceiling.
- Check: Drive every squint and nose muscle to 1 at once and look for black pixels.

### Redden, blanch and recover skin from the physics

From strain and contact pressure p (kPa): capillaries stay open by 0.15+0.85/(1+(p/4.5)^2); blood follows area ratio A as A^-0.5 (1/A turned pulled cheek yellow); refill time constant 0.6 s times an age factor, drain 0.12 s; flush after release H=0.5(1-e^(-q/3)) where the debt q decays in 25 s; oxygen 20 s when blocked, 1.5 s when flowing; dent 0.5p/(p+8) mm, 0.3 s in. [`harita.wgsl:16`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/harita.wgsl#L16)

- Solves: Skin that stays one colour under a finger reads as plastic.
- Check: Press for 3 s and release: white patch, then a red flush, then normal.

### Fit a smooth curve to the lip margin every frame

Symptom: with the mouth open the lip edge from physics bulges and pinches 2 to 5 mm beside the corner and looks stepped. Fix: on 256 points of the two margins fit a Gaussian-weighted quadratic along arc length (sigma 5.5 mm at the corners, 1.2 mm mid-mouth, out to 2.6 sigma), take the difference, and carry it to nearby skin fading over 11 mm. It does nothing while the lips touch. [`dudak.ts:2`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/agiz/dudak.ts#L2)

- Solves: The lip edge is where the eye goes on an open mouth.
- Check: Open the jaw to 25 deg and check the margin curvature has no sign flips near the corners.

### Build the tet layer from the surface by dropping a line inward

Each skin node drops a line inward, of length min(tissue thickness, 0.94 x radius of the largest inscribed ball). Thin parts (ear, lip, lid, nostril wing) stop at a mid surface tied to the opposite face; elsewhere the end springs to bone. One, two or three layers below 6.8 mm, below 14.5 mm, above. Upper and lower lip tissue must not be linked, or the mouth stays stuck. [`ag.ts:106`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/ag.ts#L106)

- Solves: Makes a soft-tissue mesh from a render head with no volume mesher.
- Check: Count inverted or under-10-degree tets after building; open the jaw and check the lips part.

### Skin that stiffens past 15% stretch

The skin membrane spring is normal up to stretch 1.15; above it stiffness grows as e^(14(lambda-1.15)), capped at e^4, with a soft 3% transition on the compression side where slope falls to 0.15. Membrane stiffness per region in N/m: forehead 110, scalp 120, chin 100, neck 80, cheek 60, under-eye 45, lip 45, ear 40, lid 26. [`basvuru.ts:14`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/basvuru.ts#L14)

- Solves: A linear skin either feels like jelly or cannot be pulled at all.
- Check: Plot force against pull distance on the cheek: soft first, then a hard knee.

### Close the eyelid skin as a thin-plate membrane solve

For the closed pose, the upper lid skin from margin to brow is solved by conjugate gradient on a thin-plate energy, hinged at the margin and tangent to the fixed skin above, with vertices pushed back out of the eyeball over 5 rounds. A local curve fit left a 1.2 to 4 mm ridge. The closing line is one near-flat parabola through both corners, not the lower lid's rest curve. [`kapak_oynat.ts:134`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/goz/kapak_oynat.ts#L134)

- Solves: Blends alone bunch into lumps when the lid closes.
- Check: Render the closed lid under side light: one smooth surface and a straight-ish lash line.

### A few big sweat glands, not many equal ones

65k glands with equal flux were invisible at home viewing distance. Pick pioneer glands with 20 to 60 times the flux, placed with a minimum spacing per region (forehead 7 mm, upper lip 2.6, chin 3.4, cheek 7) and clumped by noise, so over half the skin stays matte. Other beads stay tiny and pass their excess to a film. [`liste.ts:47`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/liste.ts#L47)

- Solves: Uniform sweat reads as dust or as nothing.
- Check: Screenshot at 1 m: separate beads must be visible on the forehead.

### Running drops follow paths drawn once on the face

Precompute drop paths in UV. Add two noise waves of up to 1.3 mm. Stop at random points every 8 to 23 mm for 0.18 to 0.93 s (1.5 s at the brow), and grow while waiting. Speed 11 to about 37 mm/s with size, slowing into stops; volume falls 0.02 per mm; at most 6 drops, a new one every 2.5 to 4 s. The trail fades over 8 s. Always erase the old head cell, or white beads never go out. [`akan.ts:36`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/akan.ts#L36)

- Solves: No surface flow solver, yet the drop hesitates and runs like a real one.
- Check: Watch one drop: at least one stop before the chin.

### Make water sounds from bubbles with the Minnaert law

A bubble of radius r m rings at f=3.26/r Hz and decays at d=0.13/r+0.0072 r^-1.5 per second; its pitch rises a little (about 0.12) over the decay, and the attack is one period. A slap is one 4 to 6 ms attack over hundreds of 1 to 20 ms noise contacts at 2 to 6 kHz with exponential arrival times. One drop is 12 tiny contacts; a single click was heard as a tick. [`tane.ts:10`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/ses/tane.ts#L10)

- Solves: Wet sound with no samples and never the same twice.
- Check: Render 10 events offline and compare their spectra: none identical.

### Drive a machine's whole sound from one motor-speed signal

A single speed signal sets the motor pitch and both gains, air as speed^1.8 and motor as speed^0.8; spin-up time constant 0.2 s, spin-down 0.28 s. The motor itself is harmonics 1, 2, 3 and 7 with wandering phase. Noise used as amplitude modulation sounded like an insect. [`calici.ts:88`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/ses/calici.ts#L88)

- Solves: Start and stop then sound like one object, not two faders.
- Check: Toggle the tool: pitch and loudness must rise and fall together.

### Drift the head less in close-up

Idle head drift is scaled by 0.35+0.65*smoothstep(0.25, 1.0, distance in m), followed with a 0.8 s lag. [`huy.ts:114`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/huy.ts#L114)

- Solves: One degree of sway is large on screen in a close view and reads as floating.
- Check: Compare on-screen pixel motion of the nose at 0.3 m and 1 m.

### No part moves alone

Every idle action that does not write brows, head, gaze or blink itself gets small extras added there. A mouth that moves on a still head reads as a puppet. Requested blinks are kept at least 1 s apart, and lowering the lid alone without the ring muscle around the eye also reads as a puppet. [`huy.ts:145`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/huy/huy.ts#L145)

- Solves: An agent writing a gesture library can apply this as a final pass.
- Check: For each action list which of head, eyes, lids and brows change; none should be a single part.

### Watchdog that lets a broken face settle back

Every solver step: a non-finite vertex, or one more than 45 mm from its expression equilibrium, is reset with zero velocity and counted; velocity is capped at 3 m/s. A compute pass every 0.2 s counts non-finite or far nodes; on a hit the whole face eases back in 0.2 s. Test finiteness by exponent bits, because a shader compiler may assume there is no NaN. [`coz.wgsl:34`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/fizik/coz.wgsl#L34)

- Solves: A shipped soft body must recover without a reload.
- Check: Write a NaN into one vertex from a debug hook; the face must be normal within 0.5 s.

### Merge and evaporate sweat beads by volume

Bead volume V=1.136 r^3. Beads closer than 0.97(ri+rj) merge: the smaller drains at rate 1-e^(-dt/0.035 s), at once below 6e-5 mm^3. The largest bead dries in 20 to 40 s with radius squared falling linearly: dV = 1.5 V^(1/3) 0.1533/T dt, times 1+2.2 wind, times 0.08 while sweating. Film is stored as integers with stochastic rounding so nothing is lost at 240 Hz. [`ter.wgsl:66`](https://github.com/EddizEge/nobody/blob/285b40c7970913da2d9d978711de83ea645ffe45/src/alet/ter/ter.wgsl#L66)

- Solves: Gives the change from dots to drops and back with little state.
- Check: Total water (beads plus film plus evaporated) must stay constant.

## What nobody has read

- src/kafes tables, *_tablo.ts, fitted shape data: generated data
- src/fizik/denetim.ts and ag.ts, kur.ts, huy.ts (parts), maymun.ts, patlama.ts, kas.ts tail: read in part; rest is touch control and special cases
- src/huy/alet.ts, govde.ts, most of isler.ts job list, tepki.ts tail: hand-tool logic and per-job tuning
- src/agiz dudakboya.wgsl, dudak_yuz.ts, dudak_renk.ts, et.ts, dis.ts body, yas.wgsl, sirt.ts: lip paint and mouth geometry; skin look studied before
- src/yas boyun8.ts, yanak8.ts, kart.ts, rest of duzle.ts, kaydirici.ts: per-face shape fixes and slider interface
- src/kafes kafa.ts, izdus.ts, nitelik.ts, yuzey.ts, kulak_ek.ts: budget; face-specific fitting
- src/goz/kapak_oynat.ts (about two thirds), kapak.wgsl: patch detail beyond the lid numbers the kit already has
- src/giysi hav.wgsl, giysi.wgsl, cocuk.ts, ses/haber.ts: shading and messaging
