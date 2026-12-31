# Bndrwe/bob

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Young engine with copyable check maths and report design; verify its silent limits before relying on it.

| | |
|---|---|
| Repository | [Bndrwe/bob](https://github.com/Bndrwe/bob), commit `7f6ec91789` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 9 %: 228 of 2453 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Command line"]
  n1["Interpreter"]
  n2["Booleans"]
  n3["Mesh and report"]
  n4["Gap gauge"]
  n5["Repair"]
  n6["Rig and weights"]
  n7["Renderer"]
  n8["Exporters"]
  n9["MCP server"]
  n10["Blender add-on"]
  n11["GLB tools"]
  n12["Fuzzer"]
  n13["Equal-time compare"]
  n9 -->|calls| n0
  n0 -->|calls| n1
  n1 -->|calls| n2
  n1 -->|calls| n4
  n4 -->|calls| n2
  n0 -->|checks| n3
  n1 -->|calls| n5
  n1 -->|calls| n6
  n0 -->|calls| n7
  n0 -->|calls| n8
  n8 -->|feeds| n11
  n8 -->|feeds| n10
  n12 -->|checks| n0
  n13 -->|checks| n7
  n8 -->|feeds| n13
  n0 -->|feeds| n9
```

- **Command line**: runs a script, writes files, prints the report (`src/cli.rt`)
- **Interpreter**: parses the script, runs ops, asserts and warnings (`src/lang.rt`)
- **Booleans**: local exact boolean with BSP fallback and retries (`src/csg.rt`)
- **Mesh and report**: weld, watertight, genus, volume (`src/mesh.rt`)
- **Gap gauge**: distance between parts, also along a motion (`src/gauge.rt`)
- **Repair**: weld, fins, winding, holes (`src/mend.rt`)
- **Rig and weights**: skeletons and heat skin weights (`src/rig.rt`)
- **Renderer**: path tracer and visibility rays (`src/render.rt`)
- **Exporters**: GLB and other formats (`src/export.rt`)
- **MCP server**: keeps scripts, patches, folds and diffs reports (`tools/mcp/bob-mcp.py`)
- **Blender add-on**: rebuilds materials and bakes maps (`tools/blender/bob_import.py`)
- **GLB tools**: bake, UVs, merge, atlas (`tools/glb_bake.py`)
- **Fuzzer**: volume identities and invariance checks (`bench/fuzz.py`)
- **Equal-time compare**: noise against Cycles (`docs/render_compare/equal_time/equal_time.py`)

## What we took from it

### Blender bake path drops metallic and other inputs

Bob's Blender add-on with --bake bakes only DIFFUSE colour, roughness and normal, then clears the node tree and builds a new Principled BSDF with just those three links. Metallic, emission, coat and transmission fall back to defaults. By Blender's usual behaviour (our inference, not run) the diffuse colour pass of a metal is also black. [`bob_import.py:1199`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/blender/bob_import.py#L1199)

- Solves: A baked steel or gold part arrives in the engine as a dark non-metal. No bake test was found in test_import.py.
- Check: Bake one metal=1 part and one emissive part, export GLB, read metallicFactor, emissiveFactor and the mean of the base colour image.

### Three boolean oracles that need no reference shape

For random pairs A, B export U, I and D. Require vol(U)+vol(I) = vol(A)+vol(B) and vol(D) = vol(A)-vol(I), within 1e-5 of the sum. Also build every part translated and rotated 90 degrees about z; volume, genus, pieces and watertight must not change (1e-5). Bob's fuzzer shrinks a failing case in up to 300 steps. [`fuzz.py:498`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/bench/fuzz.py#L498)

- Solves: Finds closed but wrong booleans and tolerance bugs that depend on position, which edge checks accept.
- Check: Run on the kit's issue-928 style mesh: the identity must fail. Run translated copies far from the origin.

### Part gap: overlap test first, then exact distance

If the two boxes overlap, intersect the parts. An intersection volume above d^3 x 1e-12 (d = the smaller box diagonal) means interference and returns -1e-6. Otherwise the gap is the least vertex-to-triangle distance in both directions plus edge-to-edge distance between segment interiors. So 0 = touching, negative = shares room. [`gauge.rt:50`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/gauge.rt#L50)

- Solves: Vertex distance misses crossed bars, and distance alone cannot tell contact from containment.
- Check: clearance(box(10,1,1), box(1,10,1)) must be negative, the same pair 2 apart in z must give 1, and a small box inside a large one must be negative.

### Bob's automatic near-miss warning skips edge pairs

clearance() runs the edge-to-edge pass only when its stop value 'enough' is 0. The almost-touch warning passes enough = 1e-4 of its threshold, so it measures vertex to triangle only. Two parts that nearly cross edge to edge can get no warning, while assert clearance() sees them. [`lang.rt:4981`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L4981)

- Solves: A silent pass from the automatic check is not proof of contact or of clearance.
- Check: Make two crossed bars with a 0.5 % gap; compare the warning with clearance().

### Near-miss warning switches off above 8 parts

Bob warns that parts almost touch only when at most 8 parts are shown, and only for pairs whose vertex counts multiply to under 1,000,000. It names at most 3 pairs. Larger scenes get no warning and no note that the check was skipped. [`lang.rt:4850`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L4850)

- Solves: An agent reads 'no warnings' on a 20-part prop as 'all joints are fine'.
- Check: Put two near-miss parts in a scene, then add 7 far-away cubes: the warning goes. Assert contacts from the part list instead.

### Almost-touch threshold that needs no numbers from the brief

For each pair of parts, t = 2 % of the smaller box diagonal. Warn if the gap is above t/10,000 and below t and no vertex of either part lies inside the other. The message gives both names and the gap, and says: join with add() or move one. [`lang.rt:4864`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L4864)

- Solves: Catches the handle that misses the mug, without a written contact list.
- Check: A mug with a handle moved out by 1 % of its diagonal must warn; welded or deeply overlapped must not.

### Swing and slide checks are samples, not a sweep

swing_clear and slide_clear move the part to 24 evenly spaced poses by default (up to 512), plus two extra places at distance tol beyond each end, and return the least gap, 0 on a hit. Nothing bounds what happens between poses. At 90 degrees and 24 steps one step is 3.75 degrees, so a tip 1 m from the hinge jumps 65 mm. [`gauge.rt:66`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/gauge.rt#L66)

- Solves: A thin post or lip can be crossed between two samples and the assert still passes.
- Check: Swing a long arm past a 5 mm plate; raise steps until the answer stops changing, or apply the r x angle bound from the kit.

### 'cut misses the part' only compares boxes

The warning fires only when no tool box overlaps the base box. A cutter inside the box but beside the material gives no warning, and one tool that overlaps hides all the others in the same list. [`lang.rt:3656`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L3656)

- Solves: A missing screw hole passes with no message.
- Check: Cut the empty corner of an L bracket, or cut a list with one good and one far tool; compare volume before and after each tool.

### Bake base colour from the GLB, with refusals

glb_bake rasterises each UV triangle at pixel centres, interpolates the 3D point and evaluates the noise there. It refuses when two triangles own one pixel, or when a whole UV island covers no pixel centre. It grows islands by pad pixels (default 4), fills the rest with the mean colour, not black, and sets sampler wrap to clamp (33071). [`glb_bake.py:96`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/glb_bake.py#L96)

- Solves: Makes a procedural colour survive into any glTF viewer, and fails loudly on bad UVs.
- Check: Feed overlapping UVs and a 16 px map with a tiny island: both must raise. Check no black seams at mip levels.

### Noise at equal render time, without a reference image

Render each engine twice with different seeds and no denoiser. RMSE = sqrt(mean((a-b)^2)/2) over 8-bit sRGB pixels. Give one engine spp from an 8 spp pilot and the other its time limit, then scale to the exact budget by sqrt(t/budget). Budgets 5, 15 and 45 s. [`equal_time.py:81`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/docs/render_compare/equal_time/equal_time.py#L81)

- Solves: Compares renderers or settings fairly when a converged reference is costly. It measures noise only, not bias.
- Check: Two renders with the same seed give 0; four times the time should about halve the number.

### Automatic skin weights by heat on the surface

Each vertex starts with its nearest bone; cost = distance + max(normal.dot(to bone),0) + 0.01 x overshoot past the bone ends. Heat is (neighbour count)x h/d^2, h = 0.5, or 0.0005 for a same-bone patch whose best squared distance is over twice that bone's best. It spreads over mesh edges with weight 1/length^2 in up to 400 alternating sweeps, then shares under 1 % are dropped. [`rig.rt:626`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/rig.rt#L626)

- Solves: Blend width follows limb thickness and weights never jump the air gap between limbs.
- Check: Bend an arm held near the torso: torso vertices must not move.

### Report only what changed since the last run

After edits the report lists only parts whose exact numbers differ, plus leaky ones, then 'gone:' names and 'same checks as before: N parts'. Runs of 3 or more numbered copies fold to one line. Compare full precision, not the 4 printed digits, or a moved hole looks unchanged. [`bob-mcp.py:654`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/mcp/bob-mcp.py#L654)

- Solves: Cuts tokens and makes an unintended change stand out.
- Check: Move one hole in a plate without changing its volume: the part must still be listed.

### Same geometry and settings for a renderer comparison

Export one GLB from the engine under test and import that file into Cycles, so meshes and shading normals are identical. Override materials by name from one JSON, fix threads and bounces, use the Standard view transform, and for timed runs set samples to 65536 with time_limit. [`cycles_scene.py:107`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/docs/render_compare/equal_time/cycles_scene.py#L107)

- Solves: Differences then come from the renderer, not from modelling or tone mapping.
- Check: Print the render time around render() and compare the two first images side by side.

### Silent repairs that change the solid

A failed full boolean is retried with the tool nudged by 1e-5 of its size, and the fallback for self-passing inputs deletes every piece with under 1e-6 of the total volume. Neither adds a warning. [`csg.rt:1080`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/csg.rt#L1080)

- Solves: A lid can stay paper-thin or a real tiny part (pin, rivet) can vanish.
- Check: Union a large part with a detached 1 mm pin and count pieces; cut flush tools and measure wall thickness.

### Quiet mode removes the geometry warnings

With -q the report skips warnings(), which holds the empty-part, doubled-face and almost-touch checks. The spec recommends -q for the final run. [`cli.rt:1365`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/cli.rt#L1365)

- Solves: A last edit made on the final command is never checked.
- Check: Run a near-miss scene with and without -q.

### Name the place where an add failed to join

When an add leaves a part in more than one piece, the note gives the part, the piece count and the coordinates of the added piece that does not touch the rest. [`lang.rt:2636`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L2636)

- Solves: The agent moves the right piece instead of guessing.
- Check: Add a sphere far from a box and read the coordinates.

### Edits to a kept script are exact-once and all or nothing

The MCP tool keeps the script in a file and takes [old,new] pairs. An old text found twice or not at all is an error and the file is not written; when missing, the closest line (difflib, cutoff 0.4) is shown. [`bob-mcp.py:707`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/mcp/bob-mcp.py#L707)

- Solves: Saves tokens and stops an edit from landing in the wrong place.
- Check: Send a repeated old string: the file must be unchanged.

### Re-check the exported GLB in a second program

The benchmark imports each GLB into Blender, welds at 1e-5, and counts non-contiguous edges, non-manifold vertices, pieces, genus and signed volume, then compares volume with what the engine reported. The authors report 32 of 32 agree within 0.1 %. [`blender_bench.py:399`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/bench/blender_bench.py#L399)

- Solves: A second kernel catches export and self-report mistakes.
- Check: Run it on a file with one flipped face: bad_edges above 0.

### Texture atlas merge: blend in linear light, keep tiles apart

glb_atlas takes the strongest factor of each kind, bakes each material's share into its tile (colour and light converted sRGB to linear and back, normals scaled about 0.5), pads each tile with its own repeat (--pad 8), packs into power-of-two sheets, and reverses triangle order for mirrored nodes. It skips and names see-through, skinned, moving, vertex-coloured and repeating-UV parts. [`glb_atlas.py:214`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/glb_atlas.py#L214)

- Solves: One draw call without darkened colours, bleeding or inside-out mirrored parts.
- Check: Merge a mirrored part and a 0.5 grey factor on a white map; compare pixel values and face normals.

### Order of a mesh repair pass

repair(): weld (tolerance at least 1e-9 of the diagonal), remove duplicate faces, fix T-junctions, delete fin faces until none are left, turn each piece so the majority of faces keeps its direction, then close boundary loops, weld again and re-orient. [`mend.rt:112`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/mend.rt#L112)

- Solves: Orienting by majority avoids turning a whole good shell because of a few bad faces.
- Check: Flip 10 % of a sphere's faces and punch one hole; the result must be closed with positive volume.

### Assert errors show both measured values

assert x >= y is parsed into the two sides and the operator, so a failure prints the message plus both numbers, with line and column. Equality uses a relative 1e-9. [`lang.rt:5514`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L5514)

- Solves: The agent sees by how much it failed and repairs the right number.
- Check: Fail a clearance assert and read the error.

### Did-you-mean with a tight distance limit

Unknown names, keywords and bones get a suggestion only if edit distance is at most max(1, length/3), with a swapped letter pair counting 1. The list of valid keywords is printed when there is no suggestion or the list is short (&lt;99 characters). [`lang.rt:1764`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/lang.rt#L1764)

- Solves: A wrong guess costs one retry, not a read of the manual.
- Check: Misspell a keyword by one swap.

### Pixel count per part without rendering

--visibility casts one ray through each pixel centre of the scene camera and reports for every part the visible pixel count and pixel box, or null. [`render.rt:4843`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/src/render.rt#L4843)

- Solves: Tells an agent cheaply that a part is hidden or off screen.
- Check: Hide a cube behind a wall: visible_pixels 0.

### Box-projected UVs added after export

Each vertex takes the plane its normal faces most, divided by a tile width in metres, v flipped for glTF; node transforms are applied first and shared meshes are split per place. Flat faces match the renderer; curved surfaces show a seam where the axis changes. [`glb_uv.py:112`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/tools/glb_uv.py#L112)

- Solves: Lets an engine texture a model that has no UVs. It is not a layout for baking, as UVs overlap.
- Check: Put a checker on a cylinder and look for the seams.

### Engine render tests for resting contact

A regression test renders a glass at 0, sunk 0.0005 and raised 0.0005 m above a table at three places. Touching must differ from sunk by less than 0.5 in mean pixel value and from raised by more than 5. [`test_contact.py:58`](https://github.com/Bndrwe/bob/blob/7f6ec91789a6b6bdeeca2f5eba9dc5691e41cf2f/bench/test_contact.py#L58)

- Solves: Coplanar contact through glass can flip between contact and air gap by rounding.
- Check: Run the same three renders in the target renderer.

## What nobody has read

- The share leaves out the .rt files: the map did not know that extension; eleven of them were opened in part
- src/csg.rt, mesh.rt, ops.rt, render.rt, lang.rt, cli.rt, export.rt: very large; only the check, gap, boolean-retry and report parts were read
- src/blend, coat, decimate, export, fall, flat, inset, jpeg, merge, read, unwrap, num, text; kernel/; heap/: outside the packet's questions or no budget
- tools/optix, gpu, metal, native, live, reel, macos, strip; tools/glb_shapes.py: renderer ports and packaging
- most bench tests, bench/photoreal, docs/FBX.md, docs/FAQ.md after line 80: tests repeat the code; FBX not asked
