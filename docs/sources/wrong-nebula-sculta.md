# wrong-nebula/sculta

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

strong, readable guard code for booleans, decimation, UV and print checks; do not take its benchmark headlines at face value

| | |
|---|---|
| Repository | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta), commit `36d0cfe892` |
| Licence | MIT (Cargo.toml, package.json and README; LICENSE file not in the map) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 5 %: 511 of 9768 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Sculta-Pipe script"]
  n1["Verified error fix"]
  n2["Scene"]
  n3["Primitives and ops"]
  n4["Boolean kernel"]
  n5["Crossing tests"]
  n6["Invariants"]
  n7["Contacts and sweeps"]
  n8["Voxel remesh"]
  n9["Mesh repair"]
  n10["UV unwrap and pack"]
  n11["Exporters"]
  n12["Print checks"]
  n13["Spec gate"]
  n14["CSG fuzz"]
  n15["Benchmark verifier"]
  n0 -->|feeds| n2
  n0 -->|calls| n1
  n1 -->|checks| n2
  n2 -->|calls| n3
  n2 -->|calls| n4
  n4 -->|checks| n5
  n4 -->|checks| n6
  n2 -->|checks| n6
  n2 -->|calls| n7
  n3 -->|checks| n5
  n8 -->|checks| n6
  n9 -->|checks| n6
  n2 -->|feeds| n11
  n10 -->|feeds| n11
  n12 -->|calls| n6
  n13 -->|feeds| n12
  n14 -->|feeds| n0
  n15 -->|checks| n11
