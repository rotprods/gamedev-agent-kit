---
name: model-natural-place
description: Use when modelling a real natural place in Blender from photos and open data - beach, dunes, salt pans, wetland, dry hills, cliff, cave, canyon or river - with its plants and animals, or when a landscape render looks like a scale model, wallpaper, plastic or balls on sand. Also in Spanish - modelar una playa, salina, sierra, acantilado, cueva o río real.
---

# Model a natural place

The shape comes from measured data. The life comes from a small simulation. What you choose by hand goes in tables at
the top of each program, so the next place changes tables and not code.

It comes from four real places: a coast with salt pans, two eroded rocks and a canyon pool. Numbers are what worked
there: a start, not a law. For buildings, cameras from photos and data download, use `model-real-place`.

## Before you model

1. **Look for what exists.** Plants, animals, water and textures, in every branch and in the shared drive. We modelled a
   plant library that was already there.
2. **One photo for each view, and one of each animal seen close.** List what is missing and ask **now**. An animal
   without a photo stays far away or waits: ours came out the wrong colour and stayed the worst part for six judges.
3. **Save outside the machine from the first round**, one folder for each version. We lost a round by writing over it.

## Order and gates

| Step | Go on only when |
|---|---|
| 1. Data, copied the same day | A table says what each photo proves |
| 2. Scale | Written down: what is real size and what is reduced |
| 3. Land in plan, features traced by hand | Seen from above, the place is recognised |
| 4. Shape in grey: hills, rock, shore | Sky outline matches in **every** photo (0.80 or more, below), and somebody else saw the pair photo / grey |
| 5. Life, without Blender | Its tests pass and you saw them fail |
| 6. Ground, then plants, then water | A small view of each |
| 7. Each animal and object alone, on a sheet | It holds up at the distance of its closest camera. Binoculars divide the distance: 40 m at 8x counts as 5 m |
| 8. Light of the day and hour of the photo | One test view, opened |
| 9. A judge who did not build it, on small renders | No defect left that would repeat the final batch |
| 10. One final batch | Every picture opened |

**The 0.80:** trace the sky in the photo, get it from the same camera in the model, and divide what both share by what they
cover together. Measure the piece at real size, before the lens. The number is not enough: a score that compared lines
passed with an overlap of 0. Look at the pair.

**Colour does not fix shape.** Twice we painted a rock whose grey did not match, and threw the finals away.

## Scale, if the map is reduced

- What the player sees close is **real size**. At 1:10 a pond is 4 m wide and a flamingo does not fit.
- Enlarge the plan of that zone with a lens that fades to the map scale at its edge. **Do not enlarge the height**: a
  flat field became a 45° slope. Raise all the relief by the same factor. Ours: lens 2.4 with half axes of
  230 and 135 m, and relief 1.9.
- **A cliff, cave or rock seen close** is a separate rigid piece at real size, stitched to the land. We built two that way
  and have not put them in the reduced map yet. The method is in `references/rock.md` of the skill `model-real-place`.
- **No trees or big rocks on the ridge of a reduced hill.** At real size, a pine looks as tall as the hill.

```python
import numpy as np
def lens(dx, dy, a, b, zoom):
    """Game point (from the centre) -> point to read on the reduced map. Half axes a, b. Zoom at the centre."""
    p2 = np.clip((dx / a) ** 2 + (dy / b) ** 2, 0, 1)
    k = 1 - (1 - 1 / zoom) * (1 - p2) ** 2      # the zoom is exact only in the centre; it never folds
    return dx * k, dy * k
```

## Recipes

**Shore.** A 30 m height map gives a beach with a slope of 35 %, and foam never looks right on it. Lay it at 8.5 cm per
metre when dry and 16 under water. Wet sand: roughness 0.16, less relief, dry again in 3 m. Foam: two cell patterns,
large and small, on a strip of fine mesh, and a second broken wave.

**Still water** (pond, salt pan, pool). A flat sheet with its own bed, 24 cm down in our pans. The bed shows at the edge
and fades with depth; red goes first. A picture of 6 cm per pixel holds the colour of that day, with streaks along the
wind. Salt crust, in plates of 3 mm, only where the water is very salty.

**Ground.** Up to ten layers with weight maps of 25 cm per pixel.
1. Mix each layer with itself, at 0.71 of its size and rotated, by noise: the repetition goes.
2. Blend layers by height, so the light grains come out first. No flat fades.
3. Multiply by the colour of the satellite or aerial photo **divided by its mean**: it tints and does not darken.

**Texture from a photo of the place.** Crop a flat piece without hard shadows or people. Divide it by its own large blur.
Fill a square with patches, choosing the best of about 70 for each, and cut where it shows least.

