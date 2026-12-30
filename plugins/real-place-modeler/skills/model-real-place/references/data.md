# Data about the real place

## What the script gets

| Data | Spain | Elsewhere |
|---|---|---|
| Ground | IGN, 2 m grid | Terrain Tiles: real detail is often 10 to 30 m, so steps and kerbs are missing |
| Aerial photo | PNOA, 25 cm for each pixel | none: ask the user for a satellite image |
| Buildings, roads, water, walls, trees | OpenStreetMap, as far as somebody drew them | the same |
| Heights | OpenStreetMap tags, or LiDAR files | the same |

The origin is the latitude and longitude that you give. x is east, y is north. Checked in December
2026 in Madrid and Paris. If a server refuses, say which one. Do not replace its data with a guess.

**From the photo to metres.** `ortho.jpg` is a square of `2 * radius` metres with north up and the origin
in the centre. With `s = 2 * radius / width in pixels`: `x = (column - width / 2) * s` and
`y = (height / 2 - row) * s`. Use it for pools, steps, paving and trees that the map does not have, and
mark them *seen in a photo*. An error of 2 pixels is half a metre.

**Turned buildings.** Take the longest side of the outline as the axis, build the thing straight on that
axis at the origin, and turn and move the parent once. Do not type turned coordinates by hand.

Outside Spain look for the open data of the country or the city, which is often better: terrain,
aerial photo, and sometimes ready 3D buildings (CityGML). Check the licence and add it to `SOURCES.md`.

## LiDAR

The IGN gives classified LiDAR for free, but its site has a captcha: **ask the user to download the
files**, and do not try to get round it. The page is
<https://centrodedescargas.cnig.es/CentroDescargas/lidar-tercera-cobertura>. Other places give it without a
captcha: look for the open data of the country or the city, and check that the points have classes 2 and 6. Then:

```bash
pip install laspy lazrs pyproj numpy
python3 fetch_place.py --lat ... --lon ... --radius 150 --out my-place/data --laz tile1.laz tile2.laz
```

- `height` is the 90th percentile of the roof points above the ground next to the walls, `eaves` the 10th and
  `top` the 99.5th. On a pitched roof, model `eaves` and `top`. If `top` is much higher than `height`, there is a
  tower, a dome or a chimney: look at the photos.
- The parts of a building (`"part": true`) keep the height of the map, because LiDAR sees only the highest surface.
  When a part has no height, take it from the photos and compare the tallest one with `top`.
- The terrain also comes from the ground points, if they cover half of the area. Under a building there are none, and
  the ground there is filled in from around it.

## Photos and satellite images from the user

- Free photos of known places: Wikimedia Commons. Write the author and the licence of each one in `SOURCES.md`. Ask for
  the 1920 px thumbnail and not for the original, one at a time, and when it answers 429 wait as long as its
  `Retry-After` header says.
- Images from Google or other maps are for looking and measuring only. Never use them as textures.
- Get sizes from things that have a known size: a door leaf (about 2.03 m), a step (16 to 19 cm), a
  brick with its joint, a car, a person. Use two different ones and write both results.
- To copy a view, solve the camera: take six or more corners that you know in metres and their pixels,
  and fit position, rotation and focal length. Write the error in pixels. A camera that fits by eye is
  not proof of size.
- When a photo and the map do not agree, check with a third thing before you call one of them wrong.
  Write in `DECISIONS.md` which one you followed.
- Keep one or two published figures out of the model. Compare at the end: that is an honest test.

## Interiors

Look for plans, sections and museum or architect pages. Without them, take from the photos what they
show and make the rest *inferred*: floor height from the windows, stairs that arrive where they must,
walls that stand on walls. Never invent inscriptions, reliefs or works of art: leave them plain and say
so. Keep inferred rooms in the collection `INFERRED`.

## Mistakes to avoid

- Degrees used as metres, or latitude and longitude swapped.
- One height function for the ground and another for the objects: things float or sink.
- A height from the number of levels taken as measured.
- A point that marks the town and not the building. Check it on the aerial photo.
- Private homes: model the outside that anyone sees from the street, without names, plates or faces.
