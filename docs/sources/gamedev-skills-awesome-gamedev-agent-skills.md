# gamedev-skills/awesome-gamedev-agent-skills

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

rewrite the checks and processes in our words; the hook and full pack are not needed

| | |
|---|---|
| Repository | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `87a50afff2` |
| Licence | Apache-2.0 (LICENSE and NOTICE) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 18 %: 515 of 2838 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Router skill"]
  n1["Session-start hook"]
  n2["83 SKILL.md folders"]
  n3["Read-only project checkers"]
  n4["Browser replay runner"]
  n5["Game-loop journal"]
  n6["Jump tuner"]
  n7["Skill validator"]
  n8["Trigger eval runner"]
  n9["Unit, engine and browser tests"]
  n10["CI workflow"]
  n1 -->|configures| n0
  n0 -->|calls| n2
  n2 -->|calls| n3
  n2 -->|calls| n4
  n4 -->|feeds| n5
  n2 -->|calls| n5
  n2 -->|calls| n6
  n7 -->|checks| n2
  n8 -->|checks| n2
  n9 -->|checks| n3
  n9 -->|checks| n2
  n10 -->|calls| n7
  n10 -->|calls| n8
  n10 -->|calls| n9
```

- **Router skill**: picks one skill from engine files and task (`router/SKILL.md`)
- **Session-start hook**: echoes a line telling the agent to load the router (`.claude-plugin/marketplace.json`)
- **83 SKILL.md folders**: instructions plus references and scripts (`skills`)
- **Read-only project checkers**: lint Unity, Godot, Defold, Steam, docs, build size (`skills/unity/unity-build-size/scripts/check_unity_build_size.py`)
- **Browser replay runner**: runs a JSON input plan, saves PNGs and report (`skills/web-engines/web-game-playtest/scripts/playtest.mjs`)
- **Game-loop journal**: counts passes, keeps the best build's hash (`skills/workflows/game-loop/scripts/game_loop.py`)
- **Jump tuner**: derives physics and checks a recorded jump (`skills/genres/platformer/scripts/jump_tuner.py`)
- **Skill validator**: frontmatter, links, hook and manifest rules (`scripts/validate-skills.py`)
- **Trigger eval runner**: scores descriptions with an external judge (`scripts/run-trigger-evals.py`)
- **Unit, engine and browser tests**: run published examples and scripts (`tests`)
- **CI workflow**: offline checks on three systems and engines (`.github/workflows/ci.yml`)

## What we took from it

### glTFast ships images embedded in a GLB uncompressed

In Unity, glTFast 6.20 decodes images stored inside a .glb (or as data: URIs) with Texture2D.LoadImage: PNG becomes RGBA32 and JPEG RGB24, with mipmaps and no importer setting to compress. A 2048 px JPEG costs 16 MB and a PNG 21.3 MB in the build; three 8K maps are near 1 GB. Fix A shrinks them with gltf-transform resize; fix B writes .gltf plus separate images so the Texture Importer compresses them (author measured RGB24 embedded against DXT1 external on a 512 px JPEG). [`gltf-textures.md:27`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/references/gltf-textures.md#L27)

- Solves: AI mesh tools and Blender export GLB with large embedded maps, and the build grows with no warning.
- Check: Read the Build Report: the .glb entries at the top. After fix B the same texture shows a block format.

### A playtest plan must check and capture after its last input

The replay runner reads a JSON plan and rejects it unless an assertion on state or text and then a screenshot come after the final press, click, drag, hold or reload. Every new input clears both flags, so an early passing check cannot vouch for a later action. Held keys must be released, output folders must be new, plans are data and are never evaluated, and only loopback URLs or one local HTML file are accepted. [`playtest.mjs:55`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/web-engines/web-game-playtest/scripts/playtest.mjs#L55)

- Solves: Agents write playtests that press keys and report success without looking at the result.
- Check: Give the runner a plan that ends with an input: it must exit 2 before opening a browser.

### Read-only state function beside the screenshot

A test-only page function render_game_to_text() returns a few stable values as JSON. The runner waits until the listed top-level fields equal exactly (strings, numbers, booleans, null), so a canvas game can be asserted without pixel reading. Use stable milestones such as phase or lives, not a moving coordinate, and leave the hook out of release builds. Any HTTP status of 400 or more, failed request, console error or page error fails the run. [`browser-plans.md:29`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/web-engines/web-game-playtest/references/browser-plans.md#L29)

- Solves: A canvas has no DOM to assert on, and a picture alone cannot show that the rule fired.
- Check: Break the rule on purpose: the expectState step must time out and the report list it.

### Pass limits and a rethink state counted outside the model

A journal helper stores one numbered JSON entry per pass, created exclusively. Presets allow 3, 8, 16 or 32 passes (or no cap), plus an optional wall-clock deadline. A discarded pass still counts; two discards in a row set the phase to rethink; at the cap or deadline it turns to review and refuses new passes. The helper runs no model and edits no game file. [`game_loop.py:203`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/game-loop/scripts/game_loop.py#L203)

- Solves: Round limits written only in prose are forgotten after a long session or a new chat.
- Check: Record two discards: status must say rethink. Exceed the cap: keep must fail.

### Fingerprint the best build so a resumed agent cannot overwrite it

Each entry can store the SHA-256 of the delivered file. Once a run tracks it, keep, discard and finish must supply it again, and discard or finish fail if the bytes differ from the best kept build. An imported browser report is refused if its run ID was used before, if it failed, or if a listed PNG lacks the PNG signature. Optional snapshots save each kept single-file build as &lt;sha>.snapshot. [`game_loop.py:169`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/game-loop/scripts/game_loop.py#L169)

- Solves: After a 'discard' the file on disk often still holds part of the rejected change.
- Check: Change one byte of the file and run discard: it must exit 2.

### Semi-implicit Euler makes jumps lower than designed

With g = 2h/t² and v0 = 2h/t, adding gravity to velocity and then velocity to position peaks short by about v0·dt/2: a 56 px jump with 0.35 s to apex loses about 2.7 px at 60 Hz and 5 px at 30 Hz. To hit the design exactly add half the gravity before the move and half after. Fall gravity of 1.5 to 2 times rise gravity shortens the drop without changing height. [`feel-tuning.md:41`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/genres/platformer/references/feel-tuning.md#L41)

- Solves: Level gaps are built from the formula and the real jump misses them.
- Check: Log y per tick for one jump and compare the maximum with h.

### Compare a recorded jump with its targets

A script takes height in tiles, seconds to apex and tick rate, prints gravity and launch speed, simulates the jump as the engine integrates it, and reads a CSV of t and y (one row per tick from the jump). It fails when apex height is off by more than 5% or apex time by more than max(5% of target, one tick), and drops a last line cut off mid-write. It warns outside apex 0.25–0.5 s, coyote 0.05–0.15 s, buffer 0.05–0.2 s, tap hop 15–60%, or a fall of over half a tile per tick. [`jump_tuner.py:163`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/genres/platformer/scripts/jump_tuner.py#L163)

- Solves: 'The jump feels wrong' becomes two numbers from the running game.
- Check: Feed a log with a deliberately lowered gravity: exit code 1 with both errors.

### Trigger evals with near-miss prompts

A JSON list holds prompts of four kinds: should, near-miss, combo, none. Each skill needs at least 3 should and 1 near-miss. A judge command gets only the skill names and descriptions plus one request and returns a JSON list; a near-miss passes only if the tempting skill is not picked and the right one is. The script reports precision, recall and worst F1, checks the file offline in CI, and calls no API itself. [`run-trigger-evals.py:249`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/scripts/run-trigger-evals.py#L249)

- Solves: A skill that is never picked, or steals its neighbour's requests, is invisible to unit tests.
- Check: Run before and after a description change, three times per side, from an empty folder so the judge does not load the skills.

### Test the code blocks the skills publish, and fail on engine error lines

Tests cut a fenced block out of a skill by its heading, write it into a throwaway Godot project and run it headless. A run passes only with exit 0, a completion marker printed by the runner, and no line starting SCRIPT ERROR:, ERROR: or Parse Error: in the output, because Godot can exit 0 after a script error. [`test_godot_examples.py:75`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/tests/test_godot_examples.py#L75)

- Solves: Guides with code rot without anyone noticing, and exit codes hide failures.
- Check: Add a runtime error to a published block: the test must fail.

### LZ4 in a Unity Steam build inflates patches

With LZ4 or LZ4HC, Unity packs player data into one data.unity3d in 128 KB compressed chunks, so a small change shifts what follows and SteamPipe, which diffs in about 1 MB chunks, sees most of the file as new. For Steam leave compression on Default; use LZ4HC only if installed size matters more. Exclude *_BurstDebugInformation_DoNotShip and *_BackUpThisFolder_ButDontShipItWithYourGame from the depot. [`platform-desktop-steam.md:33`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/references/platform-desktop-steam.md#L33)

- Solves: Players download hundreds of MB for a one-line fix.
- Check: Build twice with one small change and hash every file in both folders.

### Count coyote and buffer windows in whole ticks

A float countdown (timer -= dt; while timer > 0) does not give round(seconds × Hz) ticks. In Python doubles 0.1 s at 50 Hz gives 4 ticks, not 5, and 0.08 s at 60 Hz gives 4, not 5 (computed here); 32-bit floats may differ again. Store tick stamps and compare integers. [`jump_tuner.py:122`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/genres/platformer/scripts/jump_tuner.py#L122)

- Solves: Input grace differs by a tick between tick rates and feels inconsistent.
- Check: Count accepted late jumps tick by tick in a test.

### Short descriptions, because the client drops long lists

The authors report that Claude Code lists skill descriptions within a budget of 1% of the context window and drops those of the least used skills beyond it. Their first rewrite reached 56,142 characters for the pack and the released set 29,866. In their 366-prompt run the shorter set with 'Not for ...' neighbour clauses kept triggering about level and lifted a small model on near-misses from 91.1% to 96.2% (one run per cell). [`RESULTS.md:31`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/evals/RESULTS.md#L31)

- Solves: A large skill set silently loses triggers.
- Check: Sum the description characters and compare with the client's current documented budget.

### Lint the SteamPipe scripts before uploading

A read-only checker parses the app and depot VDF (no escape processing, so paths may end in a backslash; platform tags are evaluated), then expands every FileMapping against disk. It errors on a LocalPath that names a folder without a wildcard, matches nothing, or leaves a depot empty, on a missing ContentRoot or depot script, and warns on case mismatch, SetLive default and BuildOutput inside the content root. [`check_steam_build.py:16`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/steam-publish/scripts/check_steam_build.py#L16)

- Solves: A wrong path uploads an empty or partial depot and you find out after players do.
- Check: Point LocalPath at a folder name: it must report localpath-is-folder.

### Predict Unity build waste from .meta files and headers

Without opening the Editor, a script reads texture .meta platform settings and image headers and audio .meta files. It flags textures of 1024 px or more stored uncompressed, Max Size above 2048, PCM clips of 1 MB or more, files of 8 MB or more in Resources or StreamingAssets, and embedded glTF images, with mip-chain byte estimates. A second script parses the last Build Report in the Editor log and fails over a budget, or if the report is cut off. [`check_unity_build_size.py:120`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/scripts/check_unity_build_size.py#L120)

- Solves: Size problems are otherwise found only after a long build.
- Check: Set one large texture to Compression None and run it on the project.

### A silent no-op and overwrites in gltf-transform resize

resize --pattern matches images by name or URI only; embedded images often have neither, so nothing matches and nothing is reported. Writing a .gltf output splits images into files named after the texture slot (baseColor_1.png) and overwrites same names, so two .gltf in one folder end up sharing images. Give each its own folder and then turn sRGB off on normal, metallic-roughness and occlusion maps in Unity. [`gltf-textures.md:65`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/references/gltf-textures.md#L65)

- Solves: The agent believes textures were shrunk, or one model silently takes another's textures.
- Check: Re-read image sizes after the command; list which files each .gltf references.

### Drive the engine clock when recording footage

Saving a PNG per frame lets the game clock run on, so motion jerks (the author saw 4 to 56 px per frame instead of 8). In Bevy, advance exactly n fixed steps per update with the fixed rate a multiple of the video FPS (60 for 30; the default 64 is not), wait until pending screenshots are saved, and compile pipelines synchronously. Encode with bt709 tags, else some players show pure red as orange-red. [`recording-footage.md:127`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/other-engines/bevy-ecs/references/recording-footage.md#L127)

- Solves: Trailers and video evidence that stutter or shift colour although the game does not.
- Check: Log the x of a constant-speed object per captured frame: equal steps.

### A memory sequence stops checking its guard

In a behaviour tree a sequence that resumes at its running child does not re-evaluate the condition in front of it, even under a reactive selector. 'Chase only while visible' needs a reactive sequence that ticks from index 0 and resets the later running child when a guard fails. Parents must reset finished and aborted children, or a timed Wait finishes at once the next time; a cooldown deadline must survive reset. [`behavior-tree-core.md:284`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/ai-behavior-trees-utility-ai/references/behavior-tree-core.md#L284)

- Solves: Enemies keep chasing a target they lost, or attack on every re-entry.
- Check: Remove the target during a move action and tick once.

### Compensate utility scores for the number of considerations

Each consideration returns 0..1 and they are multiplied. To stop actions with more factors scoring lower, use p' = p + (1 − p)(1 − 1/n)·p; zero stays zero, so it remains a veto. Add about 0.05 inertia to the current action after discarding zero scores, and subtract the best score before exp() in softmax to avoid overflow. [`utility-ai-system.md:62`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/ai-behavior-trees-utility-ai/references/utility-ai-system.md#L62)

- Solves: Agents pick the action with fewest conditions, or flicker between near ties.
- Check: Draw every action's score live; two equal situations with 2 and 5 factors.

### A lost reply must not double a save or a reward

Keep two keys: player plus request ID returns the stored outcome on retry, and player plus reward period allows one grant across devices; write receipt, grant and balance in one transaction using server time. For profile saves compare-and-swap a revision kept beside the local save, and remember the last accepted save ID so a repeat is accepted and not applied twice. The pack tests this with two SQLite connections released by a barrier, 25 races. [`check_online_state.py:65`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/save-systems/scripts/check_online_state.py#L65)

- Solves: Offline or retried clients duplicate currency or overwrite newer progress.
- Check: Send the same request after midnight; inject a failure in the balance update and see the claim rolled back.

### Steam Auto-Cloud timing and root settings

Auto-Cloud uploads after the game exits and downloads before the next launch, so a mid-session save is not yet in the cloud; quotas must be set or it is inactive. Set the cross-platform OS option on every root even for one platform, or later ports will not sync. Keep .tmp files out of the pattern; with Dynamic Cloud Sync the game must reload files changed during a session. [`versioning-and-migration.md:122`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/save-systems/references/versioning-and-migration.md#L122)

- Solves: Lost progress between PC and Deck.
- Check: steam console: testappcloudpaths &lt;AppId>, set_spew_level 4 4, save, quit, read the upload lines.

### Itch and web build limits apply to compressed files

itch.io HTML5: 1,000 files, 500 MB extracted, 200 MB per file, 240 characters per path. Unity Web: only release builds compress; set Brotli (needs HTTPS and Content-Encoding: br) and Disk Size with LTO, which is a user setting under Library so CI must set it in the build script. Never test by opening index.html from disk. [`platform-web.md:11`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/references/platform-web.md#L11)

- Solves: A build that runs locally is refused or fails to start on the host.
- Check: In the Network tab confirm content-encoding br and the transferred size.

### A test report only counts if a named test really passed

A checker for NUnit XML fails when no case passed, when the run result is not Passed, when header counts differ from the cases, or when a required test name is absent. The guide adds: use a new output path per run, because a stale XML can belong to another build. [`check_test_results.py:32`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-csharp-scripting/scripts/check_test_results.py#L32)

- Solves: A run with zero tests or an old file looks green.
- Check: Point it at an empty run: exit 1.

### Capture state and picture from the same tick

If the state is logged in each update and the screenshot is taken at draw time, a catch-up frame can pair different moments. Label the image with its state tick and report when that tick was never drawn. Observe intermediate states of an action chain, not only the final score. [`playtest-diagnostics.md:36`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/ebitengine/ebitengine-game/references/playtest-diagnostics.md#L36)

- Solves: False agreement or false disagreement between rule and picture.
- Check: Force two updates in one frame and compare labels.

### The step clamp turns slow frames into slow motion

An accumulator loop clamps the frame delta to step × max_steps (5 in the example) to avoid the spiral of death; below PHYSICS_HZ / max_steps frames per second the game then runs in slow motion. Godot's default is 8 steps per frame; Unity bounds it with Maximum Allowed Timestep. Reset previous state after a teleport or interpolation slides the object. [`timestep-and-ccd.md:40`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/physics-tuning/references/timestep-and-ccd.md#L40)

- Solves: Timers and physics drift from real time on weak hardware.
- Check: Stall a frame for a second and compare game time with wall time.

### Separate seeded streams per system and floor

Derive sub-seeds as a stable hash (blake2b) of run seed, stream name and depth: map and spawn per floor, combat and loot separate. Floor N then depends only on seed and N, not on how many attacks happened. Do not use Python's hash(), which is randomised per process. Save 64-bit seeds as text in JSON. [`run-seeds-fov.md:50`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/genres/roguelike/references/run-seeds-fov.md#L50)

- Solves: Same seed gives different levels after any change in play.
- Check: Generate floor 3 before and after consuming combat rolls: identical.

## What nobody has read

- 83 SKILL.md: read by the earlier study, per packet (router/SKILL.md not opened either)
- check_godot_project.py, check_unity_project.py, check_defold_project.py, check_docs.py, check_steam_build.py (mostly headers or parts): rule lists taken from their headers; bodies not needed
- skills/ebitengine references and scripts (except one diagnostics page): Go-specific 2D; outside 3D aim; may hold further testing ideas
- Roblox, Defold, LÖVE, pygame, Unreal, most Godot and Unity API references; game-docs templates: API usage notes, low expected value
- most of tests/, scripts/generate-site.py, scripts/site: tests repeat the code; site building
