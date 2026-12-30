# Rock from photos: caves, arches, pillars, cliffs

For natural rock that must be recognised next to its photos. For the land around it, use the skill `model-natural-place`. It comes from two real places at 1:1, a cave with a hole
to the sky and a cliff with two mushroom rocks. Their numbers are a start and not a rule. The tool,
`rock_from_photos.py`, was tested with invented shapes, not yet with a third real place. An agent that did not know the
work used an earlier version, in another language, to rebuild a hidden arch and a mushroom rock from four pictures in 8 minutes, and shared 0.89 and 0.83 of
their volume. We then repaired what made it stumble.

**The shape comes first, in grey, from the camera of each photo.** Colour and detail do not repair a wrong mass. We
threw away the first two shapes because we had painted them before this test.

```bash
python3 "$SKILL/scripts/rock_from_photos.py" test arch.png
```

It needs numpy, scipy and scikit-image. It rebuilds an arch from three simulated photos in about 20 seconds and must say PASS.
Copy the script to your project and write one function that joins the pieces, and another that also joins the ground: the
score and the mesh need the ground.

`photo_camera.py` solves one photo from places that you know. `solve` here fits several photos together, and moves the
points a little too. If you have six known points or more, start with `photo_camera.py` and use what it finds as the first guess:
`from_photo_camera(json.load(open("cameras.json"))["CAM_front"])`. At the end `to_photo_camera()` gives each camera back in that
format, so that `photo_camera.py add` puts it in Blender and `judge_outline.py` can use it. All the angles of this script are in
**radians**, also `heading`. A photo that was cut is refused.

## Order

| Step | Go on when |
|---|---|
| 1. Cameras, all at once: `solve` | each point under 2 % of the width, **and** the measured horizon fits |
| 2. Outlines by hand: sky, each opening apart, 8 to 12 lines that make the place known | they are in a file |
| 3. Grey masses: `grey`, `likeness` | sky 0.80, openings 0.75, **and** you opened the pair and know the place |
| 4. Mesh: `mesh`, 16 cm to try and 8 cm to finish | `check_mesh()`: one piece, no open edge inside the box, sign near 1 |
| 5. Fine relief, only where the camera looks | open edges do not grow |
| 6. Colour and light, by causes | measured area by area against the photo |
| 7. Ground, plants, far hills | no seam from behind or from above |

## Which technique for each mass

| Mass | Technique | Function |
|---|---|---|
| Cliff, wall, block | the outline of each photo rounded into the depth, and crossed | `cushion` |
| Pillar, mushroom | at each height, an oval between the left and the right edge | `lathe` |
| Hard cap | a thin sheet that hangs over what is below, by unequal amounts | by hand |
| Arch, window | a cushion minus the opening. The openings of all photos are added | `through_hole()`, `remove` |
| Cave | distance from a point inside, with 50 to 90 points read in the photos | `cave` |
| Mouth of a cave | the outline holds at the throat, and from there it opens towards the camera | `mouth`, `remove` |

- Two outlines crossed without rounding give prisms and caps that float.
- The outline of an opening is what you see through it: sky, and the ground of the other side. Not the inner wall.
- Always give `heading`, the direction of the thickness, in radians. Without it our test went from 0.84 to 0.71.
- With a low camera, the foot of a rock is a bad measure: `triangulate` the same point in two photos.
- On flat ground the horizon is drawn at the distance `far`. Choose the one that fits the photo before you score.
- Outlines do not give the bumps of a face. Add them by hand where the shadows show them.
- Leave enough rock over a cave, or the roof breaks.
- One photo does not give the depth. Mark it as inferred.
- Official terrain cuts the top of sharp hills. Raise the crest to the line of the photo, and write by how much.

## Relief, from big to small

1. Layers of unequal thickness, and grooves with a direction: to the back of the cave, down a slope.
2. A hard crust above and a smooth trunk below. Pores in groups, not everywhere.
3. Pores of 5 to 12 cm do not fit in a mesh of 8 cm. Divide only what the camera sees, and move it for real.
4. Work out the colour after that, on the fine mesh: dark at the bottom of the pore, light on its edge.

## If you see this

| You see | It is often | Do this |
|---|---|---|
| "That is not the place" | camera, direction or masses | back to step 1 or 3 |
| A wall with a hole | the mouth was cut along the view | throat, and open it outwards |
| Whipped cream | layers at equal distance | unequal layers |
| Modelling clay | relief only in the material | real relief for that camera |
| Striped cloth | noise stretched too much | take it out, put the layers in the colour |
| A fan of lines on a face | outline with many points | `smooth=6` |
| White dots | open mesh | count the open edges |
| Pale rock | ground too light, it lights the rock | darken the ground first |
| A gap or a colour line at the foot | terrain sunk below the piece | raise the terrain to the edge, and share the colour |

## Stop

One change, one check, all the photos. After two rounds without improvement use another technique, not another number.
Blind judges gave our views between 3.5 and 6.5 out of 10: known at once in the best, never taken for a photo.
