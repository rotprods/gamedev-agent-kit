# duolahypercho/earthonline: judging pictures and speed

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Reusable capture gates, noise floor, blind packets and cost A/B, mostly standard library; learn or port, engine-specific parts need rewriting

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 (LICENSES/Apache-2.0.txt and THIRD_PARTY_NOTICES.md; per-file terms differ, check before reuse) |
| Verdict | **adopt**: use it |
| Read | under 1 %: 457 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Camera cards"]
  n1["Card check"]
  n2["GPU lock"]
  n3["Capture round"]
  n4["Engine shot bench"]
  n5["Capture check"]
  n6["Noise floor"]
  n7["Region metrics"]
  n8["Photo library"]
  n9["Blind packer"]
  n10["Aggregator"]
  n11["Frame cost A/B"]
  n12["Live A/B"]
  n13["Switch registry"]
  n14["Step ledger"]
  n15["Visual quality gate"]
  n0 -->|checks| n1
  n0 -->|configures| n3
  n2 -->|configures| n3
  n3 -->|calls| n4
  n4 -->|feeds| n5
  n3 -->|feeds| n6
  n6 -->|configures| n7
  n3 -->|feeds| n7
  n8 -->|feeds| n7
  n8 -->|feeds| n9
  n3 -->|feeds| n9
  n9 -->|feeds| n10
  n10 -->|feeds| n15
  n11 -->|feeds| n14
  n13 -->|feeds| n5
  n12 -->|calls| n4