**Rock.** With caves or overhangs, a volume and not a height map. Judge it with rays before you mesh: 6 seconds a view.
- Blocks of several sizes and a few long ledges. Regular layers look like whipped cream.
- Use the outline of a hole only at its narrowest point, and open the shape towards the camera. Cut along the view, its
  walls are always seen edge on and it looks like a hole in a board.
- Holes of 5 to 12 cm do not fit in a mesh of 8 cm: split the faces that the camera sees, and displace those.

**Plants.** A plant is wood and twigs. Model the twig once and repeat it.
- **Low scrub is one continuous mantle** of several species that touch. Small ones sew the big ones together. Big bushes
  alone on sand read as balls.
- **Narrow trees such as cypresses:** trunk, branches that climb to the skin, and on each one a tuft of twigs that points up and out. Fill
  the inside with dark twigs. Loose sheets on a green sleeve show the hill behind them. Make several outlines (thin tip, wide, two leaders,
  open at the foot, with bare patches), and compare the brightness of tree and photo, zone by zone. Ours matched in colour (38 against 37
  of brightness), and those near the entrance were still among the worst things of the scene.
- Place them on a jittered grid. The chance of each species comes from slope, moisture, distance to the sea and to paths.
- Groups with the old one in the middle. Species brought by people, only near paths and houses.
- Three levels: whole, light up to 40 m, and two or three crossed cards photographed from the same mesh, with the colour
  spread under the transparent part.
- Cycles needs `transparent_max_bounces = 48` with cards. With 8 there were black spots.
- Leave clear circles: cameras, paths, and the line from each window or viewpoint to the animals.

**Life.** One function without Blender that gives a state for each day: weather, water, food, how many animals and what
each one does. It runs in less than a second, so it can have real tests. Animals have a reason: they eat, rest, watch
and flee at a distance. Bring more than one species.

**Animals.** Say where the mouth ends and where the feet stand, and solve the bones backwards. Different sizes and poses,
each with its own start. **Fur, wool, down and eyes: use real strands, or a scanned or licensed animal, from the first
version.** A sculpted fleece with 56,000 curls still looked like stone after five rounds. We have not proved the strands: try
one animal before you make the rest. Ask before you pay for one.

**Light and air.**
- Sun 0.53° wide, at the place, day and hour of the photo.
- Haze by distance, with the colour of the sky **in that direction**. One fixed colour leaves a cut on the sea.
- On leaves, haze only in the opaque part. Added at the end, each transparent leaf adds its own and the woods go blue.
- More blue only in the sky that the camera and the reflections see. For the whole sky, the shadows go blue.

**Memory, 16 GB without a graphics card.** Instances from point clouds, never copies. One render at a time (up to 11 GB):
tests 640 pixels wide with 24 samples, finals 1280 wide.
Stop if a level of detail is missing: a silent `try` gave 22 million triangles in place of 2.6.

## If you see this

| You see | It is | Do |
|---|---|---|
| A scale model | Real size trees on reduced hills | Clear the ridge |
| Wallpaper | A layer that repeats | Mix it with itself, tint it from above |
| Balls on sand | Big bushes only | Small species between them |
| Blue woods or blue shadows | Haze or sky added twice | See Light and air |
| Dark patches in the trees | Few transparent bounces | 48 |
| Plastic rock | Detail smaller than the mesh | Split what the camera sees |
| Everything looks right and one thing is out of place | You did not measure where it is | Print positions before you touch it |
| The same defect after two rounds | The method | Change it. Do not turn the same knob |

## In every round

1. The contact test: nothing floats and nothing sinks, against the **final** mesh. Four rounds without it left rocks 61 cm
   in the air.
2. Open the pictures. With zero failures, a crag had sunk out of sight.
3. After any change of light or material, **one** test view before the batch. A comment in the middle of a line turned the
   sun off, and eight pictures came out without an error.
4. Each small thing you add gets its own close camera. Six out of six hidden details were wrong, and no program complained.

## Before you say that it is done

- All tests pass **and** somebody opened every view.
- The export has the same plants as the scene, **kind included**: `check_copies.py` of `model-real-place`. In one of ours the totals were
  right, and a part that asked for 4 shrubs of one species had 191.
- Somebody rebuilt it in a clean copy from your instructions only.
- The hand over says what is measured, inferred and invented, the decisions with their other options, and the worst
  defect left.

## What we do not know

- Judges who did not build the coast gave it between 4.7 and 5.8 out of 10. The best part was a boardwalk with its plants,
  and the worst was the animals seen close.
- We used it for still pictures and a browser viewer. Speed in a game engine is another job.
- No recipe for a live dune, for crops, for gullies or for a wide river.
- There is no pass mark for the judge. The gate is that no defect is left that would repeat the final batch.
