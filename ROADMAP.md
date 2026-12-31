# Roadmap

What is missing, most useful first. Each line is done when somebody has run it and shown the result.

## Version 0.8.0 is done when

- [x] Two faults that no program saw are caught: faces in one plane, and faces on the same place of a UV map. An agent that did not write the
  two programs has tried to break them.
- [x] Every check runs in about a minute.
- [x] Every skill of `game-studio` has been used once, and what its first user had to guess is written.
- [x] Two of them were compared with agents that did not have them, and what did not help is out.
- [x] Both plugins install from the public address.
- [ ] It has a tag and a release.

## Version 0.7.0 is done when

- [x] Agents that did not write them have checked the fifteen new guides against their sources, and what they found is corrected there, in
  the source pages and in the graph.
- [x] An agent that did not write them has tried to break the three new programs, and each fault in the code has a test.
- [x] Both plugins install from the public address.
- [x] It has a tag and a release.

## Version 0.6.0 is done when

- [x] The programs that need Blender pass their tests inside Blender itself (5.3.1, on macOS), and not only with the module `bpy`.
- [x] The plugin installs from the public address with the command of the README.
- [x] Agents that did not write them have checked a sample of the claims of the fourteen new guides against their sources, and what they
  found is corrected.
- [x] It has a tag and a release.

## Version 0.5.0 is done when

- [x] An agent that did not write them has checked a sample of the claims of each new guide against its sources, and another has looked for contradictions
  between them.
- [x] Each new skill was compared with an agent without it, or carries a program with its tests. The ones that did not help are out.
- [x] A clean clone runs every check, and the plugin installs from it.
- [x] It has a tag and a release.

## Version 0.4.0 is done when

- [x] Each part that came in has been reviewed by an agent that did not write it, and what it found is corrected with tests.
- [x] Each new skill says what nobody has tried with it yet.
- [x] It has a tag and a release.

## Version 0.3.0 is done when

- [x] The real place modeler has been tried with photos of a known monument, in three rounds, and the
  [result](docs/guides/real-place-example.md) is public with its failures.
- [x] Three new skills were tried against agents without them. None was better, so none is here.
- [x] It has a tag and a release.

## Version 0.2.0 is done when

- [x] A stranger can clone it, run every check and install the plugin from the public address.
- [x] Every tool, action, path and link in the documents exists.
- [x] It holds no private data and no unused dependency.
- [x] It has a tag and a release.

## Not tested yet

- [ ] The real place modeler with several agents at the same time, and with a LiDAR file of the Spanish IGN.
- [ ] The real place modeler with library trees. In the monument, the trees gave the render away.
- [ ] The skill `model-natural-place`, with a whole place modelled from start to end. Only plans were compared.
- [ ] The skill `model-monument`, with a second monument from start to end, and its `horizon.py solve` with a real photo.
- [ ] The water guide with steep waves, or in another engine.
- [ ] The space between islands of a UV map, and normals on large flat faces. They are ideas: no code checks them.
- [ ] The five subagents of `.claude/agents` and the [chains of work](docs/guides/chains-of-work.md), in a real project. Two of the five, the
  visual judge and the geometry auditor, were used on pieces made for the test.
- [ ] The skills `playtest-probe`, `make-a-game-person` and `game-audio-check`, on a real game. The first two were compared in
  writing only.
- [ ] The guides that come from reading source code: foliage, streets, light, performance, people, sound. One house front,
  one grass slope, one car and one walking person were made with them in Blender. Each guide says what nobody has run.
- [ ] `check_texture.py`, `check_parts.py` and `check_gaps.py`, on the assets of a real project.
- [ ] `check_clothes.py` on the characters of a real project (one invented person was checked), `check_motion.py` on captured motion and
  `check_captures.py` on captures of a real game.
- [ ] The other five skills of `game-studio` against an agent without them, and all seven in a real game. Each was used once, on something
  invented for the test.
- [ ] `drive_game.cjs` on a commercial game, `check_grain.py` on the textures of a real project and `check_streets.py` on a whole city.
- [ ] The skill `model-real-building`, with a whole new building, and `finish.py apply` judged in a large scene.
- [ ] The rock method and `rock_from_photos.py`, with a new real place.

## Waits for a closed world

Nothing here is tested until there is a finished place to test it in.

- [ ] The guides of versions 0.6.0 and 0.7.0, followed in an engine. Most of them were read, not run.
- [ ] The Unreal plugin of [`lab/room-kit`](lab/room-kit/README.md), compiled and run with the real engine.
- [ ] The guide for [Unreal with agents](docs/guides/unreal-with-agents.md), followed step by step in the editor.
- [ ] `lab/room-kit` on Windows with MSVC.
- [ ] The starter projects for Unity and Unreal, opened in the version that their README names.

## Next

- [ ] Try `check-prop-geometry` with files exported by other programs.
- [ ] Ask BlendKit if the asset list may be refreshed from their API. Their `robots.txt` says no to automatic programs.
- [ ] Lessons about sound, animation and performance from inside an engine. The few that exist come from numbers, not from a game.
- [ ] More free materials in the asset catalogue. It has 9.
- [ ] Turn a bridge from "plan only" into one that moves a real file. See [`lab/bridges`](lab/bridges/README.md).
- [ ] Models that make motion from text or from a video, with what their licences ask. They were studied and are not in a guide yet.
- [ ] Checks for each engine taken from public skill packs. They were read, and nobody has run them.
- [ ] Publish the documentation as a website: enable Pages, then run the workflow "Deploy docs".

## Not planned

- Tests of the MCP servers with their programs open. They belong to other projects, which test them. We
  check that the tools we name exist in their source.
- A server that controls every program at once.
- Copies of the upstream projects. They stay as submodules.
