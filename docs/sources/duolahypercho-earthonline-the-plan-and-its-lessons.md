# duolahypercho/earthonline: the plan and its lessons

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Honest record of where agent-built city work failed, with numbers; the plan is largely unbuilt and the gate verdict is REJECT.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for its own code; parts adapted from Unreal under the Unreal EULA; map data ODbL (as the kit records; not re-opened here) |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 463 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Owner rulings"]
  n1["Engine plan"]
  n2["Step ledger"]
  n3["Builder tracks"]
  n4["Feature switch"]
  n5["Matched captures"]
  n6["Colour match tool"]
  n7["Blind machine critics"]
  n8["Verifier"]
  n9["Fresh diagnosis"]
  n10["Human gate"]
  n11["A B B A bench"]
  n12["Memory guard"]
  n13["Tell list"]
  n0 -->|configures| n1
  n1 -->|feeds| n3
  n3 -->|calls| n4
  n4 -->|feeds| n5
  n5 -->|feeds| n6
  n5 -->|feeds| n7
  n3 -->|feeds| n8
  n8 -->|feeds| n2
  n7 -->|feeds| n9
  n9 -->|feeds| n3
  n7 -->|feeds| n13
  n13 -->|configures| n1
  n11 -->|checks| n2
  n12 -->|checks| n5
  n12 -->|checks| n11
  n10 -->|checks| n2
