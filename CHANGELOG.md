# Changelog

## Unreleased

**Made, not only read**

- `build-city-block`: `wall_wear.py` draws the marks of time on a flat wall, each from the sill, pipe, eaves or ground that causes it. Without the
  sill, its streaks go and nothing else changes. Tried on one house.
- "Cities and streets": an old house was made by following the guide. It now gives the size and the light of the room behind the glass, which
  ledges count for soot, and where splash and damp end.
- "Foliage": a dry slope of 444,000 blades with wind was made from it. Six statements were wrong for tussocks. Blades now widen by the whole share
  that is lost, never below a quarter of them, only a short lawn fades into the ground, and wind no longer stretches a blade.
- "Ground and wear", "car paint", "textures from formulas": an old car was made from them. Nothing was wrong. New: push a dent along one direction,
  and how much dust shows from far away.
- The subagents `blind-visual-judge` and `geometry-auditor` were used in real work for the first time. The auditor found a wrong width that we had
  planted. The judge saw faults that the numbers had passed. What was unclear in their instructions is corrected.
- "Clothes and rigs", "Walking and crowds": an invented woman with a blouse, a skirt, a scarf and shoes was dressed and made to walk. Six
  statements were wrong, such as measuring the slide at the ankle. New: a walk made by script whose sole drifts 1.5 mm.
- `check_clothes.py` no longer sees cloth through eye sockets and open shoes: about 230 false points on that woman are now 19 or fewer. It counts
  the places by bone, takes a limit for each garment (`--max-gap 0.08 Skirt=0.25`) and knows stiff garments (`--rigid`).
- `check_motion.py` follows a foot over the seam of a loop, and `--ground-speed` finds a ground that moves at another speed than the feet.
- Two lessons: print every place that a check reports, and make one thing by following a guide before you trust it.
- `check_grain.py --smooth` is for clean paint and gloss plastic, which are flat on purpose.

## 0.8.0 (2026-12-31)

Two programs that find what nobody sees in a picture, ten more guides, and the first use of the seven `game-studio` workflows. Two of them were
compared with agents that did not have them, and what did not help is out.

**New programs**

- `check-prop-geometry`: `check_planes.py` finds faces that lie in one plane, in a prop or in a whole scene. Cycles draws them black and engines
  flicker. On its first scene it found window bars that nobody had noticed in the pictures.
- `game-asset-conventions`: `check_uv.py` measures the UV map of an exported model: overlap, stretch, mirrored triangles and even density.
- An agent that did not write those two programs tried 62 scenes and models on them and found 15 faults, such as a crash with copies placed by
  nodes. All are corrected, each with a test.
- `model-real-place`: `check_copies.py` compares what was exported with the scene, copy by copy: place, turn, size and kind. It finds plants
  that changed kind while every total stayed right. Tried on small scenes and on an invented list of 150,000 copies, not in an engine. Meshes called `Plane` and
  `Plane.001` count as two kinds.
- `model-monument`: `stones.py` places flat stones that fit on a wall and leaves its openings clean, for rubble masonry. `model-natural-place`: how to
  build a narrow tree that does not look like a sleeve.
- `drive_game.cjs` reports a first key that does nothing by itself. `check_gaps.py` compares the size and the place of each part with the list, and
  `check_parts.py` accepts capital letters in names.

**The seven workflows of `game-studio`, used and compared**

- `game-studio`: an agent used four of the seven skills for the first time, on a 40 m street with a tree and sounds. What it had to guess is now
  written: which programs check a street, the ratio of sun to sky without a photo, old stone paving, limits for far trees, and what to do
  with no game yet.
- `game-studio`: the three skills that nobody had used were used once each, to make a small game, a film of 20 seconds and a wheelbarrow from a
  museum photo. What each agent had to guess is now written in the skill.
- `build-city-block` and `make-game-plants` were compared with agents that did not have them, three runs each, judged blind: 9.2 against 8.8 points of
  12, no real difference. What every agent knew alone was taken out, and so was a step that made them export a ground of 120 m. The figures are in the lesson
  [try the task without the skill](learnings/working-with-agents/try-the-task-without-the-skill-first.md).
- `game-studio`: an agent that did not write the seven skills compared them with the guides. Sixteen corrections, three of them serious: a
  sound check that could not read the files that ship, a limit of time with no source, and a test result told wrongly.

**New guides and lessons**

- Nine guides for areas that the kit hardly covered: finding a way and avoiding others, how characters decide, levels measured from the
  character, interface and accessibility, translation, music that follows the game, automatic builds, telemetry and crashes, VR and AR.
  Each one has small tests that we ran, with programs and output in `lab/guide-tests`. Reviewers who had not written them
  checked about 138 claims with the source: 16 were wrong and 23 overstated, and they are corrected. No game engine was run except Godot.
