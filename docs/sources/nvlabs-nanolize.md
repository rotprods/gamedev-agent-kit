# NVlabs/nanolize

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Working Blender generators and numeric checks under a permissive licence; end-to-end quality is self-reported and marked research preview.

| | |
|---|---|
| Repository | [NVlabs/nanolize](https://github.com/NVlabs/nanolize), commit `7971439b63` |
| Licence | Apache-2.0 (LICENSE and SPDX headers); asset files may differ |
| Verdict | **adopt**: use it |
| Read | 2 %: 1282 of 61000 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Scene brief and reference pack"]
  n1["Lead session"]
  n2["Plan review"]
  n3["Package builders"]
  n4["Camera proposals"]
  n5["Reviewer"]
  n6["Shot sessions"]
  n7["Generators"]
  n8["Shot lock"]
  n9["Contact check"]
  n10["Blind judges"]
  n11["Photo comparison"]
  n12["Fix session"]
  n13["Render farm"]
  n14["Film QC"]
  n15["Editor"]
  n16["paving.surface"]
  n17["paving layer rules"]
  n18["wet.basins"]
  n19["wet.wetten"]
  n20["wet.veil"]
  n21["sky.daylight"]
  n22["closeup hand fit"]
  n23["closeup skin bake"]
  n24["closeup perform"]
  n25["closeup contact"]
  n26["Showrunner role"]
  n27["kit/build.py"]
  n28["Integrator"]
  n29["Light, surface, motion passes"]
  n30["Plan matcher"]
  n31["Findings ledger"]
  n32["Source freeze"]
  n33["Delivery checks"]
  n34["Revision notes"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n1 -->|configures| n3
  n1 -->|configures| n4
  n7 -->|feeds| n3
  n3 -->|feeds| n5
  n5 -->|feeds| n3
  n4 -->|feeds| n6
  n3 -->|feeds| n6
  n3 -->|checks| n9
  n6 -->|feeds| n8
  n8 -->|feeds| n10
  n11 -->|feeds| n3
  n11 -->|feeds| n12
  n10 -->|feeds| n12
  n12 -->|feeds| n13
  n13 -->|checks| n14
  n13 -->|feeds| n15
  n17 -->|feeds| n16
  n16 -->|feeds| n19
  n18 -->|feeds| n19
  n21 -->|feeds| n20
  n22 -->|feeds| n23
  n24 -->|calls| n25
  n26 -->|configures| n3
  n3 -->|feeds| n27
  n28 -->|feeds| n27
  n29 -->|feeds| n27
  n2 -->|checks| n26
  n14 -->|feeds| n30
  n30 -->|feeds| n31
  n32 -->|feeds| n33
  n34 -->|checks| n31
```

- **Scene brief and reference pack**: the scene text and researched photos (`nano-code2video/harness/roles/LEAD.md`)
- **Lead session**: writes base.py, shot contracts and work packages (`nano-code2video/harness/roles/LEAD.md`)
- **Plan review**: box animatic read by someone who never saw the brief (`nano-code2video/harness/checks/animatic.py`)
- **Package builders**: each writes one region module (`nano-code2video/harness/roles/R2.md`)
- **Camera proposals**: several camera setups compared blind (`nano-code2video/harness/roles/DP.md`)
- **Reviewer**: per package notes on set crops (`nano-code2video/harness/roles/CRITIC.md`)
- **Shot sessions**: camera, light and motion per shot (`nano-code2video/harness/roles/SHOT.md`)
- **Generators**: flora, wear, panels, hands, sim, tremble (`nano-code2video/harness/kit/flora/trees.py`)
- **Shot lock**: saves the file and checks contract rules and proofs (`nano-code2video/harness/kit/shotcheck.py`)
- **Contact check**: measures declared relations on each merge (`nano-code2video/harness/kit/compose_scan.py`)
- **Blind judges**: pair votes, line-ups and close checklists (`nano-code2video/harness/judge/PAIR.md`)
- **Photo comparison**: measure and judges against photographs (`nano-code2video/harness/checks/realcheck.py`)
- **Fix session**: repairs the elected shot (`nano-code2video/harness/roles/FIX.md`)
- **Render farm**: renders saved files with Python off (`nano-code2video/harness/docs/ARCHITECTURE.md`)
- **Film QC**: finds temporal faults and encode faults (`nano-code2video/harness/kit/qc/qc.py`)
- **Editor**: writes the cut list (`nano-code2video/harness/roles/EDITOR.md`)
- **paving.surface**: material stages and scatter from features (`nano-code2video/harness/kit/paving.py`)
- **paving layer rules**: seeded features in (s,d) (`nano-code2video/harness/kit/paving.py`)
- **wet.basins**: hollows and water levels (`nano-code2video/harness/kit/wet.py`)
- **wet.wetten**: per-material wet shading (`nano-code2video/harness/kit/wet.py`)
- **wet.veil**: rain in air (`nano-code2video/harness/kit/wet.py`)
- **sky.daylight**: sky world plus calibrated sun (`nano-code2video/harness/kit/sky.py`)
- **closeup hand fit**: grip solver (`nano-code2video/harness/kit/closeup/hand.py`)
- **closeup skin bake**: height and colour maps (`nano-code2video/harness/kit/closeup/skin.py`)
- **closeup perform**: motion layers (`nano-code2video/harness/kit/closeup/perform.py`)
- **closeup contact**: pins and error (`nano-code2video/harness/kit/closeup/contact.py`)
- **Showrunner role**: writes bible, scene texts, shared module, timeline (`nano-code2video/harness/roles/SHOWRUNNER.md`)
- **kit/build.py**: loads packages with rollback, then passes (`nano-code2video/harness/kit/build.py`)
- **Integrator**: makes packages load together (`nano-code2video/harness/roles/INTEG.md`)
- **Light, surface, motion passes**: whole-set functions voted blind (`nano-code2video/harness/roles/SURFACE.md`)
- **Plan matcher**: explains findings from planned events (`nano-code2video/harness/checks/qcsort.py`)
- **Findings ledger**: settles every finding, checks fixes (`nano-code2video/harness/checks/closure.py`)
- **Source freeze**: fingerprints edit inputs (`nano-code2video/harness/filmwork/editsafe.py`)
- **Delivery checks**: encode read-back and peaks (`nano-code2video/harness/docs/FILM.md`)
- **Revision notes**: director plans, shot sessions revise (`nano-code2video/harness/roles/REVDIRECTOR.md`)

## What we took from it

### Camera shake: build it from noise and measure that it is not a sine

Take the camera path per frame and subtract a running mean of about 1 s (mirror the ends). Pass only if the strongest frequency of 2 Hz or more holds at most 1/3 of the fast power, the largest self-correlation within 12 frames (after it first turns negative) is at most 0.4, and std/mean of the RMS in quarter-second windows is at least 0.35. Reported: a sine scores 0.86-0.99 / 0.96 / 0.1; hand-written sums of sines 0.2-0.8 / 0.45-0.83 / 0.14. [`tremble.py:59`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/tremble.py#L59)

- Solves: Agents asked for a slight tremble write sums of sines, which viewers read as a machine. A still cannot show it.
- Check: Run it on a sine (must fail) and on low-passed noise with gusts (must pass). Trust it only from about 40 frames.

### Judge a render against a set of real photos, only outside what photos span

Resize both to 960 px long side and compute tone, three-scale contrast, edge width, grain in 8x8 blocks after removing the block plane, saturation, falloff, flat and clean shares. Speak only if a number is beyond all photos by max(3 x widen(n) x (p90-p10), a floor), with widen=(48/n)^1.5 and at least 16 photos; plus one combined test on razor edges, perfect gradients, highlight headroom and colourfulness that fires at a 5 % false rate (needs 19+). An empty result is not a pass. [`photostats.py:140`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/photostats.py#L140)

- Solves: Turns 'looks like a render' into sentences with a place in the frame.
- Check: Leave-one-out on the photos: about 5 % or fewer of real photos may be flagged by the combined rule.

### Puddles from the ground's own heights: priority flood plus runoff budget

Sample the ground as a height grid. Priority-flood from the edge (and drains) gives each cell its fill height and the cell it drains to. Walking the pop order backwards adds each dry cell's area to its parent (a wet cell passes nothing on); a hollow's catchment is the sum over its cells. Want = amount_mm x 1e-3 x catchment area; bisect the level 40 times until the volume under it equals that, never above the brim. Drop puddles whose water is under 3 mm deep or covers under 4 cells. amount 1 = after a shower, 3 = an hour of rain, 10 = all it holds. [`wet.py:1821`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/wet.py#L1821)

- Solves: Painted puddle masks sit on slopes and ignore ruts; here ruts and kerb feet fill first and a wide dip gets only a film.
- Check: Render top view: every shore follows a height contour; no hollow is filled above its lowest exit.

### Wet look per material: drink first, shine later

Per material: colour multiplier, saturation multiplier, the wetness at which pores are full, film strength, beading, damp roughness factor. Asphalt 0.42/1.10/0.50, concrete 0.55/1.12/0.60, stone 0.60/1.20/0.35, brick 0.55/1.20/0.75, soil 0.40/1.15/0.55, wood 0.50/1.25/0.70, cloth 0.50/1.10/0.95, metal 0.97/1.0/none, paint 0.95/1.05/none. Darkening ramps with wetness from 0 to the pore value; the clear coat (IOR 1.33, roughness 0.025) only on porous materials: smoothstep from the pore value over the next 0.3 (to at most 1), times film strength. [`wet.py:3213`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/wet.py#L3213)

- Solves: One 'wetness' slider that darkens and glosses everything alike looks like varnish.
- Check: Sweep wetness 0 to 1 on asphalt and painted metal: asphalt darkens before it shines; metal barely darkens.

### Hand: acceptance numbers that refuse a bad hand

At rest: thumb base bone 0.24 of hand length (0.21-0.29); 0.6 or more of the ball-of-thumb skin follows the thumb; thumb free part 0.80 of index (0.60-0.95), 2.2-2.9 times long as wide (fingers 3.6+); each finger (not the thumb) is at its last joint 0.85-1.0 and at its nail 0.80-0.95 of its own middle joint width; web path 1.27 x straight line. Middle finger 0.46 of hand; index, ring, little 0.87, 0.94, 0.66 of middle. The unadjusted base mesh failed several: thumb base 0.149, ball share 0.46, nail area 0.25 and 0.69 against 0.30-0.60. Numbers can refuse a hand, never accept it. [`README.md:61`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/README.md#L61)

- Solves: Agent-built hands read as mittens: thumb like a fifth finger, cone fingers.
- Check: Script these on the mesh and skin weights, then look at it in a low view.

### Performance layers on top of authored keys, with numbers

Write to a copy of the action. Weight shift: root follows 10 % of the hand's travel, 0.12 s early, tanh-capped 3 cm, sinking 18 %. Anticipation: -12 % of the move 0.18 s ahead, only while quiet. Follow through: spring 4.5/(1+0.25 link) Hz, damping 0.55. Breathing 14/min, phase sin(p+0.45 sin p), chest tips 0.6 deg, rises 1.5 mm, never scaled, held under effort. Corrections 1.2 mm and 0.8 deg at 0.31/0.83/1.9 Hz plus 0.4 regrips/s. Cloth spring 2.2 Hz, damping 0.35, gain 0.004, cap 15 mm. [`perform.py:67`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/perform.py#L67)

- Solves: Keyed motion is correct and dead.
- Check: Compare original and layered sequence; pins report under 1 mm.

### A failed package is rolled back and its stand-in stays

The scene is base, then one module per package in a fixed list, then optional passes. The base puts grey boxes in a collection PROXY_&lt;ID> for each package. The assembler records object names, calls the module, and on success deletes that proxy. On any error it removes every object that was not there before and keeps the proxy, then writes status, seconds, objects, polygons and the traceback to a report. Only objects are removed: materials, images and edits to other objects stay. [`build.py:240`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/build.py#L240)

- Solves: One agent's broken code cannot break the scene for the others, and the gap stays visible.
- Check: Plant an exception after a module adds an object; build; the object is gone, the box is there, the report names it.

### Guard against a rework that empties its own package

After a second-round edit, an object ID pass counts, per package, the pieces of 64 px or more and the package share of the frames, only for shots rendered in both rounds. Each measure is compared with 0.8 times its earlier value; by default the version is refused only when both the piece count and the share fall below, since fewer pieces covering as much picture means remodelled, not emptied. A wanted reduction is declared by a first line "less: &lt;ID>" in the notes file; the words of a note never lift the guard, and the record keeps guard_would_refuse. [`SCENE.md:401`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L401)

- Solves: Agents "improve" by deleting or hiding; the picture looks calmer and a judge may accept it.
- Check: Delete half of a package: the guard refuses; add the line: it passes and is recorded.

### Protected values are read back on every frame

Later stages may not change a named list per shot: camera (position, lens, sensor), shutter (all motion blur settings), aperture and focus, plus any data path named. After saving, every protected value is read on every frame of both the source and the saved file from the evaluated scene, so a change made through a driver counts. One difference rejects that version. [`SCENE.md:431`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L431)

- Solves: A finishing or fix agent quietly changes the framing or the blur to hide a problem.
- Check: Add a driver on the lens in a copy; the check must reject it.

### Every finding ends in a state; unverified is never a pass

All checks write to one findings.json through two functions, add and settle, under a file lock with atomic replace; a damaged file is kept and writers refuse. An id is source:shot:key@place, and a finding found again on a new version reopens with its history. States: open, note, repair, dismissed, explained, left; none is open when the scene ends, and each left carries why. A check that could not be made (no answer, judged outside the planned frames, probe did not measure) becomes an unverified item. [`closure.py:21`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/checks/closure.py#L21)

- Solves: Report-only checks pile up, nobody acts, and the fixed version is never looked at again.
- Check: At the end assert no item is open; kill one judge and see its element listed as unverified.

### "Worse than before" needs two judges, not one

An element is worse only when at least 2 fewer judges pass it and at least 2 more reject it (closure_drop); a judge who did not answer counts as neither. From looks of ten delivered scenes the author estimates that with 1 an unchanged element is refused once in fifteen (a shot of ten elements every second time), with 2 once in seventy (such a shot one time in eight). This is a fitted model, not a count. [`closure.py:59`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/checks/closure.py#L59)

- Solves: Model judges are noisy; a one-vote regression rule rejects good fixes.
- Check: Ask the same judges twice about unchanged crops and count the flips.

### Explain check findings from the plan before fixing them

The contract lists sudden events with what they show: switch, flash, flicker, impact, cut, hold, silence or dark. A finding is explained if a moment of a fitting kind lies within 2 frames. One instant explains one finding of each kind; a flicker span over 24 frames explains single flashes only at its two ends. Events written by a simulation explain nothing unless they say what they show. Missing or unreadable frames are never explained by a plan. [`qcsort.py:45`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/checks/qcsort.py#L45)

- Solves: A frame-difference check flags every planned lamp switch, and a loose plan would hide every real pop.
- Check: Plan a flash at frame 40 and inject another at frame 80: only the second stays open.

### Cut lint from camera numbers alone

With camera position, subject and lens per shot, framing width = distance x 36 / lens. A cut is "too alike" when the subjects are under 1.0 framing widths (the smaller of the two) apart, the width ratio (larger over smaller) is under 1.4 and the view angle under 30 degrees. It crosses the axis when the cameras are on opposite sides and both at least 15 degrees off it. A shot is a still risk at 6 s or more with at most one move and under 3 degrees of camera sweep, unless marked as a hold. Three equal sizes in a row are flagged. [`measure.py:244`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/animatic/measure.py#L244)

- Solves: Jump cuts, side swaps and dead shots are found before anything is built or rendered.
- Check: Feed two nearly equal cameras and a mirrored pair; each must be flagged.

### Recipe for a believable tremble: slow wander, gusty fast part, rare bumps, operator

Slow part: Gaussian noise through two one-pole low-passes (about 0.35-0.8 Hz), which carries most of the size. Fast part: band noise 2-6 Hz under raised-cosine gusts about every 1.6 s, 0.25 of full strength between them. Bumps: damped sine 1.5-2.8 Hz, decay 0.12-0.2 s, about every 3.5 s. Handheld: an operator re-centres by subtracting a low-pass of the path delayed 0.2 s. Size is a share of frame width (handheld slow RMS 0.16 % pitch, 0.13 % yaw), bake at 4 samples per frame on a delta transform. [`tremble.py:48`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/tremble.py#L48)

- Solves: Gives handheld, mounted, chase or vehicle motion that works with any lens and does not destroy the authored move.
- Check: Pass the regularity check of the claim above; pitch and yaw must correlate below 0.5.

### Tree wind from two vertex attributes and 4D noise

The tree generator stores per vertex the branch base (wind_pivot) and (lever = metres out on the branch squared over its length, phase per branch, flutter 0 wood to 1 leaf tip). a = strength * max(1+(n-0.5)*3.2*gust, 0.15), n = noise at scale 0.04 sampled at position minus direction*speed*time. Offset = a*(0.6 wind + 1.6 slow noise) * rel_height^2 * height * 0.012, plus a * lever * 0.06 * (noise(t*0.9) with vertical x1.6 + 0.3 wind), plus flutter * (a+0.3*strength) * (noise at 2.2 t x0.12 + noise at 6 t x0.03). Instanced trees are tilted about their own foot. [`wind.py:164`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/wind.py#L164)

- Solves: A stand answers a gust as a travelling wave; nothing loops; no script at render time.
- Check: Play it: the gust front crosses the stand downwind, trunk bases do not move, neighbours are not in step.

### Grow a tree as levels of noisy stems with droop, lift and kinks

Each stem is a polyline. Per segment the direction gets correlated noise w = 0.6w + 0.8n scaled by wander/sqrt(P-1), a downward term droop*(0.4+1.2s)/(P-1), an upturn lift*5.5*((s-0.45)/0.55)^2 on the last half, and random kinks. The trunk uses w = 0.75w + 0.65n plus a 0.02 up pull, radius top+(r0-top)*(1-t)^taper, r0 varied by exp(N(0,0.17)), one in ten leaning 0.06-0.2. A child is never thicker than 0.7 of its parent; limbs are shortened to stay inside a species crown outline; children sit at golden-angle-like 2.4 rad. [`trees.py:137`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/trees.py#L137)

- Solves: A small rule set gives species habit and individuals without scans.
- Check: Grow 8 seeds and overlay silhouettes; no two equal, no limb outside the crown envelope.

### Repeat control: deal individuals on a lattice and measure nearest twins

Count as twins two things of the same individual turned within 12 degrees and sized within 10 % (compare |log ratio|). Report the nearest such pair per kind within 150 m. To prevent them, give grid cells a number ((ix + iy*q) mod n)*g mod n with q chosen so equal numbers lie about sqrt(n) cells apart and g about 0.618 n, and derive individual, turn and size from it. [`scatter.py:2874`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/scatter.py#L2874)

- Solves: A viewer catches two equal trees side by side at once; random choice produces them often.
- Check: Run on instance transforms; random placement gives near twins at a few metres.

### Wear masks from a bevel node and two ambient occlusion probes

In Cycles: Edge = 5*(1 - dot(BevelNormal, TrueNormal)) with bevel radius = wear reach, suppressed where cavity is high (inner corners are never rubbed). Cavity = 2*(1-AO) over a reach, ignored where a 0.3 mm AO probe shows a label or tape merely lying on the surface. Both nodes are switched off for diffuse and deep rays so they add no noise. Edge wear threshold = 1.6 - 1.45*amount, plus two noises; paint shows a primer rim before bare metal, and the bevel normal rounds the worn edge. [`wear.py:331`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/fitout/wear.py#L331)

- Solves: Curvature wear without baking, correct on convex edges only.
- Check: Show Edge and Cavity as emission on a box with a recess and a stuck label.

### Big wear materials render black in Cycles without an error

Cycles compiles a material into a stack of 255 values. When it does not fit it logs 'out of SVM stack space' and renders the material black. What counts is values alive at once, not node count. Keep few scratch or mark groups per material (the author: at most 2 of its own) and test with a tiny render or the log before saving. [`wear.py:350`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/fitout/wear.py#L350)

- Solves: Agents stack procedural effects until surfaces go black with no failure.
- Check: Grep the render log for 'out of SVM stack space' and assert on it.

### Blind line-up with all-photo controls, and a fixed form for 'tells'

Show four square crops saved identically: three photos and one render, or four photos as a control; the judge picks one or 'none'. Report the pick rate beside the false pick rate. Separately show the render labelled beside three photos and ask for at most five tells: place, object, visible property (never 'looks artificial'), which photo shows it right and where, and kind (surface, wear, density, geometry, light, lens, motion). [`TELLS.md:32`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/judge/TELLS.md#L32)

- Solves: Gives a rate that can be compared between versions and notes a builder can act on.
- Check: A judge that picks often in four-photo controls is not reliable.

### Checklists per kind of close-up element

Crop the risky element at delivery size and ask fixed items. Hand: every digit nameable; thumb shorter, thicker, from a fleshy base with a web; nails only on the back; joints bend one way; pads press; placement readable. Contact: no gap, no crossing, soft gives, contact shadow, support, holds through frames. Reflection: reads as reflection, stays in the surface, dimmer and tinted, right way round, moves with source and camera, source exists. [`hand.json:20`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/judge/close/hand.json#L20)

- Solves: A whole-frame review misses bad hands, contacts and reflections.
- Check: Run on a known-bad crop (missing thumb web, floating cup); the item must fail.

### Read the plan cold, on a box animatic, before building

Make pictures from the shot list only: named boxes, three camera positions per shot and a top view, and each cut side by side. A reader who never saw the brief retells the film and lists what cannot be told, events with no visible cause, things unprepared or never paid off, cuts that are too alike or swap sides, and static stretches, with at most five changes. It is advice and blocks nothing. [`COLDREAD.md:21`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/judge/COLDREAD.md#L21)

- Solves: The maker knows the intent and cannot see what the picture does not say.
- Check: Compare the retelling with the intent; each mismatch is a picture that must say more.

### Declare every reading that only runs one way

Each shot lists things like a clock, counter or liquid level as {run, from, to}; a script checks across shots that none goes backwards (with slack and named resets), and the editor's cut is refused if it plays a later reading first. The shot module imports the same literal it declares. [`READINGS.md:7`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/READINGS.md#L7)

- Solves: Separate agents build shots; clocks and levels jump on cuts.
- Check: Reorder two shots: the script must name both and their values.

### Film QC: find pops, steps and periodic steps by tile statistics

Per tile compare each frame with the tile's own spread over the shot and with its local running median. Pop (1-2 frames out and back): z>=8, 4x local, 2 codes, return >=0.5, 3 touching tiles. Step that stays: z>=10, 6x local, 4 codes. Periodic steps: 4 events, weaker thresholds. A change is read as motion if the pattern changes by over half the level change or the same change shows next door a frame apart. Black: 99.9 % under code 8. Repeat: under 2 % of the usual change. [`qc.py:64`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/qc/qc.py#L64)

- Solves: Finds key pops, mixed renders and baked-grid stutter that nobody sees in stills.
- Check: Inject a one-frame light off and a level step; both must be listed with place.

### Contact and clearance declared in the contract, measured on every merge

The lead lists relations {a, b, window or event, kind: touch|clear|slide, gap_mm, depth_mm, source}. After each assembly, changed parts and neighbours (sorted bounding-box sweep) are measured; an old overlap may stay at its old depth, a new or deeper crossing is a finding; a slide follows one vertex pair in the frame of b. Unmeasurable counts as 'unobserved', not pass. [`compose_scan.py:203`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/compose_scan.py#L203)

- Solves: Parallel builders break each other's joints; tolerances must come from a source, not from the candidate.
- Check: Move one part 2 mm in a test scene and expect a lost_contact or deeper_crossing row.

### Wetness is never uniform, and a wet paving is a broken mirror

wetness = amount + 1.6u(noise 0.35/m - 0.5) + 0.8u(noise 3.1/m - 0.5), u = 0.35; add 0.6c(pit - 0.5), 0.35 x hold (ruts, silt); multiply by 1 - 0.35(1 - up) and by clamp(4nz + 1.2) so undersides stay dry; splash near the ground; wheel bands add near^2 x 0.3. In pits, water stands where (pit - (1 - fill))/0.12 + 0.5 > 0, gated by smoothstep(0, 0.15, fill) so dry pits hold none; stone heads stay dull until flooded. No film on faces steeper than 9 to 17 degrees (true normal z 0.988 to 0.956). [`wet.py:3423`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/wet.py#L3423)

- Solves: A mesh step one cell wide mirrors the sky as a white line; a uniform film hides the texture.
- Check: Look at a wet kerb or patch edge at grazing angle: no white rim; pits shine, stone heads do not.

### Rain rings sized from the drop distribution

Drops per m3 above d mm: 8000/L x exp(-L d), L = 4.1 R^-0.21. Fall speed 9.65 - 10.3 exp(-0.6 d) m/s, never below 0.3. On a pond use two ring classes: small (1-2 mm): life 0.28 s, wavelength 10 mm, crest 0.25 mm, 2 layers; big (2 mm up): life 0.85 s, wavelength 20 mm, crest 1 mm, 4 layers. Each layer is a Voronoi with cell = sqrt(layers/(rate x life)), one ring per cell and period, reach 0.42 cell; height falls as sqrt(wavelength/radius). Fade rings out on water thinner than 1 to 3 mm. Heights are the author's estimates. [`wet.py:3682`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/wet.py#L3682)

- Solves: Ring ripples at invented density and size look like a shader demo; rings sloping under 1/50 vanish in the render.
- Check: At 8 mm/h about 1,200 rings per m2 per second, about 100 of them big.

### Rain in the air: near drops in a wrapping box, streak sticks, far sheets

Near drops live in a box of half side 6 m that follows the camera (position wrapped), at most 60,000; the smallest drop is 1 mm; if the box holds more drops over 1 mm, add ln(n/max)/L to it. Each is a stick as long as its motion relative to the camera over the shutter time, with transparency = 1 - the share of the streak the drop fills, lit 0.35 translucent/diffuse. Far rain is 5 emissive sheets out to 450 m using the horizon sky colour (mean of the panorama rows 52-70 %). Nothing that decides a drop may be read at sub-frame time, or drops dash through shelters. [`wet.py:4220`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/wet.py#L4220)

- Solves: Particle rain costs grow with path length and nearly vanishes, or looks like confetti, under motion blur.
- Check: Drive the camera at 25 m/s: rain comes almost level at the lens; count stays constant.

### Paving as a layered history in (s, d) with seeded features

Give the ground two attributes: s metres along, d metres from the centre line. History is a list of features in fixed order: cracks, patches, seams, paint, marks, deposits, edges. Each rule is seeded (seed, layer salt) and accepts hand-placed items. Features are drawn into 2 cm maps over (s, d); the material adds detail below that with noise; the same feature list feeds the loose-object scatter and the physics ground. Paint moves under patches when patches are newer. [`paving.py:31`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L31)

- Solves: Noise-mask wear has no cause or order; a car's wheels, the picture and the props disagree.
- Check: Turn one layer off: only its marks go; patches sit over the cracks they repair.

### Crack families, each with its cause and numbers

Longitudinal in wheel tracks: lengths lognormal median 9 m, 40 % branch off at 0.5-1.2 rad. Cross cracks: spacing 0.6-1.4 x 15 m, 55 % full width. Edge crescents: 2-8 m long, 0.2-0.5 m inside, shaped sin^0.6. Alligator: patches median 2.5 m, 0.5-0.95 m wide, cell 8-16 cm. Block: 1.1-2.6 m rectangles never square. Width lognormal median 4 mm, clamped 1.5-16. A crack wanders amp at 2.2 m + 0.35 amp at 0.35 m + 0.2 amp per point (4 cm step). [`paving.py:207`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L207)

- Solves: Random Voronoi cracks everywhere read as dried mud.
- Check: Cracks lie where the load or the cold puts them: tracks, edges, joints, across.

### Store a vector to the nearest line, not the distance

For thin lines in a coarse map (cracks in 2 cm cells) store the vector from the cell centre to the nearest point of the line, plus the line's half width. Across the line the vector changes sign, so bilinear filtering still finds zero. The shader takes its length, warps the lookup with 12 mm and 3 mm noise, and cuts at the half width with a 1.2 mm ramp. [`paving.py:255`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L255)

- Solves: A filtered distance map never reaches zero between two texels, so thin cracks break into dots.
- Check: A 2 mm crack on a 20 mm map stays continuous at close range.

### Close-up window: subdivide only where the camera is, pin the borders

Mark faces inside the camera window, subdivide them at render time by levels = ceil(log2(face width/target) - 0.25), at most 6. A point may move only if all its faces are divided and it is not on the mesh border, so no gap opens. Refuse before changing anything above 8 million faces (about 2.2-2.7 KB of memory per face, 20 GB) and print the window length that would fit. Below 3 mm leave relief to shading; far away fade fine relief by 85 % into roughness. [`paving.py:2979`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L2979)

- Solves: Fine displacement over a whole road runs out of memory; naive windows crack.
- Check: No slits at window edges; face count printed and under budget.

### Compute low sun colour from three scale heights

Integrate along the sun ray over a spherical Earth: air density exp(-h/8000), dust exp(-h/1500), ozone exp(-((h-22000)/6000)^2), 1200 steps to 120 km. Optical depth per R,G,B = (0.0411, 0.0973, 0.2428) x air/8000 + 0.03 x turbidity x (0.759, 1.0, 1.337) x dust/1500 + (0.012, 0.030, 0.002) x ozone x column/10630. Lamp colour = exp(-tau), normalised so that a white card facing the overhead sun at sea level reads 1.0. [`sky.py:360`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/sky.py#L360)

- Solves: Hand-picked sunset colours do not match the sky model, so ground and sky disagree.
- Check: Sun at 90, 10, 2 degrees: strength falls and turns orange without hand tuning.

### One brightness unit for sun and sky (Blender Nishita)

Measured: sun lamp strength 3.14159 makes a white card facing it read 1.0; the Nishita world needs strength 0.02415 to match its own sun. Sky fills the shade at about 7 % of sun. For dusk or night, choose what a white card facing up should read (dusk 0.12, night 0.03, storm 0.18) and scale the sky by level/measured_card instead of guessing strengths. [`sky.py:67`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/sky.py#L67)

- Solves: Agents tune exposure and light strengths in circles.
- Check: Render a white card: the pixel equals the asked value in linear.

### Grip acceptance: contact error, penetration, pad patch

For each fitted grip print contact error (accept under 0.3 mm), skin inside the object beyond the press, smallest pad patch (at least 30 mm2 on a plane), thumb opening 10-50 degrees. Pads sink 1.5 mm, then the skin is flattened onto the surface after the motion is keyed. Grips are fitted against simple solids (cylinder, sphere, plane, box); choose pinch, tripod, power, flat, point or rest by the object. [`README.md:75`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/README.md#L75)

- Solves: Fingers that float or pass through, or touch with a nail edge.
- Check: Print the line per grip and assert the limits.

### Skin relief and colour that stop the mannequin look

Bake height, colour and mask from the joint positions. Tendons +0.24 mm, gaussian 2.6 mm; veins +0.30 mm, 1.5 mm; knuckle folds 1.9 mm apart with uneven length, only on the back (back^3; full rings read as wood grain); palm creases -0.32 to -0.38 mm; nail plate from 0.44 of the last bone, ending 0.10 short of the tip. Colour: red at knuckles and tips, palm paler by more for dark skin (k=(0.62-lum)/0.4), folds x0.78, fine mottling +-4.5 %. [`skin.py:294`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/skin.py#L294)

- Solves: A correct skeleton with smooth even skin reads as plastic.
- Check: Close crop at film resolution from back and table-height views.

### Grip fitting as staged least squares with multi-starts

Unknowns: joint angles plus a small hand move (8 cm, 0.9 rad). Residuals scaled 0.5 mm for contacts, 0.3 mm for penetration: pads at press depth, pad normal against surface normal, thumb opposing fingers, thumb opening limits, stiffness toward the named pose; finger spread held within 8 deg. Contacts use a soft minimum (0.4 mm) while closing, then the lowest vertex is fixed and solved again. Touch at 0.5 mm first, then press to 1.5 mm. Restart from wrist turns 0, +-18, +-36, +-54 deg and seeded pose noise (9 deg) until error &lt; 0.2 mm. Moving objects: contacts ride the object, each frame starts from the last. [`hand.py:861`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/hand.py#L861)

- Solves: Hand-keyed grips float or pierce; one solve gets stuck.
- Check: Printed contact error, depth and pad patch per grip and the worst frame of follow.

### Prop settling: enlarge small things, lift overlaps first

The rigid body solver is poor below 10 cm and throws intersecting boxes apart. Simulate scaled by k = clamp(0.25/median size, 1, 50) and scale back; first lift objects from lowest up until boxes clear (gap 4 mm); 20 substeps, 30 iterations, 120 frames; then fix transforms and remove physics. Report how much still moves; put back anything that left (0.5 m under the floor). [`sim.py:286`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/sim.py#L286)

- Solves: Heaps explode or small props fall through tables.
- Check: Log says flew-off 0 and residual motion near 0 mm.

### Prove a volume or effect shows: render with and without it, twice each

Render at about 256 wide, 8 samples, two seeds, with and without the effect's objects. A 4x4 tile counts if both pairs change in the same sign by more than max(0.04, seed noise) in one channel; keep only clusters of three or more touching tiles. Mute hide_render animation while hiding and verify it hid. [`visibility.py:50`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/medium/visibility.py#L50)

- Solves: Object-ID passes cannot tell whether smoke or haze is visible, and noise fakes a change.
- Check: An effect behind the camera scores zero tiles.

### Close fingers until contact, then search the thumb

From an open pose each digit moves toward a closed pose in 0.02 steps; bisect the first penetration and freeze joints up to the one that touched, then carry on with the rest. If the thumb ends in air, grid its 4 joint angles (10x10x6x6), reject collisions, score distance of pad to object plus closeness to an opposed pose. The wrist placement is chosen first by scanning roll every 15 deg then 3 deg for the easiest arm (flex/55)^2+((dev-5)/22)^2+(turn/75)^2. [`body.py:968`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/operate/body.py#L968)

- Solves: A cheap deterministic grip with no optimiser; wrists stay natural.
- Check: No segment inside the object; arm joint limits reported in words when unreachable.

### Close-up skin material and pressing flat

Principled random-walk skin, weight 1.0 (nail 0.55), radius (1, 0.35, 0.18), scale 2.6 mm, IOR 1.4; roughness 0.40 + pores, nail 0.17 with coat 0.6. Pores: two 3D Voronoi edge sets (2600 and 1100 per m) on a rest-position attribute, 0.06 mm, so pose and scale do not move them. Where a pad presses, a Shrinkwrap (outside, nearest point) after subdivision, limited to vertices within 3 mm of the thing in any frame. [`build.py:153`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/build.py#L153)

- Solves: Plastic skin; fingertips passing into the held thing.
- Check: Close crop: pads lie flat, no skin elsewhere snaps to edges.

### One owner per file, collection and name prefix

Each builder writes one module (region_&lt;id>.py, helpers with the same stem). All its objects go in a collection &lt;ID> and start with &lt;ID>_. Positions come from constants in base.py. Only that module is collected, so edits to base, build or other packages are dropped by construction. [`BUILDER.md:35`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/BUILDER.md#L35)

- Solves: Parallel agents cannot overwrite each other, and any object can be traced to its owner.
- Check: A script lists objects whose prefix does not match their collection; the hand over copies only the owned files.

### Integrator: make it load and stop clashes, never tidy

A separate session after the builders edits their modules only to make them load, and cuts a failing part out instead of rewriting it. Cross-package fixes go in finish.py, which looks objects up by name and skips missing ones. It removes or moves a thing only if it intersects, floats or blocks a camera, because disorder is deliberate. It times a frame and hands on, per package, what is weak as seen through the cameras. [`INTEG.md:29`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/INTEG.md#L29)

- Solves: An integrator with a free hand removes the variety the builders were asked to add.
- Check: Diff object transforms before and after: each changed one has an intersection, float or occlusion reason.

### Whole-set passes find things by property and must survive change

Material and motion passes run while builders still edit, so each is one apply() function over whatever is there. It finds by name pattern, collection or property, never exact lists; each kind of surface or motion sits in its own try; it prints how many objects each reached and what it did not recognise. The material pass may not move or reshape anything and may add about 15 % render time; motion about 10 %, and leaves already animated objects and cameras alone. A pass is used only if the set with it beats the set without it blind. [`SURFACE.md:45`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/SURFACE.md#L45)

- Solves: One agent can unify materials or add secondary motion without locking the others.
- Check: Run with and without the pass (a --no-surface switch), compare frame time and pictures.

### Lamp names let a lighting agent work on an unfinished set

Builders name every light &lt;ID>_LAMP_... and every emitting material &lt;ID>_EMIT_.... The lighting function finds them by these names each time it runs, never counts on a lamp existing, and has a default by package and kind for lamps it has never seen. Lighting never moves cameras or set objects. Lamps of one kind are spread by plus or minus 300 K and plus or minus one third in strength with a fixed seed. [`LIGHT.md:25`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/LIGHT.md#L25)

- Solves: Lighting can run at the same time as modelling, and late lamps still behave.
- Check: Add a new _LAMP_ light after the look is written; it gets the default.

### A revision note unlocks by name, never by its wording

A revision holds camera, motion blur, aperture and focus unless the note carries an unlock line naming them. "Walk towards the camera" then moves the figure only. The director of a revision is told to write one or two changes a shot, say what is wrong as seen, what must be there, and what must stay; shots without a note are not touched or rendered again. A second way can be written as a fallback that runs only if no version of the first was kept. [`REVISE.md:54`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/REVISE.md#L54)

- Solves: Free text notes are read too widely and change what the client never asked for.
- Check: Measure the protected values of both versions after the session.

### Sound track checks with thresholds

Length may differ from picture by 1 frame. Silent: peak under -70 dBFS. Clipping: 3 or more samples in a row at 0.999 or more. Dropout: 10 ms windows 20 dB under the running median of about a second each side, lasting 30 to 1000 ms. Level jump: 100 ms medians differ by at least 12 dB and 6 robust sigmas, with 60 % of it between two neighbouring windows; within 2 frames of a cut it is named as a hard join. [`qc.py:101`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/qc/qc.py#L101)

- Solves: An agent cannot listen; these catch the usual mix faults.
- Check: Insert a 50 ms gap and a 15 dB step into a copy and run the check.

### A model can judge sound from annotated spectrograms

Each track and the mix is drawn as a spectrogram (20 Hz to 20 kHz, log) with event ticks, red ticks where an event has no sound, the pitch predicted from scene data as dotted lines, loudness and left-right panels, and a real recording on the same scale. The judge answers seven questions: every event on time and side, followers on their line, loops, hits with a tail, depth, balance, clipping or pumping; then up to six repair lines naming track and change. [`SOUNDJ.md:1`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/judge/SOUNDJ.md#L1)

- Solves: Gives an agent a way to review audio it cannot hear.
- Check: Shift one event by 0.5 s or loop the bed; the judge should name it. Not measured here.

### Read the encoded master back, and measure peaks as float

After encoding, the file is read back and the stage fails unless: picture count, a sound stream, exactly 2000 sample pairs per picture (48 kHz at 24 fps), range, matrix, primaries and transfer tags, size, first picture at 0, decodes, and not silent if the source was not. A 16-bit read-back shows an over-full-scale peak as 0.0, so peaks are decoded as float. Repair lowers the track by the excess plus 0.1 dB, at most 2 tries and 3 dB in all, and keeps a new encode only if its peak is lower, since an encoder can answer a lower track with a higher peak. [`FILM.md:138`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/docs/FILM.md#L138)

- Solves: Delivery faults that no frame check sees.
- Check: Encode a full-scale square burst and confirm the float reading exceeds 0 dBFS.

### ffmpeg YUV to RGB reads about one code dark

Measuring frames from a video with default scaling reads it about one 8-bit code darker than it is (author measured -0.9, -1.5, -0.8 in R, G, B). Adding scale flags area+accurate_rnd+full_chroma_int gives 0.1, 0.0, 0.2. [`qc_media.py:175`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/qc/qc_media.py#L175)

- Solves: False brightness differences when a check compares a video with its source frames.
- Check: Encode a flat grey, decode both ways, compare means.

### Pin only the few moments an editor must not lose

The planner declares 3 to 8 named moments: scene, frame, optional bar and beat, slack 1 frame, frames around it with no cut, and material that must not be seen before it. A hard pin that the cut loses, repeats, moves or anticipates makes the edit invalid; a soft one may move only with a written reason. A second editor is told why the first failed; if both fail, plain scene order is used. [`FILM.md:50`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/docs/FILM.md#L50)

- Solves: An editing agent reorders or trims away the reveal without noticing.
- Check: Cut a held moment in the edit list; the checker must reject it.

### Freeze the list of sources before editing

Extra handle frames arrive late, so the driver waits a bounded time, fixes the count per shot, and ignores later ones. Every list of sources is saved under its fingerprint with per-frame hashes. An old edit is kept only if the same shots are there in the same order, every frame it uses has the same hash and every range fits; otherwise it is moved aside and redone. A film already cut stops and names scene, shot, field and both values. [`editsafe.py:459`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/filmwork/editsafe.py#L459)

- Solves: An edit made on frames that later change is silently wrong after a restart or re-render.
- Check: Change one used frame and one unused frame; only the first invalidates the edit.

### What must match between teams goes in numbers or shared functions

Teams that cannot see each other get three things from the planner: a bible, their scene text and shared.py. The bible fixes hour, sun azimuth and elevation, wetness, five to eight named sRGB colours, lamp kelvin and exact sizes of recurring things; each recurring thing is also a function, tested by a render, that changes nothing on import. Each cut is described by what both frames share. [`SHOWRUNNER.md:56`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/SHOWRUNNER.md#L56)

- Solves: Whatever is left open comes out different in every scene.
- Check: Build the same recurring object in two scenes and compare bounds and materials.

### Identical pictures are a tie without asking a judge

Before a pair goes to judges the difference is measured: mean under 0.10 and peak at most 2 (luma-weighted, 0 to 255) means tie, recorded as identical and not counted as a seat that chose. A contest of only such seats keeps the first candidate. [`SCENE.md:569`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L569)

- Solves: Saves calls and removes coin-flip winners between equal images.
- Check: Send the same render twice: no call is made and the record says identical.

### Hidden control twins measure how often a judge invents a difference

About one pair seat in twenty (control_share 0.05, chosen by seat name so restarts agree) gets a twin with the same picture on both sides. Its answer goes to a separate log that no decision reads, and gives per model how often it picks a side and which. In package votes the control is compulsory: if a family does not answer tie on it, the holder stays. [`SCENE.md:605`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L605)

- Solves: Gives a live false-preference rate without a separate calibration run.
- Check: Read the controls log: the share of non-tie answers per model and the left or right bias.

### A judge with no tools, pictures inline, and a receipt

The judge gets all pictures in its only message, each under its name, with tools disabled. A receipt stores name, hash and size of every picture sent. The ballot counts only if the receipt lists exactly the question's pictures, the session had no tool, and the answer matches the result line. Pictures over 1920 px or 3.5 MB are shrunk, all of one question the same way. [`SCENE.md:556`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L556)

- Solves: A judge cannot vote without having seen the pictures, or read other files.
- Check: Drop one picture from the message: the ballot is refused.

### One human go-ahead before the render farm, tied to what was shown

With farm_hold, the run stops once before the full render and prints the low-resolution reel, frame count and GPU hours from timed frames (example: 960 frames, about 10.7 GPU hours, 40 s a frame). The go-ahead is bound to digests of versions, files, proofs and reels; a new winner or changed reel asks again. A stop is exit code 2 with blocked.json holding reason and resume commands, separate from failure (1). [`SCENE.md:518`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L518)

- Solves: Spending is approved on the thing actually rendered.
- Check: Change a shot after approval: it must ask again.

### Three knobs make one species fit its place: crowding, light side, health

In the spruce rules, crowding 0..1 moves the crown base from 0.08H to 0.62H, narrows the crown (R x (1-0.35cr) for spruce), thins the trunk (slenderness H/(2r0) 55 to 95) and keeps dead whorls low down. light_from lengthens branches on the open side by 1+0.35*lit*(0.4+cr), keeps lower limbs there and leans the trunk out. health kills low branches first (below 0.6 also the top) and cuts the ends off dead ones. [`trees.py:243`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/trees.py#L243)

- Solves: Edge trees and forest-interior trees look different; one uniform tree shape reads as made.
- Check: Make crowding 0 and 0.9 from one seed: bare trunk and narrow crown in the second.

### Levels of detail by budget, with far cards painted from the tree itself

Budgets are 450,000 / 20,000 / 2,000 triangles, used up to 2 tree heights, 2-7 and beyond. Mid and far replace branches by two crossed flat cards cut to the box of what grows on the branch; the card picture is painted in code by projecting that branch's own twigs and leaves into its straight frame (side and top), back-to-front, older darker. Author reports screen coverage within 4 % for a tree in leaf, bare crowns a quarter denser far off. [`trees.py:40`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/trees.py#L40)

- Solves: Far levels keep the silhouette of the near tree with no render-to-texture step.
- Check: Render the three levels from one camera and compare covered pixel share and mean colour per channel.

### Cycles makes level of detail irrelevant for render time of leaf cut-outs

Measured by the author on one H100: a road through spruce took 49 s all near level, 50 s by distance, 62 s all middle. Time goes into light crossing cut-outs. They recommend adaptive_threshold 0.05 and transparent_max_bounces 16-32; with 8, crowns go black. [`CARD_trees.md:51`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/CARD_trees.md#L51)

- Solves: Agents lower triangle counts and gain nothing in a path tracer.
- Check: Time one frame at each level; inspect crowns for black patches at 8 and 32 transparent bounces.

### Spacing by priority rounds, so zones built apart agree

Each candidate has a radius and a random priority. A point stays when its priority is highest among undecided neighbours closer than the mean of the two radii; losers leave; repeat a fixed number of rounds and drop the rest. A decision depends only on points within 2*rounds*max_radius, so a zone computed with that margin gives the same result as the whole. [`scatter.py:499`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/scatter.py#L499)

- Solves: Several builders (or streamed chunks) fill one forest with no seam and no duplicate.
- Check: Build two halves with margin and the whole; point sets inside each half must be identical.

### How deep a wood must be to hide what is behind it

A level sight line is stopped after 1/(density*stem_width) metres on average, and a share s of lines within -ln(1-s)/(density*width). The author's example: 480 stems per hectare 0.35 m wide stop the mean line at 60 m and 99 % at 275 m. A shallower wood needs a dark backing wall behind the last trunks. [`scatter.py:2892`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/scatter.py#L2892)

- Solves: Sky between trunks gives away a shallow forest; adding more trees near the road does not fix it.
- Check: Compute from density and trunk width, then render a level view and count sky pixels below the crowns.

### Cull scatter to the camera path: size-scaled reach, thinning, ground occlusion, one LOD per shot

A thing counts up to 40 times its size from the path (longer for lenses over 35 mm), is thinned with a smooth curve from half of that, and dropped when a height-grid viewshed says the ground hides it (the hide test is checked on top and both sides). It keeps one level of detail for the whole take. Items are hidden, not deleted, so a new camera can be re-judged. [`scatter.py:1567`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/scatter.py#L1567)

- Solves: Millions of instances fit a budget and nothing pops in the shot.
- Check: Render first, middle and last frame with and without culling; images must match.

### Age from years and care, not from six free sliders

Each effect (fade, scratches, edges, grime, runs, dust) has a rate and a ceiling per care level (kept, working, neglected, abused): amount = ceiling*(1-exp(-years*rate)). Zones multiply by place (0.2 behind a cover, 2 by the door); hand, foot, tool and hinge marks are added by naming where use happens; then add a repair (tape, sealant, odd screw, newer panel). [`wear.py:2213`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/fitout/wear.py#L2213)

- Solves: One uniform age reads as a filter; an agent can set two words instead of guessing amounts.
- Check: years=0 must give the original picture; kept and abused at 10 years must differ in kind, not only strength.

### must_see is judged over the shot, by ID pass, not at one frame

Render a one-sample ID pass and count each package's share of pixels; seen from 0.001 of the frame; panes are looked through. Only for parts missing in the middle frame, look at up to 12 more frames (target windows first). Record at which frames a part was hidden. [`presence.py:17`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/presence.py#L17)

- Solves: A single-frame visibility test fails parts that enter later or passes parts nobody can see.
- Check: Put an object behind a wall only in the middle frame; the check passes and lists that frame.

### Black-frame test that accepts designed darkness

A still is lit if mean > 0.02 and std > 0.01. Otherwise it is 'sparse' and accepted if std > 0.01 and the brightness-weighted mean (std^2+mean^2)/mean >= 0.18. Frames inside passages the plan marks dark are exempt, but at least one still must be lit. [`dark.py:35`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/dark.py#L35)

- Solves: A simple mean threshold rejects titles and candle scenes, or accepts failed renders.
- Check: Test a black frame, a dim even frame and a small bright object on black.

### Track scene points through every frame without rendering

At the middle frame cast 9 rays per cell of a 4x3 grid, keep the nearest hit (and farthest if 1.5x deeper) in object space, then project those points through the camera on every frame. The resulting screen paths feed the shake regularity test and show near against far motion. [`track.py:16`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/track.py#L16)

- Solves: Motion over a whole take is checked in seconds with no GPU.
- Check: Give the camera one sine: all paths report one frequency.

### Probe reach and hold clearance on proxy balls before anyone builds

For each moving end the lead gives chain link lengths, width of the end effector, and balls [x,y,z,r] for holds and obstacles; a script tests reach to every hold and a ball of that width along the straight way between holds. A conflict without a written risk note sends the plan back. [`compose.md:107`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/cards/compose.md#L107)

- Solves: A scripted hand that cannot reach is found hours late, when the set is built around it.
- Check: Put a hold 1 cm out of reach: the probe must refuse the plan.

### Measure data fits separately from validation

Each simulation channel lists fit_sources. A measurement used to drive the motion cannot also validate it; hold-out measurements stay out of the brief and only the scheduler reads them. The proof runs the sim twice, at several step rates, and with a cause removed to see that the difference starts then and there. [`RANK.md:12`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/RANK.md#L12)

- Solves: Agents tune to the reference and then report agreement as proof.
- Check: Remove the input force: only the declared channels change, from the declared time.

### A fix is kept only if it does not buy calm by removing things

A fix session's result is discarded if a rule that passed now fails, visible pieces in the middle frame drop by more than 10 % (in the gate mode), the frame renders slower, or blind judges do not prefer it. Judges are told never to propose removing, hiding, darkening or blurring. [`FIX.md:97`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/FIX.md#L97)

- Solves: Agents satisfy a reviewer by dimming or deleting.
- Check: Count visible IDs of at least 64 px before and after.

### Render-time and file traps for Blender agents

Reported facts: GPU compositor can return black frames with no error (use CPU); with --factory-startup Cycles silently renders on CPU until a device is enabled; an instanced thing must not itself carry instances (100,000 trees x 200 leaf instances: 130 s first frame against 6 s with leaves joined); realizing 10,000 copies of a 10,000-triangle mesh needs 27 GB. [`density.md:11`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/cards/density.md#L11)

- Solves: Silent failures in headless agent runs.
- Check: Assert a rendered frame is not black; print the device list; count nested instancers.

### Repairs and holes: the numbers that make them hand-made

Of repairs per 100 m: 22 % hand-filled round holes 0.35-0.9 m, then 40 % in a wheel track (0.7-1.4 m wide), 23 % along an edge, 15 % half width. Length lognormal median 2.2 m, 0.6-14. Half are 1-4 overlapping blobs of different age with no straight edge; rectangles stand +3 to +10 mm or sink 3 to 12 mm; 35 % get a tar band. Potholes 0.3-0.9 m, 3-8 cm deep, 60 % inside alligator areas, with 25-60 broken stones around. [`paving.py:899`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L899)

- Solves: Uniform rectangles on a random grid look like decals.
- Check: Potholes cluster in failed areas; patches have height, age and overlap.

### Loose things come from the same maps, by rule

Densities per m2: gravel stones 420 (size 6 mm + 11 mm x gravel amount, lognormal 0.45), mud clods 60, leaves 30, needles 140. Along an edge per metre and side: 22 x grass tufts in runs on a 2.5 m wave, 30 x stones stones (both 0.5 by default); verge 110 x grass tufts per m2, evenly; grass grows in cracks 4 mm and wider. Stones are thrown out of wheel tracks (kept where rand > wear); gravel roads need 320 stones/m2 between tracks because a flat picture gives the road away. Stones sink so lift = 0.12 x size. [`paving.py:1630`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/paving.py#L1630)

- Solves: Even scatter over a road shows that no traffic ever passed.
- Check: Tracks are clean, edges and centre carry debris.

### Sky traps: dark below the horizon, noisy sun disc, stars that flicker

The Nishita texture is dark below the horizon: clamp the lookup direction z to 0.004 or more so far ground fades into the right colour. Show the sun disc only to camera rays and light with a lamp. Show stars only to camera and glossy rays. Size star discs in pixels of the shot's lens (radius = 1.3 px x fov/width); keep the fraction of cells on at keep x 2.1e-4/theta so density holds. [`sky.py:444`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/sky.py#L444)

- Solves: Grey band at the far horizon, fireflies, shimmering stars.
- Check: Night frame with and without stars has equal noise on the ground.

### Contact lock: damped least squares, error read back from the scene

Every frame solve a small Jacobian over the chain: w = J^T (J J^T + 1e-3 trace/3 I)^-1 error, cap each link turn at 0.35 rad, apply from the body outward, iterate; key with quaternion sign continuity. Then re-evaluate the finished animation and report the largest distance. Above 1 mm shows in close-up and usually means the target is out of reach. [`contact.py:104`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/closeup/contact.py#L104)

- Solves: Solver-reported success differs from what the scene evaluates.
- Check: Re-read positions after baking.

### Close the far side of a forest with torn dark walls

Behind the last readable trunks place 3 rows of walls on a 10 m grid, inset one cell and 2 cells apart, 0.55 of median tree height, following the ground. Stem streaks about 2 m apart, tops torn by noise from 0.7 height, near walls holed and lighter, far wall solid and darkest (0.2 x tone). No wall within 25 m of a camera path or for cameras above twice wall height. A few thousand faces. [`scatter.py:3005`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/scatter.py#L3005)

- Solves: A wood needs hundreds of metres of real trees before sky stops showing between trunks.
- Check: From the path no sky pixels between far trunks.

### Judges who see no difference is not a vote for the change

A revision is compared blind with the delivered shot on two questions: where is the request done, and which fits the film better. It is rejected if it breaks a check the old one passed, shows more than 10 % fewer visible pieces in the middle frame (one configuration), changes a held value, or the judges do not find the request done or find it fits the film less. The author is told that doing nothing and saying why is a right result, and that half the request in the same style beats all of it in another. [`REVISE.md:202`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/REVISE.md#L202)

- Solves: Stops change for its own sake and style drift in fix rounds.
- Check: Submit an unchanged shot: it must be rejected as not done.

### Hold all sessions of a kind when they die before the first model step

A pool-wide hold opens on a quota or login message, or when 6 different tasks of a kind in a row end within 10 minutes with no model step. Held tasks keep their clocks and full time, a probe reopens it, and a person's pause is never lifted by a probe. Claude sessions start only if the login lasts longer than their remaining time. Never work around with another account. [`SCENE.md:617`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L617)

- Solves: An expired login or cap otherwise burns every queued task as failed.
- Check: Point sessions at a bad credential: after six, nothing more starts.

### Pick the prompt cache lifetime by the gap between requests

Judges that are one short call write the five-minute cache, billed lower. Authors, editor and research sessions keep the one-hour cache, because a render between two of their requests can take longer than five minutes. The result of each session shows which tier it paid. [`SCENE.md:700`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/SCENE.md#L700)

- Solves: Cost control without changing any answer.
- Check: Read ephemeral_5m and ephemeral_1h input tokens in the usage record.

### Re-render a doubted frame once, and compare pixels

A frame flagged as flash, black or missing with nothing planned is rendered again from the hashed saved file with the worker's exact settings and scripts off. Compare pixels, not files, since a PNG carries render time: mean, max and worst block of a 32 by 18 grid. With a time limit and adaptive sampling a good frame can differ by more than the 0.75 code bound, so use a fixed sample count. [`again.py:16`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/qc/again.py#L16)

- Solves: Tells a one-off render corruption from a scene fault.
- Check: Corrupt one tile of a frame: re-render gives a clean one with a high tile value.

### Cover silent cut parts and match the joins

At a change of ambience the two tracks are crossed over 60 ms centred on the cut, equal power for different sounds and equal gain when nearly the same wave. The film fades in 0.4 s and out 0.6 s only at its ends, and scene tracks must not fade themselves. A part with no sound borrows the neighbour track, repeating its last steady seconds. The record lists level 0.1 s before and after every cut. [`FILM.md:88`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/docs/FILM.md#L88)

- Solves: Holes and pumping at cuts.
- Check: Read the listed steps; find the lowest level near each cut.

### Cut-out mips by premultiplied averaging

Painted sprites are reduced by averaging premultiplied RGBA 2x2 and then dividing by alpha, so thin needles fade instead of vanishing. Straight averaging or threshold sampling loses thin parts when a sprite is painted small. [`trees.py:895`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/trees.py#L895)

- Solves: Sprigs and needles disappear in small cards.
- Check: Paint a needle sprite at 1/8 size: total alpha should stay close to the full-size total.

### Recipe critics ask for numbers; outcome critics leave the method free

The repo has two critic modes: RECIPE (per package: at most three visible faults, at most four instructions each with a number, editable in ten minutes) and OUTCOME (what a viewer must see for the fault to be gone, no means, no quantities). The outcome mode is off by default because its gain is unproven. [`CRITIC.md:78`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/CRITIC.md#L78)

- Solves: Choose deliberately who decides the fix.
- Check: Check the critic JSON: every RECIPE item contains a number; no OUTCOME item does.

## What nobody has read

- checks/closure.py after line 420; checks/qcact.py, pilots.py, owner*.py, compose*.py, versions.py, timejudge.py: budget
- drivers/*.py, lanework/lanerun.py, soundlane.py, simlane.py, lookfarm.py; sched.py: budget; behaviour learned from docs only
- filmwork/revfilm.py, revise.py, deliver.py, master.py, masterpeak.py, beats.py, timeline.py; editsafe.py after 510: budget
- kit/qc/qc.py after line 230, qc_picture.py, temporal.py; kit/reel.py; shotcheck.py rest: budget; picture tests already reported
- docs/CONFIG.md, MAP.md, other harness docs; remaining judge and role texts; nanolize/ core and owner-checks.md: outside this packet or low yield