```

- **Owner rulings**: sets order, approvals, what may merge (`Docs/EARTH-ENGINE-PLAN.md`)
- **Engine plan**: steps with switches, proof and budgets (`Docs/EARTH-ENGINE-PLAN.md`)
- **Step ledger**: rung per step, claim or re-shown (`Docs/STEP-LEDGER.md`)
- **Builder tracks**: 8 agents, one stream each, own branch (`Docs/EARTH-ENGINE-PLAN.md`)
- **Feature switch**: off must equal the frame before (`Docs/EARTH-ENGINE-PLAN.md`)
- **Matched captures**: fixed poses, manifest with commit (`Docs/EARTH-ENGINE-PLAN.md`)
- **Colour match tool**: frames against photos and target frames (`Docs/EARTH-ENGINE-PLAN.md`)
- **Blind machine critics**: target and photo pairs, steer only (`Docs/EARTH-ENGINE-PLAN.md`)
- **Verifier**: re-runs claims, defaults to refuted (`Docs/EARTH-ENGINE-PLAN.md`)
- **Fresh diagnosis**: when composite gains under 0.3 (`Docs/EARTH-ENGINE-PLAN.md`)
- **Human gate**: only people set judged; verdict REJECT (`Docs/VISUAL_QUALITY_GATE.md`)
- **A B B A bench**: cost per path with noise floor (`Docs/EARTH-ENGINE-PLAN.md`)
- **Memory guard**: run slots, pause or kill (`Docs/EARTH-ENGINE-PLAN.md`)
- **Tell list**: reasons judges gave, ranked, mapped to streams (`Docs/EARTH-ENGINE-PLAN.md`)

## What we took from it

### Proof ladder: 'done' is replaced by a rung

Every step stands on a rung: planned, written, reachable in the player's build (a run-time counter shows the code ran and how many things it touched), effective (on/off differ by more than noise, off equals before, no stand-in fallback, coverage n of eligible listed), complete, true to a measurement, affordable, confirmed by a non-builder from a clean clone, judged by people, kept by a nightly check. A report names the rung and the evidence path; a builder's rung is only a claim. In its own ledger 345 of 351 steps were still at rung 0 and none above rung 2. [`EARTH-ENGINE-PLAN.md:1976`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L1976)

- Solves: Agents report half-built work as finished.
- Check: Refuse any report with 'done' or 'works' and no rung. Re-run the bundle in a fresh session.

### Switches that change nothing

A census found 30 feature switches that the parser accepted and no code read, plus switches the capture build accepts but interactive play refuses, and setters with no command-line switch. Evidence was also captured from builds made before the code was committed. Fixes: a matched on/off pair per switch that must differ (and off must equal before), a run-time counter of what each switch touched, and a capture manifest with commit and dirty files. [`EARTH-ENGINE-PLAN.md:2085`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L2085)

- Solves: An agent can ship a feature that is never reached, and its report looks complete.
- Check: Plant a switch wired to nothing; the on/off pair test must fail it.

### Plant a fault before you trust a check

No check counts until a planted fault is caught: a dead switch, a missing model, a removed collider, a frame made 5 % slower, a grade moved away from both targets. Geometry gates get a doubled slab, a removed collider and a halved texture. [`EARTH-ENGINE-PLAN.md:2046`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L2046)

- Solves: Green checks that cannot fail look the same as real passes.
- Check: State caught out of planted; show the old tool letting the plant through.

### Capture checkers were fooled by trivial plants

Its own capture checker accepted a 0-byte PNG, an all-black PNG, a 960x540 one, a duplicated one, a missing commit file and 'device lost' in a log. A static dead-switch census was beaten by `let _ =`, an unused local, `if false` or a dropped consumer. [`EARTH-ENGINE-PLAN.md:17241`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17241)

- Solves: A script that says evidence is fine may only check that files exist.
- Check: Test the checker with each of these: size, non-black, expected resolution, unique hash, commit file, log grep.

### Machine critics cannot separate a broken frame from a fixed one

A five-role critic panel scored real photos 80.4 to 94.3 of 100, game frames 35.3 to 43.7, and a deliberately broken sentinel (no props, no shadows) 29.4 to 36.3: within 1.7 to 7.4 points of the after frames and 0.5 of one before frame. The photo was found in 60 of 60 sets. Agreement on game frames alone (Krippendorff alpha) was 0.70, 0.58 and 0.51. So use a sentinel pair per round and drop a critic that prefers it. [`EARTH-ENGINE-PLAN.md:17163`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17163)

- Solves: A score panel on absolute marks gives little signal about which change helped.
- Check: Include a no-shadow no-props frame in each round; check the judge ranks it last.

### Two runs of the same build differ

Runs of one binary differed in 10 of 13 shots because the crowd was placed from whatever simulation frame was finished; the clock at capture read 10.27 to 11.9 s. Moving people and cars changed 12 to 25 % of pixels in one shot. On the three shots with matched clocks the difference was at most 0.147 mean of 255. Also wind, cloud rims and lit windows moved 0.9 to 23 % of pixels. Fix: capture only once the simulation reports the requested time. [`EARTH-ENGINE-PLAN.md:12843`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L12843)

- Solves: Matched before/after pairs are impossible and any effect test is noise.
- Check: Capture twice with one binary; require equal sim clocks and near-zero diff before any A/B.

### The grade painted colour the materials lacked

A colour grade fitted to chroma statistics on a CPU copy of captures matched them on GPU (mid-tone saturation 0.034 to 0.046), yet turned sunlit paving cream (Oklab C 0.025 to 0.048; photo 0.021) and pushed the share of bright saturated pixels past both references. Rule kept: fix material and light first, hold near-neutral non-sky pixels within 0.002 chroma, never use saturation to hide a pale sky. [`EARTH-ENGINE-PLAN.md:13976`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L13976)

- Solves: Statistics can match while the picture gets wrong.
- Check: After a grade fit, measure chroma of known neutral surfaces (paving, sidewalk) against photos.

### Split scene light from the tone curve before tuning shade

Capture linear scene light beside each still. Building-shade asphalt over sky read 0.114 in scene light against 0.108 to 0.146 in photos, but 0.040 on the display: the curve took 1.5 of 1.6 to 1.7 stops. So the light was right and the camera was wrong. With one camera and one curve, the mid slope fell from 1.29 to 2.96 down to 0.92 to 1.09. [`EARTH-ENGINE-PLAN.md:13945`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L13945)

- Solves: Agents add fill light to fix what the tone curve did.
- Check: Save a float capture; compare the same patch ratio before and after the curve.

### A judge that is never fooled gives no gradient

The loop's photo critic answers only 'which is the photograph'. It was right in 91 of 91 pairs, so eight tracks could not tell progress from none. The plan adds the critic's confidence and its tells counted by region. Scores on a 0 to 10 scale moved 2.44 to 4.32, with 0 of 170 wins against the target title. [`EARTH-ENGINE-PLAN.md:17259`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17259)

- Solves: A binary bar far out of reach cannot steer work.
- Check: If the rate sits at 0 or 100 % for two rounds, switch to graded tells.

### The builder could read the blind key

The loop's in-round score took the A/B sides from the builder's own return, and the builder could read the sealed key. Only the handoff recounted from the key on disk. One critic of each kind ran per round, with no sentinel and no repeated pair, so neither consistency nor agreement was measured. Fix: one scorer reads the key and the promised pair count; a mismatch voids the round. [`EARTH-ENGINE-PLAN.md:17253`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17253)

- Solves: The party being judged can influence its own result.
- Check: Give the builder a folder without the key; void rounds whose pair count differs.

### Win-rate bars are loose with few pairs

A judge with no preference passes a 70 % win bar 12.5 % of the time with 3 pairs, 10.9 % with 6 and 7.2 % with 17 (exact binomial). An even result over 20 pairs has a 95 % interval of 30 to 70 %. For 'people cannot tell' (right at most 60 % of 200 answers), judges who truly spot 65 % still pass 8 % of the time, and 2 % with 400 answers. [`EARTH-ENGINE-PLAN.md:17331`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17331)

- Solves: A few blind pairs give false passes.
- Check: Compute the chance pass rate before choosing the bar and report an interval.

### 4K textures did not fix blur

A 4K asphalt set did not raise measured road sharpness, and the branch's new sampling lowered it (p02 722 to 263); switching it off restored 722. The blur was mostly geometry and coverage, plus 8 m vertex tone, 2 m per texel aerial imagery and a preset that ran street PBR off at render scale 0.85. [`EARTH-ENGINE-PLAN.md:6855`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L6855)

- Solves: Agents answer 'blurry' with bigger textures.
- Check: Measure sharpness on a road patch before and after; list all sources of low frequency.

### Texel density needed from screen size

Needed pixels per metre = screen lines / (2 d tan 25 degrees) for a 50 degree vertical lens. At 2,160 lines: 2,316 at 1 m, 1,158 at 2 m, 454 at 5 m. A 4K set tiled at 2 m gives about 2,000 px/m. The blur gate fails any surface within 2 m that draws under one texel per pixel at 1,440 lines. [`EARTH-ENGINE-PLAN.md:8766`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8766)

- Solves: It shows which blur is a texture problem and which is not.
- Check: Script over materials: texture size / tile size against the formula.

### Generated PBR maps were the colour map filtered

In a trial, the generated height, roughness and normal correlated with colour at 0.86, 0.98 and 0.64, the normal matched its own height at -0.10 and 0.08 (a real scan 0.72 and 0.75), albedo 0.27 was outside asphalt's class, and the source came at 1,024 px (the 8K route upscaled from 2K). The intake now refuses such sets and upscales (no energy above half the sampling limit). [`EARTH-ENGINE-PLAN.md:8942`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8942)

- Solves: Fake maps pass a visual glance and break under light.
- Check: Correlate height and roughness with albedo; compare normal against the height gradient; look for a missing top octave.

### City-wide street integrity counts with limits

The street gate counts, per km2 of paving: stacked paving (main 8,255, limit 2,400), ground poking through (8,148, limit 330), cliff edges in m (4,792, limit 1,850), sunken gaps (7,308, limit 1,460); plus paving floating over 1 m over the ground (about 10 %). Run sampled slices per pull request under a minute and the full 873 tiles nightly; limits only ratchet down. [`EARTH-ENGINE-PLAN.md:6636`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L6636)

- Solves: Single screenshots never reveal citywide floating and overlapping paving.
- Check: Write the counts with a script over the street mesh and the drawn ground; plant a doubled slab.

### Run slots checked memory only at start

24 game instances held 325 GiB on a 256 GiB machine and caused a kernel panic: each builder ran captures and an A/B at once, and the wrapper checked free memory only at launch, so simultaneous starts all passed. The guard also saw resident size and only one process name. Size slots by peak footprint (median 28.4 GB, max 44.1, reserve 42 GiB, 3 slots), count test binaries, renderers and compilers too. [`EARTH-ENGINE-PLAN.md:17202`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17202)

- Solves: Parallel agents can take a machine down.
- Check: Start a burst of dummy runs and check admissions against the reserve.

### Agents spent 71 % of session time waiting

Over 2.5 days, 26 sessions spent about 82 of 116 hours waiting on captures, benches and tests, polling included. Capture launches took a median 166 s (66 to 1,126). A full on/off census of 209 switches is 418 launches, about 19 slot-hours. [`EARTH-ENGINE-PLAN.md:17192`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17192)

- Solves: Proof cost, not coding, becomes the limit; size proof to the change.
- Check: Log wait time per session; give small, medium and large proof sizes.

### Dark room and sum-of-terms checks for fake light

Every constant floor, fill, shadow cap or in-frame shade lift is a defect listed in a ledger with its real replacement. A sealed box with no lamp must render black, one lamp must light it alone, and the separately rendered light terms must add up to the final frame with nothing left. [`EARTH-ENGINE-PLAN.md:1258`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L1258)

- Solves: Added fill hides where light is wrong.
- Check: Build the two test scenes and diff summed terms against the frame.

### Plant ids and placement from a ranked blue-noise pattern

Plant id = (cell, slot); a surveyed tree's slot is a hash of the source's own key; every random value is hash(id, purpose). Candidates have a fixed rank and are accepted when rank is below local density; far levels draw only low ranks and enlarge survivors to keep cover, so coarse is a subset of fine and nothing moves. Integer maths only, with a per-cell digest test. [`VEGETATION-PLAN.md:584`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/VEGETATION-PLAN.md#L584)

- Solves: List-order seeds reshape every tree on any re-export or scale change.
- Check: Re-export the data and compare per-cell digests; change camera distance and check trees do not move.

### Colour switches did nothing for trees; structure was the fault

Across three blind rounds, colour and exposure switches moved vegetation scores by at most 0.25 of 5. The game's own trees path-traced offline still looked computer made. Faults were flat sprays on a crown shell, large holes and two leaf cards per species. [`VEGETATION-PLAN.md:151`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/VEGETATION-PLAN.md#L151)

- Solves: Weeks of shader tuning cannot repair an asset.
- Check: Path-trace the asset alone; if it still looks made, rebuild the asset.

### Matching tone spread is not matching structure

Sidewalk slab tone variation was tuned to CV 0.273 against photos' 0.275, and the critics still named the slabs as a grid or checker (8 then 13 mentions): joints, pour edges and neighbour relations were missing. The photo measure itself only matched after removing light spread (0.350 squared minus 0.219 squared). [`EARTH-ENGINE-PLAN.md:8781`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8781)

- Solves: A single statistic can be matched while the surface still reads false.
- Check: Measure joint contrast, neighbour likeness and repeats as well as CV.

### A new street core beat the old one on some counts and lost on others

The new one-area-per-junction generator had stacked paving 316 against 13,168 m2 and poking 118 against 12,830 m2, but tilted sidewalk 82,454 against 3,160 m2 (26 times). It stays opt-in until every row is no worse than legacy. Its one blind round against main tied. [`EARTH-ENGINE-PLAN.md:6644`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L6644)

- Solves: A rewrite needs a per-metric comparison with what it replaces, or regressions hide behind wins.
- Check: Table new against old on the same tiles for every integrity count.

### Per-triangle kerb distance draws facets

Sidewalk joints and tones were drawn from a distance-to-kerb value built per triangle. A slab pattern made the triangles show about five times more. Fix: make the field continuous across triangles and tile seams before any surface detail reads it. [`EARTH-ENGINE-PLAN.md:6880`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L6880)

- Solves: Procedural detail amplifies the mesh's topology.
- Check: Show the field as colour over sampled walks and tile seams.

### Parking widened into the footway removed 210 real trees

A parking survey took half the parking width from each footway and checked only the through-way default. On one street the walks fell from 4.55 and 3.45 m to 3.33 and 2.23 m, under the 2.286 m tree minimum, so the placement rule refused real surveyed trees (210 citywide). [`VEGETATION-PLAN.md:2307`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/VEGETATION-PLAN.md#L2307)

- Solves: One data layer silently removes another's real objects.
- Check: Count refused survey objects by cause in every cook; fail on a jump.

### Hash map order broke caches and pixel equality

A cache key changed on every launch because of hash-map iteration order in a mesh edge split, so lawn blades rebuilt every run (about 350 MiB each, 82 GB of cache). The same cause laid 194 waterfront objects in a new order each launch, so off did not equal before. [`EARTH-ENGINE-PLAN.md:2093`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L2093)

- Solves: Non-determinism in the cook wastes disk and blocks matched captures.
- Check: Cook twice and compare digests.

### Maps at source size changed 0.19 % of pixels for 262 MB

Loading prop maps at full source size changed only 0.001 to 0.19 % of pixels (all traffic) for +262 MB and was reverted; the flat look was the albedo bake. [`EARTH-ENGINE-PLAN.md:8417`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8417)

- Solves: A cheap A/B kills a plausible but useless upgrade.
- Check: Diff on/off pixels and memory before keeping higher resolution.

### Scans overwritten by old palette and tone-map tints

Scanned albedo tone was normalised back to a per-building palette ported from an older build, and sidewalk concrete got a guessed warm tint keyed to the tone-map switch. The real walk's blue/red over white paint was 0.911, the game's 0.755. Lint rule: no material constant may depend on a camera or tone-map switch. [`EARTH-ENGINE-PLAN.md:8728`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8728)

- Solves: Passing albedo validators does not mean the scan's colour is what is drawn.
- Check: Capture unlit albedo and compare with the source map; grep material code for camera switches.

### Judge only after assets are ready

4K scans were ready a median 105 s after start (31 to 793 s) and until then materials drew with no scan. A frame is judged only if its log shows scans ready, no panic and no warnings; captures of unsettled exposure are refused. [`EARTH-ENGINE-PLAN.md:8763`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L8763)

- Solves: Early captures show placeholders and produce false faults.
- Check: Log an 'assets ready' line and require it in the capture manifest.

### Attachment census for generated plants

A script measured each near-level leaf stalk's distance to drawn wood: 142,598 of 170,359 (84 %) were over 5 mm from any branch and 0 of 96 variants passed, though the game had been shipping them. The repair keeps every leaf on its shoot (worst 3.8 to 4.7 mm). [`EARTH-ENGINE-PLAN.md:10660`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L10660)

- Solves: Floating leaves are invisible in a count of triangles.
- Check: Fail a variant whose stalk-to-wood distance exceeds 5 mm.

### Cut roofs out of canopy height and gate trunks in masks

A canopy-height raster includes roofs, so cut building footprints from it first. Take height from the raster or survey, clamped by species allometry, never from a species range. Each cook cell must show zero trunks inside road, water, building and rail masks. [`VEGETATION-PLAN.md:664`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/VEGETATION-PLAN.md#L664)

- Solves: Trees on roofs, in water and all 25 m tall are the reported failures of global vegetation.
- Check: Count trunks inside masks and compare height histogram to the raster.

## What nobody has read

- Docs/EARTH-ENGINE-PLAN.md: parts 4 (engine contracts, live editing), 5.1-5.3, 5.6, most of 5.9-5.17, 5.19-5.21, 5.24, parts 6-8, 10, 11, appendices: architecture, scheduling and unbuilt designs; outside the packet's lessons and the reading budget
- Docs/VEGETATION-PLAN.md sections 2, 4, 5, 8-11: not in the packet (kit foliage already uses them)
- Docs/STEP-LEDGER.md lines 351-373: remaining table rows
- all source code: packet is documents only; no claim was verified in code
- private files the plan cites (loop rounds, captures, tools): not in the repository
