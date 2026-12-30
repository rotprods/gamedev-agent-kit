# A real place, from start to end: the Jefferson Memorial

What the plugin [real-place-modeler](https://github.com/rotprods/gamedev-agent-kit/tree/main/plugins/real-place-modeler)
gives with a real monument, what we measured and what failed. One agent built it in three rounds, about three hours in
all, with code in Blender 5.0.1 on four CPU cores. No downloaded models or textures, and nobody touched it by hand.

![On the left a photo of the front, on the right the render](../images/real-place-example-front.jpg)

*Left: photo by Michael Jimenez, public domain, from
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial,_by_Michael_Jimenez.jpg). Right: the
model from the same place. People are left out on purpose.*

## The result

| Test | Result |
|---|---|
| Two heights that the builder did not know, from the LiDAR | ridge of the front 21.89 m against 21.74 (+0.7 %), dome, 10.5 m from its centre, 28.32 m against 28.42 (-0.4 %) |
| The roof at 7,300 LiDAR points, with the map moved 1.1 m | half of the points within 0.07 m, 83 % within 0.5 m |
| Cameras of five photos | typical error 0.6 to 1.8 pixels, in photos 1920 pixels wide |
| `check_scene.py` | pass, no errors. It compares sizes only for the six small side buildings. The two rows above are the test of the monument |
| Art director, after round 2 | the shape is right in the three views. The front needed its sculpture |
| Blind judge, at the end | **fail**: it found the render in the three pairs, and it was 93 to 97 % sure |

So the size is right and the picture is not yet a photo. **The trees gave it away in the three views**, before the stone.
The pines have flat pads of needles on bare branches, and the real ones do not.

![The model from the side](../images/real-place-example-side.jpg)

![The model from the back](../images/real-place-example-rear.jpg)

## What came from the plugin

The order of work, the data, the roles, the check and the views. The builder wrote its own code for the monument, for the
sun and for the cameras, which it solved from five photos together. The script `photo_camera.py` was made later,
from what we learnt here. We tried it on two of the photos: it gave 21.86 and 21.88 m for the ridge of the front.

## What each round did

1. **Grey model.** Cameras of the photos, then heights, columns, dome and stairs. No colour.
2. **Stone, sun and setting.** Joints, marble, dirt with a cause, the sun from the shadows of the photo, water and trees.
3. **The list of the art director.** Sculpture of the front, blocks of the dome, depth of the niches, woods behind.

## What we learnt

- **The map was wrong, and the photos knew.** The map gives 39 m to the dome. The LiDAR says 32.5 m. The map has 7 columns
  in front and 25 around, and the photos show 8 and 26. Count, and compare two sources.
- **Solve the cameras first.** The heights that no map had came from five photos at once.
- **Compare at the same points.** The 90th percentile of the model was 0.6 m over the LiDAR. The reason was how we took
  the points: at the same places it is 0.08 m under.
- **The LiDAR and the map can be a metre apart.** See
  [the lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/real-places/check-if-the-lidar-and-the-map-are-shifted.md).
- **Judge the trees as hard as the building.** With good plants from a library the result would be better. We did not try.

## What is invented

The folds and hands of the statue and of the sculpture, the shape and species of every tree, the cause of the dirt and
the inside of the building. Railings, signs and lamps are missing. The scene mixes two seasons, because the photos do.

## Sources

- Map: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- LiDAR: District of Columbia, 2018, from the
  [open data on AWS](https://registry.opendata.aws/dc-lidar/). Read its terms before you share the points.
- Photos used to measure and compare, from Wikimedia Commons. Only the first one is shown here.
  - [Jefferson Memorial, by Michael Jimenez](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial,_by_Michael_Jimenez.jpg), Michael Jimenez, Public domain
  - [Jefferson Memorial Columns](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial_Columns.jpg), TwilightLiliez, CC BY-SA 4.0
  - [Jefferson Memorial Facade](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial_Facade.jpg), TwilightLiliez, CC BY-SA 4.0
  - [Jefferson Memorial Washington April 2017 001](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial_Washington_April_2017_001.jpg), King of Hearts, CC BY-SA 4.0
  - [Jefferson Memorial v. Süd-Osten](https://commons.wikimedia.org/wiki/File:Jefferson_Memorial_v._S%C3%BCd-Osten.JPG), Vincent Devens, CC BY-SA 3.0
