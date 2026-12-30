---
name: check-prop-geometry
description: Use when a prop made by a script, a CAD-like tool, a boolean operation or an image-to-3D model has to be accepted, or when an exported .glb, .fbx, .obj or .blend may have a wrong size, missing holes, floating pieces, open edges or inverted faces.
---

# Check prop geometry

A closed mesh can still be the wrong mesh. Check the exported file with a second program, against numbers that
you worked out before you built it.

1. From the brief, write the size, volume, number of pieces and number of holes through the solid.
2. Export. Then run, with `$SKILL` as the folder of this skill:

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL/scripts/check_prop.py" -- prop.glb \
  --size 4 2 0.4 --volume 2.576 --pieces 1 --holes 5
```

   Without Blender in the terminal, use the Python module `bpy`: `python "$SKILL/scripts/check_prop.py" -- prop.glb ...`

3. Exit code 0 means that every value you gave agrees. 1 lists what does not. 2 means a wrong command or file.
4. Look at the prop too. The script knows nothing about shape, bevels or beauty.

- Size is X Y Z in metres in Blender, with Z up. The default tolerance is 1 mm (`--tol`) and 0.5 % of volume
  (`--vtol`).
- A cylinder with 32 sides has 0.994 of the area of a true circle, and one with 16 sides has 0.974. Use the
  real polygon in your sum.
- Pieces that overlap are counted twice in the volume. Leaves, cloth and cards need `--open`.
- Parts that touch or overlap still count as separate pieces, if they are separate objects.
- A hole that does not go through the solid is not counted. If a hole is missing, look whether it is absent or only
  too shallow.
- The volume does not find small mistakes: in a plate, one bolt hole can be less than the 0.5 % of tolerance. If you
  know the real polygon, give a smaller `--vtol`.
- The diameter and the place of each hole are not checked. Measure them if the brief gives them.
- Values that you leave out are printed, not checked. Open or badly joined edges always fail without `--open`.

For gaps between separate parts of an assembly, use another check: this one treats each part as solid.

## Status

`--selftest` accepts a good plate and finds a missing hole, a floating piece, an open face, inverted faces and an
error of 5 mm. Run with `bpy` 5.0.1 on Linux, with `.glb`, `.fbx`, `.obj` and `.blend` made by Blender. An earlier
version ran in Blender 5.3.1 on macOS with `.glb`. Files exported by other programs were not tried.

In one trial, two agents judged the same bad bracket. Both refused it. The one with this skill also saw that a hole
was only too shallow.
