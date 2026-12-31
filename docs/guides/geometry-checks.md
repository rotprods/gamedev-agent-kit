# Find wrong geometry before you render it

For parts made by a script, with booleans, or by an image-to-3D model. A closed mesh can still be the wrong mesh.

**How far to trust it.** Each check says **runs**, **read** or **idea**. *Runs* means that the script of the skill
[check-prop-geometry](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/check-prop-geometry/SKILL.md)
does it and has a test for it. *Read* means that we saw it in the source of another project and did not run it. *Idea* means
that nobody here has written or run it. The limit of a read or idea row is a place to start. **Computed** marks our own
arithmetic.

## Order of work

1. Write the size, volume, pieces and holes **before** you build.
2. Check the inputs of each boolean. A bad input makes a good operation look guilty.
3. Work on a copy of the mesh. Replace the original only if the result passes. If not, delete the copy and say so.
4. After each union or cut, compare the result with its inputs.
5. Export under another name, check the **file**, and then give it its name.
6. Look at a render. None of this knows if the shape is right.

Short of time: do 1, 4 and 6, and run the script on the exported file.

Bevels, unwraps and print files have their own page: [bevels, unwraps and prints](bevels-unwraps-and-prints.md).

## One part

| Fault | How to find it | State |
|---|---|---|
| Open edge, or an edge with three faces | count the faces of each edge | runs |
| Some faces turned round | the two faces of an edge must run along it in opposite directions | runs, `WINDING` |
| Two bodies joined at one point | the faces round a vertex form more than one fan | runs, `PINCH` |
| A loose piece inside out | signed volume of **each piece**. Negative is right only for a cavity | runs, `INVERTED`. A bad piece inside the box of a larger one is taken for a cavity |
| One piece goes through itself | pairs of triangles that cross | runs, `SELF_CROSS` |
| Two loose pieces go through each other | the same, between pieces | runs, but only as a note: it passes |
| A position that is not a number | look at every coordinate | runs, `NAN` |
| Long thin triangles | height / longest edge under 0.001, in more than 0.5 % of the faces | idea |
| A body as thin as paper | 2 x volume / area / diagonal under 0.005 | idea |

Why the total is not enough, in four parts that the first version of the script would have accepted, by our reading of its code:

- A cube with its base at the origin and that base turned round has the right volume, because a face in a plane through the
  origin adds nothing.
- Two cubes that share one corner have good edges everywhere.
- A 1 m cube with a loose cube of 0.1 m inside out: the volume is wrong by 0.2 %, within the tolerance.
- Two blind pockets, one from each side, that pass each other inside the block: all the edges are good.

### Two tests that do not rely on edges or boxes (read)

**Is a negative piece a real cavity?** A box cannot say: a bad piece in the notch of an L is inside the box and outside the
body. Sculta adds the solid angles of all **other** pieces, seen from one vertex `p` of the negative piece:

```text
for each triangle (A, B, C) of the other pieces:  a = A - p,  b = B - p,  c = C - p
omega = 2 * atan2( a . (b x c),
                   |a||b||c| + (a . b)|c| + (b . c)|a| + (c . a)|b| )     # radians
w = sum(omega) / (4 * pi)                                                 # no unit
cavity if w > 0.5, otherwise inside out
```

Computed on an L block: `w` is 1.000 inside an arm and 0.000 in the notch. Measure the signed volume of each piece about its
own vertex or box centre, not the world origin, or parts far away lose precision.

**Does a closed mesh fold through itself?** img2threejs pushed an eye socket through a skull and both edge counts stayed 0.
Step from each vertex outwards by 0.001 of the box diagonal, cast 3 rays that follow no axis, and count crossings. If most
rays cross an odd number of times, the point is inside the body. Grazing hits are "undecided", not a pass. Up to 4,000
vertices are sampled: report the share.

A test of triangle pairs often skips neighbours. A face folded back onto its own neighbour can then pass (read: Sculta).

### Thin walls (read)

One ray from each face centre misses sharp tips and reports corners as thin walls. Sculta samples each flat patch and casts
5 rays inwards: the reversed normal and four tilted 12 degrees. A hit counts only if the ray meets the back of that face
(`ray . normal > 0.25`) and the two faces oppose (`n1 . n2 < -0.25`). Hits caused by a convex corner are dropped. Under the
limit is a warning, under half of it a failure. Check: a 0.4 mm plate and a cube at a limit of 0.8 mm: only the plate fails.

## One union or cut

`V` is the volume. These need no numbers from the brief. Give both inputs: `--op cut --inputs part.glb tool.glb`.

| Fault | Rule | State |
|---|---|---|
| A union gained or lost material | the larger of `V(A)` and `V(B)` ≤ `V(result)` ≤ `V(A) + V(B)` | runs, `--op union` |
| A cut added material | `V(A) - V(B)` ≤ `V(result)` ≤ `V(A)` | runs, `--op cut` |
| A cut did nothing | the volume did not fall | runs |
| The result left the box of its inputs | a union, against the box of both. A cut, against the box of the first | runs |
| Small error inside a large overlap | `V(A∪B) + V(A∩B) = V(A) + V(B)` | read (Bob), not in the script |
| A difference disagrees with the overlap | `V(A-B) = V(A) - V(A∩B)` | read (Bob) |
| The order changes the result | compare A+B with B+A | idea |

