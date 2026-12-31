# Play a game with an agent

For finding out if a build can be entered, answers its controls and keeps running, and proving it. It does not tell if the
game is fun. The checklist and its verdicts are in the skill
[playtest-probe](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/playtest-probe/SKILL.md);
this guide says how to build the run behind it.

**How far to trust it.** All of it is **read**: seen in the source of
[genex-desktop](https://github.com/genex-games/genex-desktop),
[Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) or
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills). We ran none of it.
**Reported** marks an author's own measurement, **idea** something nobody tried.

**For a browser game** the skill has a program that does steps 1, 3 and 4: `drive_game.cjs`. That one we wrote and ran, on three small
games.

## Decide first

| Question | Choice |
|---|---|
| How is the game driven? | Browser: an injected script. Godot, Unity or native: a step protocol |
| Can it say its state? | A read-only function that returns a few stable values. Without it you have only pictures |
| What proves "entered"? | Name the witness before the first run (step 2) |
| How many fix rounds? | Set the number now, and let a script count it (step 9) |

**Short of time:** steps 2 to 4, with screenshots. Report the rest as not run.

## 1. Own the clock, chance and the input

If the same inputs give the same game, replay reaches any moment again.

For a web game, inject a driver before the game's first script, in a temporary copy, so that no test code enters the game:

- Replace `performance.now`, `Date.now` (fixed start date) and `Math.random` (a small seeded generator).
- Advance in steps of 1/60 s. If the game offers a step function, call it. Else take over `requestAnimationFrame` and the
  timers. CSS animations, workers and pointer lock are **not** covered by that.
- Send real keyboard, pointer, wheel and gamepad events. Draw only when you need a picture, for speed.
- Give each system its own random stream, derived from run seed, stream name and level number with a stable hash. Else one
  extra attack changes the next map.

For an engine, speak a small protocol of one JSON line per message: hello, screenshot, key, pointer, look, pause,
step (milliseconds), reset with seed, state, quit. The state carries:

- a checksum that changes only when the simulation changes;
- an echo of the input received;
- a `volatile` block for values that will not repeat.

| Trap | What you see | Do |
|---|---|---|
| Key down and up queued while paused | Both apply in one tick; the press is unseen | Send one press that lasts a tick |
| Hold timed by wall clock, slow editor | A long hold gives about 1 s of input | Game clock; wall cap `4 × s + 10` s |
| Unreal editor in the background | A few frames per second | `bThrottleCPUWhenNotForeground` = false (reported) |
| Unreal: a forced key stays forced | It fires again each frame | A hold of 0.15 s or less is a one-tick tap |
| Unreal: a forced mouse axis is released | The view moves back | Force it one frame, then zero one frame |
| Headless browser on virtual time | Screenshot shows frame one | Tick by timer after 100 ms without a frame |

**Check:** run the same seed and input log twice. State without `volatile`, and screen hashes, must be equal.

## 2. Confirm that the game was entered

Changed pixels prove nothing: it may be a menu or a loading card. Accept one of these witnesses:

- a pointer lock is held after your gesture;
- the start control that you clicked, or the "press any key" line, is gone;
- the camera moved (over 0.25 units or 5 degrees) and was not already moving while idle;
- the state says that play started.

If you saw a door and never opened it, every "does not respond" becomes **unknown**, never a pass.

A headless browser may refuse pointer lock. A fake lock from a wrapper around `requestPointerLock` proves nothing alone: count
mouse look as delivered only if the heading swept 5 degrees or more right after your mouse movements. Else input is unknown.

**Check:** with a start screen that it cannot click, every row says unknown, not fail.

## 3. Find dead controls

Two tests. Use both when you can.

**Replay with and without input** (needs step 1). Play the log up to the first key pressed in the play scene, run 60 more
steps, hash the screen. Run again from the same start with no input from that key on. Equal hashes: the controls do nothing.
If no key ever reached play, the row is not assessed.

**Against the idle noise** (no replay needed):

```text
threshold = max(3 × P95(idle_diffs), 0.004)
idle_diffs: frame differences with no input, at least 5 samples, as a share from 0 to 1. P95: 95th percentile.
A response is over the threshold AND over the largest difference in the 1.2 s before the press.
A sound response reaches 2 × P90 of the recent RMS level and at least 0.002 (full scale = 1).
```

Take a second idle baseline after entering: the drift of a menu is not that of the game.

**Direction keys.** Find the sideways shift from column sums of a 160 × 90 frame. Fail a pair of opposite keys only if both
shift the same way by 6 columns or more. Else unknown.

**Check:** remove the key listener in a copy: the row must say "does nothing".

## 4. Watch for a state that does not change

After each input, compare the state with the last one. Use the game's checksum, or drop fields that move by themselves
(clock, frame, fps, input echo, held keys). From the third unchanged input in a row, say that something holds the controls:
menu, cutscene, dead player, lost focus. If the game clock stood too, it is paused. This is a note, not a verdict.

For long runs, hash the screen every 60 steps and report **stuck** when it has not changed for 600 steps (10 s) while new
input was sent. A timer does not count. Also look for NaN and Infinity in the state.

Run these while anything plays. Report a kind on its 1st, 10th and 100th time, with a picture of the first:

| Detector | Starting value |
|---|---|
| Player position | not a finite number, or the player is gone |
| Falling | faster than 3 m/s for 8 game seconds |
| Teleport | over 20 m in one frame |
| Freeze | one frame over 0.75 s of wall time, skipping the first 3 s and screenshot stalls |

