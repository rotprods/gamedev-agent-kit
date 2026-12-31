# Water that the camera can cross

Sea, lake or harbour water that holds from above, from below and with the lens half under it.

**How far to trust it.** We built most of this once, in Three.js r188 on an Apple M1 at 1080p, with gentle waves: the
largest has 50 cm from crest to trough. Each part says one of these:

| Mark | Meaning |
|---|---|
| **Measured** | we have a number of our own from that build |
| **Built** | it is in our build and looked right, but has no number apart |
| **Read** | a rule from the source code of [Earth Online](https://github.com/duolahypercho/earthonline) or [Crest](https://github.com/wave-harmonic/crest). We did not try it |

No other engine, phone or WebGPU was tried. The numbers show that the program follows the formulas, not that it matches a
real sea.

**A short version of these steps did not help an agent.** We gave it as a skill to one of two agents with the same job, once.
Four of four judges, who did not know what the test was, chose the water of the agent without it. So the skill is not here.
Nobody has tried the whole guide in that way. The judges marked these faults, so look for them in your own water:

- A thin black line at the lens looks like a cut.
- With the camera on the surface, a floating object is cut in two by a band.
- From 5 m down the rocks disappear, and the player gets lost.

## Decide first

| Question | Why |
|---|---|
| Open sea, coast, bay or river? | It fixes colour, visibility and fog together |
| Lowest and highest eye? | It fixes the mesh, the filtering and whether repetition shows |
| Does the camera touch the water? | If not, the `Water` addon of Three.js costs about 1 ms and may be enough. It is a flat plane: it draws nothing when the camera is below it (measured) |
| Is the bottom visible? | Then you need a real seabed and the depth of the scene |

A pixel near the horizon is centimetres wide and many metres long. Filter each direction by its own size.

## The passes, in order

### 1. Wave shape: measured

- One list of waves and one clock, for the shader and for the CPU. Five Gerstner waves, total steepness under 1.
- If they also move sideways, search back for the point that moved over the camera. Error against the drawn mesh over
  2,341 points, less than 15 m from the camera: 5.1 mm at worst, 0.7 mm on average.
- Mesh dense near the camera and past the horizon. Fewer sectors (160 for 256) saved no time and raised the error to 6.3 mm.
- **Fails:** from 20 m up, five waves and one ripple tile show a regular weave in the path of the sun. Use more waves.

### 2. Light on the surface: built

- Reflection of 2 % looking straight down, rising towards the horizon.
- When a pixel outgrows a wave, take that wave out of the normal and **add its slope variance to the roughness** (to `alpha` squared, not
  to the slider that a material calls roughness). If you
  only delete it, the far sea turns into a mirror.
- Draw small ripples once per frame into a repeating slope map of 512 px, with the squared slope in a third channel. The
  variance that a pixel lost is the mipmap of the squared slope minus the square of the mipmap of the slope. The slope map cut the added cost at 200 m from 5.8 to 4.2 ms (measured).
- Look at it from 2 m: the far sea must be darker than the sky just above it.

### 3. Colour from what is in the water: built

Do not paint the sea. Choose the water, and take colour, visibility and fog from the same data.

- `Kd` is the loss of daylight going down. `c` is the loss of a sharp image along the view, and is larger. With one number
  for both, the water is too clear for images or too dark for light.
- Loss per metre, red / green / blue, calculated by us from the water types of Earth Online with the sun at 30 degrees from
  the vertical. The two `c` with a star are a guess of ours, used in the build: the source does not give them.

| Water | `Kd` | `c` | Look |
|---|---|---|---|
| Open ocean | 0.29 / 0.073 / 0.033 | 0.29 / 0.11 / 0.08 | deep blue |
| Clear coast | 0.32 / 0.10 / 0.11 | 0.52 / 0.37 / 0.44 * | blue green |
| Lake | 0.30 / 0.087 / 0.079 | 0.35 / 0.18 / 0.20 | dark blue green |
| Turbid bay | 0.45 / 0.26 / 0.44 | 1.9 / 1.9 / 2.3 * | grey green |
| Silty river | 1.2 / 1.4 / 3.6 | 6.8 / 7.2 / 9.5 | brown |

- Use data for your place if you have them.
- To mix two waters, mix what is in them and then compute the colour. Do not mix the final colours.

### 4. Bottom and depth: built, measured in part

- Bottom seen = its colour x exp(-`Kd` x depth - `c` x path through the water). The depth is vertical. The path is the
  slanted way from the bottom to the surface, or to the eye if the camera is under water. The air does not count.
- The water also adds its own light along that path. Without it, deep water is black.
- Put a white post with a mark each metre. Red goes first. From under water, the daylight on ours fell as `Kd` says, within 0.3 %
  on the coast and 0.14 % in the bay. That checks the program and not the view from above.
- **Behind a wave there may be sky, or land higher than the water.** Treat both as deep water. Without this, a strip of sky
  covered 16 to 21 % of the water pixels at the line, and the numeric checks of that day did not see it.
- If you shift the read of the scene with the normal, reject a read that lands on something in front of the water
  (built).

### 5. From below: measured in part

- Beyond 48.6 degrees from the vertical all light reflects, so the sky fits in a circle about 97 degrees wide. Ours was
  97.1 from 1, 5 and 15 m deep, with flat water. Outside it, show the colour of the water, and the bottom reflected if it is near (we did not do that part).
- Looking up is bright and looking down is darkest. One flat fog colour fails this (built).
- Without caustics, particles or a change of exposure, 5 m down looks dark and empty. That part is missing in our build.

### 6. The waterline: measured

- Test each pixel of the near plane against the plane of the wave at the camera. It differed from the exact wave in 0.10 %
  of the pixels.
- Rising 1 cm per frame, the largest change was 21 % of the screen level and 17 % rolled 45 degrees. We checked 25 frames
  and did not watch it as a video.
- With short, steep waves the plane can fail. Crest draws the surface into a mask instead (read).

### 7. Foam, wet sand and caustics: read, not built

- **Each patch of foam has a cause:** a squeezed crest, old foam that drifts, the last wave on the shore, a rock or a hull. A line
  at constant depth looks false. Light foam like matt ground, or it glows at dusk.
- Sand below the last wave is darker and smoother, and dries late.
- Caustics come from direct sun only, blur with depth, and must keep the mean brightness.

## Cost

GPU milliseconds that the full water adds, 1080p, Apple M1, median of 25 batches in random order, without antialiasing. The limit that we
had written before was 4:

| Camera | Added |
|---|---|
| 2 m | 3.4 |
| 20 m | 3.8 |
| 200 m | **4.2, over the limit** |
| At the line | 1.8 |
| 1 m below | 2.3 |

Leaving out the copy of the scene saved nothing that we could measure.

## When it looks wrong

| You see | Cause | Do this |
|---|---|---|
| A mirror at the horizon | small waves deleted by the filter | add their variance to the roughness |
| Sparkling noise far away | waves smaller than a pixel | fade each one by the size of the pixel |
| Swimming pool colour | painted colour | choose a type of water |
| Clear water and a black bottom | one loss for light and image | separate `Kd` and `c` |
| A strip of sky inside the sea | nothing behind the wave | treat it as deep water |
| Sky everywhere from below | no total reflection | use the critical angle |
| The line and the sea do not meet | two wave lists or two clocks | use one of each |

## Not done

Transparent objects, shadows, foam, caustics, shafts of light, breaking waves, steep waves and any engine but Three.js.

## Sources

Read in part, as code: Earth Online at commit `0293a06` (Apache-2.0 for its own code; other parts have other licences) and Crest at commit
`03cad68` (MIT). The text and the build are our own. For Unreal, start with the water tools of the engine.
