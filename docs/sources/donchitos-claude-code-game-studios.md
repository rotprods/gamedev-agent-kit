# Donchitos/Claude-Code-Game-Studios

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

take the check-harness ideas and evidence gates, not the studio roles

| | |
|---|---|
| Repository | [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios), commit `abc0de79d6` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 12 %: 867 of 7011 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Game brief"]
  n1["Genre sheets"]
  n2["System ownership"]
  n3["Skills"]
  n4["Agents"]
  n5["One-shot game"]
  n6["Check driver"]
  n7["Run script"]
  n8["Page shot"]
  n9["Small check"]
  n10["Grow replay"]
  n11["Hooks"]
  n12["Receipts"]
  n13["Studio tests"]
  n14["bot.js (BOT.end, BOT.lose)"]
  n15["one-shot-run.sh"]
  n16["window.game"]
  n17["TSV rows"]
  n18["config values with min, max, step"]
  n19["tune.js panel"]
  n20["one-shot-tune.sh"]
  n21["feel-log.md"]
  n1 -->|feeds| n0
  n2 -->|configures| n0
  n3 -->|calls| n4
  n0 -->|feeds| n5
  n9 -->|calls| n7
  n7 -->|configures| n6
  n7 -->|calls| n8
  n6 -->|checks| n5
  n0 -->|feeds| n9
  n10 -->|calls| n7
  n11 -->|checks| n3
  n12 -->|feeds| n3
  n13 -->|checks| n3
  n3 -->|calls| n9
  n15 -->|configures| n6
  n14 -->|feeds| n6
  n6 -->|calls| n16
  n6 -->|streams| n17
  n18 -->|feeds| n19
  n19 -->|feeds| n20
  n20 -->|checks| n18
  n20 -->|streams| n21
