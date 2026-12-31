# duolahypercho/earthonline: real map data and streets

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Deep, measured street-on-terrain and lidar methods; mixed licences, so rewrite from the ideas.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code; some parts adapted from Unreal Engine under its EULA; data ODbL, PDDL, public domain, CC BY |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 448 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["OSM and city surveys"]
  n1["Elevation grid"]
  n2["Roof deck fix"]
  n3["Projection frame"]
  n4["Street ingest"]
  n5["Junctions"]
  n6["2D geometry"]
  n7["Height solver"]
  n8["Street world"]
  n9["Street ground"]
  n10["Validator"]
  n11["Roof massing"]
  n12["Crown measuring"]
  n13["Planet stream"]
  n0 -->|feeds| n4
  n3 -->|configures| n4
  n2 -->|configures| n1
  n1 -->|feeds| n7
  n1 -->|feeds| n8
  n4 -->|feeds| n5
  n5 -->|calls| n6
  n5 -->|feeds| n7
  n7 -->|feeds| n10
  n10 -->|checks| n5
  n8 -->|feeds| n9
  n1 -->|feeds| n9
  n1 -->|feeds| n13
  n0 -->|feeds| n11
  n0 -->|feeds| n12
```

- **OSM and city surveys**: roads, footprints, widths, signals (`Docs/CITY_DATA_PIPELINE.md`)
- **Elevation grid**: 3DEP ground plus topobathy, bilinear (`native/eo-data/src/lib.rs`)
- **Roof deck fix**: lowers roofs kept as ground (`native/eo-data/src/decks.rs`)
- **Projection frame**: lat/lon to local metres (`native/eo-data/src/geo.rs`)
- **Street ingest**: OSM tags to source records (`native/eo-streetscape/src/ingest.rs`)
- **Junctions**: trims, fillets, one polygon (`native/eo-streetscape/src/junction.rs`)
- **2D geometry**: offsets, booleans, triangulation (`native/eo-streetscape/src/geom2d.rs`)
- **Height solver**: profiles, junction surface, walls (`native/eo-streetscape/src/heights.rs`)
- **Street world**: old ribbon builder with seams (`native/eo-street/src/lib.rs`)
- **Street ground**: 2 m lattice round streets (`native/eo-street/src/ground.rs`)
- **Validator**: geometry and traffic invariants (`native/eo-streetscape/src/validate.rs`)
- **Roof massing**: roof form and boxes from lidar (`native/eo-data/src/lidar_buildings.rs`)
- **Crown measuring**: tree crowns from lidar (`scripts/vegetation/crown-lidar/measure-crowns.py`)
- **Planet stream**: ECEF cells, rebasing (`native/eo-data/src/planet/stream.rs`)

## What we took from it

### A coarse terrain grid cannot make room for streets

The project pushed an 8 m terrain grid under every street, one cell past the paving, to the lowest street in reach. It reports that 93 % of paving then floated over 3 m above the drawn ground, and 4,455 of 10,521 junctions sat over a hole deeper than 1 m. The fix is a 2 m ground lattice per street tile: undug away from streets, held 0.05 m under the paved corridor only, and snapped onto the paving edge. Where it is not needed the coarse terrain still draws. [`ground.rs:13`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/ground.rs#L13)

- Solves: Lowering a coarse heightfield makes pits, floating roads and cliffs on every slope.
- Check: For each paving vertex measure height over the drawn ground; count junctions with a hole over 1 m.

### Elevation models keep some roofs as ground

A bare-earth lidar DEM can class a large roof deck as ground. Here a convention centre roof stood 5 to 9 m above the streets and drew as an earth mound with banks 25 m into them. The fix is a table of cells with old and new heights (harmonic fill from the cells round the block), written into the grid before terrain, collision, streets and planting read it. The whole table is refused if the grid version, frame or any old height differs by more than 1 cm. [`decks.rs:4`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/decks.rs#L4)

- Solves: Every later system inherits a wrong ground, and patching one consumer leaves the others wrong.
- Check: Compare DEM height inside large footprints with the street height round them; flag steps of several metres.

### Degree constants from the equator shrink north-south

The project projects with 110,574 m per degree of latitude (the value at the equator) and, worldwide, 111,320 x cos(lat) for longitude. Its own plan says the true scale at San Francisco is 0.377 % larger north-south and 0.125 % east-west, about 40 m at the city edge, and about 0.6 % in Amsterdam. Use transverse Mercator (UTM), or at least latitude terms: metres per degree of latitude = 111132.95 - 559.82 cos(2 lat) + 1.175 cos(4 lat). [`PLANET-SCALE-PLAN.md:780`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/PLANET-SCALE-PLAN.md#L780)

- Solves: A 1:1 map built from a fixed constant is not 1:1, and lidar, buildings and hand models then disagree.
- Check: Measure a long known distance (a bridge span, a long street) in the model and compare with the survey.

### Junction height: blend the exact cross-section of each mouth

For a point inside a junction, project it on each leg's mouth segment and evaluate that leg's own cross-section (crown, gutter) there. Weight it 1/d^2, where d is the distance to the mouth; on the mouth itself return the value exactly. Add one weak centre anchor on the terrain with weight 0.45 / (min(dc^2,16) + 2) on ground (0.35 / (dc^2 + 2) on decks). This is inverse distance blending, although the comment calls it harmonic. [`heights.rs:393`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/heights.rs#L393)

- Solves: Each approach meets the junction with no step, even on steep or skewed streets with unequal widths.
- Check: Sample both sides of every mouth edge and require a height gap under 1 mm.

### Ear clipping drops collinear vertices and opens T-junctions

The ear clipper removes boundary points that lie on a straight edge: subdivided junction mouths, tile borders, kerb seams. On a crowned road that opens cracks and chord sag. After triangulating, find unused ring vertices and split the triangle edge through them (at most 3 passes). Then split any unshared edge that has a vertex within 2.5 mm, but never an edge lying on a tile or sub-cell border line (8 m). [`geom2d.rs:744`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/geom2d.rs#L744)

- Solves: Hairline cracks and height steps between meshes that share an edge.
- Check: Every input ring vertex must be used by a triangle; no vertex may lie within a few mm inside another triangle's boundary edge.

### Kerb corner fillet with a safe fallback chain

Intersect the two kerb tangent lines of neighbouring mouths. Accept the corner only if it lies behind both mouths and each tangent length is between 0.05 m and 2.5 chords. Radius = min(shorter tangent x tan(half angle), 1.5 x rule radius), drawn with 6 segments. If it does not fit, use a quadratic Bezier with the corner as control point; for nearly opposite legs use a cubic Hermite with handle 0.45 x chord. [`junction.rs:2252`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/junction.rs#L2252)

- Solves: A circular fillet alone inverts or bulges into the next street on skewed and short legs.
- Check: Every corner polyline is simple, never crosses a mouth line, and has no kink at its ends.

### How far to cut each street back at a junction

For each neighbouring pair of legs, intersect their outer kerb lines and add the fillet tangent r / tan(angle/2). Below 60 degrees scale the radius by (angle/60)^2, not under twice the kerb height. Cap the cut at 2.2 x widest half width + maximum radius and 8 lane widths (acute: 5 x plus twice the radius, and 18), and at 42 % of the street length (acute 45 %). [`junction.rs:287`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/junction.rs#L287)

- Solves: Acute forks otherwise push the cut tens of metres back or make streets overlap.
- Check: No two junction polygons overlap; no street is left shorter than 15 % of its length.

### Sidewalk on a side slope: clamp the cross fall

Walk height starts from the terrain at the point. It is clamped to the terrain at the nearest kerb point plus or minus distance x the maximum ramp slope (8.33 %). The clamp fades out by smoothstep from 80 % to 100 % of a fixed search radius. The result depends only on the point, so neighbouring tiles agree. What is left over becomes a retaining wall. [`heights.rs:220`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/heights.rs#L220)

- Solves: A walk draped on a steep hill tilts sideways far beyond anything walkable.
- Check: On the steepest streets measure walk cross slope; evaluate a border point from both tiles and compare.

### One rule for ground height, read by everything

Streets used terrain plus 0.45 m (an unsourced value carried over from an older renderer) while open ground used terrain plus 0.11 m. Every walk stood 0.49 m over the land round it, a bank round each block and a dug moat round each house. The fix is one datum function read by streets, carpet, building seats, props and collision: paving where there is paving, else street ground, else the coarse terrain. It is still opt-in in the code. [`one_ground.rs:9`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/one_ground.rs#L9)

- Solves: Plinths round blocks and floating or buried buildings come from two different answers to the same question.
- Check: Step between the back of walk and the ground next to it; it should be near zero on flat land.

### Two carriageways side by side must meet at one surface

Each street takes its height from its own centreline, so parallel roads on a cross slope stood up to 0.6 m apart. Rank streets by priority. A lesser road that overlaps a busier one within 35 degrees of heading is clipped to 2 cm inside it; edges within 0.75 m are also matched. Its height moves at most 1 m and the move fades over 24 m along the road. A clipped part narrower than a vehicle is removed. [`seams.rs:48`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/seams.rs#L48)

- Solves: Doubled, z-fighting or stepped surfaces at slip roads and divided roads.
- Check: Probe height across every overlap and near edge pair; no step, no two surfaces.

### Lidar clouds in Web Mercator are not in metres

The public EPT copy of USGS 3DEP is in EPSG:3857, whose plan units are stretched by 1/cos(latitude) (about 1.27 at San Francisco). Heights are NAVD88 metres. Unproject every point to longitude and latitude before measuring. To ask for a box of H ground metres, use H / cos(lat) in Mercator units. [`measure-crowns.py:166`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/crown-lidar/measure-crowns.py#L166)

- Solves: Crown widths, roof sizes and distances come out about 27 % too large, or the download box is too small.
- Check: Measure a known building in the cloud against its footprint.

### Trees from lidar: segment one crown

Rasterise foliage height at 0.5 m over a 32 m window round a listed tree, smooth it, and take maxima of at least 3 m more than 3 cells (1.5 m) apart. Flood downhill from them. Merge two basins when the saddle is at least 0.80 of the lower peak and the peaks are within max(2.5, 0.3 x height + 1) m. Then drop cells below 25 % of crown height and ignore returns under 2.2 m. [`measure-crowns.py:412`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/crown-lidar/measure-crowns.py#L412)

- Solves: Joined canopies and multi-lobed crowns are otherwise counted as one tree or as several.
- Check: Draw crowns over imagery for a sample; a listed trunk should fall inside one crown.

### Reject bad crowns by rule, not by eye

Voxel PCA on 0.5 m voxels with 26 neighbours flags wires (middle eigenvalue under 3 % of the largest) and hard flat surfaces (thin patch with over 85 % single returns). A crown is rejected if over 5 % of points are hard, over 4 % wire, over 10 % over a building footprint, under 10 % split-pulse returns, under 120 points, plan elongation over 2.2, or over 15 % of its rim touches a neighbour. Height must also fit the trunk diameter allometry. [`measure-crowns.py:45`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/crown-lidar/measure-crowns.py#L45)

- Solves: Roofs, trucks, poles and wires otherwise become trees.
- Check: Count rejections by reason and look at a few of each.

### Fit shapes through the same estimator that reads them

A crown outline measured from sparse returns is distorted, so fitting a formula to the raw outline is biased. For each candidate shape make synthetic returns with a real tree's point count per level, read them with the same base and outline code, and pick the shape whose reading matches. Report bootstrap 90 % ranges, and test with known shapes, uneven ones and hollow shells. [`measure-crowns.py:520`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/vegetation/crown-lidar/measure-crowns.py#L520)

- Solves: Measured parameters look precise but describe the estimator, not the object.
- Check: Feed known shapes in; the fit must return them.

### Geometry validator that fails hard

A validator runs on hard sites and whole city tiles and fails on any of: overlapping walkable surfaces on one level, empty or dropped streets and junctions, lanes under 2.03 m (cars) or 2.59 m (bus), markings outside the road, inverted or self-crossing polygons, open kerbs round blocks, unwelded seams at mouths or 128 m tile borders, verge triangles more than 1 cm above paving, and a rebuild that differs. [`validate.rs:14`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/validate.rs#L14)

- Solves: Generated streets break in ways no screenshot review will find across a city.
- Check: Run it on the whole city; the total must be zero.

### Road edge offsets that never fold on tight bends

Use one shared normal per station for both edges, mitred with cos(half angle) clamped to at least 0.45. Then relax up to 160 times: every span edge must advance at least 2 % of its length, and both triangles of each quad must have positive area. Bad spans rotate their normals toward a common average while keeping the sideways component at least 1, so width never collapses. [`geom2d.rs:516`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/geom2d.rs#L516)

- Solves: Plain offsetting makes bow-ties and inverted quads inside sharp bends.
- Check: Signed area of every road triangle is positive.

### Ground streets follow the terrain; only structures get grade limits

Stations go every 4 m at most. Ground streets take terrain plus road lift with no grade clamp, so real 31 % city hills survive. Bridges, ramps and tunnels get 6 passes: each inner station becomes a 0.25/0.5/0.25 average clamped to the maximum grade from both neighbours, with ends pinned to the junction heights. [`heights.rs:622`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/heights.rs#L622)

- Solves: A global grade limit flattens real hills; no limit leaves steps at abutments and portals.
- Check: Print realised maximum grade per street and compare with the DEM and the limit.

### Crown, gutter and kerb numbers from a standards table

Carriageway cross slope 2 %, with the crown height computed on a half width capped at 4.5 m (at most 9 cm). Gutter pan 2 ft (0.61 m) at 8.33 % (5 cm deep). Kerb 6 in (0.15 m). Sidewalk cross slope 1.5 %. Corner radius 15 to 25 ft on minor streets. Kerb ramp at most 7.5 % by design, so its run is kerb height / slope, about 2 m, with width 4 ft. [`heights.rs:174`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/heights.rs#L174)

- Solves: Invented street sections look wrong and wide crowns make humps where side streets join.
- Check: A cross-section drawing of the mesh matches the table.

### A sag lifts a coarse ground triangle through the road

Terrain vertices held under the road datum still give a chord that rises above the road in a sag. Lower the cap by the rise of the datum chord taken one cell diagonal before and after the point. It adds nothing on a steady grade or a crest. [`lib.rs:1914`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/lib.rs#L1914)

- Solves: Grass pokes through asphalt at the bottom of dips although every vertex is below it.
- Check: Sample the terrain under road triangles, not only at terrain vertices.

### Unprojected street ends need a shared mitre

Where a street is split in two records with no junction, each half ended square to its own heading: a wedge of ground showed outside the bend and the halves overlapped inside. Match end points (5 cm grid) used by exactly two runs, and end both on the bisector when their half widths differ by under 0.5 m. [`seams.rs:172`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/seams.rs#L172)

- Solves: Map data splits ways at every tag change, so these wedges are everywhere.
- Check: Look for gaps at every degree-2 node.

### Roof form and roof boxes from lidar cells

From 0.5 m roof height cells: a stepped roof is an Otsu split between two levels at least 2.2 m apart with low spread inside each. A pitched roof is accepted only if a gable or hip model cuts squared error below 0.68 of a flat one; hip must beat gable by 8 %. Roof boxes are connected groups of 12 or more raised cells, each no more than about half the roof, keeping the 2 largest by area x rise. [`lidar_buildings.rs:655`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/lidar_buildings.rs#L655)

- Solves: Gives each building a believable roof without storing the point cloud.
- Check: Residual of model against cells; compare a sample with imagery.

### Moving origin now exists in code, with rules

Positions are f64 ECEF; a local frame is re-anchored when the eye passes 1,024 m (32-bit step 61 to 120 micrometres there). The change set carries old and new frames for history reprojection. The plan adds: noise and wind from content-local coordinates, and move TAA history, motion vectors, shadow caches, probes and physics together. It is in the planet path only; whether the street city uses it was not checked. [`mod.rs:150`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/planet/mod.rs#L150)

- Solves: Jitter far from the origin, and pops or swimming noise at the moment of a rebase.
- Check: Draw the same walk 6,000 km from the origin and at it; compare.

### Read OSM multipolygons and building parts correctly

Stitch member ways end to end into rings, reversing where needed, and fail on a gap rather than closing it. Put each hole in the smallest outer ring that holds it. When an outline has building:part children, emit the parts and not the outline. A part inherits outline tags, but its own height removes the inherited level count and the reverse. Allow 2.5 cm when a part only roughly shares the outline edge. [`osm_buildings.rs:328`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/osm_buildings.rs#L328)

- Solves: Filled courtyards, doubled solids and wrong wing heights.
- Check: No footprint has both an outline and its parts; holes remain open.

### Aerial image services can widen your box

Tiles requested with non-square pixels in degrees were widened north and south about their centre by the image service, so content sat up to 154 m from the recorded box. Request tiles with pixels square in degrees, register them against building footprints, and refuse tiles more than 4 m off. (Author's account; the code was not read.) [`CITY_DATA_PIPELINE.md:240`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/CITY_DATA_PIPELINE.md#L240)

- Solves: Colours and vegetation read from imagery land on the wrong building.
- Check: Overlay footprints on each tile and measure the offset.

### A whole-tile rebase is not exact for every float

The plan says subtracting a whole number of 128 m tiles is exact in f32 for every representable coordinate, so a rebase changes no position bits. That is not true in general: coordinates much smaller than the shift have finer spacing than the result can hold. It is exact only when the result is representable (for example when the value is between half and twice the shift). (Our own reasoning from the float format, not run.) [`PLANET-SCALE-PLAN.md:364`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/PLANET-SCALE-PLAN.md#L364)

- Solves: Physics determinism across client and server can break if this is trusted.
- Check: In a test, shift many random f32 positions and shift them back; compare bits.

### Crack-free terrain cells across LOD levels

Each cell is a 16 x 16 interval grid. On an edge that borders a coarser cell, every odd vertex is replaced by the midpoint of its two neighbours, computed in 3D and not in latitude, longitude or height. The cell tree is kept at most one level apart across edges, and a split is published only when the neighbours are ready. [`tile.rs:73`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-data/src/planet/tile.rs#L73)

- Solves: Cracks between levels of detail.
- Check: For all 16 combinations of coarse edges compare shared edge points.

### Building skirt down to the lowest ground round the wall

The bottom of a building is the lower of floor minus a minimum skirt and the lowest drawn surface along its outline minus an embed depth. A separate measure samples every 0.25 m of the outline, on the wall line and just outside, and reports any gap under a wall. [`grounding.rs:575`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/grounding.rs#L575)

- Solves: Buildings on slopes float on the downhill side.
- Check: Gap under every wall must be zero or less.

## What nobody has read

- native/eo-app/src/planet (surface_gpu, footways, residency, lighting_gpu, neighborhood_gpu, roof_gpu, etc.): budget; mostly renderer and pilot surveys; only the head of osm.rs was read
- eo-streetscape: mesh, network, section, access, blocks, cook, switchback, stairway, contract, paving_material, most of ingest and junction: budget; switchback and blocks/access (driveways, sidewalks) are the most promising left
- eo-street: plan.rs, mesh.rs (most), lib.rs (most), ground.rs body, driveway*, inlets, fillmore_geary, streetscape_adapter: budget
- scripts/world-data builders other than pavement and planet relief; eo-data standards and survey loaders: mostly table bakers
- Docs/PLANET-SCALE-PLAN.md and STREET-CREATOR-PLAN.md (large parts); crown-lidar report/plot half: plans, not code
