# Model shops and shopping centres

**First the walk, then one perfect shop, then the rest, and the finish last and in one place.** Plans, cameras, the six
tests and the delivery are in `SKILL.md`; the finish pass is in `finish.md`.

It comes from one real shopping centre with more than a hundred units, a third of them open to walk in, all by code and without a GPU. Numbers
are what worked there: a start, not a law.

## Order and gates

| # | Step | Go on only when |
|---|---|---|
| 1 | Look for what exists: kit pieces, materials, plants, programs | A list of what you will reuse |
| 2 | Measure: aerial photo, terrain, street map. Terrain rules at the entrances: one street was 6 m above the other | Each number has its grade |
| 3 | Table of photos: section, finish, light, what is in front, and **what is not there** | One line per photo |
| 4 | Plan as data: units, galleries, voids, bridges, stair mouths, doors | No overlaps; the share of open units comes from a count |
| 5 | **Walk it in grey**, with rays, **before** you hand out shops | Every open unit, toilet, cinema and car park is reached |
| 6 | **One pilot shop and 20 m of gallery**, finished next to the photo. Export the shop to GLB | Light, materials, minutes per picture and GLB size are fixed |
| 7 | A kit of repeatable pieces with variants, and its sample sheet | Each piece looked at on the sheet |
| 8 | List of shops: name, architecture idea, goods | No idea twice; no name contains a brand |
| 9 | Split: the brief below, one file per agent | You opened every render and sent back its worst defect |
| 10 | Window displays of closed units, and common areas | No empty wall in the galleries |
| 11 | Assembly, timed per piece | The tests pass with furniture in |
| 12 | Finish pass (`finish.md`) | Before and after from the same camera |
| 13 | Judges who did not build it, then one final batch | The worst thing is fixed |
| 14 | **Build again from a clean copy**, with only what you saved | It comes out the same |

We did step 5 at the end, and had to open passages through finished decoration. Step 14 found 30 textures that
existed only on the machine of another job.

## The plan

- A unit is a record: id, front (two points), depth, floor, and open or display only.
- **Model each shop in its own coordinates:** front at y = 0, back towards +y. Place it at assembly. Alone, it renders
  in a minute.
- Define voids, bridges and stair mouths once. Floor, ceiling and **railing** read them: one unbroken railing closed
  the cinemas.
- The walk test sends a ray from 3 m in front of each unit, at body height, and skips none. Skipping the odd ones hid
  18 units behind a slanted wall.
- Decide here what goes on walls without a shop: a corner cabinet, a light box, slats with a bench.

**How much to build.** We opened 30 % of the units. The others have a display **2.5 to 4 m deep**, with goods and light.
Ten front styles were enough for 95 displays. A flat photo behind the glass shows as soon as you walk past.

## One shop

1. **One architecture idea that you can see from the gallery,** different in each shop: giant glasses as the front of
   the optician, a mine entrance for the jeweller, a baggage belt for suitcases. "A shop that sells X" is not an idea.
2. **Front:** glass with an edge, plinth, fittings. A passage of 1.8 m always open, and 1.5 m free behind the door.
3. **12 to 18 m deep,** aisles of 1.1 m to the counter. More depth only empties the shop.
4. **Walls full up to 2.2 m,** low furniture in the middle, so the back shows from the door.
5. **Five to ten objects of the trade** that exist only in that shop, made by hand.
6. **Two traces of use:** an open box, a stool out of place, a cup.
7. **A ceiling with things in it:** spots, air conditioning, sprinkler, exit sign. This is what gets forgotten.
8. **Four area lights at most,** 200 to 450 W each. Lamps that you see do not light the room; hidden light does.
9. **Goods with shape and no small print.** At two metres nobody reads it. Signs are readable and spelled right.
10. **Parody without the brand inside.** "Brand + joke" is still the brand. A program searches every text for brands.

Limit: 250,000 faces per shop. On 4 shared cores, 960 x 600 at 48 samples does not fit in 110 seconds: test at 640 x 400 and 20 samples, and render the final in strips (`render.use_border`). Keep the bevel of solid letters small: one sign reached 276,000 faces. Two rounds: from the front and from inside.

