# Changelog

## Unreleased

- **Installing the plugin could fail:** Claude Code also downloaded the eight submodules and stopped after 120 seconds. The command now
  has `--sparse .claude-plugin plugins`.
- Three agents that had not written this version reviewed its guides and checks. Corrected: checks that passed broken files
  (a floating mesh outside the list, a gap of 0.95 m in a list in metres, a seam between planks, `--frames` without `--loop`), a shader line that did not
  compile and was up to twice too strong, the width of Burley's profile, and the terms of Unity Asset Store and of two sets of motion.
- `fetch_polyhaven.py` refuses a folder with the licence of somebody else. `local_ci.py` accepts a push of `HEAD~1` or of a hash.
- Skills `playtest-probe` and `make-a-game-person`. Each was tried once in writing against the same question
  without it, with a judge that did not know which was which. Two others, for meshes made by AI and for slow games, helped little or nothing and are not here.
- Five definitions of subagents in `.claude/agents`: a judge of pictures, an auditor of geometry, one that measures
  performance, one that plays and one that opens sources. None can write files with an edit tool. No orchestrator.
- Guides: agent roles, chains of work, where to get assets and editor servers. `policies/AGENT_RULES.md` has the written rules.
- `asset_sources.json`: 29 sites and what each one allows. An answer that nobody verified says so.
- Corrected: Unity-MCP by IvanMurzak starts in cloud mode, and hiding a tool does not turn it off. MetaHuman outside Unreal is
  reported as allowed since Unreal 5.6: the guide of characters said that it was not settled.
- Four guides: foliage, cities and streets, ground and wear, and an atlas of 27 techniques. The tests of wear are ours, on one
  box. The rest was read in source code, and nobody has run it here.
- Four lessons about wear seen from far away and about judges of images.
- Skill `game-audio-check` with `check_wav.py`: clipping, peaks, loudness, silence at the start and the join of a loop. An agent
  cannot hear, so it still asks a person to listen.
- Three guides: game audio, game characters and digital people. Nobody built a character with them yet.
- Three lessons: loops that change length, poses shorter than a frame, and springs that explode at a low frame rate.
- The knowledge graph has a new mark, `computed`: worked out from a formula, and not seen in a game.
- Three guides: light and materials, performance, and programs for textures, light and rigs. Written from source code and
  documents. No effect was drawn or timed for them.
- Skill `game-asset-conventions`: `check_texture.py` checks an exported texture: size, channels, colour space, seams, normals and
  sprite cells. **Packed textures are now called `_ORM`,** in the order that glTF and Godot read. Before, the name was `_RMA`.
- New skill `search-game-knowledge` and page `docs/knowledge.md`: a graph of what the kit knows, from the symptom to the cause and
  the fix, with the evidence of each piece. It needs only Python and no network.
- Four guides: from a generated mesh to a game asset, modelling engines made for agents, from one picture to named parts that
  move, and art direction with agents. Written from the source code of the projects they name. None of those projects was run.
- Skill `game-visual-qa`: a choice that changes when the sides are swapped means that the judge cannot tell, not that both
  pictures look the same.
- Skill `third-party-game-assets`: `fetch_polyhaven.py` downloads CC0 textures, skies and models with their origin and hashes.
  Tested with a false server, not with the real one.
- `lab/local-ci`: runs your checks on a clean copy of a commit, of the staged files or of a merge, without a server.
- Three lessons: pictures that pass by their brightness, servers that list tools and do not answer, and the licences that a 3D
  generator downloads.
- Skill `check-prop-geometry`: two checks for things made of several parts. `check_parts.py` finds faults in the list of
  measures, parents and hinges before you build. `check_gaps.py` finds gaps and parts in the air in the finished `.blend`.
- The skill for a camera at the waterline came in after 0.4.0 and is out again. Two agents did the same job, one with it and one without.
  Four of four judges chose the water made without it.
- Three guides: water that the camera can cross, car paint and sun shadows, and finding wrong geometry before you render it.
  Each one says what we measured, what we only read and what nobody has tried.
- New skill `model-real-building`, in the plugin `real-place-modeler`: large buildings with rooms, shops and shopping centres, and the
  finish pass of any interior, with `finish.py`. The shop guide was tried by modelling one shop: its first version lost a
  blind test, the corrected one won by a little. Nobody has made a whole new building with it yet.

## 0.4.0 (2026-12-30)

- New skill `model-natural-place`, in the plugin `real-place-modeler`: beaches, wetlands, hills, cliffs and canyons with
  their plants and animals. Tried with written plans only: nobody has modelled a place with it yet.
- New skill `model-monument`, in the same plugin: statues, castles, towers and ruins with all that is around them. It has
  three scripts: the camera of a photo from the hills behind it, stone cloth and old walls by code, and haze without a
  volume. Tried with written plans only: nobody has made a second monument with it yet.
