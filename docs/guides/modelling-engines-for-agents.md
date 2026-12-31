# Modelling engines made for agents

Sculta and Bob are small programs that turn a short script into a solid, with text reports for an agent. This says what
they are, where their checks stop, and what to copy into your own Blender scripts.

**How far to trust it.** We read their source and documents on 30 December 2026. We ran neither. **Read** means we saw it
in the source. **Reported** means the author or an issue says so. **Idea** means nobody here has tried it. For checks on
a finished part, use [geometry checks](geometry-checks.md). It is not repeated here.

## Decide first

| Job | Use | Why |
|---|---|---|
| Finished game prop | headless Blender | baked maps, UVs, levels of detail and both export formats in one place |
| Fast blockout, many size variants | Blender, or Sculta in a sandbox | short scripts, errors that name a fix |
| Picture of a prop without a GPU | Bob in a sandbox, or Cycles on the CPU | Bob has its own path tracer |
| Part that must fit another | Blender, measured by a second program | both engines have boolean cases that need care |
| Organic shape | none | see [from a generated mesh to a game asset](ai-meshes.md) |

Both are young. Learn from them before you depend on them.

## How they hold a shape (read)

- **Meshes of polygons, built by script.** Primitives, extrude, revolve, sweep, loft, then booleans and bevels. The script
  is the source; the mesh is made again from it.
- Z up and metres inside, Y up in GLB. Both can change the unit, with `units("mm")`.
- Both booleans use a plane tolerance of 1e-7 in working units. That is a limit of the kernel, not a promise of accuracy.
- **Sculta** (Rust) keeps tags for true surfaces (cylinder, sphere, torus and more) beside the triangles. It uses them for
  STEP export and for bevels and booleans. A wrong tag changes the shape (below).
- **Bob** has a language close to Sculta's and also rigs, clips and a renderer. STEP has flat faces only.

## What their checks catch and miss

| Check | Sculta | Bob |
|---|---|---|
| Open and non-manifold edges | yes; strict mode, on by default in the CLI, rolls back | yes, `WT`, edge counts and one open place |
| Winding, bad numbers, volume, box, genus | yes | volume, box, pieces, genus |
| Faces that cross | yes, also a lint, with a work budget | none found in the report |
| Thin walls, slivers, parts that cross or nearly touch | `lint` warnings | `assert`, and a warning for near parts, vertex to triangle only, up to 8 parts |
| Intent: clearance, grounded, hinge swing | `assert`, `clearance`, `swing_clear()` | `assert`, `clearance`, `swing_clear()`, `slide_clear()` |
| **Wrong volume in a closed result** | **no** | **no** |

