# What you see, why, and what to do

<!-- Made by knowledge.py, of the skill search-game-knowledge. Do not edit. -->

It comes from a graph of 190 pieces of knowledge and 193 relations.
To ask it from your agent, use the skill
[search-game-knowledge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/search-game-knowledge/SKILL.md).

## How far to trust it

| Evidence | What it means | Pieces |
|---|---|---|
| measured | we have a number of our own | 15 |
| read | we saw it in the code or the document of the source | 101 |
| reported | its author says so, and we did not check it | 13 |
| idea | nobody here has tried it | 61 |

## The kinds of pieces

| Kind | What it is | How many |
|---|---|---|
| technique | a way to do something | 68 |
| tool | a program, library or service | 20 |
| asset | a model, texture, sound or set of them | 4 |
| workflow | steps in an order | 10 |
| principle | a rule to decide with | 11 |
| risk | what can go wrong before it does | 25 |
| license | what you may do with something | 10 |
| symptom | what you see or hear when something is wrong | 25 |
| metric | what you measure, and its limit | 11 |
| engine | a game engine or 3D program | 4 |
| skill | a skill of this kit | 2 |

## Symptoms

| You see | Causes | Try | More |
|---|---|---|---|
| Everything looks like plastic | — | HDRI sky light *(read)*<br>Plausible material values *(reported)*<br>Noise at three scales *(idea)* | [light and materials](guides/light-and-materials.md) |
| Export writes nothing or blank maps | Export starts before the GPU device *(reported)*<br>Command line keeps old material files *(read)*<br>-t is taken by Godot *(reported)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| Fixed but unchanged | — | Baseline capture *(idea)* | [art direction with agents](guides/art-direction-with-agents.md) |
| GPU limited by triangles | — | Levels of detail *(read)* | [performance](guides/performance.md) |
| Highlights burn or keep a pure hue | ACES fitted curve *(read)* | AgX curve *(read)* | [light and materials](guides/light-and-materials.md) |
| Level of detail flicker | Godot range fade on Mobile *(read)*<br>Levels of detail *(read)* | — | [performance](guides/performance.md) |
| Lid turns about its middle | — | Put the pivot where the part turns *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Mesh follows the wrong bone | UniRig *(read)* | — | [ai meshes](guides/ai-meshes.md) |
| Metal and roughness look wrong in engine | Unity .meta marks data maps as sRGB *(read)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| More effects, not better | — | Fixed order of repair *(idea)* | [art direction with agents](guides/art-direction-with-agents.md) |
| Objects seem to float | — | Ambient occlusion *(read)*<br>Screen-space contact shadows *(read)* | [light and materials](guides/light-and-materials.md) |
| Out of texture memory | — | KTX2 texture compression *(read)* | [performance](guides/performance.md) |
| Outline passes but a part is gone | Silhouette overlap (IoU) *(read)* | ID pass per part *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Score rises, picture does not | — | Critic with the reference in front *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Single slow frames | — | Object pooling *(idea)* | [performance](guides/performance.md) |
| Slow to start | — | Draco compression *(read)*<br>meshopt compression *(read)*<br>Vertex quantization *(read)* | [performance](guides/performance.md) |
| Slow with many objects | — | Draw call batching *(read)*<br>Instancing in cells *(read)* | [performance](guides/performance.md) |
| Stripes on lit surfaces | Fitted and cascaded sun shadows *(read)* | — | [light and materials](guides/light-and-materials.md) |
| Surface sparkles in motion | Custom shader *(idea)*<br>Noise at three scales *(idea)* | Fade noise below two pixels *(idea)* | [light and materials](guides/light-and-materials.md) |
| Turning away does not help | Instancing in cells *(read)* | Frustum culling *(read)* | [performance](guides/performance.md) |
| Wear looks like a sticker | — | One mask drives all maps *(measured)* | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
