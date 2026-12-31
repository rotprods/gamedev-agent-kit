# Light meshes from heavy ones

From a scan, sculpt or AI mesh with millions of triangles to a game mesh with levels of detail (LOD: lighter copies for distance).

**How far to trust it.** We ran none of these pipelines on a real asset. A line with no mark is **read**: seen in the source
of another project, not tried. Numbers are that project's choices, not laws. **Reported** means its author says it saw or
measured it. **Computed** is our own arithmetic. **Idea** is ours and nobody has tried it.

AI generators, their licences and triangle budgets for props and characters are in [ai-meshes](ai-meshes.md). Skin weights are in
[clothes and rigs](clothes-and-rigs.md).

## Decide first

| What you have | Route |
|---|---|
| Static prop, no old textures to keep | decimate (remove triangles), new UVs, bake from the source |
| Scan already posed on a rig | remesh posed, reduce, bring back to rest (steps 2 to 4) |
| Vehicle or other object of named parts | a triangle cap for each part (step 6) |
| Creature or person seen very far | build the last level from a coarse copy (step 7) |

Write first: each level's triangle cap and distance, what must move, and which atlas (shared texture) it uses.
**When time is short:** keep the source, set caps, check the far outline, keep the label.

## 1. Keep the source and read it

- Never edit the original. Record its size in metres, its triangle count, and its `asset.generator` and `asset.extras`
  fields if it is a glTF (step 10).
- Count loose pieces and open edges on a copy welded by position, as in [geometry checks](geometry-checks.md).
- Look for places that are hollow behind: an open beak, a missing underside, holes. They decide step 2.

## 2. Remesh into one skin

A voxel remesh fills the shape with small cubes and builds a new surface around them. Use it when plain edge collapse tears a
scan of millions of triangles.

1. Size the voxel by the thinnest thing that must stay. Two animals used 1.8 mm (a dog) and 1.4 mm (a pigeon).
2. Delete islands under 0.2 % of the largest one.
3. **A mouth that must open is remeshed open.** Remeshing a closed mouth fuses the lips. Pose the jaw at the widest frame of
   the animation, remesh, then go back to rest (step 4).
4. **Not if the scan is hollow behind it.** Reported: with the pigeon's beak open the fill leaked inside and gave 121,000
   triangles in 2,908 pieces, where the rest pose gave one skin of 776,000. They remeshed at rest and let the beak stretch.

**Check:** count islands and triangles right after the voxel step. Fewer triangles or many more islands means a leak.