```

- **Game brief**: person's words, features, keep pins (`.claude/docs/templates/game-brief.md`)
- **Genre sheets**: defaults and feel lines per genre (`.claude/genres/chipsets.yaml`)
- **System ownership**: which genre leads each system (`.claude/genres/mashups.md`)
- **Skills**: slash workflows that drive the work (`.claude/skills`)
- **Agents**: role files spawned by team skills (`.claude/agents`)
- **One-shot game**: index.html plus config.js with a test hook (`.claude/engines/web/scaffold/src/hook.ts`)
- **Check driver**: fixes clock and chance, sends input, measures (`.claude/scripts/one-shot-driver.js`)
- **Run script**: copies game, injects driver, TSV rows (`.claude/scripts/one-shot-run.sh`)
- **Page shot**: headless browser screenshot (`.claude/scripts/page-shot.sh`)
- **Small check**: keys, text, brief items, record refusal (`.claude/scripts/one-shot-check.sh`)
- **Grow replay**: before and after same-seed comparison (`.claude/scripts/one-shot-grow.sh`)
- **Hooks**: commit, push, read, write guards (`.claude/settings.json`)
- **Receipts**: content hashes of reviewed files (`.claude/scripts/review-receipts.sh`)
- **Studio tests**: text-reading specs and rubric for skills (`studio-tests/README.md`)
- **bot.js (BOT.end, BOT.lose)**: plays the game by returning keys (`.claude/scripts/one-shot-run.sh`)
- **one-shot-run.sh**: injects driver and bot, sets seed, cap and limit (`.claude/scripts/one-shot-run.sh`)
- **window.game**: step, state, scene, events (`.claude/scripts/one-shot-driver.js`)
- **TSV rows**: loop, pressure, frametime, noexit, nonfinite (`.claude/scripts/one-shot-driver.js`)
- **config values with min, max, step**: all tunable numbers (`.claude/docs/templates/one-shot-lean/tune.js`)
- **tune.js panel**: live sliders, copies a block (`.claude/docs/templates/one-shot-lean/tune.js`)
- **one-shot-tune.sh**: checks and writes tuned values (`.claude/scripts/one-shot-tune.sh`)
- **feel-log.md**: date, value change, the person's words (`.claude/scripts/one-shot-tune.sh`)

## What we took from it

### Drive a web game on a check-owned clock

A driver script is injected before the game's first script, in a temp copy, so no test code enters the game. It replaces performance.now, Date.now (fixed epoch) and Math.random (mulberry32 from a seed), steps the game at 1/60 s through window.game.step(1,false), sends real keyboard, pointer, wheel and virtual gamepad events, and draws only once per simulated second. A game without that hook is still driven by taking over requestAnimationFrame and the timers (not covered: CSS animations, workers, pointer lock). [`one-shot-driver.js:4`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L4)

- Solves: Same inputs give the same game, and any moment can be reached again by replay.
- Check: Run the same input log twice and compare the scene, state and screen-hash rows.

### Prove the game answers the keys: replay with and without them

Play the input log to the first key pressed in the play scene, run 60 more steps, and hash the screen. Run again from the same start with no input from that step on. Equal hashes mean the controls do nothing ('responds same'). If no key ever reached play, the row is not_assessed, not a pass. [`one-shot-check.sh:439`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-check.sh#L439)

- Solves: A screen that animates looks alive even when input is dead.
- Check: Unplug the key listener and watch the row turn to 'same'.

### Render game audio offline and measure it

Replace AudioContext with an OfflineAudioContext (22,050 Hz, at most 120 s) whose currentTime is the check's clock and whose state reads 'running'. After the run, report peak dBFS, clipped samples (|a|>=1), RMS dBFS, silent share (100 ms windows below -60 dBFS) and a count of sound onsets: a 10 ms window above -40 dBFS, over twice the one before, at least 50 ms after the last. [`one-shot-driver.js:172`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L172)

- Solves: An agent cannot hear; this shows that sounds fired, and finds silence or clipping.
- Check: Play a log that triggers three sounds; expect about 3 onsets and 0 clipped. Audio from &lt;audio> elements is only reported as 'media', not rendered.

### Headless screenshots can freeze on the first frame

A headless browser on a virtual time budget runs timers but almost no animation frames, so a delayed screenshot shows the first frame. The loop keeps requestAnimationFrame and adds a 50 ms timer that ticks when no frame has come for 100 ms on a visible page. Frame time is clamped to 0.25 s so a stall does not fast-forward. [`main.ts:117`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/engines/web/scaffold/src/main.ts#L117)

- Solves: Stops false 'the game is frozen' or wrong-moment shots.
- Check: Screenshot after 2 s of virtual time and check the game has moved.

### Measure HUD text from the draw calls

Wrap fillText and strokeText while one frame is recorded, map each box through buffer canvases to the window, take glyph height scaled to 1080p and WCAG contrast against the median-luminance pixel behind it. Flag text outside the window, under 14 px at 1080p or under 3:1, and pairs of different texts whose boxes overlap by a quarter of the smaller one. [`one-shot-2c-self-check.md:57`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/prototype/references/one-shot-2c-self-check.md#L57)

- Solves: Clipped, tiny or unreadable UI that a picture glance misses.
- Check: Draw a label half off screen and one grey on grey; both must be listed.

### Reference run twice before comparing anything

Before a refactor or port, play the old build twice with the same log and seed. Only if the two runs' rows match exactly is it a reference; if not, the later comparison is NOT ASSESSED. Each step (copy into new tooling, then TypeScript split) must reproduce scene, state, screen and per-step frame hashes of the last 2 s of a 3600-step run; browser and timing rows are dropped before comparing. [`one-shot-grow.sh:389`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-grow.sh#L389)

- Solves: Proves a refactor changed nothing, and catches non-determinism that would make the proof meaningless.
- Check: Change one constant and see 'match no' with the first differing row.

### Pin the values the user loves

A 'Keep' line in the brief may end 'pins: key value, ...' naming entries of config.js. Before every check a script compares each pin with the file and prints same, changed or gone. Every tuning value must live in that file with value, min, max and step. [`one-shot-check.sh:117`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-check.sh#L117)

- Solves: A later tuning change silently undoes what the person liked.
- Check: Edit a pinned value and run with --keep.

### A pass needs evidence on disk or a number

Each Features item, First-minute and Challenge sentence and Look line of the brief gets an id. The record step refuses to write results while an item is unlisted, or a 'pass' has neither an existing file nor a number; 'not_assessed' needs a reason. It also refuses boots=pass if the rows show a crash or blank screen, and shot=pass with no screenshot. [`one-shot-check.sh:201`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-check.sh#L201)

- Solves: Stops an agent from marking work done that nobody looked at.
- Check: Give a pass with evidence 'ok'; the script must refuse.

### Content hashes show stale evidence and reviews

Each screenshot or review is stored with a SHA-1 line for every file it covers. A later check prints UNCHANGED, CHANGED, NEW or GONE per file (and per ## section for documents). mtime and git status are not used: restores and sync can keep old mtimes on new content. [`review-receipts.sh:5`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/review-receipts.sh#L5)

- Solves: Evidence taken before an edit must not count for the edited code.
- Check: Edit a stamped file and run check: CHANGED.

### Combine genres by giving each system one owner

For a mashup, name for each system which parent leads it: input and camera go to the genre whose verb repeats most; death and saving to the one whose stakes are wanted; progression and economy to the one whose choices shape a run; rules, enemies and structure likewise; a theme decides none. Write the 'seam', the one moment where one parent's verb changes the other's system, end the first minute on it and build it first. [`mashups.md:25`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/mashups.md#L25)

- Solves: Stops two half games glued together.
- Check: Each system in the brief names one genre.

### Two scripted players: one must win, one must lose

The game folder holds bot.js with window.BOT.end and window.BOT.lose. The check calls the bot once per fixed step (60 a second) with a frozen {scene, copy of state}; it returns the keys to hold, so it can play but never change the game. The run ends 300 steps after results or over, half a second after leaving it, or at a 600 s cap, and a throwing bot is its own result row. The repository ships no bot, and the current build skill tells the agent to write none. [`one-shot-driver.js:559`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L559)

- Solves: Proves that both endings can be reached through the real controls.
- Check: Run BOT.end and BOT.lose; each must report an end row with the expected scene. A missing bot is 'not assessed', never a pass.

### Pity timers raise the real drop rate above the table

The economy template lists 12% rare with a 10-drop pity and 3% legendary with a 30-drop pity beside rates that sum to 100%. With independent pity counters the mean number of draws is (1-(1-p)^N)/p, so the effective rates are about 16.6% and 5.0%, not 12% and 3%. About 41% of legendaries come from the pity (0.97^29). Tune with the effective rate, or solve for a lower base rate. [`economy-model.md:90`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/economy-model.md#L90)

- Solves: An economy balanced on the written rate hands out far more rare items than planned.
- Check: Simulate 100,000 draws with the pity and compare the observed rate with the design target. The figures here are computed from the formula, not simulated.

### A tuned value is only valid against the value it replaced

The tweak panel builds a slider for every config entry with value, min, max and step, and buttons for every word entry with options. A value saved in localStorage is stored as {value, was}; it is applied only while the config still holds 'was' and the value still fits, otherwise it is dropped. Save also copies a text block of 'key old → new' lines. The panel works only on file: or localhost, is left out of shared builds and hides its hint under automation. [`tune.js:45`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/one-shot-lean/tune.js#L45)

- Solves: Stale browser tuning silently overriding an edited config file.
- Check: Save a value, change the same key in the config, reload: the file's value must win.

### Prove every level or board can be cleared

Three proofs by genre. Made levels: a level is saved only after its maker plays it to the goal. Physics puzzles, which no solver can search: fixed time step and a recorded input clear kept per level. Logic puzzles: a solver shows the board is solvable by reasoning from the first move, with a safe first click and no guess. Generated runner chunks must each be passable at the current speed. [`physics-puzzle.md:4`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/physics-puzzle.md#L4)

- Solves: Unwinnable content that only a player discovers.
- Check: Replay each recorded clear in CI; run the solver over many seeds and fail on any unsolved board.

### Offline audio trap: param.value applies at time 0

In an offline render a plain `param.value = v` takes effect at the render's start, so a mute set at 30 s silences the whole recording. The fix is to override the AudioParam value setter to call setValueAtTime(v, clock) and to return the stored value on read. [`one-shot-driver.js:135`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L135)

- Solves: Otherwise the audio check reports silence for a game that sounds fine.
- Check: Mute late in a run and check the earlier sounds still appear.

### Software WebGL in headless: cheap render, then a real-time retry

Checks add render=cheap (half resolution, no shadows, antialias or post effects) because a three.js city took about 6 s a frame in software at full cost. If the virtual-time screenshot hits the cap with no picture, retry once with Chrome's --timeout at half the cap: one city gave no picture in 900 s with a time budget and gave one in 66 s this way (author's numbers). SwiftShader flags: --use-gl=angle --use-angle=swiftshader-webgl --enable-unsafe-swiftshader. [`page-shot.sh:46`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/page-shot.sh#L46)

- Solves: 3D screenshots on a machine without a GPU.
- Check: Time one shot with and without render=cheap.

### Stuck detector: input in, screen unchanged

Once per 60 steps draw and hash the screen. Report 'stuck' when the hash has not changed for 600 steps (10 s) while new inputs were sent. A timer in the state does not count. The same pass walks the state (depth 4) for NaN or Infinity, and reports end screens that never leave and staged failures that never recover. [`one-shot-driver.js:686`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L686)

- Solves: Finds softlocks without knowing the game.
- Check: Block the exit of an end screen and run the log.

### The user's look words must be shown or declared missed

A regex pulls view and style words from the user's own text (2.5D, isometric, low poly, cel shaded, 'like X' ...). Each must be in a table with how the game shows it and a screenshot that exists, or with 'miss: why'. [`one-shot-check.sh:181`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-check.sh#L181)

- Solves: Agents swap the asked look for an easier one without saying.
- Check: Ask for 'isometric' and omit the row: record refuses.

### Hard cap on check-and-fix rounds, enforced by the script

The check script counts its played runs in a file and refuses a third run in a round (exit 2): one run, one fix round, one re-run, then the rest is reported as still broken. Recording the results resets the count. [`one-shot-check.sh:381`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-check.sh#L381)

- Solves: Stops endless polishing loops that prose limits do not stop.
- Check: Call it three times in a round.

### Hook messages can reach nobody

PreToolUse/PostToolUse stderr with exit 0 goes only to the debug log, and exit 1 shows it to the user but not to Claude. Warnings must be sent as hook JSON (systemMessage for the person, additionalContext for Claude); errors for Claude need exit 2. PostToolUse cannot block: the file is already written. A hook's default on timeout or crash lets the call through. [`validate-push.sh:272`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/hooks/validate-push.sh#L272)

- Solves: Guards that look installed but never inform the agent.
- Check: Trigger each hook once and look for its text in the transcript.

### Refuse a whole-file read of a big design doc

A PreToolUse hook on Read refuses a read with no offset or limit of files over 40 KB under design/, docs/architecture/ and session-state/, and answers with up to 40 headings and their line numbers, so the retry reads one section. A ranged read always passes; the bar and switch are settings. [`validate-read.sh:16`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/hooks/validate-read.sh#L16)

- Solves: One whole read can cost tens of thousands of tokens.
- Check: Read a 50 KB doc without offset.

### Spec tests of skills read the files; they never run the skill

The pack has a catalog, a rubric per category and a spec per skill and agent (fixtures, cases, assertions), but all modes only judge the text of the skill with the model; skill-improve keeps a change if the count of static and category FAILs and WARNs drops, else offers restore. The files say this: behaviour shows only when a real request runs in a throwaway project, per model, with and without the skill. [`SKILL.md:33`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/skill-test/SKILL.md#L33)

- Solves: A green skill-test is not evidence that the skill works.
- Check: Look for any step that executes a skill: there is none in skill-test.

### Gate authoring rules: derived coverage and unwritten keys

Before defaulting an absent setting, check that something writes it: a key with a reader and no writer takes the default branch on every project. A gate should derive the set it covers from the repo, not from a list, and must assert a token that cannot match by accident ('unity' also matches 'community'). [`skill-authoring.md:40`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/rules/skill-authoring.md#L40)

- Solves: Common ways a check silently covers less than it claims.
- Check: Add a new file of the class and see the gate include it.

### Genre sheets give defaults with a reason and an exit, not numbers

69 one-page genre sheets list 'Card defaults' and 'Feel' lines, each 'what, Why, Break it when' (e.g. stealth: sight cones drawn, suspicion fills faster near and in light, guard searches last seen spot; idle: prestige shows the gain before reset). They give no timings or ranges and say they are the model's reading, not measured; some say the research is missing. [`chipsets.yaml:5`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets.yaml#L5)

- Solves: A compact checklist of what players expect; no tuning data.
- Check: Use a sheet to write the brief, then check each line in the built game.

### Pressure number from the game itself

The game keeps state.margin in play: 1 safe, 0 lost (health left, food left, distance to the wall). The check reports the lowest value and its step, the mean and the share of play at or under 0.25. It gives numbers only and never judges difficulty. [`one-shot-driver.js:667`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L667)

- Solves: A cheap sign of a game that is never tense or always losing.
- Check: Run an idle bot and an active one and compare the two rows.

### Formula spec must give the output range and what causes each end

Every formula needs: named expression, variable table with types and ranges, clamped or not with the minimum and maximum over those ranges and the inputs that give them, and a worked example. A reachable unusable value (negative damage, divide by zero) is flagged. [`systems-designer.md:104`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/systems-designer.md#L104)

- Solves: Balance bugs hide at the ends of the variable ranges.
- Check: Evaluate the formula at all range corners.

### A script writes tuned values back and refuses the unsafe ones

The pasted block is applied by a script, one row per line: set, same, moved (the file no longer holds the old value), out_of_range, unknown, unreadable, bad_line, other_game. It writes only the number, keeps the comment and line ends, refuses a block from another game, and logs date, key, old, new and the person's words. Widening min or max happens only when the person asks. [`one-shot-tune.sh:178`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-tune.sh#L178)

- Solves: An agent that retypes tuning numbers by hand can miss one, overwrite a newer value or leave the range.
- Check: Feed a block with one stale, one out-of-range and one good line: only the good one changes.

### Judge a physics shot only when everything is at rest

Run physics on a fixed step, never the frame rate, so the same shot gives the same result. Judge only after all bodies have come to rest; a wobbling tower can still fall. Keep a recorded clear for each level. [`physics-puzzle.md:15`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/physics-puzzle.md#L15)

- Solves: False misses, and a puzzle that cannot be solved twice.
- Check: Run the recorded shot at two different frame rates and compare the final state.

### Count the steps of the core loop from the game itself

The game logs loop events of kind act, result and reward, and keeps state.beat (show, try, test). The check reports how often each happened, the step of the first reward, acts after it (repeat), deaths, restarts, acts inside the try beat, and whether each ending had something gained. [`one-shot-driver.js:609`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L609)

- Solves: A build that renders and takes input but never rewards, never repeats or cannot restart.
- Check: Our advice (idea; the source sets no such rule): a bot run shows act, result and reward above 0 and a restart after a loss.

### End screen with no exit, failure with no recovery

Two rows cost a few lines. noexit: an end scene was reached and never left during the extra steps. norecover: the game set state.staged while showing a planned failure and the run ended with it still set. Both are skipped after a crash. [`one-shot-driver.js:702`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L702)

- Solves: Soft locks after winning, dying or a scripted setback.
- Check: Plant a results screen that ignores input; the row must appear.

### Scan the live state for NaN and Infinity

Every 60 steps and at the end, walk the game state to depth 4 and the first 200 keys of each object, and report each path holding a non-finite number once. [`one-shot-driver.js:544`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L544)

- Solves: A NaN in a position or timer spreads quietly and shows later as a vanished object or a dead control.
- Check: Set one value to 0/0 in a test build; the path must be named.

### Headless resize wipes the canvas before the picture

Headless Chrome can set the window to its final size just before taking the screenshot. A game that resizes its canvas on that event has then cleared it. The driver draws and measures the frame again on every resize and keeps the last measurement. [`one-shot-driver.js:717`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L717)

- Solves: Black or empty screenshots from a game that works.
- Check: Fire a resize just before capture and compare with the earlier frame.

### Answer "too easy" with a rule, then with numbers

When the complaint is that the game is too easy or every part is the same, add at least one rule that raises pressure or gives a new choice (an escalating threat, a chase, a new hazard or tool), and only then move numbers. Plain tuning goes into config values, never into game code. [`one-shot-4-change.md:69`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/prototype/references/one-shot-4-change.md#L69)

- Solves: Raising health and damage makes the same play longer, not harder or more varied.
- Check: The change list for such a note names a new rule, not only values.

### Balance verdict is healthy only if every value had a target

Each data value is compared with its target (a registry value or a design range). A value with no target is listed as 'no stated range, not judged' and the verdict is NOT ASSESSED, not HEALTHY. A range is never inferred from the data itself. A registry value beats a stale range in a design doc. The spec is a text test; the skill was not run. [`balance-check.md:213`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/studio-tests/skills/analysis/balance-check.md#L213)

- Solves: An agent invents a plausible range and passes its own numbers.
- Check: Add an orphan stat to a fixture: the verdict must not be HEALTHY.

### Depth-lane brawlers need line-up help

In a side view with a strip of depth, a swing can look like a hit and miss because the fighter stands a little higher or lower. Attacks should nudge the attacker into line with the enemy they face. [`beat-em-up.md:26`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/beat-em-up.md#L26)

- Solves: The old complaint of the genre: hits that visibly connect and do nothing.
- Check: Offset the target by half the depth tolerance and attack; it must connect.

### A # comment breaks a .gdextension file

A .gdextension file uses Godot's ConfigFile format, where only ';' starts a comment. A '#' after a value becomes part of the next key, swallows the [libraries] header, and the extension fails to load. Also: an extension built for a later 4.x does not load in an earlier one. [`godot-gdextension-specialist.md:250`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/godot-gdextension-specialist.md#L250)

- Solves: A silent native-library load failure from an innocent comment.
- Check: Lint .gdextension files for '#'.

### Rules for hand-editing Godot scene files

Never change format=, never reuse an ext_resource or sub_resource id, drop unique_id= when copying a node (4.6+), never invent a uid://, never hand-edit TileMapLayer or GridMap data, commit and move .uid files with their script. Then run godot --headless --path . --import and open the scene once. [`godot-gdscript-specialist.md:261`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/godot-gdscript-specialist.md#L261)

- Solves: A broken hand edit can drop references with no error.
- Check: A script can check duplicate ids and orphan .uid files, then run the headless import.

### Only one thing in the commit hook blocks

The pack's commit gate exits 2 only for data files that are not valid JSON (or cannot be checked). Missing design sections, hard-coded gameplay numbers and unowned TODOs are warnings; the push hook only warns on protected branches, with the blocking line commented out. All other 'gates' are prose or LLM verdicts. [`validate-commit.sh:491`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/hooks/validate-commit.sh#L491)

- Solves: Shows which parts of a large studio pack really hold.
- Check: Read the hooks for 'exit 2'.

### Count sinks that run out

For each currency state faucet rate, sink capacity and projected surplus over time, including sinks that end, such as a shop catalogue the player can buy out. With the sink question open the design is not approved. The balance report says NOT ASSESSED for values with no stated target and calls an economy loop with no sink critical. [`economy-designer.md:120`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/economy-designer.md#L120)

- Solves: Late-game inflation appears when one-off sinks are exhausted.
- Check: Simulate until the shop is empty and watch the balance.

### Live sliders must give the keyboard back to the game

A focused range slider takes the arrow keys. The panel blurs the slider on pointerup and each option button after its click, stops keydown from leaving the panel, and listens for its toggle key on the capture phase so it runs before the game's handlers. Slider values are rounded to the number of decimals of the step. [`tune.js:121`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/one-shot-lean/tune.js#L121)

- Solves: After one drag the character no longer moves, or the sliders move instead.
- Check: Drag a slider, then press an arrow: the game must react and the value must stay.

### Changing digits need one width

For each font that draws a digit, measure '0' to '9' with measureText. A spread under 0.01 px is tabular; anything more is proportional. [`one-shot-driver.js:590`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/one-shot-driver.js#L590)

- Solves: Scores and timers that jitter as they count.
- Check: Read the digits row for every HUD font.

### Starting economy targets are placeholders, not results

The template proposes a sink-to-source ratio of 0.7 to 0.9, wealth Gini under 0.4 with a warning above 0.5, and under 5% of players at the currency cap with a warning above 10%. All are bracketed defaults with no data behind them; its simulation section is empty. [`economy-model.md:60`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/economy-model.md#L60)

- Solves: Gives a first band to measure a simulated economy against.
- Check: Simulate play sessions and report the three figures.

### Hit areas smaller than the sprite, pickup areas larger

Put the player's hit area a little inside the sprite and the catch area for pickups a little outside it. Bullet games shrink it to a small core and draw enemy shots over every effect; each pattern leaves a way through and no spot is safe from all patterns. [`arcade-classic.md:27`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/arcade-classic.md#L27)

- Solves: A near miss looks like one, and a grab that looks like a grab counts.
- Check: Draw the hit shapes over a capture.

### Shown odds and softened misses contradict each other

The tactics sheet asks that the shown hit chance is the real one and also that a run of misses is softened. Softening changes the real probability after a miss. Either show the adjusted chance for the next roll or say that the number is the base chance. [`tactical-rpg.md:11`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/tactical-rpg.md#L11)

- Solves: Players, and tests, find a hit rate that differs from the screen.
- Check: Roll many attacks at a shown 50% and compare, split by the previous result.

### A bot partner or rival needs written limits

Rivals react after a human delay, miss sometimes and never see through walls. A co-op partner never gets the player caught, never blocks a door and revives them. The sheets give no delay or accuracy numbers. [`co-op.md:11`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/genres/chipsets/co-op.md#L11)

- Solves: Perfect or clumsy bots make one-player modes feel unfair.
- Check: Log the bot's reaction times and line-of-sight checks in a bot run.

### Do not edit Unity YAML while an editor may be open

With the Editor reachable (open, or through its command line or MCP tools), change scenes and prefabs through it: its next save can overwrite a file edit. If unsure, treat it as reachable. With none, keep every fileID and guid, never invent a GUID or touch .meta files, and open the scene afterwards. [`unity-specialist.md:106`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/unity-specialist.md#L106)

- Solves: Edits that vanish or conflict, and broken references.
- Check: After an edit, open the scene and check for missing references.

### Unreal GAS tags match only their own parents

Applying 'Stunned' and checking 'Status.Stunned' are two different tags; hierarchical matching only matches a tag to its parents. Apply and query the same full tag. A stacking rule governs one effect only: several effects pushing an attribute out of range must be clamped in the AttributeSet. [`ue-gas-specialist.md:127`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/ue-gas-specialist.md#L127)

- Solves: A stun or buff that applies and is never detected.
- Check: Grep applied and queried tag names and compare the full strings.

### Per-pass frame budget as a first split

At 60 frames per second the agents propose: opaque geometry 4-6 ms, shadows 2-3, transparency and particles 1-2, post 1-2, UI under 1 to 2; draw calls under 2000 on PC and 500 on mobile; variants under 500 per shader. These are unsourced starting targets. [`unity-shader-specialist.md:146`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/unity-shader-specialist.md#L146)

- Solves: Gives each pass a number to be judged against before profiling exists.
- Check: Compare with a GPU profile on the target machine.

## What nobody has read

- genre sheets mmo, party-game, cozy-cleanup, skate-and-surf, sailing, pet-raising, hidden-object; parts of puzzle-platformer, co-op, sandbox, parkour: same form, low yield
- .claude/docs/effects-map.md (beyond its head), other docs, UPGRADING, yaml-helper and config scripts: settings documentation and plumbing
- agents: live-ops, lead, engine, gameplay, ui, tools, ux, accessibility, sound, prototyper; tails of godot-specialist and godot-shader: outside budget
- most studio-tests specs, team-* and process skills, prototype references 1-9 and card files: process text
