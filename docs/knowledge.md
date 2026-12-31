# What you see, why, and what to do

<!-- Made by knowledge.py, of the skill search-game-knowledge. Do not edit. -->

It comes from a graph of 1288 pieces of knowledge and 1201 relations.
To ask it from your agent, use the skill
[search-game-knowledge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/search-game-knowledge/SKILL.md).

## How far to trust it

| Evidence | What it means | Pieces |
|---|---|---|
| measured | we have a number of our own | 115 |
| read | we saw it in the code or the document of the source | 871 |
| computed | we worked it out from a formula, and did not see it in a game | 51 |
| reported | its author says so, and we did not check it | 87 |
| idea | nobody here has tried it | 164 |

## The kinds of pieces

| Kind | What it is | How many |
|---|---|---|
| technique | a way to do something | 643 |
| tool | a program, library or service | 55 |
| asset | a model, texture, sound or set of them | 18 |
| workflow | steps in an order | 48 |
| principle | a rule to decide with | 54 |
| risk | what can go wrong before it does | 154 |
| license | what you may do with something | 26 |
| symptom | what you see or hear when something is wrong | 200 |
| metric | what you measure, and its limit | 82 |
| engine | a game engine or 3D program | 4 |
| skill | a skill of this kit | 4 |

## Symptoms

