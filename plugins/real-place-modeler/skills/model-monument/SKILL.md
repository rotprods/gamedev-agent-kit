---
name: model-monument
description: Use when modelling a monument, statue, castle, tower, chapel, ruin or the outside of an old building in Blender at real size from photos, with its hill and its town around, or when the statue looks like plastic, the old wall looks new, the camera does not match the photo or the city far away looks white. Also in Spanish - modelar una estatua, castillo, torre, ermita o monumento real en Blender.
---

# Model a monument from photos

Almost everything is measured or read from a picture. What is not, is marked *inferred*. Shapes are written as functions,
so any step can be repeated.

It comes from one real piece: a large statue on a pedestal, with old walls and its surroundings. Numbers are
what worked there: a start, not a law. Data download, photo cameras from corners and scene checks are in
`model-real-place`; natural places are in `model-natural-place`. `$SKILL` is the folder of this file.

The scripts need `pip install numpy scipy scikit-image opencv-python-headless rasterio`. `haze.py` runs inside Blender.

## The first day

1. **Look for what exists:** plants, textures and programs of the project first, then CC0 sites.
2. **Ask now** for what a program cannot download (LiDAR behind a human check) and for a photo of each side that is
   missing. We asked at the end, when it was too late.
3. **Table of photos:** what each one proves, its hour, and which sides no photo shows.
4. **Crop and enlarge each part** that will be seen close (face, hair, hands, base) and write at least five features of
   each. The shape is approved with this list. Without it we made the head twice.
5. **A folder outside the machine,** and the first copy.

## Order and gates

| Step | Go on only when |
|---|---|
| 1. Data: aerial photo, near and far height maps, OSM | Each datum has a source and says how sure it is |
| 2. Height, direction and one camera for each photo | Two or three fixed things and the hills behind fall where the photo has them |
| 3. Grey shape: outline, then each part | Every feature of the list is ticked with grey and crop side by side, and somebody who did not build it agrees |
| 4. Rock, walls, ground, houses and plants | Nothing floats or sinks, and from above it matches the aerial photo |
| 5. Materials, sun and haze of each photo | One small test of each view, opened |
| 6. A judge who did not build it sees **all** the views, small | No defect left that would repeat the final batch. That is the gate; there is no pass mark |
| 7. One final batch | Every picture opened |
| 8. GLB, copies and a rebuild in an empty folder | The GLB was opened, and the rebuild compared |

If nobody else can judge: open only the photos and the renders, write the defects before you go back to the code, and say in the
hand over that nobody else judged it.

If something does not look right, doubt in this order: **camera, shape, light, colour**. Colour does not fix shape.

## Camera, height and direction

**The hills behind a photo are a ruler.** What lies exactly on the line of the horizon is as high as the camera.

```bash
python3 "$SKILL/scripts/horizon.py" draw --dem near.tif far.tif --at E N --height 131 --out hills.png
```

1. `draw` shows the hills all around. Find the outline of the photo by eye and read the azimuth of each top.
2. `solve`, with the column, row and azimuth of four tops or more, gives direction, tilt, width of view and height, each with
   its margin, and how much each top misses. It works with a tilted camera and an unknown lens, and not with a photo that was
   cut. The margin does not count an error in the place of the camera: with the place 100 m off, one test gave 49 +- 11 m
   for a true 150, and the tops missed by 6 pixels. If it says that they miss too much, look again. Tested with simulated photos only.
3. **You need one near top, from 1 to 6 km.** At 15 km, 20 m of height are 0.08°: far hills give the direction and not the
   height. If the margin is 20 m, the height is not known.
4. Read the place of the camera on the aerial photo (road, viewpoint, hill). Between several, the one that misses least.

It needs height maps as GeoTIFF in metres, with heights above the sea: one near (5 m) and one far (25 to 30 m, out to the
mountains). The `terrain.json` of `fetch_place.py` is local and too small for this.

- **A published altitude does not say of which point it is.** Check it like this before you use it. Ours was 23 m low, and
  so was everything.
- **Direction:** measure it with two photos. Do not suppose that the statue looks at the town.
- **Close or telephoto picture, without hills:** a known width and its width in pixels give the distance, and a corner of the
  pedestal gives the turn. Write that it is less certain.
