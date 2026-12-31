# NVlabs/nanolize

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Working Blender generators and numeric checks under a permissive licence; end-to-end quality is self-reported and marked research preview.

| | |
|---|---|
| Repository | [NVlabs/nanolize](https://github.com/NVlabs/nanolize), commit `7971439b63` |
| Licence | Apache-2.0 (LICENSE and SPDX headers); asset files may differ |
| Verdict | **adopt**: use it |
| Read | under 1 %: 470 of 61000 KB of text, on 2026-12-31 |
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

## What we took from it

### Camera shake: build it from noise and measure that it is not a sine

Take the camera path per frame and subtract a running mean of about 1 s (mirror the ends). Pass only if the strongest frequency of 2 Hz or more holds at most 1/3 of the fast power, the largest self-correlation within 12 frames (after it first turns negative) is at most 0.4, and std/mean of the RMS in quarter-second windows is at least 0.35. Reported: a sine scores 0.86-0.99 / 0.96 / 0.1; hand-written sums of sines 0.2-0.8 / 0.45-0.83 / 0.14. [`tremble.py:59`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/tremble.py#L59)

- Solves: Agents asked for a slight tremble write sums of sines, which viewers read as a machine. A still cannot show it.
- Check: Run it on a sine (must fail) and on low-passed noise with gusts (must pass). Trust it only from about 40 frames.

### Judge a render against a set of real photos, only outside what photos span

Resize both to 960 px long side and compute tone, three-scale contrast, edge width, grain in 8x8 blocks after removing the block plane, saturation, falloff, flat and clean shares. Speak only if a number is beyond all photos by max(3 x widen(n) x (p90-p10), a floor), with widen=(48/n)^1.5 and at least 16 photos; plus one combined test on razor edges, perfect gradients, highlight headroom and colourfulness that fires at a 5 % false rate (needs 19+). An empty result is not a pass. [`photostats.py:140`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/photostats.py#L140)

- Solves: Turns 'looks like a render' into sentences with a place in the frame.
- Check: Leave-one-out on the photos: about 5 % or fewer of real photos may be flagged by the combined rule.

### Recipe for a believable tremble: slow wander, gusty fast part, rare bumps, operator

Slow part: Gaussian noise through two one-pole low-passes (about 0.35-0.8 Hz), which carries most of the size. Fast part: band noise 2-6 Hz under raised-cosine gusts about every 1.6 s, 0.25 of full strength between them. Bumps: damped sine 1.5-2.8 Hz, decay 0.12-0.2 s, about every 3.5 s. Handheld: an operator re-centres by subtracting a low-pass of the path delayed 0.2 s. Size is a share of frame width (handheld slow RMS 0.16 % pitch, 0.13 % yaw), bake at 4 samples per frame on a delta transform. [`tremble.py:48`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/tremble.py#L48)

- Solves: Gives handheld, mounted, chase or vehicle motion that works with any lens and does not destroy the authored move.
- Check: Pass the regularity check of the claim above; pitch and yaw must correlate below 0.5.

### Tree wind from two vertex attributes and 4D noise

The tree generator stores per vertex the branch base (wind_pivot) and (lever = metres out on the branch squared over its length, phase per branch, flutter 0 wood to 1 leaf tip). Offset = trunk lean with rel_height^2 * height * 0.012, plus branch bob noise(t*0.9) * lever * 0.06 (vertical x1.6), plus flutter * (noise at 2.2 t x0.12 + noise at 6 t x0.03). A gust is noise at scale 0.04 sampled at position minus direction*speed*time, gain max(1+(n-0.5)*3.2*gust, 0.15). Instanced trees are tilted about their own foot. [`wind.py:164`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/wind.py#L164)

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

### Cut-out mips by premultiplied averaging

Painted sprites are reduced by averaging premultiplied RGBA 2x2 and then dividing by alpha, so thin needles fade instead of vanishing. Straight averaging or threshold sampling loses thin parts when a sprite is painted small. [`trees.py:895`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/kit/flora/trees.py#L895)

- Solves: Sprigs and needles disappear in small cards.
- Check: Paint a needle sprite at 1/8 size: total alpha should stay close to the full-size total.

### Recipe critics ask for numbers; outcome critics leave the method free

The repo has two critic modes: RECIPE (per package: at most three visible faults, at most four instructions each with a number, editable in ten minutes) and OUTCOME (what a viewer must see for the fault to be gone, no means, no quantities). The outcome mode is off by default because its gain is unproven. [`CRITIC.md:78`](https://github.com/NVlabs/nanolize/blob/7971439b6313599fa9c301d46d97ddc61fea6276/nano-code2video/harness/roles/CRITIC.md#L78)

- Solves: Choose deliberately who decides the fix.
- Check: Check the critic JSON: every RECIPE item contains a number; no OUTCOME item does.

## What nobody has read

- kit/closeup, kit/operate, kit/graphic, kit/people, kit/medium, sim.py, sky.py, wet.py, paving.py, course.py, camlike/lensfilm code: only READMEs or cards read, or not opened; budget went to flora, wear, checks and roles
- flora/under.py, fitout/panels.py and parts.py, most of scatter.py, wear.py materials: cards and key functions only
- filmwork (except editsafe header), lanework, drivers, most of checks (closure, pilots, qcact, owner): scheduling and film assembly; not opened or searched only
- harness tests, pool, node, common, tools: tests and cluster plumbing
- nanolize/strategies and nanolize/skills: not opened; they are not about building scenes (inferred from paths)