- **A closed wrong solid.** [Sculta issue 928](https://github.com/wrong-nebula/sculta/issues/928), open on 30 December 2026:
  in versions 0.4.8 to 0.5.0, a union of parts that share walls and have holes gains volume (129,726 in place of 116,545
  mm³, reported). The corners of an octagon lie on one circle, the walls were tagged as a cylinder, and the flat sides
  bowed out. We did not test it on 0.6.0. Compare the volume with your own sum, or with the limits of a union and a cut.
- **A moved tool.** When a cut cannot close, both engines can move the cutting tool a little and try again. Sculta marks the
  result as approximate and strict mode refuses it (`SCULTA_BOOLEAN_APPROXIMATE`, read). Bob moves it by 1e-5, then 1e-4
  and 1e-3 of the tool's size (`csg.rt`, read). We found no warning for it. Measure thin lids and fits.
- **"Unknown" is not "passed".** Sculta's crossing test can give up as unverified. Read which of the three you got.
- Neither knows if the shape is right. Render it and look.

## What you lose on export (read)

| What | Sculta | Bob |
|---|---|---|
| Default export | only the last part changed; use the scene option | only the last part; `--scene` for all |
| Normal, roughness-metallic and occlusion maps | dropped from a loaded GLB, with a warning | you can give image maps such as `normal_tex`, by its spec |
| Skeletons, weights, clips of a loaded GLB | dropped | authored in Bob: written to GLB |
| Normals and tangents | made again on export | not checked |
| FBX | needs a local Blender | a separate program |
| STEP | true surfaces where tagged, flat faces elsewhere | flat faces, closed parts only |
| 3MF | per part | closed parts only |
| OBJ, STL, PLY | no unit in the file | no unit in the file |

Bob's add-on for Blender bakes only base colour, roughness and normal. Metal and glow go back to their defaults (read).

After any export: open the file in a second program, count the parts and measure the box.

## Ideas to copy into your own scripts

1. **Write the numbers first:** size, wall, holes, moving parts, pivots, closest view, triangle budget.
2. **One line of text per part before any picture:** faces, closed or not, pieces, genus, volume, box. It costs far less
   than an image.
3. **All or nothing.** A failed step restores the last good state. In Blender, start from an empty scene and save only after
   the checks pass.
4. **Put intent in the script:** `assert` that a part stands on the floor, keeps a gap, and swings without hitting.
5. **Select edges by meaning** (top rim, vertical, sharp), never by number. Numbers change after each edit.
6. **Errors with line and fix.** Sculta shows a corrected line only if it runs on a copy of the scene. Do the same in your
   helpers: a suggestion that was tried.
7. **Refuse an approximate result** unless the caller asks for it, and mark it in the file.
8. **Patch the script**, do not send it all again.
9. **Lint thresholds** as warnings: slivers in over 0.5 % of faces, `2 × volume / area` under 0.5 % of the diagonal
   (Sculta, read; the print profile uses 1 %).

## Numbers to start with

| Number | Value | Mark |
|---|---|---|
| Area of an n-sided circle, against a true one | 8 sides 0.900, 16: 0.974, 32: 0.994, 64: 0.998 | arithmetic |
| Sides for an allowed error `e` on radius `r` | error is `r × (1 − cos(π/n))`; 50 mm and 0.5 mm need 23 | arithmetic |
| Smoothing angle | 35 degrees, the default of both | read |
| Cutter overshoot on a through hole | 5 % of the wall, at least 1 mm, both sides | idea |
| Overlap of parts to be joined | at least 1 mm | idea |
| Rounds of picture and repair | 2 or 3 | idea |

Test parts for a new engine or version: a plate with one large and four small holes; a plate whose cut corners lie on one
circle, with a box cut in one side; two solids that share a face, joined in both orders; a hinge swung through its range.

## Speed

Bob's [own benchmark](https://github.com/Bndrwe/bob/blob/main/bench/results/BLENDER.md) (reported, its parts, one machine)
gives whole runs 245 times faster than Blender and 1.9 times faster than Sculta, and modelling alone 27 times faster than
Blender. So much of the gap is Blender's start-up: build many parts in one Blender process.

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Part is larger after a union or cut | boolean or surface tag error | reject; swap the order; add sides or move a corner off the circle |
| Only one part arrives | default export is the last part | scene option, then count |
| Hole flickers or stays closed | cutter ends on the face | extend past both sides |
| Flat colour in the engine | procedural shader or map not in the file | bake in Blender |
| Edge bevel hits the wrong edges | edges chosen by number | choose by angle or position |

## Trying one safely

1. Pin a version. Do not install from a `latest` link or a moving branch.
2. Sculta: the npm package is published with a provenance attestation (reported in `SECURITY.md`). Give its MCP server
   `--root` with one project folder.
3. Bob: the released Linux program is a file committed in `dist/`, and the release workflow publishes that file. Its
   installer also adds an agent skill, fetches helpers from the main branch, and in Docker mode mounts your home folder
   (read). Run it in a container that you made.
4. Keep `bob-live --lan` off unless you want other devices to watch.

## Not done

- Neither engine was run. No number above was reproduced.
- Sculta's kernel was read in part. Issues other than 928 were not opened.
- Bob's importer and renderer were not read.

## Sources

| Source | Commit | Licence |
|---|---|---|
| [Sculta](https://github.com/wrong-nebula/sculta) (version 0.6.0): its reference pages, `crates/sculta-core/src/boolean.rs` | `36d0cfe` | MIT |
| [Bob](https://github.com/Bndrwe/bob): `src/spec.txt`, `src/csg.rt`, `tools/install.sh` | `7f6ec91` | MIT |
| [Sculta issue 928](https://github.com/wrong-nebula/sculta/issues/928) | read 30 December 2026 | |
