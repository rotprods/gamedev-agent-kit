---
name: check-prop-geometry
description: Use when a prop made by a script, a CAD-like tool, a boolean operation or an image-to-3D model has to be accepted, or when an exported .glb, .fbx, .obj or .blend may have a wrong size, missing holes, floating pieces, open edges, inverted faces, parts that go through themselves or a bad union or cut.
---

# Check prop geometry

A closed mesh can still be the wrong mesh. Check the exported file with a second program, against numbers that
you worked out before you built it.

1. From the brief, write the size, volume, number of pieces and number of holes through the solid. With only a picture,
   take the size from your list of parts. A number that you copy from the exported file checks nothing.
2. Export. Then run, with `$SKILL` as the folder of this skill:

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL/scripts/check_prop.py" -- prop.glb \
  --size 4 2 0.4 --volume 2.576 --pieces 1 --holes 5
```

   Without Blender in the terminal, use the Python module `bpy`: `python "$SKILL/scripts/check_prop.py" -- prop.glb ...`

3. Exit code 0 means that every value you gave agrees. 1 lists what does not. 2 means a wrong command or file. 3 means
   that nothing failed but the test of crossings did not finish. It is not a pass: the file is too large (`--max-tris`) or
   a part is too far from the origin.
4. Look at the prop too. The script knows nothing about shape, bevels or beauty.

## Faults that it finds without any number

| Word | What it means |
|---|---|
| `INVERTED` | A closed piece has its faces pointing inwards, and it is not a cavity |
| `WINDING` | Some faces are turned round |
| `PINCH` | Two bodies are joined at a single point |
| `SELF_CROSS` | One connected piece goes through itself |
| `NAN` | A vertex has no valid position |

`SELF_CROSS` and `PINCH` break unions, cuts and 3D printing. In a prop that is only looked at, they can be harmless. Then
use `--crossing`, which allows both, and say it in the delivery. Separate pieces that go through each other, like the
planks of a crate, do not need it: they give a note and pass.

## A union or a cut

Check each one just after you make it. It needs no numbers from the brief:

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL/scripts/check_prop.py" -- result.glb \
  --op cut --inputs part.glb tool.glb
```

`--op` is `union` or `cut`. It finds a result with impossible volume, a cut that did nothing, a result that grew outside its
inputs, pieces that were never joined and an input that was already broken. The inputs have to be clean: `--crossing` is
only for the result, because the volume of a part that goes through itself is not reliable. A wrong result with a possible volume and size still passes.

## Several parts

Before you build, check the list of measures. It needs only Python:

```bash
python3 "$SKILL/scripts/check_parts.py" parts.json
```

It finds a part whose parents go round in a circle, a name written twice, a hinge far from its part, an axis whose length is
not 1, limits without the rest pose, a critical size that nobody knows and a part more than 1 mm from its parent (the field
max_gap changes that for one part). The `unit` is `mm`, `cm` or `m`. The form of
the list is in `$SKILL/scripts/parts_example.json`.

After you build, look for gaps and for parts in the air:

```bash
blender -b --factory-startup --python-exit-code 2 --python "$SKILL/scripts/check_gaps.py" -- parts.json model.blend
```

`check_gaps.py` also reads the shorter form with `on`. It allows 0.05 mm, or the max_gap of the part, and it reports a mesh
that is not in the list as `EXTRA`: hide helpers from the render. If the list has `size` and `at`, it compares them with what you
built, and allows 1 % of the longest side. **Both compare boxes, not surfaces:** a ring and the peg that misses it can pass. Exit code
0 means no fault, 1 means faults, and 2 means that it could not run. With the Python module `bpy` and no Blender, write
`python "$SKILL/scripts/check_gaps.py" -- parts.json model.blend`.

## Two faces in one plane

A bar that crosses another, a sill level with the pavement, a decal on another decal: both faces are at the same depth. Cycles draws them
black or speckled and an engine flickers, while every other check passes.

```bash
blender -b --factory-startup --python-exit-code 2 -P "$SKILL/scripts/check_planes.py" -- scene.blend
```

It reads a prop or a whole scene, copies made by nodes too, and gives the place of each pair. `SAME_PLANE` fails: under 0.1 mm between them
and over 1 cm² (`--least`; use `1e-6` for a small prop). Up to 2.2 mm it only gives a note. Raise or shorten one of the two faces. It took
20 seconds for 156,000 triangles on 4 busy cores.

## Limits

- Size is X Y Z in metres in Blender, with Z up. The default tolerance of the size is 1 mm, or 0.1 % of the diagonal if that
  is less (`--tol`). For the volume it is 0.5 % (`--vtol`).
- A cylinder with 32 sides has 0.994 of the area of a true circle, and one with 16 sides has 0.974. Use the
  real polygon in your sum.
- Pieces that overlap are counted twice in the volume. The script says so if their surfaces cross, but not if one is whole
  inside the other or if they are two copies in the same place. Leaves, cloth and cards need `--open`.
- Parts that touch or overlap still count as separate pieces, if they are separate objects.
- A hole that does not go through the solid is not counted. If a hole is missing, look whether it is absent or only
  too shallow.
- The volume does not find small mistakes: in a plate, one bolt hole can be less than the 0.5 % of tolerance. If you
  know the real polygon, give a smaller `--vtol`.
- The diameter and the place of each hole are not checked. Measure them if the brief gives them.
- Values that you leave out are printed, not checked. Open or badly joined edges always fail without `--open`.
- `check_prop.py` does not find two faces in one plane. Use `check_planes.py`.
- Things that only touch are not reported. Where an edge ends exactly on another surface, the script looks at up to 12 places
  for each two pieces to tell touching from crossing, and only between closed pieces.
- A very small part far from the origin (1 cm at 20 m) always ends in exit code 3. Move it to the origin to check it.
- A piece inside out within the box of one with more volume is taken for a cavity.

`check_prop.py` does not look for gaps between separate parts. Use `check_gaps.py`.

## Status

`--selftest` has 61 cases: good meshes that must pass and meshes with one mistake that must fail for that mistake. All agree
with `bpy` 5.0.1 on Linux, and there the tests with `.glb`, `.fbx`, `.obj` and `.blend` made by Blender pass too. The version
before this one, with 36 cases, also ran in Blender 5.3.1 on macOS. In tests with
pairs of boxes, on a grid or turned and up to 100 m from the origin, it found the 291 that overlap and gave no false alarm in
the 575 that only touch. Files exported by other programs were not tried.

`check_parts.py` has 29 tests on written examples. `check_gaps.py --selftest` has 17 cases, and ran with `bpy` 5.0.1; the first
13 also ran in Blender 5.3.1 on macOS. An agent used both for a wheelbarrow made from a photo. Its handles were 21 mm off the list and
everything passed, so now sizes and places are compared.

`check_planes.py` has 46 tests. An agent that did not write it tried to break it with 28 scenes: 12 went wrong, one with a crash, and all
are right now. It ran with `bpy` 5.0.1 only. On 12 published models it found no fault. On a street made by an agent, which had passed the other programs, it
found overlapped bars in all six houses: small black squares that nobody had noticed in the pictures.

In one trial, two agents judged the same bad bracket. Both refused it. The one with this skill also saw that a hole
was only too shallow.
