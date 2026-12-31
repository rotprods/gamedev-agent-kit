# Donchitos/Claude-Code-Game-Studios

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

take the check-harness ideas and evidence gates, not the studio roles

| | |
|---|---|
| Repository | [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios), commit `abc0de79d6` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 7 %: 495 of 7011 KB of text, on 2026-12-31 |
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

### Only one thing in the commit hook blocks

The pack's commit gate exits 2 only for data files that are not valid JSON (or cannot be checked). Missing design sections, hard-coded gameplay numbers and unowned TODOs are warnings; the push hook only warns on protected branches, with the blocking line commented out. All other 'gates' are prose or LLM verdicts. [`validate-commit.sh:491`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/hooks/validate-commit.sh#L491)

- Solves: Shows which parts of a large studio pack really hold.
- Check: Read the hooks for 'exit 2'.

### Count sinks that run out

For each currency state faucet rate, sink capacity and projected surplus over time, including sinks that end, such as a shop catalogue the player can buy out. With the sink question open the design is not approved. The balance report says NOT ASSESSED for values with no stated target and calls an economy loop with no sink critical. [`economy-designer.md:120`](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/agents/economy-designer.md#L120)

- Solves: Late-game inflation appears when one-off sinks are exhausted.
- Check: Simulate until the shop is empty and watch the balance.

## What nobody has read

- most of the 69 genre chipsets: same form; 21 read
- .claude/docs (templates, effects-map, config docs), docs/, UPGRADING, CHANGELOG: process and reference text
- most SKILL.md files, engine-specialist agents, studio-tests specs: same pattern; samples read
- yaml-helper.sh, session hooks, config, test-scaffold and registry scripts; bot-player and tune.js templates: plumbing, or outside the budget