- **Six corners known in metres:** solve it with `photo_camera.py` of `model-real-place`.
- **Two photos disagree:** the one that shows more far ground wins.
- **The outline is right and the surroundings are not in their place:** it is the camera. We blamed the model, and the
  photo came from another hill.

## Statue

`$SKILL/scripts/sculpt.py` works without Blender, near 0, 0: move the finished mesh to its place. `python3 "$SKILL/scripts/sculpt.py" demo out/` makes a figure, two towers and
a wall in 20 seconds. Order: outline, clothes, hands, head.

**What changes with the size.** Scale with the statue: the cell (height / 640, and half in the head), the thickness of cloth (1 to
2.4 % of the height) and the folds. Do not scale what belongs to the material: joints, courses, grain, streaks, fallen pieces.

- **Face and hands** from a free mesh that is nobody (MakeHuman, CC0), mixing its shapes (age, nose, cheeks, lids) until
  the list is met. **Do not fuse them with the body:** they are separate meshes, and the join stays inside the neck and cuffs. Eyes are seldom closed all the way: lids at 30 %.
- **Cloth is not modelled, it is painted** as relief on the body unrolled flat (outline × height, cells of 1.25 cm).
  `Cloth.layer`: each cloth on top of the last one, with a round edge and a hem. `Cloth.fold`:
  each fold is a cord along a curve, steeper on one side; it starts where the cloth is held and fades before the edge.
  `Cloth.pleats`: tubes of unequal width where it hangs.
- **Sleeves and arms:** another volume with its own relief, one in front and one behind, joined with `smin`. With joined hands, each
  sleeve ends in a hollow and the hand comes out of it.
- **Hair and beard:** the mass first, then locks in layers from the parting, each with three or more strands that twist and
  get thin (`Field.tube`). Order: long hair, front locks, forehead, jaw, moustache, eyebrows. Take off the ears it covers.
- **Model what is broken:** a missing finger, the iron in sight. People know it by that. A crack is noise, not a line.
- **Thin metal** (crown, sword): separate sheets, close to the head and visible from the main camera.

## Old walls, rock and pedestal

- **Plan** from the aerial photo or LiDAR; **height** from photos with a solved camera.
- **`sculpt.old_tower`:** crown eaten most at its edge, round corners, a joint at each course (82 cm in rammed earth; in cut stone
  count the rows in a photo) and fallen pieces only where the noise passes a threshold.
- **Middle wear.** Clean towers looked new, and very worn ones no longer read as towers. No two alike: change size, turn,
  corner and seed. If the plan was measured, use `exact=True` and change only the seed.
- **`sculpt.old_wall`:** a piece of wall between two points, with the same wear. Cells of 12 to 20 cm; bigger ones lose the joints.
- **Rubble masonry** (`$SKILL/scripts/stones.py`): flat stones that fit, from the big ones to the small ones, sunk in the wall with only
  their flat face out. Round pebbles at random look like barnacles. Copy six shapes with instances, and change `scale` by zones: one
  size for the whole building looks like wallpaper. The stones cover half of the wall, so give the wall behind them a texture of small
  stones with relief. For cut stone in rows, use another method.
- **Rock:** a height map of 5 m does not have it. A step with a different slope on each side, and three families of tilted
  planes for the strata.
- **The side that no photo shows** copies the opposite one, without new ornaments, and is marked *inferred*.

## Surroundings

People know the place by what is around the monument as much as by the monument.

- **Ground** in four rings, with cells of 1, 5, 20 and 100 m, out to the mountains. The aerial photo in rings too: ±300 m at
  25 cm, then ±1, ±5 and ±15 km, coarser.
- **Bushes where they are.** Subtract two blurs of the aerial photo: each dark spot is a plant. The same with green for crops.
- **Houses that the map does not have:** light or reddish spots, compact, from 45 to 520 m². Plan measured; heights and
  windows inferred. Tiles only if the aerial photo is reddish there.
- **Aerial photos come out washed.** Darken the crops and tint the walls, or the city far away looks white.
- **Plants** go to a separate agent from the start. With fewer leaves, make them bigger to keep the mass. Several of each
  species: cloned cypresses show.

