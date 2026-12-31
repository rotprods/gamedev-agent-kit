# Make it look real

What to look at, and in which order. Start with the light: it changes more than any texture.

## Light

1. Find where the sun is in the reference photo, with [several conditions at
   once](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/light-and-materials/find-the-sun-with-several-conditions.md).
2. Compare a wall in the sun with the same wall in the shade, in the photo and in the render. The author of
   [gary-hometown-3d](https://github.com/garycaogan/gary-hometown-3d), a public project, measured that on real old walls the shade was only 0.7 to 1.8 stops darker, and a little
   blue. The first render of that project had 4 stops, and yellow shade.
3. Only then change materials. First make sure that the tone curve did not make the shade:
   [light or grade](sky-light-and-weather.md).

## Materials

- **Engines do not read procedural materials from Blender.** For a picture or a video you can use them. For
  a game, use texture maps from the first day.
- **Dirt has a cause.** Water runs down from edges and windows. Damp climbs from the ground. Spread evenly,
  it looks false.
- **Wear is small.** It is on edges and where things rub. Large and dark, it looks like a mistake.
- **Few strong colours.** Keep them for a few small things.
- **Not everything has the same roughness.** If it does, all of it looks like plastic.
- **Car paint:** put the metal flakes in the base layer, never in the clear coat. More in
  [Car paint and sun shadows](car-paint-and-sun-shadows.md).
- **Small worn objects:** fine damage looks better than large stains. In one test with a crate, four of four AI judges
  chose the fine damage. They were not people.
- **Far away, replace a mark with its mean colour and roughness.** Look at the result: with bare metal in it, the simple mean
  came out 38 % lighter.
- **Count the bricks or tiles** in a texture before you choose its size.

## Shapes and composition

- Nothing is perfect: no equal distances, and no edges as sharp as a knife. A bevel of two segments and
  smooth normals do more than extra geometry.
- Things cover one another. If you can see all of each object, it looks like a shop.
- Detail follows the camera: seams, cracks and nails up close, and nothing far away.
- Fill the empty directions before you add detail.

## Compare with numbers

| Question | Measure |
|---|---|
| Is the shape right? | how much the outline shares with the outline in the photo, from the same camera |
| Is the colour right? | mean and percentiles of the same area in both pictures |
| Is the light right? | difference between sun and shade, in stops |
| Is the size right? | a door, a step or a person next to it |

An AI that gives a mark to a picture is only a hint: the mark changes from one try to the next. Show it the
pictures from before and after together, ask one concrete question, and check the answer with a measure.

## The blind test

From gary-hometown-3d. It finds what you have stopped seeing.

1. Take pictures at fixed intervals. Do not choose the best ones.
2. Mix them with real photos of a similar place.
3. Give them to somebody who has not worked on the scene, and ask which are false. Do not say how many there
   are.
4. Test the judge too: include one pair of equal pictures and one with a fault that you know. If it fails them, do not
   use its other answers. Always show a good picture beside the one to judge. With that, four AI judges found 55 of 56 faults
   made on purpose. We did not try without it.
5. Ask what gave each one away. Fix that, and repeat.
6. Try it with people too. An AI does not look at the same things.
