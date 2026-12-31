# Find wrong geometry before you render it

For parts made by a script, with booleans, or by an image-to-3D model. A closed mesh can still be the wrong mesh.

**How far to trust it.** Each check says **runs** or **idea**. *Runs* means that the script of the skill
[check-prop-geometry](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/check-prop-geometry/SKILL.md)
does it and has a test for it. *Idea* means that nobody here has written or run it, and its limit is a place to start. Part
of the ideas come from the code of two modelling engines for agents, Sculta and Bob. We read them and did not run them.

## Order of work

1. Write the size, volume, pieces and holes **before** you build.
2. Check the inputs of each boolean. A bad input makes a good operation look guilty.
3. Work on a copy of the mesh. Replace the original only if the result passes. If not, delete the copy and say so.
4. After each union or cut, compare the result with its inputs.
5. Export under another name, check the **file**, and then give it its name.
6. Look at a render. None of this knows if the shape is right.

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

## One union or cut

`V` is the volume. These need no numbers from the brief. Give both inputs: `--op cut --inputs part.glb tool.glb`.

| Fault | Rule | State |
|---|---|---|
| A union gained or lost material | the larger of `V(A)` and `V(B)` ≤ `V(result)` ≤ `V(A) + V(B)` | runs, `--op union` |
| A cut added material | `V(A) - V(B)` ≤ `V(result)` ≤ `V(A)` | runs, `--op cut` |
| A cut did nothing | the volume did not fall | runs |
| The result left the box of its inputs | a union, against the box of both. A cut, against the box of the first | runs |
| Small error inside a large overlap | `V(A∪B) + V(A∩B) = V(A) + V(B)` | idea |
| The order changes the result | compare A+B with B+A | idea |

**A real case.** In [issue 928 of Sculta](https://github.com/wrong-nebula/sculta/issues/928), open when we read it on 30 December
2026, a plate with cut corners grows during a union: 162.8 mm wide in place of 120. The result is closed, so a
check of edges accepts it. We made a mesh with the same fault, and `--op union` rejects it.

## Between parts

`check_prop.py` does not know which parts should touch. It only notes surfaces that cross. `check_gaps.py`, of the same skill, reads
the list of parts and finds parts in the air and gaps with **boxes**, so a round part can pass and still show a gap. The rest
of this table is ideas.

Write each contact in the list of parts: resting, clear, pressed or welded, with a limit in millimetres.

| Fault | How to find it |
|---|---|
| A part floats | follow the written contacts from the base. Each gap must be under its limit |
| Two parts almost touch | a gap over 0 and under 2 % of the diagonal of the smaller part, that nobody wrote down |
| One part inside another | triangles that cross, **or** a point of one inside the other |
| Two faces in the same plane | sample points of one lie on the other, with the same normal. It flickers |
| It hits while it moves | measure the gap at steps along the motion |

- **Vertices are not enough.** Two crossed bars have no vertex near each other. Put points along the edges too.
- **Steps are not motion.** Between two steps, a point at distance `r` from the hinge moves up to `r x angle` (in radians). Take
  `r` for the farthest point that moves. If the gaps at both ends add up
  to more than that, nothing is hit between them. If not, halve the step.

## UVs, shading and the file: ideas

- Every face has some area in the UV map, and no two faces share a place unless you wanted it.
- Leave at least 4 pixels between islands, and more if the texture has small mips.
- On a large flat face, the normals of the corners agree with the face. If not, it shows a dark gradient.
- Read the bytes of the `.glb` before Blender does. An importer can repair or drop what is wrong.
- Names, parents and pivots in the file are those of the list of parts.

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
- "Did not finish" is a third answer. Never write it as a pass.
- Do not suggest turning the check off. An agent will do it.
- The same word in the same step twice: change the construction, not the number.

## Common mistakes

| You see | Cause | Do this |
|---|---|---|
| Every glTF is "open" | the format splits vertices at the seams | join the vertices of a copy, one part at a time |
| A good hollow body fails | its inner wall has negative volume | accept a negative piece inside a positive one |
| The volume changes when the part moves | open edges or turned faces | check those first |
| A good union fails | an input had pieces that overlap, counted twice | check the inputs first |

## Sources

[Sculta](https://github.com/wrong-nebula/sculta) at commit `36d0cfe` and [Bob](https://github.com/Bndrwe/bob) at commit `7f6ec91`,
both MIT, read in part. The text and the script are our own.