- `search-game-knowledge`: nine topics from those guides.
- New guide [long work over many sessions](docs/guides/long-work.md), with three programs to copy from `templates/long_work`: `receipt.py` (what was
  tested and has not changed), `check_branch.py` (joins a branch in a temporary folder and tests it there) and `warn_before_compact.py` (a hook that
  asks for a short save in time).
- Eight lessons from modelling real places: compare each version with the one before, judges need photos of the place, a repeated number is no
  proof, test a viewer by changing its state, light versions that are missing, map data that expires, map readers tried in one place only, and
  searches that the network refuses. Two older lessons have a new case.
- Fourteen lessons from modelling real places: names in the order of Blender, positions in the world and not in the object, missing height
  tiles, deleting in one call, and what agents cost.
- Four lessons: check between the angles that a thing was made for, do not leave two faces in one plane, keep the whole name when you match
  by name, and let somebody use a skill once before you call it reviewed.

**This repository**

- `check_public.py` also looks at the author, committer, message and files of each commit before it is pushed, and finds email
  addresses, more kinds of keys, links to private storage and chat sessions, and GPS positions in photos and videos. Your own list
  of private words now goes outside the repository. Run `bash scripts/install_local_ci_hook.sh` again to get the new hook.
- `scripts/ci_local.sh` runs its checks at the same time, in about a minute instead of more than two. `--one-by-one` keeps the old way.
- This repository does not accept contributions from outside. The licence does not change.

## 0.7.0 (2026-12-31)

Fifteen more guides, a second plugin with seven workflows, and three programs that check a game, a texture and a street. Agents that had
not written them read the sources again and tried to break the programs: what they found is corrected.

**New plugin**

- `game-studio`, with seven skills that turn the guides into work to follow: `run-game-studio`, `polish-game-visuals`,
  `picture-to-game-asset`, `build-city-block`, `make-game-plants`, `make-game-audio` and `make-first-person-film`. They come from
  reading projects of others. Nobody has used them for real work yet, and they were not compared with an agent without them.

**New programs**

- `playtest-probe`: `drive_game.cjs` plays a browser game on its own clock, with and without each input, and names dead keys, blank or
  frozen pictures, hangs, errors and runs that do not repeat.
- `game-asset-conventions`: `check_grain.py` tells noise, camouflage, blur and flat fills from the grain of a real material, alone or
  against a scan.
- `model-real-place`: `check_streets.py` measures streets on real ground: road off the ground, cracks, steps, doubled surfaces, slopes.
- Another agent tried to break these three with 39 inputs of its own and found 20 faults, 8 of them serious. They are corrected, with a
  test for each fault in the code, and so is one more that we found ourselves.

**New guides**

- Fifteen, from second readings of the sources: effects by formula, game cameras, steady and cheap pictures, rain and old paving, rivers,
  roads and boats, several players, many agents in one scene, a person up close, stairs and shop fronts, light meshes from heavy ones,
  bevels, unwraps and prints, textures that match a scan, big worlds in the browser, rules and balance, and shipping a game. Read, not
  run, except the sums and the small tests that each one names.
- Extended: foliage, clothes and rigs, from a picture to parts, and editors that say success.
- Five agents that had not written them compared these guides with the source: of 469 claims, 89 were wrong and are corrected, also in
  `docs/sources` and in the graph. The worst were the bias of shadows, the wind in trees and the water in the pores of paving.

**More**

- `search-game-knowledge`: about 330 more pieces and 310 relations.
- `docs/sources`: the largest sources were read a second time, and three parts of a city project have pages of their own.
- Four lessons: check a guide against its source and not against the notes, try a new check on files known to be good,
  follow the ground between the points of a road, and test the colour of a video with colours instead of grey.

## 0.6.0 (2026-12-31)

More to read and more to check with. Fourteen guides come from reading other projects, six new programs find faults that a picture hides, and
an outside review corrected what 0.5.0 got wrong. If you have 0.5.0, update: some of its checks passed broken files.

**Corrected from 0.5.0**

- **Installing the plugin could fail:** Claude Code also downloaded the eight submodules and stopped after 120 seconds. The command now
  has `--sparse .claude-plugin plugins`.
- Three agents that had not written that version reviewed its guides and checks. Corrected: checks that passed broken files
  (a floating mesh outside the list, a seam between planks, `--frames` without `--loop`), a shader line that did not
  compile and was up to twice too strong, the width of Burley's profile, and the terms of Unity Asset Store and of two sets of motion.
- `check_parts.py` allowed a gap of 1 in any unit, so a list in metres passed with a part 93 cm away. Now it is 1 mm.
- `fetch_polyhaven.py` refuses a folder with the licence of somebody else. `local_ci.py` accepts a push of `HEAD~1` or of a hash.

**New programs**

