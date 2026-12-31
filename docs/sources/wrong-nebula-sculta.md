# wrong-nebula/sculta

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

strong, readable guard code for booleans, decimation, UV and print checks; do not take its benchmark headlines at face value

| | |
|---|---|
| Repository | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta), commit `36d0cfe892` |
| Licence | MIT (Cargo.toml, package.json and README; LICENSE file not in the map) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 9 %: 913 of 9768 KB of text, on 2026-12-31 |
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
  n16["Profiled bevel"]
  n17["Bevel postcheck"]
  n18["Chart solver"]
  n19["Atlas packer"]
  n20["Print facet refiner"]
  n21["Format writers"]
  n22["Slicer 3MF"]
  n23["Auto orient"]
  n24["Fit tables"]
  n25["Fit calibration"]
  n26["STEP import"]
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
  n16 -->|checks| n17
  n18 -->|feeds| n19
  n20 -->|feeds| n21
  n20 -->|feeds| n22
  n25 -->|configures| n24
  n23 -->|feeds| n22
  n26 -->|feeds| n21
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
- **Profiled bevel**: contact limit, superellipse rails, corner patches (`crates/sculta-core/src/bevel_pro.rs`)
- **Bevel postcheck**: refuses open or folded results (`crates/sculta-core/src/ops.rs`)
- **Chart solver**: LSCM, relaxation, fold repair, cuts (`crates/sculta-core/src/uv.rs`)
- **Atlas packer**: MaxRects with several orders and heuristics (`crates/sculta-core/src/uv.rs`)
- **Print facet refiner**: splits curved faces at export (`crates/sculta-core/src/print_facets.rs`)
- **Format writers**: GLB, STL, OBJ, 3MF, STEP (`crates/sculta-core/src/export.rs`)
- **Slicer 3MF**: per-material objects and slicer settings (`crates/sculta-print/src/export_3mf.rs`)
- **Auto orient**: scores bed poses with the print audit (`crates/sculta-print/src/orient.rs`)
- **Fit tables**: ISO 286 and fasteners (`crates/sculta-cad/src/fits.rs`)
- **Fit calibration**: measured bore undersize per setup (`crates/sculta-print/src/calibration.rs`)
- **STEP import**: tessellates and reports losses (`crates/sculta-cad/src/step_import.rs`)

## What we took from it

### Uniform bevel limit found from corner velocities

