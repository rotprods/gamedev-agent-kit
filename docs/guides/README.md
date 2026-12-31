# Guides

How to do one kind of work from start to end. A
[lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/README.md) says what went wrong
once. A guide says in which order to work.

<!-- auto:guides-list -->
- [A believable person, drawn in real time](digital-people.md)
- [A person up close: skin, age, water, breath, hair, hands and small motion](people-up-close.md)
- [A real natural place: rock, water, plants and life](natural-places.md)
- [A real place, from start to end: the Jefferson Memorial](real-place-example.md)
- [A rigged character for a game: choose the route, clear the rights, then build](game-characters.md)
- [Adaptive music that changes on the beat without clicks or holes](adaptive-music.md)
- [An open world city and a street that looks alive](cities-and-streets.md)
- [Art direction with agents](art-direction-with-agents.md)
- [Bevels, unwraps and files for 3D printing](bevels-unwraps-and-prints.md)
- [Big worlds in the browser: a large open world in WebGPU](big-worlds-in-the-browser.md)
- [Build and check a game from the command line](build-automation.md)
- [Buildings by script](buildings-by-script.md)
- [Car paint and sun shadows](car-paint-and-sun-shadows.md)
- [Cars that drive, crash and fill a street](vehicles-and-traffic.md)
- [Chains of work, from input to result](chains-of-work.md)
- [Clothes, skin weights and face shapes on a scripted character](clothes-and-rigs.md)
- [Editor calls that say success and do nothing](editors-that-say-success.md)
- [Feet that do not slide, crowds that look alive, and a camera held by a hand](walking-and-crowds.md)
- [Find wrong geometry before you render it](geometry-checks.md)
- [From a generated mesh to a game asset](ai-meshes.md)
- [From one picture to named parts that move](from-picture-to-parts.md)
- [Game and cutscene cameras that an agent can test with numbers](game-cameras.md)
- [Game interface and accessibility that a program can check](interface-and-accessibility.md)
- [Ground and wear](ground-and-wear.md)
- [Hands, first person and characters](first-person-and-characters.md)
- [Keep the rules of the game out of the engine](game-rules-in-cpp.md)
- [Large worlds: stream them without holes](large-worlds.md)
- [Letting an agent drive an editor without giving it the whole computer](editor-servers.md)
- [Levels measured from the character, and proven finishable by a script](level-design.md)
- [Light and materials in real time](light-and-materials.md)
- [Light meshes from heavy ones](light-meshes-from-heavy-ones.md)
- [Likeness and soft parts: a head that matches its photo and moves like flesh](likeness-and-soft-parts.md)
- [Localisation: text that survives other languages](localisation.md)
- [Long work over many sessions](long-work.md)
- [Make it look real](make-it-look-real.md)
- [Many agents, one scene](many-agents-one-scene.md)
- [Model an asset with code](model-an-asset.md)
- [Modelling engines made for agents](modelling-engines-for-agents.md)
- [Navmeshes and crowds that do not strand characters](npc-navigation.md)
- [Performance: find what is slow and fix it in order](performance.md)
- [Play a game with an agent](play-a-game-with-an-agent.md)
- [Prove that visual work is done](prove-visual-work.md)
- [Rain, snow and old paving](rain-and-old-paving.md)
- [Real-time effects by formula: fire, smoke, lightning, blasts and trails](effects.md)
- [Rivers, roads and boats](rivers-roads-and-boats.md)
- [Rooms you can enter, and an interface you can read](rooms-and-interface.md)
- [Rules, balance and levels that can be cleared](rules-balance-and-levels.md)
- [Scenes and levels](scenes-and-levels.md)
- [Several players in one world](multiplayer.md)
- [Ship a game: saves, controls, screens, stores and purchases](ship-a-game.md)
- [Sky, light and weather](sky-light-and-weather.md)
- [Sound for a game made with agents](game-audio.md)
- [Split the work between agents](work-with-agents.md)
- [Stairs, doors and shop fronts where a building meets the street](stairs-and-shop-fronts.md)
- [Steady and cheap pictures: a sharp image in motion, shadows at a fixed cost](steady-and-cheap-pictures.md)
- [Streets on real terrain](streets-on-real-terrain.md)
- [Surf and shore: waves that break, run up and leave wet sand](surf-and-shore.md)
- [Technique atlas: 27 techniques and where to start](technique-atlas.md)
- [Telemetry and crash reports you can trust](telemetry-and-crashes.md)
- [Textures from formulas](textures-from-formulas.md)
- [Textures that match a scan](textures-that-match-a-scan.md)
- [Textures, light rigs and 2D rigs that an agent can drive](texture-light-and-rig-tools.md)
- [Townspeople and guards that decide, notice and keep a day](npc-behaviour.md)
- [Trees, grass and plants that hold near and far](foliage.md)
- [Unreal Engine with agents](unreal-with-agents.md)
- [VR and AR: frame time, comfort, size and text](vr-and-ar.md)
- [Water that the camera can cross](water.md)
- [When something goes wrong](troubleshooting.md)
- [Where to get game assets, and what you may do with them](where-to-get-assets.md)
- [Which jobs deserve a separate agent in a small game project](agent-roles.md)
<!-- /auto:guides-list -->

To model a real place, start with [Model a real place](../real-places.md) and its plugin.

## How far to trust them

- **Measured** means that we have a number of our own, from the game assets and scenes that we made.
- The rest is advice that worked for us, or for the people named below. We have not measured it.
- Guides that mark each line (**measured**, **read**, **reported**, **idea**) list their sources, with the commit read, at the end.
- Nothing here has been checked inside the real Unreal Engine by us, unless the page says so.

## Where the ideas come from

The texts are our own. These sources gave us part of the method:

| Source | What we took from it | Licence |
|---|---|---|
| [Claude + Blender: The Full 3D Guide](https://x.com/ditherxyz/status/2135843391292510690), by ditherxyz on X | measures in a file, stages, looking for gaps with code, one task for each prompt | not stated, so nothing is copied |
| [gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d), by Gary Cao | light before textures, the blind test, exporting to an engine | MIT for the code |
| [palm-heat](https://github.com/david-higgsfield/palm-heat) | rules in C++ apart from Unreal, fixed step | none, so only the ideas |
| [Earth Online](https://github.com/duolahypercho/earthonline) and [Crest](https://github.com/wave-harmonic/crest) | how water loses light, and the waterline | Apache-2.0 in part, and MIT. Only the ideas |
| [Sculta](https://github.com/wrong-nebula/sculta) and [Bob](https://github.com/Bndrwe/bob) | checks after each operation, and messages with a place | MIT. Only the ideas |
| [Talk by Epic about agents in Unreal 5.8](https://www.youtube.com/watch?v=k0tgmrBuIJc) | connecting an agent to the editor | video |
| [How a 3D character is made](https://www.youtube.com/watch?v=sKaz2bQzMCQ) | the order of the steps for a character | video, promotional |