| You see | Causes | Try | More |
|---|---|---|---|
| A character stands still for ever | State machine for few clear modes *(read)* | Log every change of behaviour with its reason *(idea)* | [npc behaviour](guides/npc-behaviour.md) |
| A gap or ledge the design allows cannot be made | Tick rate changes the jump *(measured)* | Take the jump from the controller, not the formula *(measured)*<br>Use at most 0.8 to 0.9 of the jump *(measured)* | [level design](guides/level-design.md) |
| A level cannot be finished | — | Search a graph of walk, jump and drop links *(measured)*<br>Keep a recorded clear per level *(read)*<br>Solver or passability test for levels *(read)* | [level design](guides/level-design.md), [rules balance and levels](guides/rules-balance-and-levels.md) |
| A recipe setting changes nothing | — | Lint the texture recipe *(read)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| A switch changes nothing | — | Effect test per switch *(read)* | [prove visual work](guides/prove-visual-work.md) |
| A window reflection trails | — | Reproject a window reflection at its mirror point *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Aged paint still looks like plastic | — | Add only the grain that is missing *(computed)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Agents destroy each other's work | — | One owner per file, group and name *(read)*<br>Stand-in boxes and rollback *(read)* | [many agents one scene](guides/many-agents-one-scene.md) |
| An earlier draw shows later data | Buffer rewritten within one submission *(read)* | Own buffer range for each run *(idea)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Asset is a 132-byte text file | — | Scan for stray LFS pointers *(computed)* | [build automation](guides/build-automation.md) |
| Back view placed in front | — | Find the camera of a generated view *(read)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Bevel makes spikes or crossed faces | Edge limit misses a concave notch *(computed)* | Bevel limit from corner velocities *(computed)*<br>Bevel a copy and refuse a broken result *(read)* | [bevels unwraps and prints](guides/bevels-unwraps-and-prints.md) |
| Big panels ruined, small trim intact | — | Triangle cap for each named part *(read)* | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| Blinks look half closed | — | Latch the closed blink frame *(idea)* | [digital people](guides/digital-people.md) |
| Blocky shadow on the character | — | Fit first cascades to what is near *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Boats float above or below the drawn water | — | One wave function for CPU and shader *(read)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| Boxes instead of letters | — | Fallback fonts *(read)* | [localisation](guides/localisation.md) |
| Build and review loop does not end | — | Limits before an agent starts *(idea)* | [agent roles](guides/agent-roles.md) |
| Building has no door anyone can reach | — | One reachable door per building *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Camera goes through drawn walls | — | Sweep the boom from every standing point *(read)*<br>Distance to drawn meshes with winding number *(read)* | [game cameras](guides/game-cameras.md) |
| Camera loses or hides the player | — | Tune the camera boom by score *(read)* | [game cameras](guides/game-cameras.md) |
| Camera spins the long way between keys | — | Keep keyed quaternions on one side *(read)* | [game cameras](guides/game-cameras.md) |
| Camouflage blotches on a prop | — | Stop colour and roughness grain early *(read)*<br>Vary colour along its own hue *(read)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Car edge breaks up in motion blur | — | Blur with the nearest motion *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Change lands off the beat | — | Schedule ahead with sample times *(measured)* | [adaptive music](guides/adaptive-music.md) |
| Character walks through air or a wall at a link | Links for jumps, ladders and doors *(read)* | — | [npc navigation](guides/npc-navigation.md) |
| Character walks towards a far goal and stops | — | Read the status flags and the end point *(measured)*<br>Raise polygon and node limits together *(measured)* | [npc navigation](guides/npc-navigation.md) |
| Characters cannot use a door that looks open | A navmesh is where the centre may be *(read)*<br>The same door opens in one place and not another *(measured)* | Choose the cell size from the narrowest door *(idea)* | [npc navigation](guides/npc-navigation.md) |
| City looks like a toy or one cream | — | White primer and capped wall chroma *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Closed mesh folds through itself | — | Ray parity self-intersection test *(read)* | [clothes and rigs](guides/clothes-and-rigs.md) |
| Code is off but still runs | One switch, many code routes *(read)* | Refusal test *(idea)* | [editor servers](guides/editor-servers.md) |
| Coloured fringes at material borders | — | Filter weights only between same ids *(computed)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Cracks look like dried mud | — | Cracks placed by their cause *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| Crash report shows only addresses | Godot release export fails silently *(reported)* | Keep symbols for every shipped build *(read)* | [telemetry and crashes](guides/telemetry-and-crashes.md) |
| Crevices bright under a low sun | — | Micro shadows from material AO *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Crowns thin far away | — | Coverage preserving mipmaps *(read)*<br>Keep leaf area when thinning *(idea)*<br>Impostor pass by weighted view share *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Currency piles up and loses meaning | — | List faucets and sinks per currency *(read)* | [rules balance and levels](guides/rules-balance-and-levels.md) |
| Cut looks like a jump or flips direction | — | Lint the cuts of a cutscene *(read)* | [game cameras](guides/game-cameras.md) |
| Dents in a bent hand after export | — | Export hand weights at 16 bits *(read)* | [people up close](guides/people-up-close.md) |
| Dirt looks soft or low resolution | — | Torn fade for dirt edges *(read)* | [textures from formulas](guides/textures-from-formulas.md) |
| Door floats or sinks at the pavement | — | Class each door by its step height *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Door stair ends in the air or underground | — | Solve the door stair from floor to ground *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Drawn hard edges and cut-in scratches | — | Hard edge and groove test *(read)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Edge wear covers whole thin panels | Curvature from two AO bakes *(read)* | — | [textures from formulas](guides/textures-from-formulas.md) |
| Edges flicker in a post effect with a still camera | — | Depth post effects before temporal smoothing *(read)* | [game cameras](guides/game-cameras.md) |
| Editor call succeeds and nothing changes | — | Prove that a Niagara change stuck *(read)*<br>Picture regression for editor agents *(read)* | [editors that say success](guides/editors-that-say-success.md) |
| Editor is open but the server never answers | — | Read log lines added since the call *(read)* | [editors that say success](guides/editors-that-say-success.md) |
| Editor screenshot looks pale | — | Grab into a linear render texture *(read)* | [editors that say success](guides/editors-that-say-success.md) |
| Effect looks different on seek or replay | Transparent effect sorts or culls wrong *(read)* | Effect as a function of action time *(read)* | [effects](guides/effects.md) |
| Every review says ready | — | NOT EVALUATED is a valid verdict *(idea)*<br>Blind visual judge *(idea)*<br>Absurd control item *(read)* | [agent roles](guides/agent-roles.md) |
| Everything looks like plastic | — | HDRI sky light *(read)*<br>Plausible material values *(reported)*<br>Noise at three scales *(idea)* | [light and materials](guides/light-and-materials.md) |
| Export writes nothing or blank maps | Export starts before the GPU device *(reported)*<br>Command line keeps old material files *(read)*<br>-t is taken by Godot *(reported)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| Eyes do not move | Photohuman *(read)* | — | [game characters](guides/game-characters.md), [likeness and soft parts](guides/likeness-and-soft-parts.md) |
| Eyes look dead | — | Cornea caustic table *(read)*<br>Eye with refracting cornea *(read)*<br>Shade on the eye under the upper lid *(read)*<br>Wet line and one cornea highlight *(read)* | [digital people](guides/digital-people.md), [likeness and soft parts](guides/likeness-and-soft-parts.md) |
| Falling leaf vanishes before landing | Falling leaves with no state *(read)* | — | [foliage](guides/foliage.md) |
| Farthest level loses head or wheels | — | Far level from a coarse remesh *(reported)*<br>Simpler wheels and trim far away *(read)* | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| Feet slide on the ground | — | Drive the walk cycle by distance *(read)*<br>World-space foot lock *(read)* | [walking and crowds](guides/walking-and-crowds.md) |
| Fingers miss or sink into the held object | — | Fit a grip and read back the error *(read)* | [people up close](guides/people-up-close.md) |
| Fire looks like orange paint | — | Fire and bursts from noise slices *(read)* | [effects](guides/effects.md) |
| Fixed but unchanged | — | Noise floor per camera *(read)*<br>Baseline capture *(idea)* | [prove visual work](guides/prove-visual-work.md), [art direction with agents](guides/art-direction-with-agents.md) |
| Freeze when a new material appears | — | Compile pipeline variants in advance *(read)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Front right, profile wrong | Fit a parametric head to a photo *(reported)* | — | [game characters](guides/game-characters.md) |
| GPU limited by triangles | — | Levels of detail *(read)* | [performance](guides/performance.md) |
| Grain reads as even felt | — | Let grain gather in places *(computed)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Grass looks like plastic ribbon | — | Clumped lawn over a real floor *(idea)* | [cities and streets](guides/cities-and-streets.md) |
| Green pipeline, broken game | Godot exits 0 with broken scripts *(measured)*<br>Tool script hangs after an error *(measured)*<br>Asset is a 132-byte text file *(measured)* | Check that the Unreal test run really ended *(read)* | [build automation](guides/build-automation.md) |
| Grey hair turns ginger | — | Search hair colour in your own shader *(read)* | [people up close](guides/people-up-close.md) |
| Ground shows a grid | — | Per-tile random turn or offset *(read)*<br>Hex tiling *(read)*<br>Macro variation *(read)* | [ground and wear](guides/ground-and-wear.md), [textures from formulas](guides/textures-from-formulas.md) |
| Head turns like a turret | — | Eyes first, head after *(read)* | [digital people](guides/digital-people.md) |
| Headless screenshot shows the first frame | — | Drive a game on the test's clock *(read)* | [play a game with an agent](guides/play-a-game-with-an-agent.md) |
| Highlights burn or keep a pure hue | ACES fitted curve *(read)* | AgX curve *(read)* | [light and materials](guides/light-and-materials.md) |
| Hissy or crunchy effects | jsfxr *(read)* | — | [game audio](guides/game-audio.md) |
| Hit feels weak or all at once | — | Hit planned in five beats *(read)*<br>Hit-stop as a flat piece of the clock *(read)* | [effects](guides/effects.md) |
| Hitch when data reaches the GPU | — | Cap uploads by bytes and time *(reported)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Holes when clothes change | Shrunk hide mask under clothes *(read)*<br>Photohuman *(read)* | Pose-aware body hiding under clothes *(read)* | [game characters](guides/game-characters.md), [clothes and rigs](guides/clothes-and-rigs.md) |
| Image soft even when nothing moves | — | Reproject with unjittered matrices *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Impostor shows the wrong side | Octahedral impostors *(read)* | — | [textures from formulas](guides/textures-from-formulas.md) |
| Improvements hide or delete things | — | Count visible pieces per package *(read)*<br>Worse than before needs two judges *(reported)* | [many agents one scene](guides/many-agents-one-scene.md) |
| jsfxr breaks above 44100 Hz | jsfxr *(read)* | — | [game audio](guides/game-audio.md) |
| Judder and swimming objects | — | Frame budget ladder *(read)*<br>Physics rate equal to headset rate *(read)* | [vr and ar](guides/vr-and-ar.md) |
| Jump is lower than the design says | — | Half gravity before the move, half after *(read)* | [play a game with an agent](guides/play-a-game-with-an-agent.md) |
| Keyed motion is correct but dead | — | Small motion layered on a copy *(read)* | [people up close](guides/people-up-close.md) |
| Keys or pad do not work for some players | — | Audit bindings for keys and pad *(read)*<br>Rebinding at run time *(read)* | [interface and accessibility](guides/interface-and-accessibility.md), [ship a game](guides/ship-a-game.md) |
| Lamps flicker with a still camera | — | Rank lights and write stable lists *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Last events missing after a crash | Events held in process memory *(measured)* | Write each event to a local file *(measured)* | [telemetry and crashes](guides/telemetry-and-crashes.md) |
| Leaf cards read as one stamp | — | Turn and vary leaves before the bake *(read)* | [foliage](guides/foliage.md) |
| Leaves look pale and grey | — | Take the gloss out of measured leaf colour *(computed)* | [foliage](guides/foliage.md) |
| Level of detail flicker | Godot range fade on Mobile *(read)*<br>Levels of detail *(read)* | Rank-stable grass thinning *(read)* | [large worlds](guides/large-worlds.md), [performance](guides/performance.md) |
| Lid turns about its middle | — | Put the pivot where the part turns *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Loop clicks or gaps | Low steady tones show a bad cut most *(measured)*<br>Encoding changes loop length *(measured)*<br>Import trim breaks a loop *(read)* | Loop that closes *(idea)* | [adaptive music](guides/adaptive-music.md), [game audio](guides/game-audio.md) |
| Loop stalls, or an end screen traps | — | One bot must win and one must lose *(read)* | [rules balance and levels](guides/rules-balance-and-levels.md) |
| Low level smears the shared atlas | — | UVs from one island per face *(read)* | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| Machine-gun repetition | — | Never the same take twice *(read)* | [game audio](guides/game-audio.md) |
| Many people, no life | — | People by place and hour *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Mesh follows the wrong bone | UniRig *(read)* | Geodesic voxel skin weights *(read)* | [ai meshes](guides/ai-meshes.md), [clothes and rigs](guides/clothes-and-rigs.md) |
| Metal and roughness look wrong in engine | Unity .meta marks data maps as sRGB *(read)* | — | [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| More effects, not better | — | Fixed order of repair *(idea)* | [art direction with agents](guides/art-direction-with-agents.md) |
| Motion jitters or explodes at low fps | — | Fixed 120 Hz step with blending *(read)* | [digital people](guides/digital-people.md) |
| Mouth cannot open after remesh | Voxel remesh into one skin *(read)* | Remesh the mouth posed open *(read)* | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| Music sags in the middle of a change | Godot interactive fades are linear *(read)* | Equal-power fade for different music *(measured)* | [adaptive music](guides/adaptive-music.md) |
| Neutral face has a mood | Fit a parametric head to a photo *(reported)* | — | [game characters](guides/game-characters.md) |
| Non-metal renders as metal | — | Checks on the exported GLB *(read)* | [geometry checks](guides/geometry-checks.md) |
| Objects seem to float | — | Ambient occlusion *(read)*<br>Screen-space contact shadows *(read)* | [light and materials](guides/light-and-materials.md) |
| Other players stutter or tick | — | Draw others slightly in the past *(read)* | [multiplayer](guides/multiplayer.md) |
| Out of texture memory | — | KTX2 texture compression *(read)* | [performance](guides/performance.md) |
| Outline passes but a part is gone | Silhouette overlap (IoU) *(read)* | ID pass per part *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Pad cannot reach a control | — | Set focus neighbours by hand *(read)* | [interface and accessibility](guides/interface-and-accessibility.md) |
| Paint chip looks stuck on | — | Halo and lip around a paint chip *(read)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Painted rivers do not follow the ground | — | Rivers from terrain drainage *(read)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| Part arrives tiny in the slicer | — | Pass the unit and read the box in mm *(read)* | [bevels unwraps and prints](guides/bevels-unwraps-and-prints.md) |
| Part of a garment does not follow the body | Barycentric clothes binding (mhclo) *(read)* | — | [clothes and rigs](guides/clothes-and-rigs.md) |
| Parts come out paler than asked | — | Compute on covered texels, per part *(read)* | [textures that match a scan](guides/textures-that-match-a-scan.md) |
| Player is corrected again and again | Replay is not the same as the server *(read)* | Predict with the rounded input *(read)* | [multiplayer](guides/multiplayer.md) |
| Pores look like sand or reptile scales | — | Varied, directional pore placement *(read)* | [people up close](guides/people-up-close.md) |
| Printed shaft does not fit the hole | — | Clearance apart from printer correction *(read)*<br>Sides of a round hole from the sag *(computed)* | [bevels unwraps and prints](guides/bevels-unwraps-and-prints.md) |
| Prints trail behind feet and doors | — | Drop history where a mover left *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Progress lost or save will not load | Cloud save overwrites real progress *(read)*<br>Godot JSON numbers come back as floats *(read)* | Temp file, backup and rename *(read)* | [ship a game](guides/ship-a-game.md) |
| Puddles on slopes and outside ruts | — | Puddles computed from ground heights *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| Puddles or snow under a roof | — | Exposure test with rays down and up *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| Recogniser says same person for a wrong head | — | Likeness on a two-point scale *(read)* | [likeness and soft parts](guides/likeness-and-soft-parts.md) |
| Reducing a scan tears the mesh | — | Voxel remesh into one skin *(read)* | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| River climbs uphill in places | — | One spline with height, width and flow *(computed)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| River mesh folds on tight bends | — | Ribbon mesh without folds *(read)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| Road sinks into the ground between points | — | Lay the road on the ground *(read)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| Roads float or terrain pokes through | DEM keeps roofs as ground *(read)* | Fine ground lattice round streets *(read)* | [streets on real terrain](guides/streets-on-real-terrain.md) |
| Saw teeth on the shore | — | Wet sand with separate decays *(read)* | [surf and shore](guides/surf-and-shore.md) |
| Score rises, picture does not | Turntable views that are one picture *(read)*<br>Fit, crop or lights fool the score *(reported)* | Critic with the reference in front *(idea)* | [from picture to parts](guides/from-picture-to-parts.md) |
| Screen corners load late | — | Load in the order the player looks *(read)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Sentences built from parts read wrong | — | One key per whole sentence *(read)* | [localisation](guides/localisation.md) |
| Server value never reaches the client | Godot authority takes the synchronizers too *(read)* | Two headless instances and their logs *(read)* | [multiplayer](guides/multiplayer.md) |
| Shadows jump at an origin rebase | — | Cached shadow map with crossfade *(read)* | [big worlds in the browser](guides/big-worlds-in-the-browser.md) |
| Shadows painted in the colour | — | Remove photo light from skin *(idea)* | [ai meshes](guides/ai-meshes.md), [game characters](guides/game-characters.md) |
| Shake that reads as a machine | — | Camera tremble from seeded noise *(read)* | [prove visual work](guides/prove-visual-work.md) |
| Shop ground floor reads as more windows | — | Shop front by parts *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Single slow frames | — | Object pooling *(idea)* | [performance](guides/performance.md) |
| Skin looks like wax or plastic | — | Skin colour from melanin and blood *(read)*<br>Light spread under skin by colour *(read)*<br>Two gloss lobes by face region *(read)* | [digital people](guides/digital-people.md) |
| Skin turns waxy as pores leave the mipmaps | — | Scale fine slope with pixel size *(read)* | [people up close](guides/people-up-close.md) |
| Sleeve trapped or jagged at the armpit | — | Two contact planes per cloth vertex *(read)* | [clothes and rigs](guides/clothes-and-rigs.md) |
| Slow at high resolution | — | Resolution from GPU queue waits *(read)* | [large worlds](guides/large-worlds.md), [performance](guides/performance.md) |
| Slow to start | — | Draco compression *(read)*<br>meshopt compression *(read)*<br>Vertex quantization *(read)* | [performance](guides/performance.md) |
| Slow with many objects | — | Draw call batching *(read)*<br>Instancing in cells *(read)* | [performance](guides/performance.md) |
| Small drops read as black dots | — | Draw sweat beads flatter *(read)* | [people up close](guides/people-up-close.md) |
| Small rocks float after landing | — | Broken floor and analytic debris *(read)* | [effects](guides/effects.md) |
| Soft particles turn black or vanish | Sampling the depth being drawn *(read)* | — | [effects](guides/effects.md) |
| Something pops when the camera moves | GPU particles culled by a 2 m box *(read)* | — | [game cameras](guides/game-cameras.md) |
| Sounds cut off | — | Voice limits *(read)* | [game audio](guides/game-audio.md) |
| Stripes on lit surfaces | Fitted and cascaded sun shadows *(read)* | — | [light and materials](guides/light-and-materials.md) |
| Surface sparkles in motion | Custom shader *(idea)*<br>Noise at three scales *(idea)* | Fade noise below two pixels *(idea)* | [light and materials](guides/light-and-materials.md) |
| Texture smeared on the new bevel faces | — | Bevel UVs from one donor face *(read)* | [bevels unwraps and prints](guides/bevels-unwraps-and-prints.md) |
| The alarm is seen only after the task ends | Choose memory or reactive per composite *(read)* | — | [npc behaviour](guides/npc-behaviour.md) |
| The player does not find the way | — | Light, one colour, landmark, floor lines *(idea)*<br>Ray sweep for landmarks along the route *(idea)* | [level design](guides/level-design.md) |
| The player is stuck with no way on | — | Search back from the goal *(idea)* | [level design](guides/level-design.md) |
| Thin cracks break into dots | — | Store a vector to the crack line *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| Too easy or all the same | — | Change a rule before the numbers *(read)* | [rules balance and levels](guides/rules-balance-and-levels.md) |
| Translated text clipped or overlapping | — | Pseudo-localisation *(read)* | [localisation](guides/localisation.md) |
| Trees float on bright ground | — | Sky shade under crowns *(read)* | [cities and streets](guides/cities-and-streets.md) |
| Turning away does not help | Buffer writes in fragment shaders defeat hidden-surface removal *(read)*<br>Instancing in cells *(read)* | Frustum culling *(read)* | [large worlds](guides/large-worlds.md), [performance](guides/performance.md) |
| Two agents block each other head on | Local avoidance between moving agents *(read)* | — | [npc navigation](guides/npc-navigation.md) |
| Two colour print file has open meshes | — | One closed mesh, material per triangle *(read)* | [bevels unwraps and prints](guides/bevels-unwraps-and-prints.md) |
| Two-form plural code is wrong | — | ICU MessageFormat *(read)* | [localisation](guides/localisation.md) |
| Unity build far larger than the models | — | Move GLB images out for Unity compression *(reported)* | [play a game with an agent](guides/play-a-game-with-an-agent.md) |
| Viaduct columns stand in traffic | — | Columns only in legal places *(read)* | [stairs and shop fronts](guides/stairs-and-shop-fronts.md) |
| Voxel remesh leaks inside | Voxel remesh into one skin *(read)* | — | [light meshes from heavy ones](guides/light-meshes-from-heavy-ones.md) |
| Walks to and fro and barely stays | Score options with curves and multiply *(read)* | Commit for longer than the trip plus the stay *(measured)*<br>Margin large enough to make the agent stay *(measured)*<br>Keep the goal until its need is met *(measured)* | [npc behaviour](guides/npc-behaviour.md) |
| Water shows inside the boat hull | — | Hull mask that cuts the water *(read)*<br>Push the water down under the hull *(read)* | [rivers roads and boats](guides/rivers-roads-and-boats.md) |
| Waves and glints smear | — | Give water less history *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Wear looks like a sticker | — | One mask drives all maps *(measured)*<br>Wear mask by share of surface *(read)* | [textures from formulas](guides/textures-from-formulas.md), [texture light and rig tools](guides/texture-light-and-rig-tools.md) |
| Web build breaks when uploaded | — | Serve the web build from a subfolder *(read)* | [ship a game](guides/ship-a-game.md) |
| Wet ground looks like varnish | — | Darken first, film later, per material *(read)*<br>Uneven wetness from noise, pits and slope *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| White line on a wet kerb | — | Uneven wetness from noise, pits and slope *(read)* | [rain and old paving](guides/rain-and-old-paving.md) |
| Windows blend in the wrong order | — | Order glass by nearest point and plane *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Wires and leaf tips step or crawl | — | Clip TAA history by motion *(read)* | [steady and cheap pictures](guides/steady-and-cheap-pictures.md) |
| Works in the editor, fails in the build | Godot release export fails silently *(reported)*<br>Unity statics survive between plays *(read)* | Export the pack and run it headless *(read)*<br>Set the web base path and test from a sub-folder *(read)* | [build automation](guides/build-automation.md), [ship a game](guides/ship-a-game.md) |
| World at the wrong height or size | — | Check on the headset, not the mirror *(idea)*<br>Choose the reference space *(read)* | [vr and ar](guides/vr-and-ar.md) |
| Worn object looks new far away | — | Fade fine wear to its mean *(measured)* | [ground and wear](guides/ground-and-wear.md) |
