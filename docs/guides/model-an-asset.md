# Model an asset with code

From a reference picture to a file that an engine can import, with Blender and Python.

## Choose the method first

| Part | From code? | What happened to us |
|---|---|---|
| Mechanical: planes, cylinders, rails | Yes | a prop with swappable parts went from 14 errors to none, with 34,426 to 58,496 triangles (measured) |
| Wheels, pivots, sockets, collision | Yes | we kept them after we gave up the car that they were for |
| Car body and other double curves | **No** | wavy reflections after 6 rounds, with 398,403 triangles (measured). Start from a scan, a licensed mesh or a generated one |
| Headlights and interiors seen from close up | Only as a base | they looked flat |
| Faces, cloth, hands | No | start from a scan, a licensed mesh or a character tool |

If two rounds do not improve the worst defect, change the method and not the parameters. Keep the measures,
the pivots, the sockets and the tests.

## One folder for each asset

```text
assets/<name>/
  ref/          photos: front, side
  parts.json    the only place with measures
  slots.json    options, if parts can be swapped
  build.py      builds the model from parts.json, one stage at a time
  check.py      measures, contacts, options, and a test of itself
  renders/      one PNG for each stage and version
  export/       .glb, LODs and collision
```

Do not write a measure in the code. A part has the same name in `parts.json` and in Blender, and says what
holds it:

```json
{
  "leg_l": {"size": [40, 400, 700], "at": [-300, 0, 350], "on": null},
  "leg_r": {"size": [40, 400, 700], "at": [300, 0, 350], "on": null},
  "top": {"size": [800, 500, 30], "at": [0, 0, 715], "on": ["leg_l", "leg_r"]}
}
```

Here the unit is the millimetre, `at` is the centre and the floor is Z = 0. Write it in the file, as `"unit": "mm"`:
Blender works in metres.

The skill `check-prop-geometry` has `check_gaps.py`, which reads this file and the `.blend` and lists gaps and parts in the
air. If parts move, use the longer form of its `check_parts.py`, with a parent, a hinge and its limits.

## Stages

Do not start a stage before somebody has approved the one before it.

| Stage | Work | Done when |
|---|---|---|
| 0. Brief | what it does in the game, distance to the camera, style, triangles | the four are written |
| 1. Reference | one real measure, a straight front view, a list of parts with names | no doubts left, after five questions at most |
| 2. Numbers | `parts.json`, and the sum of the heights | the feet are at Z = 0 and each part has a support |
| 3. Grey shapes | boxes and cylinders in one grey. Judge only proportions | no gaps, and the proportions are approved |
| 4. Bevels | round edges, same camera | compared with the grey render |
| 5. Materials and light | three values of colour, one of roughness, one of metal | three rounds of changes at most |
| 6. Game | UVs, LODs, collision, pivot, export | the list at the end of this page |
| 7. In the engine | real camera and real light | somebody who did not make it accepts it |

After each change: look for gaps with code, render, **open the picture** and name the worst defect. A render
can hide a gap of 1 mm, and a script cannot see that something is ugly.

## Parts that the player can swap

1. For each option, write what it needs and what it excludes.
2. Check every valid combination, not a sample. Ours had 3,456.
3. Move each moving part along its whole range, against everything that can be mounted.
4. Paint and finish are parameters, not new meshes.
5. Put the parts that are not mounted in a second scene of the `.glb`. In the main scene, all of
   them would appear at the same time.

## Before you deliver

- [ ] Triangles inside the limit, counted after the modifiers
- [ ] LODs chosen from the distance to the camera
- [ ] Simple collision, apart from the mesh that you see
- [ ] Pivot at the base, the hinge or the grip. Scale and rotation applied. Normals outwards
- [ ] Every mesh has UVs and a material, and as few materials as possible
- [ ] Texture maps, not procedural materials: base colour, normal, and occlusion, roughness and metal in one
- [ ] Texture sides are powers of 2
- [ ] Moving parts are separate and have names. Clips have the right name and length
- [ ] Sights and crosshairs: size in pixels and contrast, measured on a light background
- [ ] The glTF validator gives 0 errors. This does not prove that an engine imports it well
- [ ] The `.glb`, imported again, has the same size, names and look from the same camera

Names, units and axes: the skill `game-asset-conventions`.
