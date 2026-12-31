# genex-games/genex-desktop

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

MIT, deep and tested-minded playtest, motion-check and judging code; adopt the mechanisms and thresholds, not the app.

| | |
|---|---|
| Repository | [genex-games/genex-desktop](https://github.com/genex-games/genex-desktop), commit `26d6e8d9a9` |
| Licence | MIT |
| Verdict | **adopt**: use it |
| Read | under 1 %: 483 of 52345 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Instrumented page"]
  n1["Entrance phase"]
  n2["Idle baselines"]
  n3["Directions, verbs, look"]
  n4["Seeded soak"]
  n5["Pixel maths"]
  n6["Verdict rules"]
  n7["Judge evidence"]
  n8["Checklist judge"]
  n9["Pairwise judge"]
  n10["Calibration"]
  n11["Agent computer"]
  n12["Play protocol"]
  n13["Unreal play driver"]
  n14["Play detectors"]
  n15["Motion check"]
  n16["Finish reviewer"]
  n0 -->|streams| n2
  n1 -->|feeds| n3
  n2 -->|configures| n3
  n3 -->|feeds| n6
  n4 -->|feeds| n6
  n5 -->|feeds| n6
  n6 -->|checks| n7
  n7 -->|feeds| n8
  n7 -->|feeds| n9
  n10 -->|checks| n8
  n11 -->|calls| n12
  n11 -->|calls| n13
  n14 -->|feeds| n11
  n15 -->|feeds| n16
  n11 -->|feeds| n16
```

- **Instrumented page**: wraps WebGL, audio, pointer lock and samples frames (`scripts/evals/prober/instrument.ts`)
- **Entrance phase**: gets past the title screen and needs a witness (`scripts/evals/prober/phases/entrance.ts`)
- **Idle baselines**: sets change thresholds with no input (`scripts/evals/prober/phases/baseline.ts`)
- **Directions, verbs, look**: sends input and measures the response (`scripts/evals/prober/phases/verbs.ts`)
- **Seeded soak**: 5 minutes of random input (`scripts/evals/prober/phases/soak.ts`)
- **Pixel maths**: exposure, diff, motion, scale (`scripts/evals/prober/frames.ts`)
- **Verdict rules**: demotes fails behind closed doors (`scripts/evals/prober/verdicts.ts`)
- **Judge evidence**: 8 frames plus log summaries (`scripts/evals/grade/checklist/evidence.ts`)
- **Checklist judge**: votes per item and family (`scripts/evals/grade/checklist/grade.ts`)
- **Pairwise judge**: both orders, blind (`scripts/evals/grade/pairwise.ts`)
- **Calibration**: planted bad games gate grading (`scripts/evals/calibrate/run.ts`)
- **Agent computer**: drives a game and notes still state (`src/substrate/computer-response.ts`)
- **Play protocol**: step-locked JSON control of native games (`docs/play-protocol.md`)
- **Unreal play driver**: holds inputs on the game clock (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/play.py`)
- **Play detectors**: falls, hitches, T-pose, slide (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/detect.py`)
- **Motion check**: per-frame slide, pop, montage numbers (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_build/motion_check_math.py`)
- **Finish reviewer**: independent yes or no on 'done' (`src/harness-seed/loop/finish-check.ts`)

## What we took from it

### Judge motion with numbers read every frame: the foot-slide ratio

