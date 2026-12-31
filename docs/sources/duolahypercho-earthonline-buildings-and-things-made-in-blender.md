# duolahypercho/earthonline: buildings and things made in Blender

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Good checks and numbers to re-implement; code is tied to its own map data and engine.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Own code Apache-2.0; some parts under Unreal Engine EULA terms; map data ODbL; asset licences mixed |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 495 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["City footprint and height"]
  n1["Cited dimension table"]
  n2["Wall grid builder"]
  n3["House builder"]
  n4["Subway builder"]
  n5["Clearance and coplanar gates"]
  n6["Vertex and atlas bakes"]
  n7["GLB files"]
  n8["Exported-file gates"]
  n9["Containment check"]
  n10["Household item pipeline"]
  n11["Item checker"]
  n12["Runtime facade kit"]
  n13["Semantic LOD"]
  n14["Room planner"]
  n15["Landmark generators and tests"]
  n0 -->|feeds| n2
  n0 -->|feeds| n3
  n1 -->|configures| n2
  n2 -->|feeds| n3
  n2 -->|feeds| n7
  n3 -->|feeds| n7
  n4 -->|calls| n5
  n4 -->|calls| n6
  n4 -->|feeds| n7
  n6 -->|feeds| n7
  n8 -->|checks| n7
  n9 -->|checks| n7
  n10 -->|feeds| n7
  n11 -->|checks| n10
  n0 -->|feeds| n12
  n12 -->|feeds| n13
  n12 -->|calls| n14
  n0 -->|feeds| n15
