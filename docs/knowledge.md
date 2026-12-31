# What you see, why, and what to do

<!-- Made by knowledge.py, of the skill search-game-knowledge. Do not edit. -->

It comes from a graph of 448 pieces of knowledge and 447 relations.
To ask it from your agent, use the skill
[search-game-knowledge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/search-game-knowledge/SKILL.md).

## How far to trust it

| Evidence | What it means | Pieces |
|---|---|---|
| measured | we have a number of our own | 34 |
| read | we saw it in the code or the document of the source | 234 |
| computed | we worked it out from a formula, and did not see it in a game | 3 |
| reported | its author says so, and we did not check it | 53 |
| idea | nobody here has tried it | 124 |

## The kinds of pieces

| Kind | What it is | How many |
|---|---|---|
| technique | a way to do something | 166 |
| tool | a program, library or service | 46 |
| asset | a model, texture, sound or set of them | 18 |
| workflow | steps in an order | 23 |
| principle | a rule to decide with | 32 |
| risk | what can go wrong before it does | 55 |
| license | what you may do with something | 26 |
| symptom | what you see or hear when something is wrong | 53 |
| metric | what you measure, and its limit | 20 |
| engine | a game engine or 3D program | 4 |
| skill | a skill of this kit | 5 |

## Symptoms

| You see | Causes | Try | More |
|---|---|---|---|
| Blinks look half closed | — | Latch the closed blink frame *(idea)* | [digital people](guides/digital-people.md) |
| Build and review loop does not end | — | Limits before an agent starts *(idea)* | [agent roles](guides/agent-roles.md) |
| Code is off but still runs | One switch, many code routes *(read)* | Refusal test *(idea)* | [editor servers](guides/editor-servers.md) |
| Crowns thin far away | — | Coverage preserving mipmaps *(read)*<br>Keep leaf area when thinning *(idea)*<br>Impostor pass by weighted view share *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Every review says ready | — | NOT EVALUATED is a valid verdict *(idea)*<br>Blind visual judge *(idea)*<br>Absurd control item *(read)* | [agent roles](guides/agent-roles.md) |
| Everything looks like plastic | — | HDRI sky light *(read)*<br>Plausible material values *(reported)*<br>Noise at three scales *(idea)* | [light and materials](guides/light-and-materials.md) |
| Export writes nothing or blank maps | Export starts before the GPU device *(reported)*<br>Command line keeps old material files *(read)*<br>-t is taken by Godot *(reported)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| Eyes do not move | Photohuman *(read)* | — | [game characters](guides/game-characters.md) |
| Eyes look dead | — | Eye with refracting cornea *(read)*<br>Shade on the eye under the upper lid *(read)*<br>Wet line and one cornea highlight *(read)* | [digital people](guides/digital-people.md) |
| Fixed but unchanged | — | Baseline capture *(idea)* | [art direction with agents](guides/art-direction-with-agents.md) |
| Front right, profile wrong | Fit a parametric head to a photo *(reported)* | — | [game characters](guides/game-characters.md) |
| GPU limited by triangles | — | Levels of detail *(read)* | [performance](guides/performance.md) |
| Grass looks like plastic ribbon | — | Clumped lawn over a real floor *(idea)* | [cities and streets](guides/cities-and-streets.md) |
| Ground shows a grid | — | Per-tile random turn or offset *(read)*<br>Hex tiling *(read)*<br>Macro variation *(read)* | [ground and wear](guides/ground-and-wear.md) |
| Head turns like a turret | — | Eyes first, head after *(read)* | [digital people](guides/digital-people.md) |
| Highlights burn or keep a pure hue | ACES fitted curve *(read)* | AgX curve *(read)* | [light and materials](guides/light-and-materials.md) |
| Hissy or crunchy effects | jsfxr *(read)* | — | [game audio](guides/game-audio.md) |
| Holes when clothes change | Photohuman *(read)* | — | [game characters](guides/game-characters.md) |
| jsfxr breaks above 44100 Hz | jsfxr *(read)* | — | [game audio](guides/game-audio.md) |
| Level of detail flicker | Godot range fade on Mobile *(read)*<br>Levels of detail *(read)* | — | [performance](guides/performance.md) |
| Lid turns about its middle | — | Put the pivot where the part turns *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Loop clicks or gaps | Encoding changes loop length *(measured)*<br>Import trim breaks a loop *(read)* | Loop that closes *(idea)* | [game audio](guides/game-audio.md) |
| Machine-gun repetition | — | Never the same take twice *(read)* | [game audio](guides/game-audio.md) |
| Many people, no life | — | People by place and hour *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Mesh follows the wrong bone | UniRig *(read)* | — | [ai meshes](guides/ai-meshes.md) |
| Metal and roughness look wrong in engine | Unity .meta marks data maps as sRGB *(read)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| More effects, not better | — | Fixed order of repair *(idea)* | [art direction with agents](guides/art-direction-with-agents.md) |
| Motion jitters or explodes at low fps | — | Fixed 120 Hz step with blending *(read)* | [digital people](guides/digital-people.md) |
| Neutral face has a mood | Fit a parametric head to a photo *(reported)* | — | [game characters](guides/game-characters.md) |
| Objects seem to float | — | Ambient occlusion *(read)*<br>Screen-space contact shadows *(read)* | [light and materials](guides/light-and-materials.md) |
| Out of texture memory | — | KTX2 texture compression *(read)* | [performance](guides/performance.md) |
| Outline passes but a part is gone | Silhouette overlap (IoU) *(read)* | ID pass per part *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Score rises, picture does not | — | Critic with the reference in front *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Shadows painted in the colour | — | Remove photo light from skin *(idea)* | [ai meshes](guides/ai-meshes.md), [game characters](guides/game-characters.md) |
| Single slow frames | — | Object pooling *(idea)* | [performance](guides/performance.md) |
| Skin looks like wax or plastic | — | Skin colour from melanin and blood *(read)*<br>Light spread under skin by colour *(read)*<br>Two gloss lobes by face region *(read)* | [digital people](guides/digital-people.md) |
| Slow to start | — | Draco compression *(read)*<br>meshopt compression *(read)*<br>Vertex quantization *(read)* | [performance](guides/performance.md) |
| Slow with many objects | — | Draw call batching *(read)*<br>Instancing in cells *(read)* | [performance](guides/performance.md) |
| Sounds cut off | — | Voice limits *(read)* | [game audio](guides/game-audio.md) |
| Stripes on lit surfaces | Fitted and cascaded sun shadows *(read)* | — | [light and materials](guides/light-and-materials.md) |
| Surface sparkles in motion | Custom shader *(idea)*<br>Noise at three scales *(idea)* | Fade noise below two pixels *(idea)* | [light and materials](guides/light-and-materials.md) |
| Trees float on bright ground | — | Sky shade under crowns *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Turning away does not help | Instancing in cells *(read)* | Frustum culling *(read)* | [performance](guides/performance.md) |
| Wear looks like a sticker | — | One mask drives all maps *(measured)* | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| Worn object looks new far away | — | Fade fine wear to its mean *(measured)* | [ground and wear](guides/ground-and-wear.md) |