```

- **Sculta-Pipe script**: source of truth for a model (`crates/sculta-lang/src/pipeline.rs`)
- **Verified error fix**: rewrites a failed line and re-runs it (`crates/sculta-lang/src/repair.rs`)
- **Scene**: parts, strict rollback, lint (`crates/sculta-core/src/scene.rs`)
- **Primitives and ops**: mesh building, decimate (`crates/sculta-core/src/ops.rs`)
- **Boolean kernel**: localized and global CSG with retries (`crates/sculta-core/src/boolean.rs`)
- **Crossing tests**: self and shell overlap with budget (`crates/sculta-core/src/boolean.rs`)
- **Invariants**: closed, winding, pinch, volume, lint (`crates/sculta-core/src/invariants.rs`)
- **Contacts and sweeps**: gap, flush, clash, swing (`crates/sculta-core/src/spatial.rs`)
- **Voxel remesh**: surface nets with mask repair (`crates/sculta-core/src/remesh.rs`)
- **Mesh repair**: weld, split, prune, fill (`crates/sculta-core/src/repair.rs`)
- **UV unwrap and pack**: charts, LSCM, MaxRects, report (`crates/sculta-core/src/uv.rs`)
- **Exporters**: GLB, STEP and others, tangents (`crates/sculta-core/src/export.rs`)
- **Print checks**: walls, overhangs, islands, bed (`crates/sculta-print/src/dfm.rs`)
- **Spec gate**: probes bores against a contract (`crates/sculta-print/src/gate.rs`)
- **CSG fuzz**: differential and oracle tests (`bench/csg_fuzz.py`)
- **Benchmark verifier**: trimesh pass gate (`bench/verify.py`)

## What we took from it

### A sealed void is found by winding number, not by box

Split the mesh into edge-connected shells. A shell with negative signed volume (measured about one of its own vertices) is a real cavity only if the winding number of the other shells at one of its vertices is above 0.5: sum their solid angles at that point. A negative shell that fails this is an inside-out body. Only shells whose box holds the point need summing. [`boolean.rs:10958`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L10958)

- Solves: A box test takes a bad inside-out piece that lies inside a larger part's box for a cavity.
- Check: Hollow box: one cavity. The same inner box flipped but placed inside the notch of an L-shaped part: not a cavity.

### Default benchmark gate never checks topology or holes

The verifier fails a result on Euler number, degenerate faces and 99th percentile surface distance only when strict_topology is true. It defaults to false and no caller in bench/ sets it. What is left is closed, outward, same number of pieces, box within max(0.08, 3% of diagonal), chamfer within 2.5% of diagonal, occupancy IoU 0.80 on a 24-cell grid and normal agreement 0.85. A small missing hole can pass all of these. [`verify.py:234`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/bench/verify.py#L234)

- Solves: Published pass rates come from this gate, so they can hide missing features.
- Check: Remove one small hole from a reference flange and run verify_mesh: expect pass with defaults, fail with strict_topology.

### Differential fuzz with a closed-form oracle

Generate seeded scripts in four tiers: analytic (35%), random (30%), adversarial (20%), chains of 30 to 100 edits (15%). Run a baseline and a candidate build; compare closedness, genus, pieces, volume and area (relative 1e-6) and box (1e-7 of diagonal). Plates with non-touching holes, pockets and bosses also carry exact volume and area, so two builds that are both wrong are caught. Save every mismatching script; export every 20th twice and compare bytes; count retries that moved a tool. [`csg_fuzz.py:453`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/bench/csg_fuzz.py#L453)

- Solves: Comparing two builds alone cannot see a shared error; edge checks alone cannot see wrong volume.
- Check: Inject a 1e-4 relative volume error and confirm the oracle column reports it.

### Adversarial boolean case list

Test these by name: coplanar pocket cap, touching holes in a row, the same cut repeated, a second hole offset 1e-6 to 1e-2 of size, notch on two faces, self union, boxes stacked on a face, edge or vertex, tool 1e-4 of size, box tilted 1e-6 to 1e-1 degrees, cylinder tangent to a face or sunk 1e-6, crossed holes, Steinmetz intersect, 128-side holes, hole wall touching the side face, counterbore. Run them at scales from 0.001 to 10000. [`csg_fuzz.py:254`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/bench/csg_fuzz.py#L254)

- Solves: These are the inputs where mesh booleans fail.
- Check: Each with a known volume where one exists; all must be closed or refused.

### Familiar syntax beats compressed syntax for agents

Author's ablation, 4 models by 12 tasks: a pipe syntax close to known code got 39/48 first-try against 35/48 for a positional mini-language that was 23% shorter (88 vs 115 code tokens), and fewer total tokens on 3 of 4 models because of fewer repair turns. Accepting unquoted selector words took one model from 8/12 to 12/12. Small sample, and the language was tuned on these same tasks. [`PHASE2_LANGUAGE_ABLATION.md:54`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/docs/PHASE2_LANGUAGE_ABLATION.md#L54)

- Solves: Shows that token length of a tool language is not its cost; repair turns are.
- Check: Count total tokens to a valid result, not script length, over several models.

### Catch a boolean that silently did nothing

If a cut or union returns the same vertex count, at most twice the faces and a volume within 1e-12 relative, sample the tool: up to about 95 vertices and face centres. A sample that is clearly inside (cut) or outside (union) the part, with 1e-3 clearance measured in units of the tool's thinnest size, turns the success into an error. An empty cut or intersect result is checked the same way. [`boolean.rs:9108`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L9108)

- Solves: A tool too small for the fixed tolerances is ignored without any error.
- Check: Cut a cylinder 1e-6 of the plate size; expect an error naming the size ratio.

### Normalise operands to the smallest feature before a boolean

Take the combined largest extent and the smallest operand dimension, also 2*volume/area for tilted thin sheets. If extent exceeds 32 times that feature, shrink the working scale to 32 features (never past an extent of 1e6). Recentre and rescale when the scale is outside 0.25 to 8, the centre is farther than 1e3, or the ratio triggered; undo after. Kernel weld is 1e-6 and plane tolerance 1e-7 in that space. [`boolean.rs:9513`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L9513)

- Solves: Fixed tolerances fail on millimetre models in metres, thin plates and far-from-origin parts.
- Check: Same cut at scale 0.001, 1, 1000 and at offset 1e5 gives the same relative volume.

### UV report with numbers a script can gate on

After packing, report charts, utilisation, mean and worst stretch (ratio of sum of squared edges over 4*sqrt(3)*area, UV against 3D, clamped 1 to 20), inverted triangles (signed UV area under -1e-10) and texel density variation (area-weighted std of sqrt(uv area / 3D area) over its mean). A triangle counts as collapsed below 1e-4 of the chart's mean density; true slivers under 1e-10 of the chart area only count if inverted. [`uv.rs:3743`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L3743)

- Solves: Pictures of a UV map do not show stretch or density errors to an agent.
- Check: A cube must give stretch 1, zero inversions, density variation near 0.

### Wall thickness by a 5-ray cone with a two-normal filter

Per flat patch, sample inside points and narrow spots and cast 5 rays inward: the inverse normal and four tilted 12 degrees. Accept a hit only if the ray meets the back of the hit face (dot > 0.25) and that face opposes the source (normal dot &lt; -0.25), and drop hits caused by a convex corner. Under the limit is a warning, under half of it is a failure. [`dfm.rs:1592`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/dfm.rs#L1592)

- Solves: One ray from each face centre misses sharp tips and reports corners as thin walls.
- Check: A 0.4 mm plate and a cube: only the plate fails at 0.8 mm.

### Check required holes by probing the finished mesh

A contract lists bores with axis, centre and diameter. Cast 5 rays each way along the axis from the found centre: 3 or more hits means blocked, none blocked means through. Cast 16 radial rays at 3 heights for the diameter and keep the circle-fit value if the median agrees within 5% plus 0.05. Match requirements to holes one to one; what cannot be measured is Unchecked, not passed. The axial ray reach is the whole part span, so a wall farther along the axis also counts as blocking. [`gate.rs:382`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/gate.rs#L382)

- Solves: Box and volume cannot say that a hole exists, is through and is the right size.
- Check: Make a hole blind or move it: the report must fail that id only.

### Retry ladder for a grazing boolean, with the exact nudges

Order: rebuild only faces near the tool, exact; widen the patch; plane splitter; whole mesh; then four fixed tool nudges: shifts about 1e-5 to 4e-5 working units, scale 1 plus or minus 2e-5 to 4e-5, and on the last two a rotation of about 0.015 degrees. Exact is always preferred. A nudged result is reported with the largest vertex move, the seam position, the shared plane and a suggested overshoot of 2% of size (clamped 0.001 to 1). [`boolean.rs:10200`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L10200)

- Solves: Gives a repeatable way past tangent and coplanar seams without hiding that the part changed.
- Check: Cut with a tool tangent to a face; the warning must name the plane and the move.

### A shallow cut can fall between the flats of a cylinder

On an n-side cylinder the flat lies r - sqrt(r^2 - (chord/2)^2) under the true radius. A cutter that goes in about that deep or less hits or misses depending on how the polygon is turned. The engine splits the ring edges 2 to 16 times when that gap is at least 0.75 of the cutter's penetration. [`boolean.rs:8841`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L8841)

- Solves: A slot or mark on a round part vanishes after a small rotation.
- Check: Cut 0.03 mm into a 32-side cylinder, rotate it 5.6 degrees, compare removed volume.

### Self-intersection test: what it skips and its third answer

Scale to unit extent, search pairs with 1e-6 padding, ignore pairs that share a vertex index or have corners within 1e-5 (unwelded neighbours), count coplanar pairs only if the shared 2D area exceeds 1e-10, and allow an edge lying on a face. Stop after 40 million candidate visits and answer Unverified; try axis frames along the main edge direction first for long diagonal parts. [`boolean.rs:11664`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/boolean.rs#L11664)

- Solves: A naive pair test reports every neighbour, or hangs on diagonal fins. The skip rule also means a face folded onto its own neighbour is not seen.
- Check: Split-vertex cube gives Clear; two crossing plates give Overlap; a folded pair sharing an edge is missed.

### Decimation that keeps a solid a solid

Quadric collapse, planes weighted by triangle area. Solve for the optimum only if |det| > 1e-8 and keep it only inside the edge box padded by 25% of the edge length, else midpoint or end. Refuse an edge without exactly two faces, without exactly two common neighbours, the tetrahedron case, or a face normal turning past dot 0.25 (about 75 degrees). Keep at least 5% of triangles. [`ops.rs:4659`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/ops.rs#L4659)

- Solves: Unguarded collapse makes non-manifold edges, spikes and flipped faces.
- Check: Decimate a torus to 10%: still closed, genus 1.

### Never decimate a clean mesh into a self-crossing one

If the input passes the self-intersection test, refuse each collapse that would cross, then test the output again in its own frame; on failure retry with half as many collapses, and return the input if none work. The result may stay above the target, so read the real count. The output also has no UVs: only material ids, tags and repainted vertex colours survive, so unwrap after. [`ops.rs:4617`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/ops.rs#L4617)

- Solves: LODs that poke through themselves flicker and break physics; a missing UV is found late.
- Check: Decimate a textured thin shell; test crossings and look for TEXCOORD.

### Voxel remesh: manifold by construction of the cell mask

Default voxel is diagonal/28, at most 128 cells on the long axis. Before surface nets, any 2x2x2 block whose inside corners or outside corners are not face-connected gets voxels added (the fewest) until both are, which removes edge and vertex pinches. Then Taubin smoothing 0.2863 / -0.3008 twice and two pushes along normals (gain 0.9641, at most 0.45 voxel) to restore volume. [`remesh.rs:238`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/remesh.rs#L238)

- Solves: Naive voxel surfaces pinch and shrink.
- Check: Remesh two boxes touching at an edge: no non-manifold edges; volume within 1%.

### Sliver lint counts absolute area, not shape

The DEGENERATE_FACES warning (over 0.5% of faces) counts faces with area under 1e-12 in model units squared. A long thin triangle with more area passes, and a tiny model in metres can trip it. It is not the height over longest edge rule the guides suggest. [`invariants.rs:591`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/invariants.rs#L591)

- Solves: Copying the 0.5% limit without knowing the measure gives a different check.
- Check: A 1 m by 1e-8 m triangle is not counted.

### Verify a suggested fix by running it

On a parse error, apply small rewrites (foreign names such as cube, difference, fillet; method chains; // comments; OpenSCAD vectors and named colours) and re-run the patched script on a copy of the scene: at most 4 rewrites per line, 5 lines and 12 runs. Show the fix only if it gets past the failing line, and report the next error too. Synonym tables matter because edit distance maps cube to tube and hole to move. [`repair.rs:61`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-lang/src/repair.rs#L61)

- Solves: One error message teaches the language and saves turns.
- Check: Feed a CadQuery-style script and count turns to success.

### Part contacts in three classes, with a declared intent

Near gap: distance above 0 and under 3e-4 of the pair's diagonal (5e-4 mechanical). Flush: touching but box overlap on some axis at most 1e-4 of the diagonal. Else intersecting if surfaces cross or one holds the other. Tags on a part (seated, reveal, display, sheet) turn a warning into a note, and a capped pair count is itself reported as CONTACT_CHECK_INCOMPLETE. [`scene.rs:4696`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/scene.rs#L4696)

- Solves: Separates a glued joint from a clash and stops agents 'fixing' intended contact.
- Check: Two boxes: apart by 0.0001, touching, overlapping.

### UV chart and pack rules

Seed charts from the largest faces; grow while the neighbour passes the crease angle, stays within a drift of the seed normal and within 0.9 of that drift of the running mean. Merge charts of 4 faces or fewer, or under 1.5% of area, only across no crease and if every normal keeps dot > 0.25. Halve a closed chart before unwrapping. Margin is clamped to 0..0.05 of the atlas and capped at sqrt(0.45/charts); bin size is found by 16 bisection steps. [`uv.rs:3608`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L3608)

- Solves: Stops folded charts and packing that fails with hundreds of islands.
- Check: Unwrap a sphere and a 500-piece part: no inversions, all inside 0..1.

### The remesher can return an invalid mesh as success

It tries voxel sizes times 1.0, 0.87, 1.13 and 0.77 until the result is a valid solid. If none is, it returns the first produced mesh with Ok and no flag. The retry idea is good; the silent fallback is not. [`remesh.rs:48`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/remesh.rs#L48)

- Solves: A caller takes success to mean the mesh is closed.
- Check: Run your own solid check after any remesh.

### Automatic repair closes openings by default

Repair welds at 1e-6 of the diagonal, drops faces under diagonal^2*1e-14 and duplicates, splits T-junctions within max(4*weld, 1e-5 diagonal), drops extra faces on a triple edge, rewinds shells and ear-clips every boundary loop (shortest diagonal first, no existing edge). Hole filling is on by default, so leaves, cloth or an open mouth get capped. When no good ear exists it clips one anyway. [`repair.rs:33`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/repair.rs#L33)

- Solves: A repair step on game assets can change what the model is.
- Check: Repair a plane and an open tube; see what was added. Read the before and after counts.

### Gaps in face groups chosen by normal

top and bottom are normal z beyond 0.7, sides is |z| under 0.3. Faces tilted between about 17 and 46 degrees from vertical are in none of them, and the groups depend on rotation. [`selector.rs:166`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/selector.rs#L166)

- Solves: An agent's edit by side name silently skips bevels and slopes.
- Check: Select sides on a 30 degree cone: empty.

### Signed volume about the box centre, quads on the shorter diagonal

Sum tetrahedra from the box centre, not the world origin. Split a warped quad on its shorter diagonal; flat polygons need no triangulation. [`invariants.rs:519`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/invariants.rs#L519)

- Solves: Far-from-origin parts lose precision, and two tools disagree on a warped quad.
- Check: Move a cube to 1e6 and compare volumes.

## What nobody has read

- boolean.rs (about 75% unread): splitting, classification, localized splice, T-junction passes: 595 KB; read the control flow and guards
- uv.rs most of LSCM, developable and quad-grid unwraps; bevel_pro, mesh, primitives, render, export (nearly all), import, step_brep, formats: outside the question or budget
- sculta-cad, sculta-cli, sculta-mcp, sculta-server, pipeline.rs (nearly all), research/rag, tests: not reached; cad fits and STEP import may hold more
- print orient, export_3mf, profiles, the middle of the thin wall sampler: printer specific
