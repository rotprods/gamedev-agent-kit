# Chains of work, from input to result

How the guides, skills and [agents](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents) fit together. **No chain here has been run from start to end.** Each
linked guide says what was measured, read or only proposed. Numbers written in this page are starting points that
nobody measured.

Several agents on one scene: [many agents, one scene](many-agents-one-scene.md).

A gate is a condition to go on. A step whose gate was not evaluated has not passed.

## 1. Prop, from a brief or a picture

**Input:** a brief with size, pieces and holes, or a picture you may use. **Output:** a checked asset in the engine.

| Step | With | Go on only if |
|---|---|---|
| 1. Right to use the picture or source model | [where to get assets](where-to-get-assets.md), [source-checker](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/source-checker.md) | Every layer allows your use |
| 2. Split into parts, or choose a generated mesh | [from picture to parts](from-picture-to-parts.md), [AI meshes](ai-meshes.md) | Each part has a size. Unsure ones are marked |
| 3. Build or generate | a connected editor: [editor servers](editor-servers.md) | A grey render shows the shape |
| 4. Check the exported file | [geometry checks](geometry-checks.md), [geometry-auditor](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/geometry-auditor.md) | Exit code 0 |
| 5. Materials and wear | [light and materials](light-and-materials.md), [ground and wear](ground-and-wear.md) | Holds in more than one light |
| 6. Judge in the engine | [blind-visual-judge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/blind-visual-judge.md) | VERDICT is PASS |

**Stop:** when two changes do not remove the same fault. The cause is another one.

## 2. Improve a scene that already works

**Input:** a playable scene and a named complaint. **Output:** one fault less, with proof.

| Step | With | Go on only if |
|---|---|---|
| 1. Measure the complaint, take a fixed-camera baseline | [art direction with agents](art-direction-with-agents.md) | The fault can be seen or counted |
| 2. Change one thing | the guide of that fault | Same camera, exposure and frame |
| 3. Compare, without saying which is new | [blind-visual-judge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/blind-visual-judge.md), both orders | The same choice in both orders |
| 4. Cost | [performance](performance.md), [performance-investigator](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/performance-investigator.md) | Inside the frame budget |
| 5. Still playable | [playtest-prober](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/playtest-prober.md) | Every control that responded before still responds; none is "unknown" |

**Stop:** when the named faults are gone and what remains is taste.

## 3. Street or district

**Input:** place or style, hour, weather, closest camera, frame budget. **Output:** one block that holds at eye level.

| Step | With | Go on only if |
|---|---|---|
| 1. Ground, kerbs and volumes in grey | [cities and streets](cities-and-streets.md) | Doors and steps have real size. Nothing floats |
| 2. Sun, sky and shade | [light and materials](light-and-materials.md) | Sun against shade agrees with the reference |
| 3. Surfaces, with a cause for each mark | [ground and wear](ground-and-wear.md) | Remove the cause and the mark goes too |
| 4. Plants and cars | chains 4 and 5 | No two neighbours are equal |
| 5. People and traffic as boxes, seen from above | [cities and streets](cities-and-streets.md) | No overlaps, and each stop has a reason |
| 6. Art for them | [game characters](game-characters.md) | Nobody appears or vanishes in view |
| 7. Fixed cameras: day, night, quick turn | [performance](performance.md) | The slowest frames fit the budget |

**Stop:** do not start a second block until the first passes step 7.

## 4. Vegetation

**Input:** species, season, nearest and furthest distance, wind. **Output:** three or more variants with levels of detail.

| Step | With | Go on only if |
|---|---|---|
| 1. References and rights | [foliage](foliage.md), [where to get assets](where-to-get-assets.md) | The height range is written |
| 2. Sky light and shade under the crown | [foliage](foliage.md) | The ground under the tree is darker |
| 3. One good near tree | [foliage](foliage.md) | No loose leaves. Forks and gaps show |
| 4. Far levels from that tree | [foliage](foliage.md) | Same outline from eight directions |
| 5. Variants and wind | [foliage](foliage.md) | The repeat is hard to find. No shimmer in a clip |
| 6. Cost | [performance](performance.md) | Fits the budget along a whole row |

**Stop:** if step 2 changes nothing on screen, find out why before you model more.

## 5. Vehicle with age

**Input:** a car model you may use, and its history. **Output:** paint and wear layers that any car can read.

| Step | With | Go on only if |
|---|---|---|
| 1. Mesh | [geometry checks](geometry-checks.md) | It passes |
| 2. Clean paint | [car paint and sun shadows](car-paint-and-sun-shadows.md) | A reflected lamp has a sharp edge |
| 3. Dust, chips and scratches | [ground and wear](ground-and-wear.md) | Each mark has a cause. At zero it looks as in step 2 |
| 4. Near and far | [performance](performance.md) | It does not turn cleaner with distance |

**Stop:** if the judge prefers the clean car at game distance, reduce the marks.

## 6. Water that the camera crosses

**Input:** kind of water, lowest and highest eye. **Output:** water that holds above, below and at the line.

| Step | With | Go on only if |
|---|---|---|
| 1. Light and sky | [light and materials](light-and-materials.md) | The sun direction is fixed |
| 2. One wave list for shader and game code | [water](water.md) | Heights agree at test points |
| 3. Surface, depth, underwater | [water](water.md) | No gap at the line, in a clip |
| 4. Cost at the surface, the worst case | [performance](performance.md) | Inside the budget |

**Stop:** if the water addon of your engine already meets the request, use it.

## 7. Person, from reference to engine

**Input:** who it is, a written consent if a real person, closest distance, engine. **Output:** a rigged model with
levels of detail, licences and the consent record.

| Step | With | Go on only if |
|---|---|---|
| 1. Permission and route | [digital people](digital-people.md) | Every step is allowed. A real face without consent: stop |
| 2. Head in neutral light, no hair | [digital people](digital-people.md) | Front and profile match, with the same lens |
| 3. Skin, eyes, hair | [digital people](digital-people.md) | It holds in three lights |
| 4. Body and animation | [game characters](game-characters.md) | Judged in a clip, not a still |
| 5. Engine | [performance](performance.md), [blind-visual-judge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/blind-visual-judge.md) | Seen in the engine, inside the budget |

**Stop:** if the head fails twice, change the route. Skin and hair do not repair a wrong head.

## 8. Sound

**Input:** a table of events. **Output:** effects and music with licences, mixed.

| Step | With | Go on only if |
|---|---|---|
| 1. Make or find each sound | [game audio](game-audio.md), [where to get assets](where-to-get-assets.md) | Licence written beside each file |
| 2. Loops, loudness, formats | [game audio](game-audio.md) | Measured, not guessed |
| 3. In the game | [playtest-prober](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/playtest-prober.md) | Each event makes a signal |
| 4. Listen | a person | Accepted by ear |

**Stop:** an agent can measure sound. It does not approve how it sounds.
