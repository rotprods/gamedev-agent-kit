# GameDev Agent Kit

Skills, checked tool lists and starter projects for using AI agents with Unity, Unreal Engine, Blender,
Houdini, Godot, DaVinci Resolve and img2threejs.

- [Connect your first program](getting-started.md).
- [Model a real place](real-places.md) in Blender.
- [Free assets for games, as a graph](asset-graph.md).
- [Pipelines](pipelines/README.md): work that goes through more than one program.
- [Notes on each project](upstream/README.md).
- [Tool registry](TOOL_REGISTRY.md): every tool, with file and line in the pinned source.
- [Set up a development copy](dev/setup.md).
- [How names are checked](dev/accuracy.md).

Guides, one for each kind of work. [How far to trust them, and where they come from](guides/README.md):
<!-- auto:guides -->
- [A believable person, drawn in real time](guides/digital-people.md)
- [A person up close: skin, age, water, breath, hair, hands and small motion](guides/people-up-close.md)
- [A real natural place: rock, water, plants and life](guides/natural-places.md)
- [A real place, from start to end: the Jefferson Memorial](guides/real-place-example.md)
- [A rigged character for a game: choose the route, clear the rights, then build](guides/game-characters.md)
- [Adaptive music that changes on the beat without clicks or holes](guides/adaptive-music.md)
- [An open world city and a street that looks alive](guides/cities-and-streets.md)
- [Art direction with agents](guides/art-direction-with-agents.md)
- [Bevels, unwraps and files for 3D printing](guides/bevels-unwraps-and-prints.md)
- [Big worlds in the browser: a large open world in WebGPU](guides/big-worlds-in-the-browser.md)
- [Build and check a game from the command line](guides/build-automation.md)
- [Buildings by script](guides/buildings-by-script.md)
- [Car paint and sun shadows](guides/car-paint-and-sun-shadows.md)
- [Cars that drive, crash and fill a street](guides/vehicles-and-traffic.md)
- [Chains of work, from input to result](guides/chains-of-work.md)
- [Clothes, skin weights and face shapes on a scripted character](guides/clothes-and-rigs.md)
- [Editor calls that say success and do nothing](guides/editors-that-say-success.md)
- [Feet that do not slide, crowds that look alive, and a camera held by a hand](guides/walking-and-crowds.md)
- [Find wrong geometry before you render it](guides/geometry-checks.md)
- [From a generated mesh to a game asset](guides/ai-meshes.md)
- [From one picture to named parts that move](guides/from-picture-to-parts.md)
- [Game and cutscene cameras that an agent can test with numbers](guides/game-cameras.md)
- [Game interface and accessibility that a program can check](guides/interface-and-accessibility.md)
- [Ground and wear](guides/ground-and-wear.md)
- [Hands, first person and characters](guides/first-person-and-characters.md)
- [Keep the rules of the game out of the engine](guides/game-rules-in-cpp.md)
- [Large worlds: stream them without holes](guides/large-worlds.md)
- [Letting an agent drive an editor without giving it the whole computer](guides/editor-servers.md)
- [Levels measured from the character, and proven finishable by a script](guides/level-design.md)
- [Light and materials in real time](guides/light-and-materials.md)
- [Light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md)
- [Likeness and soft parts: a head that matches its photo and moves like flesh](guides/likeness-and-soft-parts.md)
- [Localisation: text that survives other languages](guides/localisation.md)
- [Long work over many sessions](guides/long-work.md)
- [Make it look real](guides/make-it-look-real.md)
- [Many agents, one scene](guides/many-agents-one-scene.md)
- [Model an asset with code](guides/model-an-asset.md)
- [Modelling engines made for agents](guides/modelling-engines-for-agents.md)
- [Navmeshes and crowds that do not strand characters](guides/npc-navigation.md)
- [Performance: find what is slow and fix it in order](guides/performance.md)
- [Play a game with an agent](guides/play-a-game-with-an-agent.md)
- [Prove that visual work is done](guides/prove-visual-work.md)
- [Rain, snow and old paving](guides/rain-and-old-paving.md)
- [Real-time effects by formula: fire, smoke, lightning, blasts and trails](guides/effects.md)
- [Rivers, roads and boats](guides/rivers-roads-and-boats.md)
- [Rooms you can enter, and an interface you can read](guides/rooms-and-interface.md)
- [Rules, balance and levels that can be cleared](guides/rules-balance-and-levels.md)
- [Scenes and levels](guides/scenes-and-levels.md)
- [Several players in one world](guides/multiplayer.md)
- [Ship a game: saves, controls, screens, stores and purchases](guides/ship-a-game.md)
- [Sky, light and weather](guides/sky-light-and-weather.md)
- [Sound for a game made with agents](guides/game-audio.md)
- [Split the work between agents](guides/work-with-agents.md)
- [Stairs, doors and shop fronts where a building meets the street](guides/stairs-and-shop-fronts.md)
- [Steady and cheap pictures: a sharp image in motion, shadows at a fixed cost](guides/steady-and-cheap-pictures.md)
- [Streets on real terrain](guides/streets-on-real-terrain.md)
- [Surf and shore: waves that break, run up and leave wet sand](guides/surf-and-shore.md)
- [Technique atlas: 27 techniques and where to start](guides/technique-atlas.md)
- [Telemetry and crash reports you can trust](guides/telemetry-and-crashes.md)
- [Textures from formulas](guides/textures-from-formulas.md)
- [Textures that match a scan](guides/textures-that-match-a-scan.md)
- [Textures, light rigs and 2D rigs that an agent can drive](guides/texture-light-and-rig-tools.md)
- [Townspeople and guards that decide, notice and keep a day](guides/npc-behaviour.md)
- [Trees, grass and plants that hold near and far](guides/foliage.md)
- [Unreal Engine with agents](guides/unreal-with-agents.md)
- [VR and AR: frame time, comfort, size and text](guides/vr-and-ar.md)
- [Water that the camera can cross](guides/water.md)
- [When something goes wrong](guides/troubleshooting.md)
- [Where to get game assets, and what you may do with them](guides/where-to-get-assets.md)
- [Which jobs deserve a separate agent in a small game project](guides/agent-roles.md)
<!-- /auto:guides -->
On GitHub:

- [Learnings](https://github.com/rotprods/gamedev-agent-kit/tree/main/learnings): <!-- auto:lesson-count -->102<!-- /auto:lesson-count --> lessons from real work
- [Skills](https://github.com/rotprods/gamedev-agent-kit/tree/main/.claude/skills)
- [Templates](https://github.com/rotprods/gamedev-agent-kit/tree/main/templates)
- [Bridges and their real status](https://github.com/rotprods/gamedev-agent-kit/tree/main/lab/bridges)
- [Security](https://github.com/rotprods/gamedev-agent-kit/blob/main/SECURITY.md)