If you write the remesher yourself ([Sculta](https://github.com/wrong-nebula/sculta)):

- Before extracting the surface, look at every 2x2x2 block. If its inside corners, or its outside corners, do not connect
  through faces, add the fewest voxels that connect them. This removes pinches.
- Smooth twice with a shrink and grow pair (Taubin, 0.2863 and -0.3008), then push twice along the normals to win back
  volume (gain 0.9641, at most 0.45 voxel).
- Retry at 1.0, 0.87, 1.13 and 0.77 times the voxel size until the result is closed. **Return an error if none is.** Sculta
  returns the first mesh as a success, which is the fault to avoid.
- Check: two boxes that touch at an edge give no edge with more than two faces; volume within 1 %.

**Holes in the input.** [UniRig](https://github.com/VAST-AI-Research/UniRig) makes a solid from six orthographic depth views:
on each axis a voxel is inside if it lies between the front and back depth, and it is kept if 2 of the 3 axes agree. Closed
hollows fill too. Check: a sphere with a small hole stays full; the gap of a U stays mostly empty.

## 3. Reduce without breaking it

1. Decimate the voxel skin to the cap.
2. Pull the light mesh back onto the voxel skin (shrinkwrap).
3. Read the real triangle count. A careful decimator may stop above the target.

Guards for a collapse ([Sculta](https://github.com/wrong-nebula/sculta)):

| Refuse or limit | Rule |
|---|---|
| Edge to collapse | exactly two faces and two common neighbours; never the last tetrahedron |
| Face turning | the new normal dotted with the old one stays over 0.25 (about 75 degrees) |
| New vertex | solve for the best point only if the determinant is over 1e-8, and keep it within the edge's box plus 25 % |
| Self crossing | if the input had none, refuse collapses that would make one, and test the result again |
| Lower bound | a ratio under 5 % is raised to 5 %; a triangle-count target has no such floor (minimum 4) |

If the last test fails, retry with half as many collapses, and give back the input if none passes. It can drop UVs: unwrap after.
**Check:** a torus at 10 % is still closed with one hole through it.

## 4. Weights, then back to rest

1. Give each new vertex the bone weights of the nearest face of the source. Keep the 4 largest and make them sum to 1.
2. The mesh is still in the pose. For each vertex, blend its bone matrices with those weights and apply the inverse:

```
B      = sum_i( w_i * M_i )          # 4x4; w_i: weight of bone i, sum 1
M_i    = pose_i * inverse(bind_i)    # pose_i, bind_i: bone to model space, posed and at rest
p_rest = inverse(B) * p_posed        # positions in model space, as (x, y, z, 1)
```

This holds for linear blend skinning and the new weights. **Computed:** 1,000 random blends of 4 bones gave
the start point back.

**Fails:** `B` can lose volume and have no useful inverse. Computed: two bones with half weight each, turned apart by `a`,
leave a determinant of `cos(a/2)^2`: 0.5 at 90 degrees, 0.07 at 150, 0 at 180. Flag vertices with a small determinant
(**idea**: under 0.1) and take their rest position from the neighbours, or pick a calmer pose.

**Check:** pose the rest mesh again and compare it with the posed remesh, vertex by vertex. Then try other poses: an exact
round trip does not show that the weights are good.

## 5. UVs: move them by island, then test overlap

For a new mesh with its own textures, unwrap and bake by closest point: see [ai-meshes](ai-meshes.md). The rules below are
for a level that **shares the old atlas**.

1. For each new face, find the old face nearest its centre and take that face's UV island (connected patch in the atlas).
2. Give every corner of the new face the UV of the nearest point **inside that one island**, by barycentric weights.

A plain transfer corner by corner lets one face span two islands and smears the atlas. **Check:** draw the UV edges. No face
may stretch far across the atlas.

**For a new atlas, test overlap yourself.** Reported: Blender's `Select Overlap` misses folds where two faces share a corner.
Test pairs of UV triangles whose boxes meet (a grid of 1024 cells finds them):

```
for each of the 6 edges e of triangles A and B:
    n = unit normal of e                      # 2D, in UV units
    pa = dot(corners of A, n);  pb = dot(corners of B, n)
    if min(max(pa), max(pb)) - max(min(pa), min(pb)) <= eps: separate     # eps: small, in UV units
overlap if no edge separated them
```

**Computed:** faces that only share an edge or corner come out separate; a face folded over its neighbour does not. Lay each
offending
face flat as its own island, pack again, at most 8 rounds, and **fail** if any pair is left. Their source used a smart-project
angle limit of 30 degrees because 66 folded more islands. Stretch and texel density numbers
are in [geometry checks](geometry-checks.md).

## 6. A budget for each named part

One decimation ratio for everything ruins the large panels while small trim keeps its triangles. For a car
([Earth Online](https://github.com/duolahypercho/earthonline)):

| | LOD1 | LOD2 |
|---|---|---|
| Triangle cap for the whole car | 22,000 | 6,000 |
| The body keeps at least | 8,000 | 1,600 |

1. Give each other part an explicit cap by name (their seal 24, diffuser 120, mirror housing 72). The body gets the rest.
2. If the body falls under its minimum, cut the trim caps first, each step times 0.6; only then the parts that shape the
   outline, times 0.8.
3. Build every level from LOD0, never LOD2 from LOD1.
4. Raise an error when a cap is missed. **Check:** print triangles for each part and for the body after each build.

## 7. Far levels that keep the shape

**Creatures.** Reported: collapsing a pigeon to 200 triangles, held back by UV seams and thin feather layers, gave a folded
shape with no head. A copy remeshed at 4 mm voxels, then decimated, kept head, tail and legs. Copy UVs and weights onto it
from LOD0 (step 5).

**Wheels and trim.**

- At the farthest level replace the parts of a wheel inside the tyre with a 20-segment dish: lip 4 mm in from the outer face,
  middle 28 mm in at 0.72 of the radius, hub 18 mm in at 0.24. Make spokes by giving every fourth segment the alloy material
  and the rest a dark one. Depth still catches light.
- Before decimating, measure each tyre's largest radius on LOD0 about its spin axis. Afterwards pull vertices outside it back.
  Check: no tyre vertex is lower than on LOD0 (a coarse tyre may sit a few mm higher).
- At LOD1, delete thin grille bars that would break into shards; the dark housing behind reads as the opening.
- Under a number plate, find the surface behind it with a ray, never delete it, pin its vertices within 0.28 m, and seat the
  plate 3.5 to 7.5 mm proud. Check: a ray from the plate hits within 3 to 9 mm.

**Check all levels:** render the outline of each level beside LOD0 at its real distance, in side light. Driving is in
[vehicles and traffic](vehicles-and-traffic.md), dent cages in [ground and wear](ground-and-wear.md).

## 8. Wear masks from the shipped mesh

Bake after the geometry is final, into one atlas (theirs: 4096 px, Blender Cycles on CPU, seed 0).

| Channel | Content |
|---|---|
| R | ambient occlusion within 1.0 m, with a road plane under the car. 1 is open |
| G | cavity = 1 - occlusion measured within 4 cm |
| B | convex edge = `smoothstep(0.02, 0.25, 1 - cos(t)) * (1 - G)`; `t`: angle of shading normal to traced 1 cm bevel normal |
| A | dirt, below |

```
dirt = 0.5*low + 0.3*down + 0.4*G + 0.2*(1 - R) + 0.25*up*R
# low = 1 - smoothstep(0.12, 0.60, height above the road in metres)
# down = smoothstep(0.15, 0.85, -nz); up = smoothstep(0.55, 0.95, nz); nz: up part of the normal, -1..1
# the source clamps dirt to 0..1
```

The traced bevel also works across split vertices and separate parts. **Computed:** the two edge limits are angles of 11.5 and
41.4 degrees, and the dirt terms can reach 1.4 (a face cannot point both down and up). **Check:** show each channel alone on the
model. Tune thresholds for each object.

## 9. Refuse a broken file

Read the shipped GLB and stop the build if any line fails (their animals):

- one mesh, one primitive, one material, exactly the expected vertex attributes;
- at most 256 joints, in the same order in every level;
- the named animation clips only in LOD0, with `LINEAR` or `STEP` interpolation;
- no compression extensions.

A check mode rebuilds in an empty folder and compares bytes. **Check the check:** add a second material on purpose; the
build must fail. Further file gates are in [geometry checks](geometry-checks.md).

## 10. Keep the AI label

The source notes that section 3.2 of Tripo's terms forbids removing the AI label of an output, and that a re-export through
Blender drops it. We did not open those terms: read the terms of your generator.

1. Save `asset.generator` and `asset.extras` from the input.
2. After the last export, write them back into the JSON chunk of the GLB. Pad it with spaces to a multiple of 4 bytes, and
   update the chunk length and the file length in the header.
3. Leave the binary chunk byte for byte. Compare the JSON before and after: only these two fields may differ.
4. Fail the build if the label is missing. **Check:** read both fields of every shipped file, every level.

## Not done

No engine import was tested. Hair, leaves and cloth are not covered: a voxel remesh is a poor tool for thin
open surfaces (**idea**). Trees are in [foliage](foliage.md).

[Sources, one by one](../sources/README.md)