**Soak** 5 minutes, seeded, with the skill's input mix. A refused input still consumes its random draws. Cut it into 20 s
windows: in 80 % or more, change must exceed the larger of 0.004 and a quarter of the idle P95 (on a still screen
that P95 is 0, and any flicker would count as life). Call the heap unbounded only if, after dropping
the first 25 %, it grows over 100 KiB/s **and** ends over 1.6 times its start. In Chromium, start with
`--enable-precise-memory-info`.

**Check:** plant a freeze and a leak at minute 2; open a pause menu and send three keys.

## 5. Take a reference before a refactor

1. Before touching the code, play the old build twice with the same log and seed.
2. Only if the two runs match exactly is there a reference. Else the later comparison is **not assessed**.
3. After each step of the refactor, replay. Compare scene, state, screen and per-frame hashes (the source uses the last 2 s of
   3,600 steps). Leave out rows that depend on the browser or on timing.

**Check:** change one constant and see the comparison name the first row that differs.

Keep tuning values in one config file and list the ones the person liked. A script prints same, changed or gone for each.

## 6. Measure the sound offline

Replace `AudioContext` by an `OfflineAudioContext` (the source uses 22,050 Hz, at most 120 s) whose
`currentTime` is your clock and whose state reads `running`. Then report:

```text
a[i]: samples, full scale = 1. N: number of samples.
peak_dBFS = 20 × log10(max |a[i]|)
rms_dBFS  = 20 × log10(sqrt(sum(a[i]²) / N))
clipped   = count of |a[i]| >= 1
silent    = share of 100 ms windows below -60 dBFS
onset     = a 10 ms window above -40 dBFS, over twice the level of the window before, 50 ms or more after the last onset
```

- **Trap:** offline, `param.value = v` applies from time 0, so a mute set at 30 s silences the whole recording. Override the
  setter to call `setValueAtTime(v, clock)` and keep the value for reading.
- `<audio>` elements are not rendered: report them as not measured.
- **Check:** trigger three sounds: about 3 onsets, 0 clipped. More: [Sound for a game](game-audio.md).

## 7. Judge motion by numbers and strips

Do not judge motion from stills. Read the bones each frame:

```text
ratio(frame) = slowest ground speed among grounded feet / ground speed of the body
Use frames where the body moves at 50 cm/s or more and the frame step is 0.15 s or less.
grounded: within 6 cm of that foot's floor height (10th percentile of its height under the body).
Report the median. Above 0.30: the feet slide.
```

The author reports 0.14 to 0.23 on a fixed duel, 1.0 with the bug put back, 0.49 with a run animation restarted each frame.

For a judge that reads pictures, send up to 24 full-size frames in order, each labelled with game time and the gap to the one
before. Ask it to compare body travel with foot steps, find pose jumps, and say when frames cannot answer. The author reports
that a sheet of tiny frames let a judge call sliding feet planted.

**Unreal trap:** a high-resolution shot stops the game clock while it renders (about 1 s at 1280 × 720, reported). Frames
asked by wall time can be identical, or jump 0.4 s. Ask one shot at a time, schedule by game time, set global time dilation to
0.0001 until the file is on disk plus one frame, and pause your wall-clock timeouts.

**Check:** files in a row differ and their time gaps are even.

## 8. Two players

Two tabs on one machine hide every latency bug: build the bad link of [several players](multiplayer.md). For a server that decides the state:

1. Run 30 game seconds with random and hostile bots. Time is `tick × step` and chance is seeded: no real clock, no timers.
2. Replay the seeded run twice and compare state hashes. Planted `Math.random` or a global counter must make them differ.
3. Add 3 bots that wander and fire, 75 ms each way, then 120 ms of jitter. Ping reads just over 150 ms; others move
   smoothly; a shot on a target as drawn hits, a dodged one misses; leaving and rejoining leaves no ghost body.
4. Attack your own messages: empty, wrong types, huge and negative numbers, very long strings, other players' objects, bursts.
   Read server state before and after. Never do this where live saved data is reachable.

Say what was not exercised.

## 9. Keep evidence, and stop

- A run with input passes only if a state or text check **and then** a screenshot come after the last input.
- A "pass" needs a file that exists or a number. "Not assessed" needs a reason.
- With each screenshot or review, store a content hash of every file it covers. Changed hash: the evidence is stale. File
  times are not enough.
- Store the best build's hash. After a rejected change, check that the file on disk is that build again.
- Let a script count rounds and refuse more. The sources differ: one allows run, fix, one re-run; another offers 3 to 32
  passes, with a rethink after two discards in a row. Start with 3 (idea).
- Exit code 0 is not a pass: Godot can give it after a script error. Scan the output for error lines.

Who may refuse: [Which jobs deserve a separate agent](agent-roles.md).

## When the probe is wrong

| What you see | Cause | Do |
|---|---|---|
| Judge scores floor or a loading card | Your drag pitched the camera; frames before entry | Restore pitch; drop those frames |
| Run leaves the game | A random click hit "Sign in" | Check the name of what you click; refuse it |
| "Renderer crashed" | A library dropped a throwaway WebGL context | Fail only if it is not restored and frames stop for 2 s |
| "Slow response" | Your screenshot loop is slow | Fail latency only if you sample every 100 ms or finer |

Before you trust the harness, run it on an empty page, a broken build and one good small game. Plant each fault once and see
it reported ([see each check
fail once](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/see-each-check-fail-once.md)).

[Sources, one by one](../sources/README.md)