- Plugin `real-place-modeler`: new script `rock_from_photos.py` and reference `rock.md`, for caves, arches, pillars and
  cliffs from the outlines of the photos. Tested with invented shapes, not yet with a new real place.
- Skill `check-prop-geometry`: finds a loose piece inside out, turned faces, bodies joined at one point and a piece that
  goes through itself. Before, a mesh with these faults could pass. With `--op`, it compares a union or a cut with its
  inputs.
- Skill `check-prop-geometry`: **a prop that passed before can fail now.** The default tolerance is 0.1 % of the diagonal
  for props of less than 1 m. `--crossing` allows a surface that goes through itself or joins at one point. Exit code 3 is
  new: the test of crossings did not finish.
- `lab/room-kit`: commands to prepare and check the test of its Unreal plugin. It has still not been compiled with the engine.
- Six lessons: the mouth of a cave, dividing a mesh, the error of a camera, scoring openings, measures and guesses, and
  small details.
- Guide "Make it look real": three notes on materials, and how to test the judge of a blind test.
- The checks also run when you push from a git worktree.

## 0.3.0 (2026-12-30)

- Plugin `real-place-modeler`: LiDAR no longer writes the height of a roof on the mapped parts that lie under it. Whole
  buildings also get `top`, the height of the tower, dome or chimney. Tried with a real file, `.las` and `.laz`.
- Plugin `real-place-modeler`: with `--laz`, the terrain comes from the ground points of the LiDAR.
- Plugin `real-place-modeler`: on a slope, the parts of a building stand on one level. If the map and the LiDAR do not
  agree on the top of a building, the script says so.
- Plugin `real-place-modeler`: new script `photo_camera.py`. It finds where a photo was taken from without a first guess,
  what each pixel shows and the height of things, with the uncertainty of each number. `views.py` then puts the photo
  next to the render.
- Plugin `real-place-modeler`: `views.py --sun` also takes two angles, and each camera can have its own sun.
- Plugin `real-place-modeler`: a mapped part that belongs to no building still gets its height from the LiDAR, unless
  another one shares its place.
- Plugin `real-place-modeler`: `check_scene.py` no longer rejects a building with a tower or a dome of the right height.
- Guide `real-place-example.md`: a known monument from start to end, with its measures and with what failed.
- Three lessons: LiDAR heights and the parts of a building, LiDAR and maps that are shifted, and trying a task without a
  skill before publishing it.
- Guide `natural-places.md`: rock, water, plants, animals, light and sound of a real place, step by step.
- Plugin `real-place-modeler`: `judge_outline.py` compares outlines of the photo with the model without a render, and
  `check_loop.py` checks that an animation closes.
- Nine new lessons, with a new topic, animation.

## 0.2.0 (2026-12-30)

- New skill `check-prop-geometry`: measures an exported model and compares it with the numbers of the brief.
- Skill `img2threejs-pipeline`: how to start a new job, why to name the profile (without it, the job can take a route
  that costs money) and when to stop.
- Skill `game-visual-qa`: before and after, movement, each light and when to stop.
- Skill `third-party-game-assets`: web games and AI training.
- Skill `mcp-health`: more ports. `SECURITY.md`: which servers can ask for a password.
- Plugin `real-place-modeler`: the art director answers ten questions in place of giving marks, and compares two renders
  without knowing which is new.
- Material pipeline: how to bake a material made of nodes.
- `learnings/`: lessons from real work, one file each, with an index by topic and by program.
- `docs/guides/`: eight guides, from modelling an asset to splitting the work between agents.
- `docs/asset-graph.md`: what the catalogue of free assets has, its licences and how to ask it from an agent.
- `lab/room-kit`: a small game core in C++ without an engine, with its tests. Its Unreal plugin has never been compiled with
  the real engine.
- `scripts/validate_all.py` also checks the links to this repository on GitHub.
- `scripts/sync_docs.py` writes the indexes, the menu of guides and the numbers of the documents, and the checks fail if one is out of date.
- `scripts/install_local_ci_hook.sh` also writes the documents before each commit, and no longer says that it
  installed a hook when `core.hooksPath` makes git ignore it.
- `CONTRIBUTING.md` and `THIRD_PARTY_NOTICES.md` give the real folders of the submodules, in `upstream/`.
- `scripts/check_public.py` finds links to files that open without a password.

## 0.1.0 (2026-12-29)

First public version.

- 13 skills for Blender, Unity, Unreal Engine, Godot, Houdini, DaVinci Resolve, img2threejs and game assets.
- The plugin `real-place-modeler`: real places in Blender at real size, from open data and photos.
- A registry of 290 tools and scripts, read from the pinned source of eight projects.
- Starter projects, written pipelines and one working bridge.

Pinned upstream versions: MCP for Blender 2.7.1, MCP for Unity 10.4.0, Unity-MCP 2.4.0, img2threejs 2.6.1,
and the last commit of the others in December 2026.