## Materials

**A free texture gives the grain, the photos give the colour, and dirt goes on top in layers, each with a cause.** Box
projection without unwrapping, except tiles and graffiti.

| Material | Layers, in order |
|---|---|
| Cast stone | Plaster and concrete mixed; cream in zones; narrow vertical streaks (noise stretched 10 to 15 times); rust beside iron; dark hollows and washed edges; black lichen where water runs; mould joints |
| Rammed earth | Old wall, broken plaster and soil; each course with its own tone; putlog holes each 1.15 m; soil on flat parts; light crown |
| Rock | Two or three rocks in big patches; iron; soil where the slope is soft; hollows almost black |
| Iron | Almost black, with rust spots |

- Relief in two or three sizes, from decimetres to millimetres.
- **Hollows and edges** come from "pointiness". Before you use it, check that the faces look out: `sculpt.volume(v, f) > 0`.
  The other way round, dirt falls on the edges.
- Graffiti: invented, without real names, drawn by a program in a picture.

## Light, haze and finish

- **Each view has the sun of the hour of its photo.** Find it with a shadow: from its tip to the corner that makes it, in metres,
  you get azimuth and height. Without shadows, the lit side and the tone of the sky, and write that it is by eye. The date of
  the file is only a check. Views that copy no photo use the light of the best photo and a camera at 1.6 m.
- Physical sky, AgX, exposure for each view. More blue only in the sky
  that the camera sees.
- **Haze painted in the materials** (`$SKILL/scripts/haze.py`): `add_to_all()` once, and `set_for(scene, range_km=18)` before each
  view. It measures the colour of **that** sky, so repeat it for each view. From 9 km (thick sunset) to 40 (clear). A volume is not possible without a
  graphics card.
- A soft finish in a separate step: contrast, glow, vignette and grain that nobody notices.

## Render and times (4 cores, 16 GB, no graphics card)

**One render at a time, one process for all the views.** Two run out of memory. Tests at half size and 14 samples: about 2
minutes. Finals, 40 samples and 5 bounces: 11 views of about 1300 px in half an hour. Wait with one call.

Ours took 2.2 h of work, 1.4 h of machine and three final batches. With these gates one should be enough: not proved yet.

## If you see this

| You see | It is | Do |
|---|---|---|
| The surroundings fall in another place | The camera | Back to the hills |
| A plastic statue | One size of relief, dirt without a cause | The layers of the table |
| Dirt on the edges | Faces the wrong way round | `volume` |
| Hair like a curtain or a string of beads | One smooth mass, or pieces joined one by one | Locks with strands; join the whole tube first |
| Folds like worms | All equal and symmetric | `lean`, unequal widths, start where the cloth is held |
| A new wall, or a heap of soil | Wear at one extreme | `wear` near 1 |
| A white city far away | Aerial colour not corrected | Darken and tint; more haze |
| The same defect after two rounds | The method | Change it |
| One piece inside another in the GLB | Different origins in the export | Open the GLB and look |

## Easter eggs

Three to six, from the history of the place, out of the first look. Each one has its own close camera, **and you look again
after every change** of plants or shape: two of ours ended up covered.

## Before you say that it is done

- Rebuilt in an empty folder from the instructions only. Ours had three gaps.
- GLB opened in grey, with every piece in its place. Say how many triangles, and if it has textures: without
  them it only shows size and outline.
- "Uploaded" only with the answer of the server in front of you.
- The hand over says what is measured, inferred and invented, the decisions with their other options, written when they were
  made, and the worst defect left.
- **Stop:** if another round brings no new data, do not start it.

## What we do not know

- Nobody has made a second monument with this. It was tested with written plans only.
- The second judge gave 6.7 out of 10. The worst: soft tunic, old walls without LiDAR and houses seen close.
- `stones.py` took away the worst fault that a judge had found in an old church ("balls stuck in the wall"). Seen close, a later judge still
  said "pebbles". It was also rendered on a test wall, beside the same sizes placed at random.
- No recipe of our own for marble, cut stone, stained glass, bronze or interiors.
- The light GLB (164,000 triangles) has no textures and no levels of detail.
