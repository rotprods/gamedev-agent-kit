# Technique atlas: 27 techniques and where to start

One row for each common technique of real-time 3D. Find the visible fault or the slow part first, then read one row
and open its guide.

**How far to trust it.** This is an index, not a test report. **Cost** is our rough ranking per frame (**idea**), unless a
row says **measured** (by us, Three.js r188 or Blender, Apple M1) or **reported** (the source says so). Starting values
and their sources are in the guide of each row. Several of the techniques were never built by us.

Cost words: **low** = hardly seen in a frame; **medium** = measure it; **high** = plan a budget and a way to turn it off.

## Surfaces

| Technique | For | Try first | Usual mistake | Cost | Detail |
|---|---|---|---|---|---|
| Procedural noise | Breaking repetition, masks | Large tone, then patches, then grain | Pattern swims or sparkles far away | low to medium; bake it if static | [light and materials](light-and-materials.md) |
| Roughness map | Telling materials apart | A mean per material, then variation with a cause | Loaded as colour (sRGB) instead of data | low | [light and materials](light-and-materials.md) |
| PBR textures | Surfaces that react to any light | Colour without painted light; correct data types | Shadows painted into the base colour | memory, not frame time | [light and materials](light-and-materials.md) |
| Surface imperfections | A used, not new, look | Name the cause; start in roughness | Spots spread evenly, with no source | low (fade far away: +0.10 ms at 4K, measured) | [ground and wear](ground-and-wear.md) |
| Subsurface scattering | Skin, wax, thin leaves | Right world scale; mask what must not scatter | Wax face from a wrong scale | medium | [digital people](digital-people.md) |
| Custom shaders | An effect the standard material lacks | The engine material with one added term and a switch | Fine detail that sparkles far away | follows covered pixels; car clear coat about 0.16 ms per million (measured) | [car paint](car-paint-and-sun-shadows.md) |

## Light and shadow

| Technique | For | Try first | Usual mistake | Cost | Detail |
|---|---|---|---|---|---|
| HDRI sky | Background, ambient light and reflections that agree | One sky for all three; align the sun light with it | The sun counted twice | low after loading | [light and materials](light-and-materials.md) |
| Soft shadows | Edges that widen with distance | Fit the shadow area, then fix bias, then soften | Objects float from too much bias | medium to high | [sun shadows](car-paint-and-sun-shadows.md) |
| Ambient occlusion | Contact in corners and under objects | Small radius, on indirect light only | Dark halos; darkening open floor | medium | [light and materials](light-and-materials.md) |
| Baked lighting | Lights and walls that never change | Second UV set, quick test bake, look for leaks | Light applied twice | low per frame; costs memory | [performance](performance.md) |
| Ray tracing | A fault that cheaper methods cannot fix | One effect, with a fallback you can switch to | The fallback runs and nobody notices | high | not covered yet |
| Planar reflections | One flat mirror or calm water | Half resolution; hide small objects from it | Expecting resolution to fix a draw-call cost | high: the scene is drawn again | [light and materials](light-and-materials.md) |

## Air, effects and finish

| Technique | For | Try first | Usual mistake | Cost | Detail |
|---|---|---|---|---|---|
| Particles | Showing an event and its cause | Spawn at the contact, short life, few layers | Hard line where a sprite cuts the ground | grows with overlapping pixels | [light and materials](light-and-materials.md), [effects](effects.md) |
| Volumetric light | Beams and fog that tell something | Cheap height fog, then one local light | Fog hides silhouettes | medium to high | [light and materials](light-and-materials.md) |
| Emissive glow and bloom | Screens, lamps, hot metal | Emission plus a real light; bloom only above white | White walls glow; glow used as light | low (emission), medium (bloom) | not covered yet |
| Motion blur | Fast action and cutscenes | Check velocities; keep the interface sharp; add a switch | Blur where the player must aim | medium | [light and materials](light-and-materials.md) |
| Colour grading | One mood for the final picture | Choose the tone curve first, grade last | Grading to repair bad light | low | [light and materials](light-and-materials.md) |

## Draw less

| Technique | For | Try first | Usual mistake | Cost | Detail |
|---|---|---|---|---|---|
| Frustum culling | Skipping what is outside the view | Look at the sky: do triangles fall? Split big groups | One instance group for a whole forest | low | [performance](performance.md) |
| Occlusion culling | Rooms and streets that hide a lot | Measure with it on and off | Turned on in open ground, where it only costs | medium; can lose | [performance](performance.md) |
| Draw call batching | CPU limit with many different meshes | Share materials, group by area | Using it when the GPU is the limit | saves CPU | [performance](performance.md) |
| Procedural instancing | Grass, rocks, trees, bolts | Fixed seed, one group per cell and kind | Visible rows; old bounds after moving | saves CPU | [foliage](foliage.md), [performance](performance.md) |
| Flat impostors | Very far trees, crowds, buildings | Bake colour and normals; circle it | Crowns thin far away; card seen edge-on | saves triangles, adds overdraw | [foliage](foliage.md) |
| Tree sway | Plants that are not frozen | Still root, phase per plant, same motion in the shadow | All sway together; trees vanish at screen edge | medium with many leaves | [foliage](foliage.md) |

## Memory, loading and sound

| Technique | For | Try first | Usual mistake | Cost | Detail |
|---|---|---|---|---|---|
| Object pooling | Single slow frames in action | Create at loading; reset everything on reuse | Old state on a reused object | memory that stays | [performance](performance.md) |
| Mesh compression and quantization | Download size and vertex memory | `gltfpack` on a copy; test the game code after | Parts merged or renamed; decoder not set | decode time at load | [performance](performance.md) |
| Texture atlas | Unique props that can share a material | Padding filled with edge colour | Repeating surfaces in an atlas | saves commands, holds memory | [performance](performance.md) |
| Audio synthesis | Clicks, engines, wind, simple impacts | Save the numbers and seed; ramp the volume | Clicks at start or end; no voice limit | CPU per voice; saves download | [game audio](game-audio.md) |

## Where to start for a look

HDRI sky, soft shadows, ambient occlusion, PBR textures, roughness map and surface imperfections. Then what your scene still
lacks, and colour grading last. Change one thing at a time with the same camera. (idea)

## Not done

No cost was measured for most rows. The cost column is a ranking to decide what to measure first, not a budget.

## Sources

The rows summarise the guides they link to, which give their sources. The two measured values come from our own tests
of car paint and of wear seen far away.