**A real case.** In [issue 928 of Sculta](https://github.com/wrong-nebula/sculta/issues/928), open when we read it on 30 December
2026, a plate with cut corners grows during a union: 162.8 mm wide in place of 120. The result is closed, so a
check of edges accepts it. We made a mesh with the same fault, and `--op union` rejects it.

### Cuts that do nothing without saying so (read)

- A warning that "the cut misses the part" can compare only **boxes**. A cutter beside the material, inside the box, or one
  good tool in a list of bad ones, gets no message (Bob). Compare the volume after **each** tool.
- A tool far smaller than the part can be ignored by fixed tolerances. Sculta then samples the tool: if a clear sample is
  inside the part (cut) or outside it (union) and nothing changed, it is an error.
- A shallow cut into a cylinder can fall between its flats. With `n` sides and radius `r`, a flat lies
  `r * (1 - cos(pi / n))` under the true circle: 0.048 mm for 10 mm and 32 sides (computed). Cut 0.03 mm, then turn the part
  by half a side (5.6 degrees) and compare the removed volume.
- A failed boolean may be retried with the tool moved a little, with no warning. Measure thin lids and fits again. See
  [modelling engines](modelling-engines-for-agents.md).

### Before you trust a modeller, a new version or your helpers (read, not in the script)

1. Take pairs of test solids. Export union, intersection and difference, and check the two identities above within 1e-5 of
   the sum (Bob's fuzzer).
2. Build each part again, moved and turned by 90 degrees. Volume, pieces, holes and closedness must not change.
3. Repeat at sizes from 0.001 to 10,000 units and far from the origin. Where you can, move to the origin and scale to a
   working size before the boolean, then undo (Sculta does it when the part is over 32 times its smallest feature).
4. Compare with a **known** volume, not only with the last version: two wrong builds agree with each other.
5. Run the hard cases by name: the same cut twice; boxes stacked on a face, an edge and a corner; a second hole moved by
   1e-6 to 1e-2 of the size; a box tilted by 1e-6 to 0.1 degrees; a cylinder that touches a face; crossed holes; a hole that
   touches a side wall; a counterbore. Each result must be closed and right, or refused.

### Holes that must exist (read)

Box and volume cannot say that a hole is there, goes through and has the right size. List each hole with axis, centre and
diameter. Probe the finished mesh: 5 rays each way along the axis (3 or more hits is blocked), and 16 radial rays at 3
depths for the diameter. Sculta keeps a circle fit if the median ray agrees within 5 % plus 0.05 (its model units). A hole
that cannot be measured is "unchecked", not passed. A wall farther along the axis also counts as blocking.

## Between parts

`check_prop.py` does not know which parts should touch. It only notes surfaces that cross. `check_gaps.py`, of the same skill,
reads the list of parts and finds parts in the air and gaps with **boxes**, so a round part can pass and still show a gap. The rest
of this table is ideas.

Write each contact in the list of parts: resting, clear, pressed or welded, with a limit in millimetres.

| Fault | How to find it |
|---|---|
| A part floats | follow the written contacts from the base. Each gap must be under its limit |
| Two parts almost touch | a gap over 0 and under 2 % of the diagonal of the smaller part, that nobody wrote down |
| One part inside another | triangles that cross, **or** a point of one inside the other |
| Two faces in the same plane | `check_planes.py` compares every pair of triangles with one normal, across the whole scene. It flickers in an engine, and Cycles draws it black: 95 % of the pixels in our test, and none with 0.1 mm between them |
| It hits while it moves | measure the gap at steps along the motion |

- **Vertices are not enough.** Two crossed bars have no vertex near each other. Put points along the edges and face centres
  too. Bob measures vertex to triangle **and** edge to edge. If the boxes overlap, it intersects the parts first: shared
  volume means interference (read). Check: two crossed bars must fail, and a small box inside a large one.
- A floor for the near miss: Bob ignores gaps under 1/10,000 of its 2 % limit, which counts as touching (read).
- Do not trust a silent pass from an automatic warning. Bob's works only with up to 8 parts and skips edge pairs (read).
- For flat floors and plates that flicker, see the numbers in [buildings by script](buildings-by-script.md).
- **Steps are not motion.** Between two steps, a point at distance `r` from the hinge moves up to `r x angle` (in radians). Take
  `r` for the farthest point that moves. If the gaps at both ends add up
  to more than that, nothing is hit between them. If not, halve the step.
  Computed: 24 steps over 90 degrees move a tip 1 m away by 65 mm each, so a thin lip can be crossed between two samples.

## UVs and shading

| Check | Limit | State |
|---|---|---|
| Every face has area in the UV map, and no two share a place unless wanted | none | idea |
| Space between islands | at least 4 pixels, more with small mips | idea |
| Normals on a large flat face agree with the face | or it shows a dark gradient | idea |
| Overlapping UV area | over 0.1 % fails, unless the material declares sharing. 29 of 41 published models have less | tested, `check_uv.py` |
| Normals that point against their face | over 0.5 % fails | read (Earth Online) |
| Stretch, mirror and density report | below | tested, `check_uv.py` |

For an agent, numbers say more than a picture of a UV map. With `q = (a² + b² + c²) / (4 * sqrt(3) * area)` for a triangle
with sides `a, b, c`, Sculta's stretch compares `q` in UV with `q` in 3D (1 to 20; report mean and worst). Density spread is
the area-weighted standard deviation of `sqrt(uv_area / area_3d)` over its mean. A cube should give stretch 1 and spread near 0.
Also count triangles with negative UV area. Computed: two different triangle shapes can have the same `q`, so a stretch of 1
does not prove that nothing is skewed. So `check_uv.py`, of the skill `game-asset-conventions`, uses the longest side over the shortest of a small
square of the map laid on the model: 1 only if nothing is stretched or skewed. It counts the overlap on a grid of 2048 cells. Look at a checker
texture too.

## The file

Read the bytes of the `.glb` **before** Blender does. An importer can repair or drop what is wrong.

| Gate | Fails when | State |
|---|---|---|
| Names, parents, pivots | they differ from the list of parts | idea |
| Topology | non-manifold edge, zero-area triangle, inside-out piece, collapsed UV triangle | read (Earth Online) |
| Origin | off its floor, wall or ceiling mount by over 2 mm | read (Earth Online) |
| Triangle count | the count after a re-import differs | read (Earth Online) |
| Metal | a material has no `metallicFactor`: the glTF default is 1.0, so stone turns to metal | read |
| Dark textured material | opaque, textured, and the largest `baseColorFactor` value is under 0.25 (it multiplies the texture) | read (Earth Online) |
| Stray glow | not declared as an emitter, and peak emissive over 0.005 | read (Earth Online) |
| Back faces | render 8 views with back faces in red and look for red | read (Earth Online) |

For the topology rows, join split vertices on a copy first (see Common mistakes). Keep the UVs.

### After a bake, a repair, a remesh or a reduction (read)

Run the checks again. These steps change more than their names say.

- **Bake.** Bob's Blender add-on bakes only base colour, roughness and normal. Metal, glow, coat and transmission fall back
  to defaults. After any bake, compare metallic, emissive, alpha and mean base colour with the source materials.
- **Repair** can close openings by default: leaves, cloth or an open mouth get capped (Sculta). Compare counts before and after.
- **Repair** can also delete very small pieces, such as a 1 mm pin (Bob, under 1e-6 of the volume). Count pieces.
- **Remesh** can report success and return a mesh that is not closed (Sculta). Check it yourself.
- **Reduction** can give up and stay above the target, and can drop UVs (Sculta). Read the real count and look for UVs.

## A message that leads to the right repair

An agent repairs what the message names. Give it:

| Field | Example |
|---|---|
| A fixed word | `SELF_CROSS` |
| Part and step | `body`, after the second bevel, line 41 |
| Measured, limit and unit | 3.2 mm, limit 0.1 mm |
| One real place | (0.12, 0, 0.40) |
| Were the inputs good? | yes |
| What state it is in now | undone, no file written |

- Give a place that exists. The mean of many bad edges can be in empty space.
- "Did not finish" is a third answer. Never write it as a pass. The same for a check that had no input.
- Do not give a default to a missing measurement. In img2threejs a gate read two misspelled keys, got 0.0 for both and could
  never fire (read). Fail on a missing key, and keep one known-bad file per gate that **must** fail.
- Do not suggest turning the check off. An agent will do it.
- The same word in the same step twice: change the construction, not the number.

## Common mistakes

| You see | Cause | Do this |
|---|---|---|
| Every glTF is "open" | the format splits vertices at the seams | join the vertices of a copy, one part at a time |
| A good hollow body fails | its inner wall has negative volume | accept a negative piece inside a positive one |
| The volume changes when the part moves | open edges or turned faces | check those first |
| A good union fails | an input had pieces that overlap, counted twice | check the inputs first |
| A baked steel part arrives dark and dull | the bake dropped metal | compare the materials after the bake |
| A screw hole is missing, no message | the tool missed, and only boxes were compared | volume after each tool; probe the holes |

## Sources

[Sculta](https://github.com/wrong-nebula/sculta) at commit `36d0cfe` and [Bob](https://github.com/Bndrwe/bob) at commit `7f6ec91`,
both MIT, read in part. [img2threejs](https://github.com/img2threejs/img2threejs) (Apache-2.0) and
[Earth Online](https://github.com/duolahypercho/earthonline) (own code Apache-2.0, some parts under Unreal terms; ideas and
numbers only), read in part. The text and the script are our own.
[Sources, one by one](../sources/README.md)