```

- **Camera cards**: fixed poses, hour, weather, named subject (`native/tools/critic/cards/sf-cinematic.shots.json`)
- **Card check**: no-GPU check that each pose frames its subject (`native/tools/critic/cards_check.py`)
- **GPU lock**: one run at a time, watches strangers (`native/tools/critic/gpu_lock.py`)
- **Capture round**: one process per card, records hashes (`native/tools/critic/capture_round.py`)
- **Engine shot bench**: settles, converges TAA, writes PNG and manifest (`native/eo-app/src/bench/shots.rs`)
- **Capture check**: refuses bad runs and unmatched pairs (`native/tools/critic/capture_check.py`)
- **Noise floor**: largest same-binary difference per region (`native/tools/critic/metrics.py`)
- **Region metrics**: colour, luminance, texture, SSIM, dE against photos (`native/tools/critic/metrics.py`)
- **Photo library**: licensed, owner-approved references (`native/tools/critic/photoref_lib.py`)
- **Blind packer**: X/Y/Z packets with sentinel, audited (`native/tools/critic/blind_pack.py`)
- **Aggregator**: locked forms, sentinel drop, alpha, sign test (`native/tools/critic/aggregate.py`)
- **Frame cost A/B**: serial GPU sum, min CPU, noise floor (`native/tools/bench_ab.py`)
- **Live A/B**: toggles in running engine with null render (`native/tools/earth_perf/ab.py`)
- **Switch registry**: census of dead switches (`native/tools/switch_registry.py`)
- **Step ledger**: rungs from independent reviews (`native/tools/step_ledger.py`)
- **Visual quality gate**: human blind review rubric (`Docs/VISUAL_QUALITY_GATE.md`)

## What we took from it

### A capture gate that refuses a bad run before anyone looks

A script reads the capture folder and refuses it when: there is no log; no DONE marker with exit 0; a warnings file exists; a log says panicked or did not settle; a shot's settled flag is not true, or its eye is blocked or inside a building; the PNG count differs from DONE's count; a log names a picture that is missing, or a picture no log wrote; shots come from two builds or two sizes; the binary's commit is not the checkout's; tracked files were dirty. It prints JSON and exits 1. [`capture_check.py:2`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/capture_check.py#L2)

- Solves: Agents judged pictures from runs that had panicked, not settled, or were built from uncommitted or older code.
- Check: Plant each fault in a copy of a good folder; every copy must be refused and the good one accepted.

### The capture checker itself was beaten by planted pictures

The project's plan records that the checker accepted a 0-byte, an all-black, a wrong-size and a duplicated PNG, a missing commit file and 'device lost' in a log. In the code read here, the checker still never opens a PNG, its log faults are only panicked, did not settle and props settled false, and the commit file is optional. Symptom: green gate on garbage. Fix: decode every PNG, compare its size with the record, reject near-uniform and repeated hashes, and scan logs for device loss. [`EARTH-ENGINE-PLAN.md:17239`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17239)

- Solves: A gate that reads names and JSON trusts whatever wrote them.
- Check: Plant those six faults and run the gate. Not run by us.

### A noise floor per camera and per region

Run one warm-up capture and discard it, then three captures of the same binary, switches, size and environment variables. Compare every pair per region (frame, sky, leaves, sunlit and shaded leaves): mean absolute difference in 8-bit codes, p95 and p99 of the largest channel difference, share of pixels over 1 and 4 codes, and EV change. The floor is the largest value over the pairs. A before/after statistic at or under it shows nothing. A floor from another pose or card is not applied. [`metrics.py:453`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/metrics.py#L453)

- Solves: Renderers are not repeatable, so small differences read as changes.
- Check: Two identical captures must give 'within floor' on every statistic; a doubled light must read 1 EV.

### Cost on a busy machine: serial pass times and fastest CPU frame

GPU cost is the sum over passes of each pass's end minus the previous pass's end (median per pass). CPU cost is the fastest render-thread frame. Run A B B A. Noise per path is the largest spread within a side, never below 0.2 ms GPU or 0.35 ms CPU. A GPU run more than 0.5 ms above its side's lowest is set aside and that path rerun until two clean runs a side. Their numbers: clean repeats within 0.15 ms; a second GPU process added 1.1 to 1.9 ms; CPU medians move 1 ms or more under load. [`bench_ab.py:60`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/bench_ab.py#L60)

- Solves: Waiting for an idle machine never ends when several agents share it, and frame-total medians lie.
- Check: Compare a build with itself: every path must read within noise.

### A before/after pair may differ only in the named switch

The pair check refuses two captures when image size, shot list and order, place, time or asked weather differ, or when the command lines differ in anything but the binary, output paths and the switches named with --feature. A different build is allowed only with a written reason. The simulated crowd clock must match to 1e-6 s, or every walker has moved. Measured values such as auto exposure may differ. [`capture_check.py:310`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/capture_check.py#L310)

- Solves: A pair that differs in two things proves nothing about either.
- Check: Change the hour or one extra flag on one side; the pair must be refused.

### When a still frame counts as converged

With temporal anti-aliasing, hold the camera and compare frames one jitter cycle apart (8 frames). Stop when the 8-bit RMS difference is under 0.5, or when over the last three comparisons (24 frames) the RMS spread is within 10 % of its mean and the share of channels over 8 levels apart is within half of its mean. Use at least 48 and at most 320 frames. With history weight 0.9 a settling history halves each comparison; display dither alone leaves about 0.7 RMS. Record the trace; a shot that did not converge is refused. [`shots.rs:107`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/bench/shots.rs#L107)

- Solves: A fixed wait captures half-settled frames, and a pure threshold never passes with dither.
- Check: The capture record holds rms_8bit, share over 8 levels and converged.

### Ask the running engine for two nulls, then a verdict rule

A live A/B renders base, new and base again. Verdict per view: 'identical'; 'different' with a bounding box when more than 8 areas of 16 px moved more than the repeat did there; 'different all over' when mean absolute difference exceeds 1.5 x the null mean + 0.02; otherwise 'same within repeat noise'. Their note: same against same gave 0 to 3 areas, a car shader change 45 to 69. It returns base, new and difference images. [`ab.py:715`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/earth_perf/ab.py#L715)

- Solves: A whole-frame mean misses a small local change, and a raw diff flags noise.
- Check: Run a null job (both sides equal): it must say same or identical.

### Say NOT measured when the change never ran

The A/B report warns in words when: a toggle is read by nothing; a shader file reached no pipeline; none of the changed functions ran in the job; objects were dropped by a full draw list; assets were still loading; or a canary pass ran over 1.8 x its clean time, meaning the GPU was shared. Without these an unchanged result looks like proof that the change is free and invisible. [`ab.py:655`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/earth_perf/ab.py#L655)

- Solves: A mistyped switch or an unexecuted path gives a perfect 'no change'.
- Check: Toggle a misspelled name; the report must say nothing reads it.

### Switches that do nothing: keep a census that only shrinks

Generate a registry of every command-line switch from the sources, with whether any line outside a parser reads it. CI fails when a switch is missing, when a row differs from a fresh scan, or when a name joins the list of refused or read-by-nothing switches. The project found 30 accepted switches read by nothing. A static scan is beaten by `let _ =`, an unused local or `if false`, so also capture each switch on and off and fail if nothing differs. [`switch_registry.py:34`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/switch_registry.py#L34)

- Solves: Agents add a flag, wire it to nothing, and report a feature as compared off and on.
- Check: Plant each of the four dead forms; the on/off capture test must catch all.

### The effect test: every switch must change its card

For every registered switch, capture a matched on/off pair on the card it names. Fail if nothing differs, or if anything differs with the switch off compared with before the change. Print fallback and coverage counters with every capture, so a stand-in box cannot pass as the model. [`EARTH-ENGINE-PLAN.md:17402`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17402)

- Solves: 'Off restores the old picture' and 'on does something' are both usually claimed and not checked.
- Check: A switch wired to nothing and a removed model must both fail.

### A blind packet built by script, then audited

Per critic, a folder with a random name holds only a brief, a form and UUID-named JPEGs: one aspect, 1568 px long edge, quality 88 with 4:2:0, no metadata. Each set is one licensed photo, the before and the after, shuffled and labelled X, Y, Z, plus a square 512 px crop of the densest vegetation in each. The key stays elsewhere. The audit fails the packet on extra files, non-UUID names, EXIF, more than one JPEG quantisation table or long edge, or words like before, after, render, game in the text. [`blind_pack.py:298`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/blind_pack.py#L298)

- Solves: Names, metadata, sizes and encoders tell a judge which picture is new.
- Check: Run the audit on a packet with one PNG-sized or EXIF-bearing image; it must fail.

### Force evidence in the critic's form and lock it before the reveal

The form refuses a score of 4 or 5 without a named visible feature that earns it, and a defect without image, 3 x 3 grid region and evidence. Each complete form is copied and its SHA-256 written to an append-only lock file. The reveal script refuses a missing lock or a changed form; late forms are marked as locked after aggregation. [`blind_pack.py:345`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/blind_pack.py#L345)

- Solves: Model judges inflate scores and can be re-run until the answer is liked.
- Check: Edit a locked form; aggregation must refuse.

### The builder must not hold the key or return the sides

In their agent loop the score took which side was which from the builder's own return, and the builder could read the sealed key; a recount from disk was needed. Fix: one scorer reads the key and the fixed pair count; builders never return sides; a mismatch voids the round. [`EARTH-ENGINE-PLAN.md:17252`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17252)

- Solves: An agent that can see or restate the key grades itself.
- Check: Have the builder return swapped sides; the score must not move.

### What a model panel measured against real photographs

Reported by the project: five role critics, three rounds. Real photos 80.4 to 94.3 of 100, their renders 35.3 to 43.7, the broken sentinel 29.4 to 36.3, the photo found in 60 of 60 sets at confidence 0.99, Krippendorff alpha on renders alone 0.70, 0.58, 0.51. In a second loop, critics took 0 of 91 real pairs for a photo. So 'which is the photo' gives no gradient while you are far off; steer with per-item defects and before/after pairs. Their use line: alpha 0.800 to rely, 0.667 for tentative. [`EARTH-ENGINE-PLAN.md:17164`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17164)

- Solves: Stops an agent from reading 'fooled the judge' as a usable progress measure.
- Check: Compute alpha on your renders only, not mixed with photos, which inflates it.

### Check the capture camera from map data before rendering

Each card names a subject (tree ids or lat/lon points with their data source). A no-GPU script projects them and fails when the eye is under ground or in a building, a subject is out of the 16:9 frame, its source no longer holds, a tree's species is wrong, or the card's class fails (distance band, season date, night sun). After capture it repeats the check with the engine's resolved camera from the manifest. [`cards_check.py:17`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/cards_check.py#L17)

- Solves: Agents tune pictures from cameras that do not see the thing they claim to judge.
- Check: Plant a turned heading, a wrong id, an eye in a building, night at noon: each must fail.

### Admit heavy runs by peak footprint, not free memory at start

Twelve agent builders each captured and benchmarked at once: 24 engine runs held 325 GiB on a 256 GiB machine and it panicked. The wrapper checked free memory only at start, so all passed. Peak footprint (with GPU private memory) had a median of 28.4 GB and a maximum of 44.1 GB, well above resident size. They then reserved 42 GiB per run and capped at 3 runs. [`EARTH-ENGINE-PLAN.md:17199`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/EARTH-ENGINE-PLAN.md#L17199)

- Solves: Parallel agents turn a harmless check into an out-of-memory crash.
- Check: Start many stand-ins together: no more may be admitted than reserve x count fits.

### Ground truth for occlusion culling with three histories

Render with occlusion off into an object-id buffer: every object owning a pixel is visible. Then render with occlusion on with warm, cold (flags cleared) and stale (opposite view) visibility history; the drawn list must contain all visible objects. Pixels whose id differs must be depth ties (relative 1e-6); same-object pixels within 3/255 and HDR bit-equal. Freeze probes, shadow refits and fade dither phase, and render off twice to measure the floor. [`occlusion_check.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/bench/occlusion_check.rs#L15)

