# genex-games/genex-desktop

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

MIT, deep and tested-minded playtest, motion-check and judging code; adopt the mechanisms and thresholds, not the app.

| | |
|---|---|
| Repository | [genex-games/genex-desktop](https://github.com/genex-games/genex-desktop), commit `26d6e8d9a9` |
| Licence | MIT |
| Verdict | **adopt**: use it |
| Read | 2 %: 963 of 52345 KB of text, on 2026-12-31 |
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
  n17["Two-client PIE tests"]
  n18["Shared movement vectors"]
  n19["Headless test runner"]
  n20["Editor log reader"]
  n21["Pilot runtime"]
  n22["Game controllers"]
  n23["Walk and look loop"]
  n24["Attack reader"]
  n25["UI shot and widgets"]
  n26["Runtime probes"]
  n27["Playtest record"]
  n28["Godot play protocol"]
  n29["Godot job runner"]
  n30["Godot output parser"]
  n31["Unity play target"]
  n32["Unity command gate"]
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
  n21 -->|calls| n22
  n22 -->|calls| n23
  n22 -->|calls| n24
  n22 -->|calls| n25
  n21 -->|feeds| n27
  n29 -->|feeds| n30
  n19 -->|calls| n17
  n19 -->|calls| n18
  n26 -->|feeds| n27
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
- **Two-client PIE tests**: drive two game instances against a real server (`src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayerEditor/Private/GenexPIETest.cpp`)
- **Shared movement vectors**: check client arithmetic bit for bit (`src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayer/Private/Tests/GenexCoreTests.cpp`)
- **Headless test runner**: run UnrealEditor-Cmd and read its report (`src/plugins/unreal/automation-tests.ts`)
- **Editor log reader**: loading, crash, port and error lines (`src/plugins/unreal/editor-log.ts`)
- **Pilot runtime**: step moves each frame, look, pick (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/pilot.py`)
- **Game controllers**: walk, aim, shoot, dodge (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/pilot_game.py`)
- **Walk and look loop**: steer by forced input with mouse calibration (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/walk.py`)
- **Attack reader**: seconds until an enemy hit (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/threat.py`)
- **UI shot and widgets**: window shot cropped to play view; UMG list (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/screen.py`)
- **Runtime probes**: ground, facing, near clip, post-process (`src/plugins/unreal/GenexEditorHelper/Content/Python/genex_loop/probes.py`)
- **Playtest record**: keeps outcome, findings and picks in the game folder (`src/plugins/unreal/playtest-record.ts`)
- **Godot play protocol**: JSON lines on stdin and stdout, step-locked (`src/plugins/godot/addon/genex/play_protocol.gd`)
- **Godot job runner**: import, check, run, capture with deadlines (`src/plugins/godot/godot-run.ts`)
- **Godot output parser**: errors with file and line (`src/plugins/godot/godot-output.ts`)
- **Unity play target**: input, shot, state through eval snippets (`src/plugins/unity/computer-play.ts`)
- **Unity command gate**: filters agent commands and paths (`src/plugins/unity/pipeline-gate.ts`)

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

### Test two players with two PIE clients in one editor process

An Unreal automation test sets 2 clients, PIE_Standalone and run-under-one-process, loads /Engine/Maps/Entry, starts PIE, then drives both game instances from latent commands. It waits until both report connected (60 s timeout), holds forward on client 1 for 1.5 s, and checks that client 1 moved at least 4 units and client 2 drew at least 2 of them (it draws about 100 ms behind). Server addresses come from environment variables; if they are missing the test fails, it does not skip. [`GenexPIETest.cpp:153`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayerEditor/Private/GenexPIETest.cpp#L153)

- Solves: A one-client test never shows that the other player sees anything.
- Check: Stop the server: the test must fail, not pass or skip.

### Prove prediction: it was exercised and never corrected

For client prediction that should match the server bit for bit, assert three things together: reconciliations happened (more than 0), visible corrections are 0 and the peak correction is at most 1e-6. The first guards against a vacuous pass. Before handing the client the collision world, the test also asserts that prediction is off with the reason world_mismatch, then that the world hash equals the room's and prediction turns on. [`GenexPIEFirstpersonTest.cpp:186`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayerEditor/Private/GenexPIEFirstpersonTest.cpp#L186)

- Solves: Zero corrections is also what you get when nothing was predicted.
- Check: Give the client a world with one box moved: the hash check and then the correction count must fail.

### Calibrate mouse look before using it

Push the mouse 10 px for one frame, wait 4 frames, and take gain = degrees turned / 10 per axis (bounded 0.01 to 10, sign kept, so inverted axes work). If nothing turned by 0.05 degrees, report that a menu or the game holds the mouse. Then each frame turn 40 % of the remaining angle, at most 20 degrees, which stays stable with a frame of lag; while tracking, move the yaw gain 30 % toward what each push of 3 px or more really turned. Aimed within 2.5 degrees. [`walk.py:549`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/walk.py#L549)

- Solves: Sensitivity, aim-down-sights and smoothing differ per game and change mid-aim.
- Check: Change the sensitivity and invert Y: the aim still settles.

### Unity: inject input through the Input System without flushing

Queue relative mouse motion with QueueDeltaStateEvent (y negated, wheel x 120) and do not call InputSystem.Update, which would consume the delta before game code reads it. Queue all keys of a combo in one state event per device so modifiers compose and wasPressedThisFrame fires. Move the aim, let one frame run, then press. Release in a finally block; call Update only to flush when the game is no longer playing. Legacy Input cannot be injected, so check ENABLE_INPUT_SYSTEM first and say so. [`computer-play-code.ts:25`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unity/computer-play-code.ts#L25)

- Solves: Scripted input that looks sent but the game never sees it.
- Check: Log mouse.delta.ReadValue() in Update while sending one motion.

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

### Judge a remote projectile by its pace frame to frame

On the watching client, for every frame compare the distance a bolt moved with speed x elapsed time, only for samples more than 5 ms apart, and fail above 0.5 units (bolt speed 18 per second). Also require: each shot is listed the same frame it is fired, each is confirmed under its predicted id, and the watcher saw at least 3 of 4 and at least 1 unit of travel. [`GenexPIEProjectileTest.cpp:141`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayerEditor/Private/GenexPIEProjectileTest.cpp#L141)

- Solves: A frozen or lag-interpolated projectile passes a simple exists check.
- Check: Draw foreign projectiles from interpolated history: the pace check must fail.

### Compare movement code bit for bit inside the engine build

One JSON file of inputs and expected states is shared by server and clients. An engine test replays it through the client step built with the engine's own compiler flags and compares the 64-bit patterns of each value (497 top-down and 3,536 first-person steps). The same run checks that the step with a broadphase gives the same bits as brute force, and that every collision world hashes to the value in the file. [`GenexCoreTests.cpp:142`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/multiplayer/GenexMultiplayer/Source/GenexMultiplayer/Private/Tests/GenexCoreTests.cpp#L142)

- Solves: Compiler float settings can change results that a separate unit test build never shows.
- Check: Turn on fast math for the module: the first differing case and step is printed.

### Run Unreal tests headless and read the report, not the exit code

Run UnrealEditor-Cmd with the project, -ExecCmds=Automation RunTests &lt;prefix>, -TestExit=Automation Test Queue Empty, -ReportExportPath=&lt;dir>, -unattended -nullrhi -nosound -nosplash -nopause -stdout. Read index.json (it may start with a byte-order mark). Without it, parse the 'Test Completed. Result={..} Name={..} Path={..}' lines; a run that crashed has no report. Count any state that is neither pass nor fail as not run, use a 30 minute deadline and kill the whole process tree. [`automation-tests.ts:80`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/automation-tests.ts#L80)

- Solves: Gives an agent a counted pass, fail and not-run result for Unreal code.
- Check: Plant a failing test and a crash: one counts as failed, the other leaves no index.json.

### A taken port leaves the editor MCP server silent for ever

Symptom: the editor is open but the MCP server never answers, often right after quitting a previous editor whose sockets still hold the port. Cause: Unreal logs 'LogHttpListener: Error: HttpListener unable to bind to 127.0.0.1:&lt;port>' and continues without that listener. Fix: scan the log for this line for your port and, if present, end that editor and open again. 'LogLoad: (Engine Initialization) Total time:' marks the end of loading; the server answers about a second later. [`editor-log.ts:55`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/editor-log.ts#L55)

- Solves: An agent otherwise waits or retries until its timeout.
- Check: Occupy the port before opening the editor and read the log.

### Detect an editor crash while a call waits

Remember the log's inode and size when the call starts and read only what is appended. A crash is a line 'appError called: &lt;msg>' or '=== Critical error: ==='; take the signal (SIG.. or EXCEPTION_..), up to 8 stack frames and name the first frame from the game's own module. Report when the stack has arrived, the process is gone, or one look later. A process missing for 2 looks in a row with no crash text is reported as exited. A new inode or a shorter file means a new log: read it from the start. [`editor-log.ts:545`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/editor-log.ts#L545)

- Solves: Turns a hung tool call into a cause and a function name.
- Check: Call a function that asserts from the game module and read the report.

### Split a game bot into fast moves and slow picking

The agent writes a pilot file: look() at 10 Hz of game time returns facts, moves() lists moves in preference order, and each move is a generator stepped once a frame. A decision model may pick (3 Hz), but if its answer takes 2 s it is dropped and list order wins; with nothing running the first move starts after 0.3 s. A running move is replaced only if it allows it and the new pick leads by 0.2 probability or is urgent. Success of a move is judged from game state. [`pilot.py:415`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/pilot.py#L415)

- Solves: A model call is too slow to play a game frame by frame; this also works with no model at all.
- Check: Run with the decider off: the pilot still reaches the goal by list order.

### A walk command that recovers and never steps off a ledge

Follow the nav mesh path (else a straight line), forcing the move action with a 0.25 s lease so a dead script lets go by itself. Progress means 30 cm closer to the waypoint within 1.5 s; else try in turn jump, side step left, right, replan (0.6 s each), then report stuck with the position. Release early by speed x 0.12 s, ease off over the last 3 m but not under 0.4 push (stick dead zone 0.2), arrive only under 100 cm/s. Without a nav path, stop if the floor 60 cm ahead is over 300 cm down. [`walk.py:471`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/walk.py#L471)

- Solves: Scripted movement overshoots, sticks on edges and falls off maps.
- Check: Send it past a low box, over a cliff edge and to a moving target.

### Dodge on the frame by reading the attack animation

Read the enemy's current montage, playhead and play rate every frame, and the times of its notifies once per montage. A hit notify has a word like hit, damage, trace, strike, swing or impact and none like check, combo, sound, fx, footstep, start, end. Seconds to the hit = (notify time - position) / rate. Press dodge once per hit when that is under 0.3 s; a new montage or a playhead that went back 0.05 s is a new attack. [`threat.py:56`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/threat.py#L56)

- Solves: A picked move arrives too late for a parry or dodge; combat tests then always lose.
- Check: Log each press with its time to hit and compare with hits taken.

### The UI is not in a high-resolution shot

Symptom: judge frames show no HUD or menu. Cause: HighResShot renders the 3D frame only; Slate draws the UI over the play view. Fix: take 'Shot showui' of the whole editor window, find the play view inside it by matching a quarter-size HighResShot (coarse 1/16, then 1/4), crop and cache the position. A shot request can land on the other viewport, so retry if the window shot is no bigger than the view (3 tries), and wait until the file size holds for 0.15 s before reading. [`screen.py:3`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/screen.py#L3)

- Solves: A HUD or a menu can block the game and the frames would not show it.
- Check: Show a full-screen red widget: it must appear in the returned shot.

### Test first-person meshes against the near clip plane

Build the near-plane rectangle from the camera (default 10 cm; camera or DefaultEngine.ini may override). For each visible mesh of the view target test overlap with its oriented box (separating axis), or for skinned meshes whether any bone, taken as 4 cm thick, reaches it. Apply the first-person field of view and scale first. The same probe flags post values outside readable ranges: motion blur over 0.7, exposure bias outside -3..4, bloom over 3, vignette over 0.8, chromatic aberration over 2, focal distance under 5 m. [`probes.py:441`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_loop/probes.py#L441)

- Solves: Weapons and arms cut open by the near plane are only visible at some angles.
- Check: Move the weapon mesh 8 cm toward the eye: clipping turns true.

### A background Unreal editor plays at a few frames per second

Symptom: a play test measures a slow game while the editor is behind another window. Cause: Use Less CPU when in Background. Fix: set bThrottleCPUWhenNotForeground to false on /Script/UnrealEd.Default__EditorPerformanceSettings, which changes the running editor and not the saved config, and read it first. The source warns that on a Mac, UE 5.8 with hardware ray tracing on then hangs the GPU, so lift it on Mac only when r.RayTracing is 0 (their report). [`editor-throttle.ts:32`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/editor-throttle.ts#L32)

- Solves: Frame-rate and timing checks are wrong on an unfocused editor.
- Check: Compare game frame rate with the editor in front and behind, before and after.

### Godot: check every script, scene and resource headless

Run an import first (godot --headless --path P --import), then a script that loads every gd, tscn, scn, tres and res under res:// (skipping dot folders) with CACHE_MODE_IGNORE and prints a count. Godot ends with exit code 0 either way, so parse lines starting SCRIPT ERROR:, ERROR:, USER ERROR: and the indented 'at: ... (res://file:line)' below, deduplicated. A missing count line means the check never finished. [`genex_check.gd:16`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/godot/scripts/genex_check.gd#L16)

- Solves: Finds parse errors and broken references in files the current scene never opens.
- Check: Add a syntax error to an unused script: it is listed with file and line.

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

### Error lines since a checkpoint, without engine noise

After each build step, read only log bytes after the saved offset and keep lines shaped 'Category: Error|Fatal: message'. Drop the categories that are never the game's (LogHttpConnection, LogHttpListener, LogModelContextProtocol, LogToolsetRegistry, LogEOS*, LogOnline*, LogPortal*), list each message once, at most 40 plus a count, and replace absolute paths with base names or paths from Source/. [`editor-log.ts:112`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/editor-log.ts#L112)

- Solves: A full Unreal log is too long and too noisy for an agent, and leaks home paths.
- Check: Plant one Blueprint runtime error: exactly one line comes back.

### Stop a bot that loops without progress

A run ends as stalled when no stage is done and no move worked for 30 game seconds, or one stage takes 120 s. A move that fails within 0.5 s twice in a row is withheld for 3 s. A wall clock cap of 4 x seconds + 10 ends it when the game clock stands. A broken look() 20 times in a row ends it as broken. Every run ends in one of done, failed, stalled, timed-out, stopped, broken. [`pilot.py:497`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/pilot.py#L497)

- Solves: A bot that bumps a wall looks busy for the whole budget.
- Check: Put the goal behind a locked door: the run ends stalled with the failed moves listed.

### Pressing a UI button by script skips hit testing

Broadcasting a UMG button's on_clicked works even when another widget covers the button, so a test can pass on a menu no player can use. The source still refuses invisible or disabled buttons and lists widget boxes in shot pixels, so compare boxes or click real pixels when the question is whether a player can press it. [`ui.py:112`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_play/ui.py#L112)

- Solves: Keeps a scripted menu test from proving too much.
- Check: Cover the button with a panel: a real click fails, the broadcast passes.

### Measure feet, facing and wheels in the running game

For every pawn trace down from 50 cm above its capsule bottom (50 m deep) to get the gap to the ground; if nothing is below, trace from 20 m above to tell under-the-floor from over nothing. Report the angle between facing and velocity (over 1 cm/s), whether the character is falling, whether its mesh is hidden, and how many wheels touch. [`probes.py:252`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unreal/GenexEditorHelper/Content/Python/genex_loop/probes.py#L252)

- Solves: A screenshot hides floating, sunk and backwards-walking characters.
- Check: Sink one pawn 30 cm and turn one by 180 degrees.

### Unity: hold input by game time and frames, with a wall bound

Wait until Time.timeAsDouble advanced by the hold and Time.frameCount rose; fail after 30 s wall as a stopped clock (paused, timeScale 0), and fail if game time went backwards (play restarted). Set Application.runInBackground for the session, keeping the old value before the write in case the reply is lost, and restore it on close. Stop only a play the agent itself started, tracked by a marker file written before the Play command. [`computer-play.ts:223`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unity/computer-play.ts#L223)

- Solves: A wall-clock hold on a stalled editor gives a different input each run.
- Check: Set timeScale 0 and send an input: it must fail, not return.

### Never save an unnamed Unity scene from a script

Symptom: the editor stops answering during an automated save. Cause: saving a scene with no name opens a system save dialog that the command server cannot see. Fix: list open scenes, save each dirty named scene by its path, then AssetDatabase.SaveAssets, only count the untitled ones, and give a new project a saved first scene at once. [`editor-life.ts:11`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unity/editor-life.ts#L11)

- Solves: Prevents an unattended run from hanging for good.
- Check: Open a new untitled scene and run the save step: it returns.

### Godot: stills need a window, so put it off screen

Use --headless only when no picture is needed: a headless script awaiting a drawn frame waits for ever. For stills run with --position -10000,-10000 --resolution 1280x720 --disable-vsync --fixed-fps 60, press keys on a frame timeline, await RenderingServer.frame_post_draw and save one PNG per camera in a chosen group. Give every job a deadline (here 30 s + 3 s per game second). A plain run is --fixed-fps 60 --quit-after seconds*60. [`godot-run.ts:252`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/godot/godot-run.ts#L252)

- Solves: Automated captures of Godot hang or cover the person's screen otherwise.
- Check: Run a capture with --headless and see it hit the deadline.

### Godot: read a stdin protocol one byte at a time

Symptom: an autoload that takes JSON commands on stdin answers late or never. Cause: per the source, a larger pipe read waits for a full buffer and a line read cannot tell an empty line from the end. Fix: read 1 byte in a thread and split on newline. Also set the node to PROCESS_MODE_ALWAYS with priority -1000000 so it runs first while the tree is paused, and after a scene reload await 2 frames before setting tick 0. [`play_protocol.gd:71`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/godot/addon/genex/play_protocol.gd#L71)

- Solves: Needed to drive a Godot game step by step from outside.
- Check: Send one short command and time the reply.

### Gate editor commands by catalogue name and real path

Let an agent run only the exact command names the editor lists, and deny run-C#-text, quit and root-widening under every old alias. Resolve each file parameter with links followed and require it inside the game folder, require a build's output folder, refuse menu items that quit or open another project, and check every operation of a batch, refusing $ references that cannot be read ahead. The source says this is a guardrail, not a sandbox. [`pipeline-gate.ts:34`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/src/plugins/unity/pipeline-gate.ts#L34)

- Solves: Aliases and batches bypass a naive deny list.
- Check: Call eval by its short alias and inside a batch: both are refused.

### A probe needs its own budget and an unresponsive mode

Give the run a budget of max(4 x soak - 120 s, soak + 360 s). Keep 90 s for writing evidence, drop optional phases first and shorten the soak rather than overrun. After 3 page calls in a row time out, treat the page as unresponsive for the rest of the run: read timeout 10 s to 2.5 s, input and screenshot 15 s to 4 s. The report says what was cut. [`probe-budget.ts:39`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/probe-budget.ts#L39)

- Solves: The source reports slow pages once ran past the grader and left no evidence at all.
- Check: Freeze the page main thread and confirm that a report is still written.

### A timed-out screenshot is still running

Racing a capture against a timeout does not cancel it, so retries pile up captures on a page that is already slow. Use one lane: keep it busy until the real promise settles, and refuse a second request as in flight. [`canvas-capture.ts:29`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/canvas-capture.ts#L29)

- Solves: Retries make a slow game look frozen.
- Check: Delay the capture 20 s with a 5 s timeout and ask twice.

### Keep the newest samples, not the first

The first version kept the first 4,000 camera samples and refused the rest, so the last entry, read as the camera now, froze mid-run and a verdict was computed from a stale slice. Use a ring buffer for samples and accumulate run-long figures (heading sweep, unwrapped by the short way round) as each sample arrives. [`instrument.ts:254`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/instrument.ts#L254)

- Solves: Long soaks silently judge old data.
- Check: Run past the buffer size, turn the camera, and read the last sample.

### Hear a web game by tapping connections to the speakers

Before page scripts run, wrap AudioContext and AudioNode.connect. When a node connects to the destination, also connect it to your own AnalyserNode (fftSize 2048) that goes nowhere, and sample RMS each frame; 0.002 counts as audible. Track new Audio() and audio tags separately for play events. [`instrument.ts:1194`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/instrument.ts#L1194)

- Solves: Says whether an input made a sound without changing what the player hears.
- Check: Trigger one effect and see RMS rise above 0.002.

### Latency: trust a fast pass, not a slow fail from a slow sampler

Target 200 ms to first pixel or sound change. A measurement under 200 ms passes at any sampler resolution; a slower one fails only if the sampler resolved 100 ms or finer, else it is unknown. No response at all from guessed verbs is unknown. [`ack.ts:97`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/phases/ack.ts#L97)

- Solves: A slow screenshot loop is not a slow game.
- Check: Throttle the sampler to 500 ms: no latency FAIL may appear.

### Refuse biased wording in a pairwise rubric by script

The rubric is fixed text, hashed, and refused if it matches incumbent, champion, challenger or 'keeps ties', contains a placeholder or a product-only contract. Five facets are asked separately (overall, works, visuals, feel, play). If one side has no build and the other has evidence, it forfeits with no model call. [`pairwise.ts:52`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/grade/pairwise.ts#L52)

- Solves: A rubric that names the old version biases the judge.
- Check: Add 'the incumbent keeps ties': loading must fail.

### A phone-size pass that only proves drawing

Open the game again in a 390x844 touch context at scale 3, poll up to 45 s for a canvas, tap the centre, wait 8 s and check that the canvas is not flat. HTTP 400 or more, or a failed capture, is unknown, not fail. It does not test layout or touch controls, and the source only flags it for a person. [`mobile.ts:23`](https://github.com/genex-games/genex-desktop/blob/26d6e8d9a92437489c74b01900c0d1310f9e68bd/scripts/evals/prober/phases/mobile.ts#L23)

- Solves: Catches a blank canvas on phones cheaply; do not report it as mobile support.
- Check: Give the canvas zero height under 500 px width.

## What nobody has read

- Unreal plugin backend, editor-mcp, editor-queue, launch, setup, blueprint-check, genex_build: budget; editor lifecycle and asset building
- GenexAuthoritySession.cpp and other multiplayer core, rest of GenexCoreTests and SubsystemTests, LocalPractice and WorldScene tests: budget
- Godot backend.ts and multiplayer GDScript; Unity backend, pipeline, editor-mcp, multiplayer C#: budget
- tests/conformance, docs/plugins.md, renderer UI: mostly repeats code or UI