**Compose the window display; do not fill it.** It is the first thing people see:
- **Its own back panel,** half height and light: it separates the goods from the room behind.
- One large piece, two medium, several small, at three heights. Nothing at equal distances.
- **Its own light,** stronger than the shop behind.
- Hanging things have a wire, rod or stand **that you can see**. Without it they float.
- Posters fully in view, not cut by the frame, with a margin around the text.

**The shop is not alone.** The front view shows its piece of gallery too: the start of the next unit, the floor pattern,
pilasters, wall lamps and something above the sign. A front stuck on a bare wall looks like a mock-up.

**Light with volume.** Warm, with bright areas and dim ones. Flat even light costs more realism than missing goods. Dark
wood needs a grazing light or it goes black.

**Common areas.** Benches with planters, bins, a directory, seasonal decoration, a floor pattern of its own, skylights
that **emit** (less noise than a real sky) and something alive at the end of each view. In the food court, tables half
cleared.

## From photo to material

1. Crop a flat piece of each material. Look in this order: **size** of the unit, **joint**, **variation** between units,
   **gloss**, and colour last.
2. Write how many metres one repeat covers. Wrong scale is more common than wrong colour.
3. Natural things (wood, concrete) from a CC0 photo; patterns (marble slabs, tapestry, posters) by code.
4. The colour in a photo has the light in it. Correct it against a render from the same camera, not with a colour picker.
5. A new material must cost one line: texture, tint and light in one name.

**Marble by code:** warped noise, thin veins, each slab cut from another place and turned, a joint, uneven gloss from wear.
**Shop glass:** transparent plus a reflection that grows with the angle, not solid glass: light gets through without
noise. Swap it for plain alpha when you export.

## Brief for an agent that builds shops

> **File:** only `shops/[group].py`, one function per shop. Do not touch the library, materials, kit, plan or other
> people's files. No commit.
> **Read:** the function signatures and one finished shop. Nothing else.
> **Shops:** [id, name, architecture idea, goods, photo if there is one].
> **Each one:** front, free passage, full walls, objects of the trade, two traces of use, a ceiling with equipment,
> four lights at most.
> **Rounds:** two, at 640 px and 20 samples, front and inside. Open the picture, write the worst thing, correct that.
> **Limits:** 250,000 faces, 400 lines per file, 2 threads, one render at a time, a time limit on every command. No
> people, no brands.
> **Hand over:** 120 words: done, worst defect left, decisions of taste with the option you rejected.

A small model does invented shops well. The building, the galleries that appear in photos and the finish need a capable one.

## If you see this, do this

| Symptom | Cause | Repair |
|---|---|---|
| Looks like a mock-up | Flat colour and sharp edges | `finish.md`, points 3 and 4 |
| Furniture floats | No dirty shadow at the contact | `finish.md`, point 5; also check that it rests on the floor |
| Every shop looks the same | Only the sign changes | One architecture idea per shop |
| Shop looks empty with goods in it | Too deep, or bare walls | Cut the depth; fill up to 2.2 m |
| Pink or green ceiling | Bounce from the floor | Correct the tint of the ceiling |
| Marble looks like wallpaper | It repeats, or has no slabs | Slab by slab, another place, another turn |
| Assembly never ends | A 3D text updates the whole scene | Make texts in a separate scene |
| Pieces come from two versions | A file was edited during the render | Do not touch programs while something builds |
| Missing materials on another machine | Textures that nobody saved | Step 14 |
| Two judge rounds and less than half a point | The limit is layout or shape | Stop, and say so |

## How far to trust this page

Tested by modelling: three small-model agents, the same invented shop, blind judges. The first version **lost** to the
shop made without it. After corrections it won by a little (9.5 to 8 of 12; realism 6 to 5.5). Three shops are not
statistics. What still failed: cloned goods, flat plastic on bins and boxes, stains on the sign, wood close to black.
Nobody has built a whole centre with it.

## What it cost

Assembly, 2 minutes. A final picture of 1,600 px and 40 samples, 100 to 270 seconds on 4 cores. In the scene, 27,669
objects and 19.8 million faces, 6.2 million of them unique.