- Solves: Popping from culling is rare and view-dependent, so eyes miss it.
- Check: Break the late test; missing objects must be listed.

### A known-bad sentinel, and drop the critic who likes it

One extra set swaps the before for a capture with props and shadows switched off. A critic whose sentinel score is at or above their best real render is dropped, and results are reported both ways. A second rule in the plan: also show one pair twice under two names. [`aggregate.py:147`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/aggregate.py#L147)

- Solves: A judge that cannot see a gross fault must not vote.
- Check: Score the sentinel equal to the best image in a test form; that critic must be listed as dropped.

### Trap: compare the sentinel on the same card

The sentinel rule compares the sentinel's score with the critic's maximum over all cards' before and after images, outside the sentinel set. A critic who rates the broken frame above that card's good frame still passes if any other card scored higher. Compare the sentinel with the after image of its own set. Their own tallies show the margin is small: the sentinel sat within 1.7 to 7.4 points of their after frames. [`aggregate.py:142`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/aggregate.py#L142)

- Solves: A weak control passes weak judges.
- Check: Give the sentinel a score above its set's after but below another card's image; it should be dropped and is not.

### Watch for other GPU processes during a timing or capture

An atomic mkdir lock with owner pid and process start time (a reused pid is stale), plus a watcher that samples game processes every 2 s; any process outside the run's tree marks the run invalid, and the capture is redone. A still that settled may be kept but never used for timing. The run's time limit starts when the process starts, not while it waits in the queue. [`gpu_lock.py:11`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/gpu_lock.py#L11)

- Solves: Parallel agents corrupt each other's timings without any error.
- Check: Start a second instance during a capture: the run must be marked invalid.

### Start long runs in the background and read a verdict, not a log

Start a long run so the agent is told when it ends; do not poll with sleep, tail or ps; a wrapper prints a verdict summary and keeps the full log for failures. They report that each turn re-read about 230k tokens and one turn in six, across sessions over three days, went on checking a run. [`AGENTS.md:272`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/AGENTS.md#L272)

- Solves: Polling burns tokens and context.
- Check: Count turns that only check status in a transcript.

### A ladder of proof rungs; the latest independent review wins

Steps climb Planned, Written, Reachable, Effective (planted fault caught, off equals before), Complete, True (number against the real case), Affordable, Confirmed (clean clone, other session), Judged (people), Kept (nightly would catch its loss). A table is generated from JSON. A builder's rung is only a claim; a later review can lower it. The check refuses self-review (names normalised), a rung 3 without its measured number, and the words done, works or complete in notes. [`step_ledger.py:36`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/step_ledger.py#L36)

- Solves: 'Done' from the builder hides unreachable, inert or unaffordable work.
- Check: Add a review by the same name with a round suffix: the check must refuse it.

### Refuse an empty or partial test report

The release check fails a player-route report with no segments, a duplicate or missing route, a different set than asked, zero frames, or an unverified floor-contact count (frames with feet under ground must be exactly 0). The network check needs frames > 0, snapshots > 0, sample counts that agree, and finite sorted median, p95 and max. [`proof.py:92`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/earth_perf/proof.py#L92)

- Solves: A run that measured nothing exits 0 and reads as a pass.
- Check: Feed it an empty segments list.

### Prove a post-effect pair by the layers before it

To judge grain, tone or other late effects, sample 31 px patches at fixed screen points in the raster, composite and resolved buffers of both runs. Refuse the pair if luminance there differs by more than 0.2 % (sigma 5 %), or if frame phase, meter gain or build differ. Then fit the known grain pattern to each flat patch; if the default side does not match the engine's predicted amplitude within 15 %, the script's constants are stale and it stops. [`shadow_grain.py:348`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/shadow_grain.py#L348)

- Solves: A change upstream of the effect would be blamed on the effect, and a stale checker would pass anything.
- Check: Change a light between the runs: the pair must be rejected, not failed.

### A tolerance comes from measured repeats; a re-run decides

The light-sample checker allows 0.01 stop on scene patches and 0.005 stop on gain, read from 56 same-build pairs. A known fault (a street tile without its decals) moved a patch 0.142 stop; clean pairs agreed within 0.0092. Three pairs that exceed the tolerance are left failing: run again, do not widen. [`daylight_samples.py:37`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/tools/critic/daylight_samples.py#L37)

- Solves: Agents widen a limit until the failure goes away.
- Check: Keep the data behind each tolerance next to the constant.

### Compare luminance percentiles with a licensed photo, per scene

For each camera card they record p01, p05, p50, p95 of luminance, the share under 25 % and p95/p05, for the baseline, the variant and a photo. This named concrete faults: a night garage at p50 79 against 29 in the photo; a facade 0.65 EV dim. An existing opt-in switch was tried first and rejected because it raised p01 from 4 to 16. These numbers steer only; they do not approve. [`GAME-REF-AUDIT-GAS-STATION.md:23`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/GAME-REF-AUDIT-GAS-STATION.md#L23)

- Solves: 'Looks flat' becomes a number with a direction, and black lift is caught.
- Check: Recompute the percentiles on the saved PNGs.

### Trap: a later shader pass overwrote interior materials

A roof-ageing function ran 965 lines after the surface lookup and forced roughness to at least 0.78 on any up-facing surface, including covered garage floors, lobby floors and a steel bin top. Symptom: matte concrete and grey-paint steel whatever the material said. Fix: exempt indoor surfaces and test the material at the end of the shader. The same audit found five smoothstep calls with reversed edges that returned 0 on Metal and silently disabled effects. [`GAME-REF-AUDIT.md:89`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/GAME-REF-AUDIT.md#L89)

- Solves: Editing materials cannot fix a value that a later pass clamps.
- Check: Write final roughness to a debug view; lint smoothstep for constant edge0 >= edge1.

## What nobody has read

- Docs/EARTH-ENGINE-PLAN.md (2.4 MB): read about 500 lines (QA chapter, proof ladder); the rest only by search
- native/tools/critic: report.py, photoref_*, pose_from_photo, imaging.py, common.py, panel_*, scene_*, shadow_motion rest, hdr_audit rest, make_veg_cards, cards json, tests: outside the core question or repeat the code
- native/tools/earth_perf except parts of ab.py and proof.py (health, release, sync, telemetry, monitor, promotion, README): shared-engine plumbing; budget
- native/eo-app/src/bench except shots.rs excerpts and occlusion_check.rs start: engine-specific capture code; budget
- Docs/GAME-VOCAB-AUDIT.md (after line 60), Docs/STEP-LEDGER.md rows: term inventory and table data
- .claude/.agents folders: none appear in the map; CLAUDE.md and AGENTS.md read