```

- **City footprint and height**: Map polygon and LiDAR height give frame and ceiling (`scripts/blender-buildings/README.md`)
- **Cited dimension table**: Missing value stops the build (`scripts/blender-buildings/gas-station/params.py`)
- **Wall grid builder**: Cell-grid walls with openings and reveals (`scripts/blender-buildings/build_building.py`)
- **House builder**: Reuses building builder; height cap (`scripts/blender-buildings/build_house.py`)
- **Subway builder**: Station interior with clearance registry (`scripts/blender-subway/build_embarcadero.py`)
- **Clearance and coplanar gates**: Fail before export (`scripts/blender-subway/build_embarcadero.py`)
- **Vertex and atlas bakes**: Light to vertices; PBR from baked maps (`scripts/blender-subway/build_station_heroes.py`)
- **GLB files**: Exported assets without embedded images (`scripts/blender-buildings/supermarket/market_common.py`)
- **Exported-file gates**: Parse GLB and lint materials and layout (`scripts/blender-buildings/supermarket/build_all.py`)
- **Containment check**: Vertices inside footprint (`scripts/blender-buildings/check_interior_containment.py`)
- **Household item pipeline**: Scan to clean GLB with parts and colliders (`scripts/assets/household-items/items/src-scripts/build.py`)
- **Item checker**: Measured defects and renders (`scripts/assets/household-items/items/src-scripts/check.py`)
- **Runtime facade kit**: Procedural facades in the game (`native/eo-kit/src/elevation.rs`)
- **Semantic LOD**: Drops part kinds by distance (`native/eo-kit/src/lod.rs`)
- **Room planner**: Fits rooms behind windows (`native/eo-kit/src/interiors.rs`)
- **Landmark generators and tests**: Code-built landmarks with tests (`native/eo-landmarks/tests/ferry_building.rs`)

## What we took from it

### Re-read every exported GLB and fail on measured defects

A separate script parses the written GLB, not the .blend. It fails on any non-manifold edge, non-unit normal, zero-area triangle, inside-out shell or collapsed UV triangle; on more than 0.5% of normals against their face; on more than 0.1% UV overlap unless the material declares sharing; on origin error over 2 mm for its floor, wall or ceiling mount; and on a re-import triangle count that differs. It also renders 8 views with back faces red. [`check.py:115`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/items/src-scripts/check.py#L115)

- Solves: It catches holes, flipped faces and wrong pivots that a beauty render hides.
- Check: Run it on a GLB with one flipped face and one 3 mm origin offset; both must fail.

### Coplanar face check that predicts z-fighting

Take up-facing faces (normal z at least 0.96, flat within 2 mm). Project them into the building's own u,v frame, so a 45 degree heading gives no false box overlaps. Bucket by height at 3 mm. Fail when two faces of different materials are less than 2.2 mm apart in height and overlap more than 15 by 15 mm. The build stops before export. [`build_embarcadero.py:1459`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_embarcadero.py#L1459)

- Solves: Z-fighting in script-built floors is found by arithmetic, not by flying a camera.
- Check: Add a decal plate 1 mm above a floor; the script must fail.

### Clearance gate for furniture, signs, stairs and doors before export

Every object registers an oriented box (2D separating-axis test plus a height interval). Ramps register as 10 slices with 2.55 m headroom; stair and lift mouths get 2.5 m landing aprons. The gate fails on furniture in a ramp or apron, sign bottoms under 2.62 m, signs under 0.85 m from an escalator, floor cells inside a stair well and anything covering a lift door. [`build_embarcadero.py:1338`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_embarcadero.py#L1338)

- Solves: An agent placing props by coordinates otherwise blocks stairs and doors without seeing it.
- Check: Move a bench into an apron and run the validate-only mode.

### Interior containment: test every vertex against the footprint

Read the interior GLB, apply node transforms, and take each vertex's signed distance to the footprint polygon. Outside fails. Within 0.24 m of the edge (wall 0.34 m minus 0.1 m slack) warns. The builder also drops faces with any vertex outside and drops instanced objects whole. [`check_interior_containment.py:26`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/check_interior_containment.py#L26)

- Solves: Furniture and slabs that poke through a facade show from the street.
- Check: Run on a notched L footprint with one shelf pushed 0.3 m out.

### Bevelling every box cuts grooves at every wall joint

Symptom: walls built from boxes show 2-4 cm grooves with a pale line at each joint. Cause: each box is bevelled although its neighbour is flush. Fix: bevel only free edges. For each edge, probe three quadrants 0.01 m out; if another box touches along more than 0.04 m, do not cut it. Glass panes do not count as neighbours. [`free_edges.rs:3`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/free_edges.rs#L3)

- Solves: Modular script modelling hits this as soon as bevels are added.
- Check: Two abutting boxes: the shared edge must stay sharp.

### LOD by what a part is, not by decimation

Each part has a semantic kind. Rung distances are 65, 170 and 470 m. Rung 1 drops mullions, transoms, dentils and jambs; rung 2 drops frames and sills; rung 3 is the extruded footprint with a painted window wall plus only silhouette kinds (bay, roof crown, penthouse, chimney, cornice), roof and bulkhead. Per-storey wall bands of one edge are merged. [`lod.rs:10`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/lod.rs#L10)

- Solves: Decimation destroys window grids; dropping named kinds keeps them.
- Check: Screenshot at each distance and compare silhouettes.

### Wall openings as a cell grid instead of booleans

Make cut lines at every opening edge along the wall and in height. Emit only the cells that are not in an opening, outer and inner skin, and reveals only where a solid cell meets an open one. Then merge doubles at 0.1 mm. Window count per wall is round((length - 2 x end pier) / bay), evenly centred (bay 2.3 m, window 1.05 m, sill 0.8, head 2.35, end pier 0.9). [`build_building.py:436`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/build_building.py#L436)

- Solves: No boolean failures, clean normals and no hidden faces.
- Check: Check manifoldness of a wall with 12 openings.

### Every dimension is cited or inferred; keep one value out as a check

A JSON holds each station dimension with source and quote, or INFERRED with the reasoning. Depths are not typed in: the code derives them from mapped escalator runs at 30 degrees. A published figure (BART platform 16.46 m below street) is used only as a test bound on the derived depth. Other values: clear ceiling 3.048 m, escalator width 1.2192 m, platform warning strip 0.61 m. [`sf-subway-dimensions.json:48`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-landmarks/data/sf-subway-dimensions.json#L48)

- Solves: A held-out number tests the model; a number fed in cannot.
- Check: Grep the build code for the check key; only tests may read it.

### Landmark unit test against the map record and cited heights

A test builds the landmark and asserts corners within 0.25 m of the city footprint, heights within 0.05-0.1 m of cited values, unit normals within 0.001, bay count within 1 of surveyed pitch, under 150,000 triangles, and that turning the feature off restores the generic box. [`ferry_building.rs:26`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-landmarks/tests/ferry_building.rs#L26)

- Solves: Turns 'looks like it' into numbers that an agent can run after each edit.
- Check: Change one height by 0.3 m; the test must fail.

### One stray vertex from an axis swap stretches shadows

Symptom: the game's far shadow map is stretched and coarse. Cause: an (x,z,y) swap put escalator soffit joints 1.7 km below. Fix: the build fails if any vertex lies outside the plan bounds plus 50 m, under -2 or over +12 m of the expected range. [`build_embarcadero.py:4923`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_embarcadero.py#L4923)

- Solves: A few invisible vertices damage the whole scene's bounds, culling and shadows.
- Check: Compare the mesh AABB with an expected box before export.

### Inner-space fit: corners inside is not enough on notched footprints

Symptom: a room or slab crosses a lightwell or L notch although all four corners test inside. Cause: polygon edges can cross the rectangle between corners. Fix: also test edge crossings. The runtime room planner tries 3 widths, steps depth down by 0.20 m, needs containment and no box overlap, and keeps the largest width times depth. [`build_building.py:664`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/build_building.py#L664)

- Solves: Real footprints are rarely rectangles.
- Check: Unit test with a U-shaped polygon and a rectangle spanning the notch.

### Micro-bevel only large boxes, width clamped to 18-36 mm

Bevel only boxes whose smallest side is at least 0.22 m and largest at least 0.80 m. Skip mullions, rails, frames, doors, windows and glass. Width is min side times 0.08, clamped to 0.018-0.036 m. Another builder clamps any bevel to 0.45 of the smallest side. [`mesh.rs:225`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/mesh.rs#L225)

- Solves: Highlights on corners without spending triangles on thin members.
- Check: Count triangles before and after on one facade.

### Envelope budget from the map footprint, and frame drift refusal

Fixed frame: +X along the front, +Z out, Y up. Nothing may pass the world-axis footprint AABB plus 0.45 m, except awnings, canopies and signs (2.5 m). On a rotated building a protrusion p costs p x (|cos| + |sin|) of the heading. The runtime refuses a GLB whose frame differs by more than 5 cm from the live footprint. Budgets: 60k exterior and 40k interior triangles, instances counted. [`README.md:70`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/README.md#L70)

- Solves: Hand-built heroes stay registered with the map and do not overlap neighbours.
- Check: Compare the GLB AABB with the footprint in the build script.

### Name all UV layers alike before joining meshes

Symptom: authored UVs vanish or go wrong after objects are joined. Cause: active UV layers have different names, so join keeps them as separate layers. Fix: rename each mesh's active layer to UVMap before the join. Box-projected UVs in metres skip materials with authored UVs. [`gas_common.py:416`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/gas-station/gas_common.py#L416)

- Solves: Common with scripts mixing primitives, fonts and imported parts.
- Check: After join assert one UV layer and no all-zero UVs.

### Sharp-edge angle of 25 degrees keeps chamfers crisp

Mark edges sharp above a 25 degree face angle after bevelling. The two 45 degree faces of a chamfer then stay hard against the flats; with a wider angle the smoothing shows a diagonal crease. Bevel only edges with face angle 30 degrees or more. [`gas_common.py:396`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/gas-station/gas_common.py#L396)

- Solves: Script-bevelled models often shade badly for this reason.
- Check: Render a chamfered box with a low sun.

### Lock the aspect of printed plates to under 0.5% distortion

For each sign, screen or price plate, compare the quad's width/height in metres with the atlas tile's width/height in pixels and fail above 0.5% difference. Sizes of the quads and tiles are kept in one table. [`BLUEPRINT.md:77`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/gas-station/BLUEPRINT.md#L77)

- Solves: Stretched digits and logos read as fake at once.
- Check: Script over (quad size, tile size) pairs.

### Missing measured value stops the build

A params module reads a standards table and an approved-deviations file. A missing or non-scalar entry raises SystemExit; nothing falls back to a literal. Numbers are of three declared kinds: table, cited source, design choice. [`params.py:52`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/gas-station/params.py#L52)

- Solves: Agents otherwise fill gaps with plausible literals that look like measurements.
- Check: Delete one entry; the build must stop.

### Emissive and dark-factor gates on exported materials

Fail a material that is not a declared emitter but has peak emissive above 0.005. Fail an opaque textured material whose baseColorFactor maximum is under 0.25, because the factor multiplies the texture and turns it nearly black. [`build_all.py:384`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/supermarket/build_all.py#L384)

- Solves: Both faults survive a Blender preview and appear in the engine.
- Check: Lint the glTF JSON materials.

### Layout math checks against interaction points

Before export: suspended items at least 2.70 m high, storefront signs at least 3.05 m, every fixture's bounding box contained in its collision box, and at least 0.35 m ground-plane clearance from all 42 character interaction points. [`build_all.py:1666`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/supermarket/build_all.py#L1666)

- Solves: Keeps NPC and player use points reachable after layout edits.
- Check: Unit test over the fixture list and point list.

### Bake lighting to vertices with metallic set to zero

Before a diffuse vertex bake, set Metallic and Transmission to 0 and restore them after; a metal has no diffuse response and bakes black. Faces are first bisected on a per-material grid (marble wall 2.1 m, concrete 3.5 m, tunnel 5.5 m) and floors share one 0.5 m grid without T-junctions. Stored value is sqrt(L/(1+L)), smoothed where normals dot above 0.72. [`build_embarcadero.py:5372`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_embarcadero.py#L5372)

- Solves: Cheap static light for large interiors without lightmap UVs.
- Check: Bake a steel column before and after the override.

### Make PBR maps from baked position, id, AO and edge maps

Bake per asset: material id, position, normal, AO (32 samples, about 0.3 m reach), and edge = 1 - dot(N, bevel-node normal at radius 0.012 m). Synthesize colour, roughness and height in numpy from these; make the normal map from height only inside one island. Measure metres per texel from the position map and fade fine brush streaks between 8 and 18 mm per texel. [`build_station_heroes.py:2286`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_station_heroes.py#L2286)

- Solves: Wear and grain follow real edges and size without hand painting, and do not alias.
- Check: View the atlas at 1:4 and look for shimmer.

### Omitted glTF metallicFactor means metal

Symptom: a painted or stone surface renders as metal. Cause: an omitted metallicFactor defaults to 1.0. Fix: write 0.0 on every non-metal; with an ORM texture write 1.0, since the channel multiplies the factor. [`ASSET-PBR-UV-SHADERS.md:49`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/ASSET-PBR-UV-SHADERS.md#L49)

- Solves: Easy to miss in hand-written or post-processed GLB.
- Check: Lint: every material has an explicit metallicFactor.

### Window assembly numbers for script-built facades

Reveal at least 0.28 m in detail mode, never more than wall thickness minus 0.02. Meeting rail at 0.54 of height when height is 1.25 m or more and width 0.65 or more. Glass 0.012 m thick at half frame depth. Casing 0.095 wide and 0.048 proud; sill projects 0.055 more with a 0.032 drip below. Coping chamfer 0.02, drip 0.03, fall 0.025 m. [`relief.rs:97`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/relief.rs#L97)

- Solves: Depth and a drip line are what make windows read as windows.
- Check: Compare a render with and without reveal depth.

### Height is a hard ceiling; report the shortfall

Nothing may rise more than 0.6 m above the LiDAR median height. A gable ridge is set to min(style ridge, height + 0.55) and the report records how far it fell short. Storey count is reduced when the rolled count does not fit at 2.6 m a storey. [`build_house.py:23`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/build_house.py#L23)

- Solves: Style defaults must not override measured data silently.
- Check: Read the build report for the shortfall field.

### Collision is authored as boxes apart from the render mesh

A function lists axis boxes separately: shop walls as four pieces that leave the door gap clear (door width plus 0.03 m), a rotated pylon as a box with half width w/2|cos| + d/2|sin|, plus lintels. They are written into the provenance file. The build also hard-fails on embedded images or missing TEXCOORD_0. [`build_gas_station.py:246`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/gas-station/build_gas_station.py#L246)

- Solves: Keeps doorways passable and collision cheap.
- Check: Walk a capsule through each door.

### Ray-cast normal repair needs an exclusion list

A pass casts rays 80 m both ways from each face and flips the normal when the back ray is longer. Thin chamfers and slats get flipped wrongly, so closed solids and analytically oriented walls are excluded from it. [`build_embarcadero.py:5310`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-subway/build_embarcadero.py#L5310)

- Solves: Automatic normal recalculation on open script-built shells is not safe.
- Check: Run back-face render after the pass.

### Frontage fit: replace the floor rise, do not add it

When a building meets sloped ground, the ground at the door foot is the base height, and the measured floor rise replaces the style's own floor band. Adding it lifts the floor twice. [`frontage_fit.rs:9`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/frontage_fit.rs#L9)

- Solves: Doors floating above the sidewalk are a common result.
- Check: Print door sill height minus sidewalk height per building.

### Never show an empty shell through see-through glass

In the exterior-only export (no interior behind), door openings are closed with a panel 0.2 m inside and every see-through pane is swapped for an opaque shell-glass material that keeps the tint. [`build_building.py:12059`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-buildings/build_building.py#L12059)

- Solves: Otherwise players see the inside of a hollow box.
- Check: Look through each window of the exterior export.

### Pad clearance envelopes because triangles stand off the section

Props are kept out of a deck or column envelope computed in sweep coordinates, then padded 0.1 m in plan and 0.25 m in height, because the triangulated quads of a curved sweep lie outside the ideal section. [`clear.rs:53`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-structures/src/clear.rs#L53)

- Solves: Zero-pad tests let props clip curved bridges.
- Check: Place props on a curved ramp and inspect.

## What nobody has read

- Most of scripts/blender-buildings/build_building.py (about 11k lines) and hand.py: Per-building ornament and monkeypatched variants; budget
- Rest of eo-kit (most of elevation.rs, archetypes, pcg, grammar, clutter, shop ground): Budget; grammar is under the Unreal licence
- Most eo-landmarks generators and eo-structures lib, mesh, sweep, tunnel: Budget
- Gas-station parts and textures, supermarket goods, subway signs, trains, modular, beaver bakes: Budget
- blender-humans (first 90 lines of glb_writer only) and scripts/assets vehicles: Covered by other packets
