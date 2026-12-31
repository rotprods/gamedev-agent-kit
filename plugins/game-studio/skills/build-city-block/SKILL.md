---
name: build-city-block
description: Use when a game needs a street, a block, a district or an open world city, when buildings look like boxes, when far buildings pop or the city runs slowly, or when streets look empty or people and cars look random.
---

# Build a city block

Finish one street of 150 to 250 m before you add a second. To copy a real place 1:1, start with `model-real-place`.

## 1. Decide

Real or inspired; the cameras (walk, drive, quick turn, high view, night); hour and weather; frame time in milliseconds; and
the furthest point from the start. Past 2 to 4 km in first person, plan an origin that moves. If the engine streams a world, use that.

## 2. Order

| Step | Do | Go on only if |
|---|---|---|
| 1. Grey | Ground, kerbs, volumes, doors at pavement height | A 1.8 m figure fits every door and step. Nothing floats, by the two programs below |
| 2. Tiles | Near, middle and far versions of each building. Fix the cameras and measure the frame time from here on | Drive over ten borders and turn 180° fast: no hole and no pop |
| 3. Light | Sun, sky and shade against a photo of that hour. No photo: sun to sky about 4 to 1 at noon, 9 to 1 late in the day | Sun and shade differ as in the photo, or a grey card measures that ratio |
| 4. Facades | A different ground floor, recessed windows, cornices, things on the roof | In clay it reads as a street |
| 5. Windows | Rooms behind the glass | You can see a room, not a black pane, and by day it is darker than the street |
| 6. Ground | Layers in the order they happen | Remove a cause and its mark goes too |
| 7. Life | People and cars as boxes, seen from above | No overlap, and each stop has a reason |
| 8. Art | Trees, cars, characters | Nobody appears in view |
| 9. Last cost check | All cameras, day and night | The slowest frames fit |

**Two programs for step 1**, both for Blender:

- [`check_streets.py`](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-real-place/scripts/check_streets.py) measures roads, seams and buildings against a ground that must reach under the houses.
- [`check_blend.py`](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/blender-mcp/scripts/check_blend.py) finds hidden faults of the file. Hide that ground in the viewport and in the render.

The first looks for doubled surfaces only among roads and walks, the second not at all. A door sill level with the pavement draws as a black
slot or flickers, and both pass it. So do window bars that cross. Run
[`check_planes.py`](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/check-prop-geometry/scripts/check_planes.py) on the
scene, and move one face of each pair by a few millimetres.

## 3. Rules that change most

- **Fade between levels:** draw both, dithered, in a band. Never drop the near one before the far one is loaded. Match mean colour and
  window light: a jump in colour shows more than one in shape.
- **Rooms in windows:** a shader draws a box behind the pane. By day multiply it by the glass transmittance squared. At night decide by
  room, not by pane, and leave many dark. A render without that shader needs a shallow box behind clear glass.
- **Marks on walls:** soot under eaves, runs only below something that sheds water, splash at the foot. One seed and age for a whole
  building.
- **Road, from the bottom up:** old asphalt, patches with sharp edges, cracks, polished wheel paths, chipped markings, oil and dust, and water
  last, in the low places.
- **Old stone paving has other layers:** bed, stones with joints that follow the kerb, repairs that replace whole stones, dirt in the joints
  and at the foot of the kerb, and a fall of about 2 % to the gutter. No markings.
- **Life:** gather people at stops, crossings and shop doors, and change the number with the hour. That does more than adding people.
- **Same seed, same city:** two runs must agree.

Values: [cities and streets](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/cities-and-streets.md),
[buildings by script](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/buildings-by-script.md),
[streets on real terrain](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/streets-on-real-terrain.md),
[ground and wear](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/ground-and-wear.md),
[stairs and shop fronts](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/stairs-and-shop-fronts.md),
[rain and old paving](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/rain-and-old-paving.md).
Trees: `make-game-plants`. Final look: `polish-game-visuals`.

## 4. Data

Beside each file keep its address, date, licence and credit. OpenStreetMap needs visible credit, and a changed database stays under
its licence. If you ship something made from it, you may also have to offer that database. Take no geometry or textures from commercial map services.

## Status

Most values come from the code of Earth Online, a city game made by others, whose own last verdict was still "reject". We read them and did
not run them. One agent built a 40 m street with this skill in Blender: steps 1, 3, 4 and part of 6. What it had to guess is now written
above. Tiles, rooms, life and cost are still untried.
