# gamedev-skills/awesome-gamedev-agent-skills

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

rewrite the checks and processes in our words; the hook and full pack are not needed

| | |
|---|---|
| Repository | [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `87a50afff2` |
| Licence | Apache-2.0 (LICENSE and NOTICE) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 33 %: 926 of 2838 KB of text, on 2026-12-31 |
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
  n11["Save systems skill"]
  n12["Input skill"]
  n13["Godot multiplayer skill"]
  n14["Godot export skill"]
  n15["SteamPipe checker"]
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
  n12 -->|feeds| n11
  n14 -->|feeds| n15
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
- **Save systems skill**: atomic write, migration, round-trip test (`skills/disciplines/save-systems/SKILL.md`)
- **Input skill**: deadzone, buffer, rebind, binding audit (`skills/disciplines/input-systems/SKILL.md`)
- **Godot multiplayer skill**: RPC, synchronizers, two-instance test (`skills/godot/godot-multiplayer/SKILL.md`)
- **Godot export skill**: CLI export and pack smoke run (`skills/godot/godot-export/SKILL.md`)
- **SteamPipe checker**: reads VDF scripts and counts files per depot (`skills/workflows/steam-publish/scripts/check_steam_build.py`)

## What we took from it

### glTFast ships images embedded in a GLB uncompressed

In Unity, glTFast 6.20 decodes images stored inside a .glb (or as data: URIs) with Texture2D.LoadImage: PNG becomes RGBA32 and JPEG RGB24, with mipmaps and no importer setting to compress. A 2048 px JPEG costs 16 MB and a PNG 21.3 MB in the build; three 8K maps are near 1 GB. Fix A shrinks them with gltf-transform resize; fix B writes .gltf plus separate images so the Texture Importer compresses them (author measured RGB24 embedded against DXT1 external on a 512 px JPEG). [`gltf-textures.md:27`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-size/references/gltf-textures.md#L27)

- Solves: AI mesh tools and Blender export GLB with large embedded maps, and the build grows with no warning.
- Check: Read the Build Report: the .glb entries at the top. After fix B the same texture shows a block format.

### A Godot release export closes or goes on with no error

In a release export, an engine method on a typed variable that is null or freed closes the game and logs nothing. Other null or index errors give null and run the next line. assert() is removed. print() is written in blocks, so a crash loses the end of the log; set run/flush_stdout_on_print=true, print the version at start and one line per event. Give testers --export-debug. [`SKILL.md:86`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-export/SKILL.md#L86)

- Solves: Players report a close and godot.log is empty; 'no errors in the release log' proves nothing.
- Check: Make a release export that calls hide() on a freed typed Sprite2D; the log stays without an error. The author ran this on 4.8 Linux.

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

### Run the exported pack before calling an export good

Export with --export-pack, run it with godot --headless --main-pack game.pck --quit-after 300, and grep the log for SCRIPT ERROR or ^ERROR:. It needs no export templates and loads only what was packed, so it finds files left out by filters and writes to res://. A .csv is imported as a translation, so reading the raw file fails only in the build. [`SKILL.md:35`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-export/SKILL.md#L35)

- Solves: Works in the editor, fails in the build.
- Check: Remove a needed .txt from the include filter and run the pack.

### set_multiplayer_authority also gives away the child synchronizers

Setting a player as authority of the avatar also sets every child MultiplayerSynchronizer. Server health and score then never reach clients, and nothing is printed. Use two synchronizers: one kept by the owner for position, one set back to peer 1 after that call for health and score. Set authority and replication_config in _enter_tree, not _ready. [`SKILL.md:218`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-multiplayer/SKILL.md#L218)

- Solves: Server damage never shows, or a client's value wins.
- Check: Change health once on the server and once on the client; the client log must show the server's value.

### Two headless instances as the multiplayer test

Host and join from arguments after --, start the server with timeout 20, wait 2 s, start the client with timeout 15, then grep both logs for SCRIPT ERROR/ERROR and for the handshake lines. A wrong synchronizer authority prints no error, so also change a server-owned value on each side and compare the logs. Report static check, handshake and synced play as three different results. [`SKILL.md:65`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-multiplayer/SKILL.md#L65)

- Solves: An agent can prove netcode without a screen.
- Check: Run the two commands; no error lines and both handshake lines.

### Godot JSON turns saved integers into floats

version 3 loads as 3.0, so MIGRATIONS.has(data.version) is false and whole-dictionary comparison fails. Integers above 2^53 (64-bit ids, seeds, rng.state) lose digits. Convert with int(), store big ones as strings, or use JSON.from_native/to_native. [`SKILL.md:196`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/save-systems/SKILL.md#L196)

- Solves: Old saves silently skip migration; seeds change after load.
- Check: Save {version:3, seed:2^60+1}, load, compare types and values.

### Atomic save, and what it does not cover

Write path.tmp, rename the old file to .bak, rename tmp into place; the loader tries the file, then .bak. Godot's Windows rename deletes the target first, so Windows also depends on the .bak. Neither flush nor close calls fsync, so a power cut can still lose the newest save. Refuse saves from a newer version, and keep every migration step forever. [`SKILL.md:96`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/save-systems/SKILL.md#L96)

- Solves: A crash in the middle of a save destroys progress.
- Check: Truncate the main file and load: the .bak values must come back. Keep one real save per shipped version as a test fixture.

### Steam has calendar gates that no code can shorten

Fee USD 100 per app, earned back after USD 1,000. For a first few titles, 21 days between paying and releasing. The store page must be public as Coming Soon for at least 2 weeks, and the clock starts only when a person clicks Post as Coming Soon. Store review takes about 3 to 5 business days; ask at least 7 business days ahead. Tax checks take 2 to 30 days. Nothing releases by itself. Dates as the author checked them on 2026-11-30. [`SKILL.md:238`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/steam-publish/SKILL.md#L238)

- Solves: Launch dates that cannot be met.
- Check: Plan backwards from the launch date and recheck the Steamworks pages.

### AI content must be declared on Steam and itch.io

Steam's Content Survey separates pre-generated AI content that ships (art, audio, text, translation) from content made while the game runs, which also needs a description of guardrails. AI used only as a work tool needs no entry, and some answers cannot be edited after approval. On itch.io, asset, soundtrack, comic and book pages with generative AI but no AI disclosure may be delisted. [`SKILL.md:190`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/steam-publish/SKILL.md#L190)

- Solves: Games built with agents usually ship AI-made content.
- Check: Keep a list of shipped files with their maker (hand, AI, third party) and fill the survey from it.

### Text size and contrast numbers for accessibility

Xbox guideline 101: at 1080p default text is at least 26 px on console and TV and 18 px on PC, and scales to 200 % without lost content. Guideline 102: contrast 4.5:1 for text, 3:1 for large text and key visuals. Never use colour as the only signal. [`SKILL.md:165`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/game-ui-ux/SKILL.md#L165)

- Solves: Gives a pass or fail limit for HUD reviews.
- Check: Measure the smallest glyph height in a 1080p capture and the contrast of text against its background.

### Unity 6.6+ keeps static values between Play runs

New projects from Unity 6.6, and 6.7 projects made from a script or -createProject, enter Play mode without a domain reload. Static fields and static event subscribers carry over to the next run; a build never does this. Reset them in a method marked RuntimeInitializeOnLoadMethod(SubsystemRegistration), or use AutoStaticsCleanup (6.5+). [`SKILL.md:141`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-csharp-scripting/SKILL.md#L141)

- Solves: An agent that presses Play repeatedly sees double events and stale state that look like game bugs.
- Check: Add a static counter, enter Play twice, read it.

### Godot Movie Maker ignores --resolution for frame size

--write-movie takes the frame size from the base size or the Window Width/Height Override, not --resolution, and crops any other window shape. On 4.8, asking for 2560x1080 gave 1152x648 frames with the right edge cut. Write a temporary override.cfg with the two override keys, capture, delete it. [`SKILL.md:207`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-ui-control/SKILL.md#L207)

- Solves: A UI check passes or fails on a picture that is not the screen asked for.
- Check: Read the size of the written PNG.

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

### A save file that can run code

str_to_var or get_var with objects allowed, a ConfigFile holding objects, or ResourceLoader on a .tres that the player can replace create an object whose script runs during the load. Saves are shared online, so keep them plain data. [`SKILL.md:202`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/save-systems/SKILL.md#L202)

- Solves: Remote code through a shared save.
- Check: Grep the save path for store_var/get_var with objects and for ResourceLoader on user://.

### Steam traps at the first upload

Add every depot to the Developer Comp package and the store package, or nobody owns the files (Mac or Linux installs nothing). Publish the App Admin config, or uploads fail with Failed to get application info. A script cannot set the default branch live. On macOS point the launch option at Game.app, not the binary inside, or it runs as Intel on Apple Silicon. Build review also asks someone to launch with Steam's Play button and play 5 minutes. [`SKILL.md:203`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/steam-publish/SKILL.md#L203)

- Solves: Uploads that succeed but give players nothing.
- Check: Install from a beta branch on each listed OS.

### Why an HTML5 game breaks on itch.io

index.html must be at the upload root. File names are case sensitive. The game is served from a subfolder, so paths that start with / break. Folder URLs return 403, and only HTTPS calls to other domains work. The page needs Kind = HTML and the channel marked as played in browser; the channel name sets neither. [`SKILL.md:115`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/workflows/itch-publish/SKILL.md#L115)

- Solves: Blank page, 403, or a download instead of play.
- Check: Serve the build from a subfolder on a case-sensitive server before upload.

### Screen size sweep and focus check

Capture the UI at 1280x720, 2560x1080 and 1080x2340 and look for clipping and overlap. The headless renderer draws nothing, so use xvfb-run. Separately, a headless script opens each screen and fails if no control owns focus. Then drive every menu without a pointer, including Back and reopen. [`SKILL.md:50`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/game-ui-ux/SKILL.md#L50)

- Solves: Ultrawide, phones and gamepad users are not covered by one desktop capture.
- Check: The script exits non-zero when a screen has no focus owner.

### Safe area on phones, without breaking on rotation

Intersect the display safe area with the window rectangle, convert to UI units, round margins up, and set them on a full-screen MarginContainer; rerun on viewport size change. If the system gives an empty rectangle during rotation, keep the last layout. In Unity, set anchorMin/anchorMax from Screen.safeArea divided by the screen size. [`SKILL.md:88`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/game-ui-ux/SKILL.md#L88)

- Solves: Notches and rounded corners hide health and buttons.
- Check: Unit-test the fit function with fake rectangles; check on a real phone.

### Input traps: layouts, player 2 and Steam Input

Bind physical key positions, or WASD moves on AZERTY; show the layout's label. A captured pad event keeps device 0; store device -1. When Steam Input is on, every pad looks like Xbox, so ask Steam for the real type. A buffer timed with wall clock expires during pause and hit-stop; use game time. [`SKILL.md:236`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/input-systems/SKILL.md#L236)

- Solves: Faults that only appear with other people's hardware.
- Check: Rebind with a second pad and a French layout; print the glyph chosen under Steam.

### Headless audit of input bindings

A script reads the input map and exits 1 when an action has no keyboard/mouse or no gamepad binding, or when two actions share an exact event (axis direction and modifiers count). Pairs that are never active together are listed as allowed. The same file gives a radial deadzone of 0.2 rescaled to the rim, with an exponent for the response curve. [`SKILL.md:175`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/input-systems/SKILL.md#L175)

- Solves: Missing pad bindings and clashes are found without a player.
- Check: Add an action with only a key and run it.

### Build each player's view on the server

Hidden cards, fog of war and private stock must be removed before serialising; hiding them in the renderer does not hide them. In matchmaking, count pending reservations, give them an expiry and a one-use join ticket, and apply a match result once, so a retry cannot score twice. [`networking.md:98`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/ebitengine/ebitengine-game/references/networking.md#L98)

- Solves: Cheating and double-booked slots.
- Check: Dump one client's received bytes and search for a hidden value; join two clients at once for the last slot.

### Two requests pass one check when the handler yields

Roblox starts handlers in order, but a handler that yields lets the next message from the same player start. Claim the cooldown or mark the request before the first yield, and spend money before any wait or store call. A token bucket (example: 6 tokens, 3 per second) rejects spam before raycasts or store calls. [`SKILL.md:61`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/other-engines/roblox-networking/SKILL.md#L61)

- Solves: Duplicated items and double purchases.
- Check: Send the same request twice while the handler waits; at most one change.

### A failed load must never save

If the load call errors, mark the session not loaded and refuse to save, or defaults overwrite real progress. BindToClose has 30 s in total. Since 2026-11-11 Roblox destroys the Player 5 s after PlayerRemoving, so read all values before the first yield. A failed write may still have happened: rewriting full state is safe, repeating an increment is not. [`SKILL.md:172`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/other-engines/roblox-datastores/SKILL.md#L172)

- Solves: Wiped player data.
- Check: Force the load to error with a store double and check that no write follows.

### Grant ads and purchases once, from a queued result

Give each request an id and each purchase a transaction id, queue callbacks for the game update, and grant at most once. Dismissed is not rewarded and submitted is not owned. Test with a fake service: no fill, close without reward, reward before and after close, duplicate, stale, timeout then late, pending, restore, restart between payment and grant. [`monetization.md:95`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/ebitengine/ebitengine-game/references/monetization.md#L95)

- Solves: Double rewards, lost purchases, stuck loading screens.
- Check: Run the listed cases against the fake; then a real sandbox.

### Play policy and C++ runtime traps in Unity

Since 2026-08-31 Google Play needs target API level 36 for new apps and updates. A Windows build from Unity 6.7 links the Visual C++ runtime dynamically and copies three DLLs beside UnityPlayer.dll; an upload script that ships only part of the folder gives VCRUNTIME140.dll not found. Developer PCs hide it. [`SKILL.md:158`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-build-pipeline/SKILL.md#L158)

- Solves: Rejected upload or a game that does not start for players.
- Check: Read the target API in Player Settings; start the shipped folder on a clean PC.

### A script error does not stop the engine, so require a finish line

In Defold a Lua error in a callback logs ERROR:SCRIPT and the game keeps running, so a test hangs or ends by timeout; bad message targets log errors without stopping. Run under timeout, require a printed marker, and fail on any ERROR: anywhere in a line, because stderr can land in the middle of stdout text. [`build-and-run.md:156`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/other-engines/defold-core/references/build-and-run.md#L156)

- Solves: Exit code 0 or a finished process proves nothing.
- Check: Add a nil access in update; the test must fail.

### Know the real UI size before testing layouts

With canvas_items and aspect expand, a 2560x1080 window on a 1152x648 base gives the UI 1536x648. A headless test can put the menu in a SubViewport of each real size, wait two frames, and fail if a visible control is not inside the screen or nothing has focus. Skip children of scroll containers. [`SKILL.md:121`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-ui-control/SKILL.md#L121)

- Solves: Layout tests at window pixels test sizes the UI never gets.
- Check: Run the script; exit code 1 on a failure.

### Godot's own frame time monitor is not per frame

Performance.get_monitor(TIME_PROCESS) is the worst frame of the last second, in seconds, refreshed once a second. Time frames yourself to find spikes and percentiles. Repeat a route at least three times and treat a change smaller than the spread as noise. [`SKILL.md:73`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/performance-optimization/SKILL.md#L73)

- Solves: An agent that samples it each frame reports wrong averages.
- Check: Inject one 50 ms frame and compare both readings.

### Godot compressor ducking numbers

Godot cuts 2.08 x (peak - threshold) x (1 - 1/ratio) dB, about twice the usual figure: with a voice at -12 dB and threshold -30, ratio 1.5 dips 12 dB and ratio 8 dips 32 dB. attack_us is in microseconds (20 to 2000) and release_ms in milliseconds. Duck a separate bus between Music and Master so the player's slider is not overwritten. Author says measured with steady tones on 4.7.2 and 4.8. [`SKILL.md:101`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/audio-design/SKILL.md#L101)

- Solves: Ratios copied from a DAW make the music vanish.
- Check: Render with a tone on Voice and measure the Music bus.

### Injected actions skip the key mapping in Unreal

A test that injects an Input Action proves the handler, not the binding. Check the mapping in PIE with showdebug enhancedinput. Add the mapping context in PawnClientRestart or the PlayerController; in BeginPlay the pawn may not be possessed, so input is dead on clients and after respawn. [`SKILL.md:104`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unreal/unreal-enhanced-input/SKILL.md#L104)

- Solves: Green tests while the key does nothing.
- Check: Remove the key from the IMC; the injection test still passes.

### Script check of a Unity project edited outside the Editor

Without Unity: fail on duplicate GUIDs, a .meta left behind when its asset moved, a malformed guid line, and a scene or prefab whose m_Script fileID 11500000 guid is in no .meta under Assets, Packages or the package cache (only a warning if some package could not be read). Warn on class and file name mismatch. [`check_unity_project.py:10`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/unity/unity-csharp-scripting/scripts/check_unity_project.py#L10)

- Solves: Agents move files by shell and break references silently until the next import.
- Check: Move a .cs without its .meta and run it.

### Script check of Godot references without Godot

Godot loads an ext_resource by uid and falls back to path. So: uid resolves is fine even with a stale path; unknown uid with a missing path is an error. Also report res:// case differences (break on Linux and in .pck), duplicate uids, parent= paths not declared earlier, [connection] nodes that do not exist (Godot drops the connection) and orphan .uid/.import files. Do not guess inside imported or binary scenes. [`check_godot_project.py:12`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/godot/godot-nodes-scenes/scripts/check_godot_project.py#L12)

- Solves: Hand-edited .tscn files fail only when loaded.
- Check: Rename a node referenced by a connection and run it.

### The step clamp turns slow frames into slow motion

An accumulator loop clamps the frame delta to step × max_steps (5 in the example) to avoid the spiral of death; below PHYSICS_HZ / max_steps frames per second the game then runs in slow motion. Godot's default is 8 steps per frame; Unity bounds it with Maximum Allowed Timestep. Reset previous state after a teleport or interpolation slides the object. [`timestep-and-ccd.md:40`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/disciplines/physics-tuning/references/timestep-and-ccd.md#L40)

- Solves: Timers and physics drift from real time on weak hardware.
- Check: Stall a frame for a second and compare game time with wall time.

### Separate seeded streams per system and floor

Derive sub-seeds as a stable hash (blake2b) of run seed, stream name and depth: map and spawn per floor, combat and loot separate. Floor N then depends only on seed and N, not on how many attacks happened. Do not use Python's hash(), which is randomised per process. Save 64-bit seeds as text in JSON. [`run-seeds-fov.md:50`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/87a50afff22be42be0deb8f60c85fac1189794e4/skills/genres/roguelike/references/run-seeds-fov.md#L50)

- Solves: Same seed gives different levels after any change in play.
- Check: Generate floor 3 before and after consuming combat rolls: identical.

## What nobody has read

- Godot: signals, animation, shaders, csharp, audio, tilemap, 2d-movement, 3d-essentials skills and most references; check_godot_project.py mostly (read about 400 lines): budget; engine API reference more than new traps
- Unity: navmesh, animation, tilemap, scriptableobjects skills and references; unity-build-size SKILL from line 28; check_unity_build_size.py rest: budget; build size largely covered by the first reading
- Unreal cpp, blueprints, niagara, behavior trees; Roblox ui, characters, physics, luau, studio skills: budget
- web: phaser, pixijs, most of threejs skills; Ebitengine gameplay-systems, tilemaps, assets; check_ebitengine.py and package_macos_app.py after the header parts; check_defold_project.py: budget; checker internals look narrow
- genre skills, dialogue, level design, camera, shader; physics-tuning SKILL from line 41; tests/, scripts/site, router, docs/: outside the packet's subjects or repeats code