Give every new corner a displacement vector per unit of bevel amount. For each old face edge u to v, approach = rate_u·e - rate_v·e; if positive the two corners meet at t = length/approach. The smallest t over all edges is the contact limit: apply min(amount, contact*(1-margin)) to all selected edges together, or refuse. Then check that no face triangle flipped or collapsed. Faces slide by offset/sin(angle between selected edge and rail), and rails with sin &lt;= 1e-4 are refused. [`bevel_pro.rs:1505`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/bevel_pro.rs#L1505)

- Solves: A bevel wider than the geometry allows crosses itself. Clamping each edge on its own gives uneven widths.
- Check: Bevel a box edge with a huge width: the reported applied value is just under the contact value and the solid stays closed.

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

### Bevel postconditions: refuse, do not return a torn solid

If the input was closed, the output must be closed with no non-manifold edge, else it is an error with advice (smaller width, fewer edges, bevel before fine detail). Only when the width was clamped does the costly self-intersection test run, and it rejects only a clean input made self-intersecting, naming a point. In one generic test a torus cut and stacked gear bevels hit these errors. [`ops.rs:1035`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/ops.rs#L1035)

- Solves: A width squeezed to about zero tears the surface or folds faces, and the next boolean then fails with a misleading hint.
- Check: Run bevel on a gear three times with growing width; expect an error text, never an open mesh.

### Gated relaxation for texel density

After LSCM, if the chart has no folds, at most 8000 triangles and area-weighted density variation above 0.08, run 5 as-rigid-as-possible passes with 0.65 damping, stopping at any flip. Keep it only if variation drops below 0.95 of before and stretch rises by at most 0.004. [`uv.rs:835`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L835)

- Solves: LSCM keeps angles but lets texel density drift on doubly curved charts.
- Check: Report density variation before and after on a sphere cap.

### Repair a folded chart by halving it over the surface

If a solved chart has bad triangles, take two faces far apart (two farthest-point walks), give each face to the nearer one, split into connected parts and solve again. Step cost = centroid distance * (1 + 2*(1 - n1·n2)), so cuts follow creases. A single face is laid on a circle by arc length with a 2 percent minimum arc. It always ends. [`uv.rs:1126`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L1126)

- Solves: Guarantees a fold-free atlas without manual seams.
- Check: Feed a closed torus at a seam angle of 180: result still has no negative UV area.

### Keep fit clearance and printer undersize as two numbers

Cutter diameter = shaft + 2 * radial clearance + measured diametral bore undersize. The measured value is keyed by printer, nozzle, material and bore direction (vertical if |axis z| >= 0.996, horizontal if &lt;= 0.087, angled between). A missing entry is reported as missing and never borrowed from another direction. [`calibration.rs:233`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/calibration.rs#L233)

- Solves: Printed holes shrink differently by direction; one global 'tolerance' hides what was measured and what was designed.
- Check: Ask for a horizontal bore with only vertical data: status must say missing.

### Facet tolerance applied at print export only

Faces tagged with their exact surface are refined at export: allowed gap = max(0.01 mm, longest side of the whole part's box * 0.0001), 0.75 of that on spheres and tori, at most 12 rounds and 500000 triangles. Shared edges split once, so the mesh stays closed; splits that would fold are pinned; if refinement adds a self-intersection the original is written. [`print_facets.rs:70`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/print_facets.rs#L70)

- Solves: Slicers print the facets they get; the modelling mesh can stay light.
- Check: Export a 40 mm cylinder of 24 sides to 3MF and count facets; check watertight.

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

Quadric collapse, planes weighted by triangle area. Solve for the optimum only if |det| > 1e-8 and keep it only inside the edge box padded by 25% of the edge length, else midpoint or end. Refuse an edge without exactly two faces, without exactly two common neighbours, the tetrahedron case, or a face normal turning past dot 0.25 (about 75 degrees). A ratio under 5% is raised to 5%; a triangle-count target has no such floor (minimum 4). [`ops.rs:4659`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/ops.rs#L4659)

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

### Bevel size measures converted by the angle between normals

With alpha the angle between the two face normals and d the slide along each face: chord width = 2 d cos(alpha/2), so d = w/(2 cos(alpha/2)); distance from the old edge to the chamfer plane = d sin(alpha/2), so d = depth/sin(alpha/2). Percent is a fraction of each sliding leg. Degenerate angles are errors. [`bevel_pro.rs:1220`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/bevel_pro.rs#L1220)

- Solves: One 'width' means different things on 90 degree and 150 degree edges.
- Check: On a cube (alpha 90) width w gives offset 0.707 w.

### Predictable triangle counts after a box bevel

With s segments, bevelling 4 vertical edges of a box gives 12 + 16 s triangles and all edges gives 12 + 24 s + 8 s² triangles. The test also counts triangles inside each exported file (STL header at byte 80, OBJ corners minus 2 per face, 3MF v3 attributes, GLB index accessors) and demands the same number. [`bevel_export_tris.rs:125`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/tests/bevel_export_tris.rs#L125)

- Solves: A silent fallback or lost faces in export shows as a count mismatch.
- Check: Run the two formulas on your own bevel; parse the exported file, not the in-memory mesh.

### One number for bevel profile: superellipse shape

Profile x^r + y^r = 1 with r = -2 ln2 / ln(shape): the curve meets the diagonal at sqrt(shape) in both coordinates. 0.5 is a circular arc, 0.25 a straight chamfer, 0 and 1 are the two sharp corners. Points are spaced by arc length (256-step table) and the second half mirrors the first. [`bevel_pro.rs:994`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/bevel_pro.rs#L994)

- Solves: One slider covers chamfer, round and squircle with even segments.
- Check: shape 0.25 gives collinear points; 0.5 gives equal angles.

### Bevel corner patch by Laplace relaxation

Where strips meet, each sector is an h x h quad block (h = segments/2); odd counts add joining quads and one centre polygon. Interior points solve mean-of-neighbours with over-relaxation factor 2/(1+sin(pi/n)), at most 200+20n sweeps. A 3-strip corner instead projects relaxed directions onto x^r+y^r+z^r=1, which cannot fold, and spreads boundary error smoothly. [`bevel_pro.rs:2388`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/bevel_pro.rs#L2388)

- Solves: Rounded corners without hand-made cases for every valence.
- Check: Bevel a cube with 6 segments: corners are sphere-like, no folds.

### LSCM with safe pins, then accept only if better

Flat projection on the chart's mean normal comes first. For curved charts, pin the two boundary vertices farthest apart (sampled about 48), keep their flat positions unless that gap is under 25 percent of the 3D gap, solve by preconditioned conjugate gradient from the flat start. Take the result only if it has fewer folded triangles, or zero folds and no worse stretch. Vertices used only by degenerate triangles are snapped onto a neighbour. [`uv.rs:574`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L574)

- Solves: A conformal solve can fold or collapse on bad input; comparing with a cheap baseline makes the step never harmful.
- Check: Unwrap a mesh with slivers: no chart is worse than planar projection.

### Cut long charts before packing

All charts share one texel density, so one long strip sets the atlas size. Limit = sqrt(total area) * a policy factor; exact unrolled cylinder or cone bands get at least 1.5 * sqrt(area) or 2.4 * their short side. Longer charts are sliced into ceil(long/limit) bands, only if every part is shorter by the required ratio, with bounded depth. [`uv.rs:1215`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L1215)

- Solves: A single long band wastes most of the texture.
- Check: Unwrap a long thin tube and compare used atlas area.

### Try cheap cuts on concave charts, solve only the best 3

For a chart that fills little of its rectangle, score 28 cuts (U, V, +45, -45 at 7 fractions) from per-face sums, run the real solve on the top 3, and keep a cut only if the sum of padded child rectangles beats the parent by a set ratio and no child folds. [`uv.rs:3451`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L3451)

- Solves: L-shaped and ring charts pack badly.
- Check: Compare fill ratio with the split on and off.

### Box projection that neither mirrors nor turns walls

Face normal by Newell's method picks the axis. The sign of U flips with the face direction (top: -x when facing down; +Y face: -x; -X face: -y), and V is Z on all walls, so brick courses align and text is not mirrored. Scale 1 means 1 UV unit per model unit. Trap: with an atlas rectangle every face is stretched to fill it by its own box, so density differs per face; only the grain axis keeps world scale and then leaves the rectangle. [`uv.rs:3967`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L3967)

- Solves: Tiling materials without an unwrap.
- Check: Put a text texture on all four walls of a cube.

### ISO 286 fits with the class rule

Clearance min = hole lower - shaft upper, max = hole upper - shaft lower; min >= 0 is clearance, max &lt;= 0 interference, else transition. Example table values for over 6 to 10 mm: IT6 9 um, IT7 15 um, g upper -5 um, so H7/g6 gives 5 to 29 um. For hole K up to IT8 above 3 mm, ES = -ei_k + (IT_n - IT_n-1). Nominal 1 to 500 mm, grades 5 to 11. These are machining fits, far tighter than a printer holds. [`fits.rs:58`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-cad/src/fits.rs#L58)

- Solves: Lets an agent compute a fit instead of guessing a gap.
- Check: 10 mm H7/g6 must give 5 and 29 um.

### Metric screw hole table for scripts

Clearance holes close/normal/loose in mm: M2 2.2/2.4/2.6, M3 3.2/3.4/3.6, M4 4.3/4.5/4.8, M5 5.3/5.5/5.8, M6 6.4/6.6/7.0, M8 8.4/9/10. Tap drill M3 2.5, M4 3.3, M5 4.2. Socket head counterbore diameter x depth: M3 6.0 x 3.2, M4 7.6 x 4.3, M5 9.2 x 5.3. Nut across flats M3 5.5, M4 7, M5 8. [`fits.rs:364`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-cad/src/fits.rs#L364)

- Solves: Agents invent hole sizes.
- Check: Compare with ISO 273 before use in a real part.

### A round hole drawn as an N-gon is too small

Circle vertices lie on the radius, so the flats sit at r*cos(pi/N): a shaft of the nominal size does not pass. The kernel offers the segment count from a chord error: N = ceil(pi / acos(1 - tol/R)), cap 1024. Default cylinder cap is 128 and the gear bore is fixed at 32 sides. The N-gon consequence is derived from the code. [`primitives.rs:133`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/primitives.rs#L133)

- Solves: Fit errors that no watertight check finds.
- Check: M5, 32 sides: clear diameter = D*0.9952; measure the flats of the export.

### Multi-material 3MF writes open sub-meshes

The print exporter splits each part by material slot, writes each slot's faces as its own object type="model" and joins them with components. A closed part with two colours therefore becomes two open meshes. The 3MF core spec asks model meshes to be manifold (spec rule from memory; not run). Extruder numbers also wrap silently with slot % slots. [`export_3mf.rs:967`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/export_3mf.rs#L967)

- Solves: Slicers may report or 'repair' the shells.
- Check: Open a two-colour cube export and check each object for boundary edges; check the material count against the printer's slots.

### Know which export formats carry a unit

3MF and STEP declare the unit and leave coordinates alone; glTF is scaled to metres; OBJ, STL, PLY and OFF carry no unit and are written in model units, and the plain byte export assumes metres. A part built in metres lands 1000 times too small in a slicer through STL. [`export.rs:5488`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/export.rs#L5488)

- Solves: Most common wrong-size export.
- Check: Read the box of the exported file and compare with the intended millimetres.

### Importer returns what it lost

STEP import reports skipped faces counted by surface kind and the names of solids that are empty or not manifold; watertight is true only if both lists are empty. One summary line says what is missing. [`step_import.rs:111`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-cad/src/step_import.rs#L111)

- Solves: A partial import otherwise looks complete.
- Check: Require both lists empty before using an imported part.

### Print orientation: candidates and weighted score

Down directions: 6 axes, up to 16 area-weighted face-normal clusters (normals bucketed by rounding x24, merged within 8 degrees), then convex hull facets; drop those within 3 degrees; at most 24. Score adds 1e6 for not fitting, 5e5 bed adhesion, 1e5 per other critical, 5e4 per floating island, 10 per mm2 overhang, 0.2 per mm3 support proxy, minus 0.05 per mm2 bed contact. Yaw (90 steps and minimum rectangle) is tried only when it does not fit; wall thickness runs only on the winner. [`orient.rs:926`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/orient.rs#L926)

- Solves: Deterministic orientation an agent can explain.
- Check: Upside-down L bracket must flip onto the flange.

### Keep UVs through a bevel by sampling one island

Fit uv = c0 + cx x + cy y per source face by least squares in the face plane, and sample new strip and corner points from a donor face. Edges count as continuous only if both endpoint UVs agree within 0.0001; at a seam vertex one donor is chosen (largest UV area, then lowest index) for the whole centre polygon. [`bevel_pro.rs:308`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/bevel_pro.rs#L308)

- Solves: Averaging corner UVs across a seam smears the texture over the new faces.
- Check: Bevel a textured box whose faces are separate islands and view a checker.

### Unroll cylinders and cones exactly, not by solving

Faces tagged with their exact surface get closed-form UVs: cylinder (r * angle, height); cone polar with radius = slant distance to apex and angle = sin(half angle) * turn. Partial arcs stay one chart. The chart is accepted only with no folded triangle, else the general solver runs. [`uv.rs:1509`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/uv.rs#L1509)

- Solves: Zero stretch and one seam on the most common curved parts.
- Check: Density spread near 0 on a tube.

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

top and bottom are normal z beyond 0.7, sides is |z| under 0.3. Faces tilted between about 17 and 44 degrees from vertical are in none of them, and the groups depend on rotation. [`selector.rs:166`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/selector.rs#L166)

- Solves: An agent's edit by side name silently skips bevels and slopes.
- Check: Select sides on a 30 degree cone: empty.

### Signed volume about the box centre, quads on the shorter diagonal

Sum tetrahedra from the box centre, not the world origin. Split a warped quad on its shorter diagonal; flat polygons need no triangulation. [`invariants.rs:519`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/invariants.rs#L519)

- Solves: Far-from-origin parts lose precision, and two tools disagree on a warped quad.
- Check: Move a cube to 1e6 and compare volumes.

### Custom bevel profile can silently become circular

In edge selections other than vertical and rim, a non-circular shape goes to the profiled engine inside `if let Ok`. If that returns an error, code falls through to a general path that takes no shape argument, and no warning says so. Also a width of 1e-7 or less returns the input unchanged as success. Read from code, not run. [`ops.rs:1157`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/ops.rs#L1157)

- Solves: A fallback that drops a parameter looks like success.
- Check: Ask for shape 0.8 on a hard junction and compare the cross-section with shape 0.5.

### Unit guess by size for unlabelled meshes

With no unit given: largest side >= 2.0 is read as mm, below 2.0 as metres (x1000) with a warning; a metres input over 5 m also warns. A 1.5 mm part or a 3 m model is misread, so pass the unit. [`units.rs:128`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/units.rs#L128)

- Solves: A rule to imitate only with the warning.
- Check: Feed a 1.9 and a 2.1 unit box and see the scale.

### STEP unit taken from the first matching entity

The importer walks entities by id and returns on the first that is either an inch/foot conversion unit or any SI length unit. An inch file whose base millimetre unit has a lower id than the conversion unit would load as millimetres. Unknown defaults to metres. Derived from code, not run. [`step_import.rs:3810`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-cad/src/step_import.rs#L3810)

- Solves: Scale errors of 25.4 on import.
- Check: Import an inch STEP and measure a known side; better, follow the unit of the geometric context.

### Candidate cap can starve the hull resting faces

6 axes plus 16 normal clusters are added first and the list stops at 24, so on organic shapes hull facets, the true stable resting faces, get very few slots. Derived from code. [`orient.rs:818`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/orient.rs#L818)

- Solves: A better pose may never be scored.
- Check: Log the source of each candidate on a figurine mesh.

### Support volume proxy

Sum over faces with normal z below -sin(overhang limit) of area * (-n_z) * (centroid height above the bed), skipping bridge faces and faces within max(half layer, 0.05 mm) of the bed. [`orient.rs:866`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-print/src/orient.rs#L866)

- Solves: A cheap ranking number for support need, without a slicer.
- Check: Compare two orientations of a T bracket.

### Gear backlash and printable thread numbers

Gear: addendum = module, dedendum 1.25 module, each tooth thinned by 0.04 module of arc (0.08 per pair), teeth 4 to 200, tip trimmed so flanks never cross. Thread: 8 rings per pitch (fewer aliases the helix), profile phases 0.12 root, 0.32 flank, 0.12 crest, faded over 0.35 pitch at both ends so caps are circles. The thread has no mating clearance built in. [`primitives.rs:2776`](https://github.com/wrong-nebula/sculta/blob/36d0cfe89252ebdfd3bd8918f3783af2e897d275/crates/sculta-core/src/primitives.rs#L2776)

- Solves: Ready numbers for generated mechanisms.
- Check: Mesh two gears at module*(z1+z2)/2 and test for overlap.

## What nobody has read

- crates/sculta-core/src/render.rs (rasteriser): pixel code and speed work, outside the question; camera and checksum files were read
- uv.rs: analytic cylinder, cone, sphere, torus and quad-grid unwraps (about 1640-2580); uv_policy models: budget
- bevel_pro.rs: UV sampling internals (330-795), vertex cap emission (2000-2160); ops.rs bevel paths after 1200: budget
- export.rs: GLB packing and tangents, analytic STEP (step_brep.rs), formats/, import.rs: budget
- cnc_dfm.rs, step tessellation body, nurbs, workplane, sketch solver, joints sweep: budget or off the question
- research/rag/build_rag.py, rest of query_rag.py: generic retrieval
- sculta-print 3MF deflate code and tests, heatmap, mcp, main: not useful here