- `game-asset-conventions`: `check_glb.py` checks an exported model without an engine, and `make_texture.py` makes tiling maps from a seed.
- `make-a-game-person`: `check_motion.py` finds sliding feet, bad loops and machine-like shake. `check_clothes.py` finds skin through cloth.
- `blender-mcp`: `check_blend.py` finds what a picture of a `.blend` hides.
- `model-real-place`: `check_elevation.py` finds roofs that a public grid kept as ground.
- `game-visual-qa`: `check_captures.py` refuses captures that prove nothing, and tells a change from the noise between two captures.

**New guides**

- Fourteen, from what the sources teach: surf and shore, streets on real terrain, large worlds, sky and weather, likeness and
  soft parts, clothes and rigs, walking and crowds, vehicles and traffic, rooms and interface, buildings by script, textures from
  formulas, proof of visual work, playing a game with an agent, and editors that say success. Most of it was read, not run: each one says so.
- Two agents that had not written these guides checked about 120 of their claims against the source. Fifteen were wrong and are
  corrected: the worst were the distance at which cloth stops following skin, a foot lock that never held, and a slope blur without direction.
- Extended guides: water, foliage, digital people, AI meshes, game audio and geometry checks. Corrected in them: what ACE-Step does
  with a repainted join, the `--rmbg` flag of PartCrafter and the bone names of UniRig.
- `search-game-knowledge`: about 300 new pieces and 200 relations, from water to the replies of an editor that hide a failure.

**New sources**

- `docs/sources`: one page for each open source project that was studied, with its graph, what is worth taking from it with the file and
  the line, how much was read and what nobody has read yet.
- `lab/source-study`: the program and the contract used to read them with several agents. Nothing is cloned or run.

## 0.5.0 (2026-12-31)

Most of what is new comes from reading the source code and the documents of other projects. Each guide says what we measured, what we
only read and what nobody has tried.

**New skills**

- `search-game-knowledge`, with the page `docs/knowledge.md`: a graph that goes from what you see to the cause and the fix, with the
  evidence of each piece. It needs only Python and no network, and it understands some searches in Spanish.
- `game-audio-check` with `check_wav.py`: clipping, peaks, loudness, silence at the start and the join of a loop. An agent cannot
  hear, so it still asks a person to listen.
- `playtest-probe` and `make-a-game-person`. Each was tried once in writing against the same question without it, with a judge that
  did not know which was which. Nobody has used them on a real game.
- `model-real-building`, in the plugin `real-place-modeler`: large buildings with rooms, shops and shopping centres, and the finish
  pass of any interior, with `finish.py`. The shop guide was tried by modelling one shop: its first version lost a blind
  test, the corrected one won by a little. Nobody has made a whole new building with it yet.

**New subagents**

- Five definitions in `.claude/agents`: a judge of pictures, an auditor of geometry, one that measures performance, one that plays
  and one that opens sources. None has a tool to edit files. Nobody has run them in a project. There is no orchestrator.

**New guides**

- How things look: light and materials, foliage, cities and streets, ground and wear, water that the camera can cross, car paint and
  sun shadows. An atlas of 27 techniques points to all of them.
- Objects and people: from one picture to named parts that move, from a generated mesh to a game asset, modelling engines made for
  agents, finding wrong geometry before you render it, programs for textures, light and rigs, game characters, digital people.
- The rest: performance, game audio, where to get assets, editor servers, art direction with agents, agent roles, and chains of work
  from a brief to an accepted result. `policies/AGENT_RULES.md` has the written rules.

**New programs**

- `check-prop-geometry`: `check_parts.py` finds faults in the list of measures, parents and hinges before you build.
  `check_gaps.py` finds gaps and parts in the air in the finished `.blend`.
- `game-asset-conventions`: `check_texture.py` checks size, channels, colour space, seams, normals and sprite cells.
- `third-party-game-assets`: `fetch_polyhaven.py` downloads CC0 textures, skies and models with their origin and hashes. Tested with
  a false server, not with the real one. `asset_sources.json` has 29 sites and what each one allows. An answer that nobody
  verified says so.
- `lab/local-ci`: runs your checks on a clean copy of a commit, of the staged files or of a merge, without a server.

**Changed**

- **Packed textures are now called `_ORM`,** in the order that glTF and Godot read. Before, the name was `_RMA`.
- The list of files in a `MANIFEST.json` that you write by hand is now `assets`, with a hash for each file, as `fetch_polyhaven.py` does.
- Corrected: Unity-MCP by IvanMurzak starts in cloud mode, and hiding a tool does not turn it off.
- `game-visual-qa`: a choice that changes when the sides are swapped means that the judge cannot tell, not that both pictures look
  the same.
- `scripts/ci_local.sh` brings its own test tools. Before, in a new clone, it could use an old pytest of the system and fail.
- Ten lessons, on wear seen from far away, judges of pictures, sound loops, short poses, springs, licences and servers.

**Tried and left out**

- Four skills that did not beat an agent without them: a camera at the waterline, wear on props, meshes made by AI and slow games.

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