While the body moves at 50 cm/s or more, take the slowest grounded foot's ground speed divided by the body's speed, each frame; report the median. Grounded = within 6 cm of that foot's floor height (the 10th percentile of its height under the body). Above 0.30 is sliding; steps longer than 0.15 s are skipped. The author's duel read 0.14-0.23 when fixed, 1.0 with the bug put back and 0.49 with a run montage restarted each frame. [`motion_check_math.py:30`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_build/motion_check_math.py#L30)

- Solves: Stills and judges miss feet that ride along with the body.
- Check: Put the bug back and see the ratio jump above 0.30; a fixed run stays under it.

### Capture frames of a running Unreal game without them coming out identical

Each high-resolution shot stops the game clock while it renders (about 1 s at 1280x720), and the automation screenshot writes its file twice. Frames asked by wall clock land in the same frozen moment, so they are identical while the pawn 'moves'; the frame after a stall can jump the game 0.4 s. Fix: shoot with HighResShot, schedule by game time, set global time dilation to 0.0001 until the file is on disk plus 1 frame, ask one at a time, pause every wall-clock timeout meanwhile. [`shots.py:14`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_build/shots.py#L14)

- Solves: An agent reads a motion strip that is false: repeated poses, or gaps of 0.02-0.42 s where 0.05 s was asked.
- Check: Record pawn pose per frame; consecutive files must differ and time gaps must equal the interval.

### Notice 'the game did not answer' from state, not pixels

After each move that pressed something, compare the game's state with the last one seen. Use the game's own checksum if it has one; else drop fields that move by themselves (clock, frame, fps, input echo, held keys, volatile). From the 3rd unchanged input in a row, say so: something holds the controls (menu, cutscene, dead player, no focus); if the game clock stood too, it is paused. The note decides nothing. [`computer-response.ts:17`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/substrate/computer-response.ts#L17)

- Solves: An agent keeps playing into a dialog and reports the game as tested.
- Check: Open a pause menu and send 3 keys: the note must appear and say frozen.

### Confirm the game was entered by witnesses, never by changed pixels

Entry counts only if one of these holds: a pointer lock is held after the gesture, the clicked start control is gone, the press-any-key line is gone, or the camera moved and was not already moving in idle (over 0.25 units or 5 degrees). If a door was seen and never opened, every input-side FAIL is turned into UNKNOWN; this demotion never turns a fail into a pass. [`verdicts.ts:1273`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L1273)

- Solves: A probe stuck on a title screen reports 'controls do not work', or a jump on the menu counts as entry.
- Check: Run it on a game with a start overlay it cannot click: rows must be unknown, not fail.

### Give the judge motion as full-size frames with their game times

Send up to 24 frames in order, each full size, each labelled with game time and the gap to the previous one, under 20 MB in total. Tell the judge to compare body travel with foot steps, look for pose jumps and cut moves, and say when frames cannot show the answer. The author reports a critic that scored stills for 17 rounds while fighters slid, and a contact sheet of tiny frames that let it say the feet looked planted. [`judge-frames-prompts.ts:26`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/harness-seed/loop/judge-frames-prompts.ts#L26)

- Solves: The kit says not to judge motion from stills; this is a way to judge it, with its limit.
- Check: Show it a strip with the slide bug planted; it must name it.

### No grading until the grader passes planted bad games and one good game

Fixtures: empty canvas, placeholder only, broken build, untouched template, a known-good mini golf. The four bad ones must never pass the gate or a checklist item; the broken build must be typed as build failed and the untouched template as untouched; the good one must pass and score at least 0.75. A green result is tied to prober version, prompt hash and model ids; change any and grading refuses until recalibrated. [`expectations.ts:19`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/calibrate/expectations.ts#L19)

- Solves: A grader that says yes to everything, or no to everything, is found before it counts.
- Check: Swap in a prompt that always answers yes: calibration must go red.

### Validate an authoritative multiplayer room by fuzz plus double replay

Run the room module in the server's sandbox for 30 simulated seconds with random and adversarial players, check every tick, hold p99 tick CPU to a budget, then replay the seeded run twice and compare state hashes. The sandbox has no Date, setTimeout or fetch: time is tick x dt, randomness is a seeded context call. A run shorter than 30 s never passes; a wall-clock stall on a busy machine is 'no verdict'. [`testing.md:10`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/genex/skills/genex-authoritative-multiplayer/references/testing.md#L10)

- Solves: Finds nondeterminism, unbounded state, orphaned entities and faults before publishing.
- Check: Plant Math.random or a module-level counter: the hashes must differ.

### Multiplayer acceptance test with bots and a bad link

Serve the room locally with 3 bots that wander and fire, at 75 ms each way, then add 120 ms jitter. Check: ping reads a little over 150 ms; others move smoothly about 100 ms behind and the delay may grow to 250 ms under jitter; a shot at a moving target as drawn hits, a dodged one misses; respawn snaps; leave and rejoin removes the body; visible corrections near 0. Then say what was not exercised. [`testing.md:116`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/genex/skills/genex-authoritative-multiplayer/references/testing.md#L116)

- Solves: Two tabs on localhost hide every latency bug.
- Check: Read the server report line: strikes 0, no last fault, p99 tick well under budget.

### Always-on bug detectors while anything plays

Each frame: player position not finite; pawn gone; falling faster than 3 m/s for 8 game seconds; one frame over 0.75 wall seconds (skip the first 3 s and screenshot stalls); move over 20 m in one frame. Report a kind on its 1st, 10th, 100th and 1000th time, with a picture for the first of each kind per run (12 at most). [`detect.py:36`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/detect.py#L36)

- Solves: A bot or an agent plays past a fall through the floor; the detector does not.
- Check: Teleport the pawn and remove a floor tile; both codes must appear once, not every frame.

### Pose-pop detector that does not flag sword swings

Per bone, in the body's own frame: a jump is 12 cm or more in one frame and at least 4 times the median speed of 5 frames either side (never under 30 cm/s). It is a pop only if a jump within 0.1 s undoes at least half of it, or 3 of the 6 bones (pelvis, head, hands, feet) jump in the same frame. Frames over 0.1 s apart are not read; if over half are, the check reports 'too slow', never clean. [`motion_check_math.py:48`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_build/motion_check_math.py#L48)

- Solves: Separates animation glitches from fast motion.
- Check: Flash a T-pose for one frame: flagged. A fast attack: not flagged.

### Three cheap character checks: sliding, T-pose, floating or sunk

Every 0.2 s for characters within 30 m: sliding = body went 150 cm in 1.2 s while every foot moved under 6 cm in body space; T-pose = both shoulder-to-hand vectors at least 35 cm long, rise/length at most 0.25, |cos with facing| at most 0.35; float or sunk = lowest foot more than 25 cm above or below a downward trace. Each must hold 1 s; skip ragdolls and hidden driver meshes. [`looks_math.py:19`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/looks_math.py#L19)

- Solves: Finds broken animation and placement without any picture.
- Check: Spawn one character with no anim blueprint and one raised 50 cm.

### Ask one checklist item per call, three votes, two model families

Each call: the request, one item, the phrase it traces to, at most 8 frames after entry, 4 kB of console and of network log. 'Probably' is NO. A vote is valid only with exactly one 'VERDICT: YES|NO' line; a failed or odd reply is invalid, not NO. Odd vote count of 3 or more, at least 2 decided, else inconclusive; two families must agree; a grade where any family passes the control item is void. [`vote.ts:18`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/grade/checklist/vote.ts#L18)

- Solves: One call with many items drifts; one model is one opinion.
- Check: Feed garbled replies: the result must be inconclusive, not fail.

### Test cases that a game judge must get right

Keep fixed pairs: startup error vs valid; disconnected input vs working; floating object vs grounded; clipped text vs legible; prettier scene that breaks a control; identical builds (tie is right); missing camera or malformed reply (stays 'no evidence'); the asked change vs an attractive unrelated one; polish vs an unfinished new system. Run a new judge in shadow mode on them before it decides anything. [`judge-evaluation.md:22`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/docs/judge-evaluation.md#L22)

- Solves: Extends planted faults from geometry to behaviour, scope and regressions.
- Check: Count false acceptance of broken builds; swapping A and B must not change the choice.

### Read the camera of a three.js game from outside

Wrap getUniformLocation and keep locations asked for the name 'viewMatrix', then copy what uniformMatrix4fv uploads to them. Camera position is -R^T t and forward is minus the third row of R. Guessing 'the matrix uploaded most often' failed: peak repeat was 1 across 87,876 uploads. [`instrument.ts:1011`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/instrument.ts#L1011)

- Solves: Gives a probe camera position, heading and pitch with no help from the game.
- Check: Turn the camera by a known angle and compare.

### Headless browsers refuse pointer lock: shim it and then prove the mouse arrived

A probe cannot get past a click-to-lock door, so it wraps requestPointerLock and grants a synthetic lock if the real one fails. The shim alone proves nothing: count look input as delivered only if the heading swept 5 degrees or more in the time windows right after the probe's mouse deltas (keyboard turns and follow cameras also move it). Otherwise input FAILs become UNKNOWN. [`verdicts.ts:298`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L298)

- Solves: Shooters look dead to a probe, or a shim hides that look never worked.
- Check: Disable the game's mousemove handler: verdict must be unknown, with the sweep numbers.

### A lost WebGL context is often not a failure

Libraries create a throwaway context to probe support and drop it, firing webglcontextlost. Counting it failed nearly half of a measured corpus of games that rendered fine. Fail only if no restore event follows and the page's animation-frame loop did not keep running 2 s or more after the loss. [`context-loss.ts:5`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/context-loss.ts#L5)

- Solves: False 'renderer crashed' reports.
- Check: Call loseContext on a spare canvas: no failure.

### A probe's own drag can leave the camera on the floor

Drag tests pitch a drag-to-look camera down and every later frame shows ground; the judge then scores the floor. Restore pitch to within 20 degrees with a closed loop (up to 3 drags, read the camera between). Withhold the judge if more than half of at least 8 camera samples are over 60 degrees off the horizon. [`verdicts.ts:517`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L517)

- Solves: Judges score the probe's damage as the game.
- Check: Read pitch after the drag phase; it must be back.

### Refuse to judge frames that never show the game

Need at least 3 page frames after the first animation frame (both times in one clock) or after the first non-flat render in a phase after the entry gesture; gameplay must have been reached; canvas-only captures do not count because they miss the HTML HUD. A frame is flat if it has 4 or fewer colours at 5 bits per channel, one colour over 99.5%, or luma deviation under 0.005 with range under 0.05. [`verdicts.ts:730`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L730)

- Solves: A judge given loading cards scored a game 0 of 9.
- Check: Feed only loading-screen frames: output is 'insufficient', no model call.

### Forbid the eval's wording inside prompts and templates

A static check scans the agent's seed prompts, game template and skills for any 7-word run of a test brief or any 4-word or longer phrase traced by a checklist item; private holdout cases are added locally. [`evals.md:199`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/docs/evals.md#L199)

- Solves: Stops a kit from being tuned to its own tests without anyone noticing.
- Check: Paste a brief sentence into a skill: the check must fail.

### Attack your own remote events and read server state before and after

List every remote the client can reach and send each: nothing, wrong types, negative, huge and broken numbers, a 50,000-character string, other players' and world objects, then a burst of 60. Read leaderstats, attributes and server storage before and after each. Stop after 2 minutes, and send nothing if the play can reach live saved data. [`computer-use.md:214`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/docs/computer-use.md#L214)

- Solves: Finds exploitable server handlers.
- Check: Plant a remote that adds the sent number to coins.

### Hold game inputs for game seconds, with a wall cap

Time every hold by the play world's clock, because a loaded editor at a few fps gave a wall-timed hold about 1 s of input. Release anyway after 4 x seconds + 10 s of wall time. A hold of 0.15 s or less is a one-tick tap, since a forced key re-fires every frame it stays forced. For mouse motion force the value for one frame, then zero for one frame: releasing a forced analog key injects its opposite. [`play.py:404`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/play.py#L404)

- Solves: Agent input that does nothing, repeats, or moves the view back.
- Check: Count key-press events per tap; yaw must not return after a look.

### A small step-locked protocol to drive any engine

JSON lines on stdin/stdout: hello with capability levels, screenshot, key, pointer, look, pause, step ms, reset seed, state, quit. State carries a checksum that changes only with the simulation, an echo of input received, and non-reproducible values under 'volatile'. Trap: a key down and up queued while paused apply in the same tick and are never seen; send a press that lasts one tick. [`play-protocol.md:150`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/docs/play-protocol.md#L150)

- Solves: Lets an agent play Godot, Unity or native games reproducibly.
- Check: Same seed and inputs twice give equal states without 'volatile'.

### Seeded soak with a stillness floor and a heap rule

5 minutes: keys 70%, pointer moves 20%, clicks 10%, seeded; a refused input still consumes its random draws. Cut into 20 s windows; change above a quarter of the idle p95 (not the input threshold) in at least 80% means no soft lock. Heap is unbounded only if slope over 100 KiB/s after dropping the first 25% AND end over 1.6x start. Chromium needs --enable-precise-memory-info or the value is quantised. [`soak-rows.ts:46`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/phases/soak-rows.ts#L46)

- Solves: Soak verdicts that are not noise.
- Check: Plant a leak and a freeze at minute 2.

### Catch montages cut, restarted or stuck

Read the active montage and position each frame. Cut: ended under 80% of its length with over 0.3 s left, blend-out counted as played. Restarted: position back by more than 0.05 s to the start before its end. Stuck: active 0.5 s or longer and advanced under 20% of what its play rate allows (something replays it every frame). Two or more full loops then a stop is a loop let go, not a cut. [`motion_check_math.py:59`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_build/motion_check_math.py#L59)

- Solves: Finds attacks that never finish, which stills cannot show.
- Check: Call Play Montage every tick: 'stuck' must be reported.

### Compare input response with what the screen did anyway

Threshold = max(3 x p95 of the idle frame diffs, 0.004), from at least 5 samples; take a second idle baseline after entering, since a menu's drift is not gameplay's. A response must also exceed the largest diff in the equal 1.2 s window before the press. Audio must reach 2 x the p90 of recent RMS and 0.002. [`baseline.ts:15`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/phases/baseline.ts#L15)

- Solves: Weather, idle animation and follow cameras pass a fixed threshold with no input.
- Check: Send no key in an animated scene: it must not count.

### Direction keys: judge only strong, opposite readings

Correlate column profiles on a 160x90 grid for translation. Opposite keys must give opposite signs; a same-sign result fails only if both shifts are 6 columns or more, else unknown. Forward motion is seen as expansion (scale search 0.88-1.12, step 0.005, both axes agreeing, correlation 0.55 or more); a top-down camera shows none, which means 'cannot tell', not 'backward'. [`verdicts.ts:610`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L610)

- Solves: Pixel motion analysis lies easily; this states its limits.
- Check: Invert one axis in a test game.

### Never let a random probe click page chrome or type into a field

A random soak click hit 'Sign in' and the run left the game. Before a click, read the accessible name of the nearest interactive ancestor at that point and refuse links and names matching sign in, account, settings, credits, privacy, close. Before a key, check what has focus. Any time off the game's origin fails the run. [`verdicts.ts:28`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/verdicts.ts#L28)

- Solves: A run that measured another page reports on the wrong thing.
- Check: Put a Sign in link over the canvas: the click must be refused and logged.

### A final reviewer for 'done', fed only evidence

On a claim, a read-only reviewer with no part in the work gets the person's own messages word for word, the claim and proof marked as data, captures, and the list of what the builder says is unfinished. It answers yes/no with done and not-done lists. A yes lapses if the build moved while it read. [`finish-check-prompts.ts:77`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/harness-seed/loop/finish-check-prompts.ts#L77)

- Solves: The builder approving itself, or relayed wording replacing the request.
- Check: Edit the build during review: the yes must be discarded.

### Latency: trust a fast pass, not a slow fail from a slow sampler

Target 200 ms to first pixel or sound change. A measurement under 200 ms passes at any sampler resolution; a slower one fails only if the sampler resolved 100 ms or finer, else it is unknown. No response at all from guessed verbs is unknown. [`ack.ts:97`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/phases/ack.ts#L97)

- Solves: A slow screenshot loop is not a slow game.
- Check: Throttle the sampler to 500 ms: no latency FAIL may appear.

### Refuse biased wording in a pairwise rubric by script

The rubric is fixed text, hashed, and refused if it matches incumbent, champion, challenger or 'keeps ties', contains a placeholder or a product-only contract. Five facets are asked separately (overall, works, visuals, feel, play). If one side has no build and the other has evidence, it forfeits with no model call. [`pairwise.ts:52`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/grade/pairwise.ts#L52)

- Solves: A rubric that names the old version biases the judge.
- Check: Add 'the incumbent keeps ties': loading must fail.

## What nobody has read

- src/substrate/engines, plugins, mcp, bonsai, local-server: model provider adapters and plugin loading; outside the wanted topics
- src/main/play, src/main/dev: main/play is store, gallery, purchases and installs; main/dev not opened
- most of src/harness-seed/loop (director, workers, chat turns, verdict.ts, observers): orchestration; only finish check, proof head and judge frames read
- prober: instrument.ts (most), full-probe, playwright-driver, probe-budget, mobile, interact, legibility: wiring and repeat of rows read
- scripts/evals report, campaign, collect, ledger, lanes, review, remote, watch, boot-scan: run management and statistics
- Unreal: pilot.py, pilot_game.py, motion_strip callers, multiplayer C++ and its PIE tests, editor-log.ts, automation-tests.ts, playtest-record.ts: budget; multiplayer PIE tests are the best next read
- Unity, Godot, Roblox plugin code; tests/; other docs and Genex skills: budget or product specific
