# Streets on real terrain

From latitude and longitude to kerbs, junctions and ground at real size. For streaming and traffic see
[An open world city](cities-and-streets.md), for a new road over open ground
[rivers, roads and boats](rivers-roads-and-boats.md). One building or square starts at [Model a real place](../real-places.md).

**How far to trust it.** We built and ran none of this. It was all **read** in one project,
[Earth Online](https://github.com/duolahypercho/earthonline), which mixes Apache-2.0 code with parts under the Unreal Engine
licence: take the method and write your own code. Its values are choices, not laws. **Reported** means its author measured
it; **computed** means we did the arithmetic.

## Decide first

| Question | Why |
|---|---|
| Which projection, frame and vertical datum? | Every layer shares them; a later change moves everything |
| Flat town or steep hills? | Hills need the walk clamp, walls and building skirts |
| Which section: gutter, kerb, walk? | The table below is in US sizes. Use local ones |
| Lidar, or only a height grid? | Without a point cloud, skip step 7 |

Short of time: steps 1 and 2, one ground height function (step 5), mouths without height steps (step 4), and the checks.

## 1. Latitude and longitude to metres

Do not use one constant for a degree. The source uses 110,574 m per degree of latitude, which is the value at the equator, and
111,320 x cos(lat) for longitude. Its own plan notes this.

At 37.8 degrees real lengths are 0.38 % longer than that north-south and 0.13 % east-west; at 52.4 degrees, 0.63 % and 0.21 %
(computed; the source agrees).

Use a transverse Mercator projection (UTM) from a tested library. For a small local frame, this is enough:

```text
a  = 6378137            equator radius, m (WGS84)
e2 = 0.00669437999      eccentricity squared
p0 = latitude of the origin, l0 = its longitude, in radians
w  = sqrt(1 - e2 * sin(p0)^2)
north_m = (lat - p0) * a * (1 - e2) / w^3       lat, lon in radians
east_m  = (lon - l0) * a * cos(p0) / w
```

- This is the textbook ellipsoid, not the source. At 37.8 degrees, 5 km north of the origin, a 5 km east-west distance
  comes out about 3 m too long (computed).
- **Lidar in Web Mercator is not in metres.** The public EPT copy of the US lidar (USGS 3DEP) is in EPSG:3857. Plan distances are
  stretched by 1 / cos(latitude), 1.27 at 37.8 degrees, and heights are metres (NAVD88). Unproject every point first. To ask for
  a box of H ground metres, ask for H / cos(lat) Mercator units.
- Aerial image services can widen your box when pixels are not square in degrees (up to 154 m off, reported). Ask for square
  pixels, lay building footprints over each tile, and refuse tiles more than 4 m off.
- **Check:** measure a long known distance (a bridge span, a long straight street) against the survey, in both directions.

## 2. Repair the elevation before anyone reads it

A "bare earth" lidar model can keep a large roof as ground. In the source, a convention centre roof stood 5 to 9 m above the
streets and drew as an earth mound with banks running 25 m into them.

1. Compare the height inside large footprints with the street height round them. Flag steps of several metres.
2. Refill the flagged cells smoothly from the cells round the block (harmonic fill: each cell the mean of its neighbours).
3. Write the fix **into the grid**, before terrain, collision, streets and planting read it.
4. Keep old and new heights in a table. Refuse the whole table if grid version, frame or any old height differs by over 1 cm.

## 3. Layout in 2D

**Map data.** Join the member ways of an OpenStreetMap multipolygon into rings and fail on a gap; do not close it. Put each hole
in the smallest outer ring that holds it. Where a building has `building:part` children, make the parts, not the outline.

**Road edges.** A plain offset makes bow ties inside tight bends.

- One shared normal per station for both edges, mitred by the cosine of half the turn, clamped to at least 0.45.
- Then relax, up to 160 rounds: each edge span advances at least 2 % of its length and both triangles of each quad keep positive
  area. Turn bad normals towards a common average, keeping the sideways part at least 1, so the width never collapses.
- Where the map splits a street with no junction, the two halves leave a wedge outside the bend. Match end points (5 cm grid) used
  by exactly two runs. If the half widths differ by under 0.5 m, end both on the bisector.

**Section** (US sizes):

| Part | Value |
|---|---|
| Carriageway cross slope | 2 %; crown height counted on at most 4.5 m of half width, so at most 9 cm |
| Gutter pan | 0.61 m at 8.33 % (5 cm deep) |
| Kerb | 0.15 m |
| Walk cross slope | 1.5 % |
| Corner radius, minor streets | 4.6 to 7.6 m |
| Kerb ramp | at most 7.5 %, so about 2 m long for this kerb; 1.2 m wide |

A parking layer that narrowed the footways under the 2.29 m of the source's tree rule made it refuse 210 surveyed trees
(reported). Count refused survey objects by cause.

## 4. Junctions

**How far to cut each street back.** For each pair of neighbouring legs, intersect their outer kerb lines, then go further back:

```text
t = r / tan(angle / 2)      r: corner radius, m; angle: between the two legs; t: fillet tangent, m
if angle < 60 degrees:  r = max(r * (angle / 60)^2, 2 * kerb_height)
```

| Limit on the cut | Usual | Acute fork |
|---|---|---|
| Widest half width, times | 2.2, plus the largest radius | 5, plus twice the largest radius |
| Lane widths | 8 | 18 |
| Share of the street's length, at each end | 42 % | 45 % |

Two acute ends at 45 % leave only 10 % of a street: flag any left under 15 %.

**Corner.** A circular arc alone turns inside out on skewed or short legs, so keep a fallback chain.

1. Intersect the two kerb tangent lines of the neighbouring mouths (the lines where the streets were cut).
2. Accept the point only if it lies behind both mouths and each tangent length is from 0.05 m to 2.5 chords.
3. Then `radius = min(shorter_tangent * tan(angle / 2), 1.5 * rule_radius)`, drawn with 6 segments.
4. If not, a quadratic Bezier with that point as control. For nearly opposite legs, a cubic Hermite with handles 0.45 x chord.

**Height inside the junction.** For each point, project it on every leg's mouth segment and evaluate that leg's own section
(crown, gutter) there. Blend by inverse distance squared, with one weak anchor at the centre:

```text
z = (sum(z_i / d_i^2) + wc * zc) / (sum(1 / d_i^2) + wc)
d_i: distance to mouth i, m; z_i: height of that section there; on a mouth (d_i = 0) return z_i exactly
dc: distance to the centre, m; zc: terrain height at the centre
wc = 0.45 / (min(dc^2, 16) + 2)      on bridges and decks: 0.35 / (dc^2 + 2)
```

**Check:** corner lines never cross themselves or a mouth, with no kink at the ends. No two junction polygons overlap. Across
every mouth the heights differ by under 1 mm.

## 5. Heights

- A station every 4 m at most. **Ground streets take terrain plus road lift with no grade limit**, so real 31 % hills survive.
- Only bridges, ramps and tunnels get a limit: 6 passes, each inner station becomes a 0.25 / 0.5 / 0.25 average, clamped to the
  maximum grade from both neighbours, with the ends pinned to the junction heights.
- **Walk on a side slope.** Start from the terrain at the point. Clamp it to the terrain at the nearest kerb point, plus or minus
  distance x 8.33 %. Fade the clamp out by smoothstep from 80 to 100 % of a fixed search radius. The result depends only on the
  point, so neighbouring tiles agree. What is left over becomes a retaining wall. This clamp is far looser than the 1.5 % of the
  section table: measure which one you got.
- **Side by side carriageways** that each follow their own centreline stood up to 0.6 m apart. Rank streets. Where a lesser road
  overlaps a busier one within 35 degrees of heading, clip it to 2 cm inside, and match edges within 0.75 m. Move its height at
  most 1 m, fading over 24 m along the road. Drop clipped pieces narrower than a vehicle.
- **One function gives the ground height** to streets, ground cover, building seats, props and collision: paving, else street
  ground, else coarse terrain. In the source, streets used terrain + 0.45 m and open ground + 0.11 m, so every walk stood 0.49 m
  above the land beside it. Its single rule is still an option there, not the default.
- **Buildings:** the bottom is the lower of (floor minus a minimum skirt) and (lowest drawn surface along the outline minus an
  embed depth). Sample every 0.25 m, on the wall line and just outside: no gap under any wall.

## 6. Ground under the street, and the triangles

**Do not dig a coarse grid to make room.** The source lowered its 8 m terrain to the lowest street in reach and reports 93 % of
paving then floating over 3 m above the drawn ground, and 4,455 of 10,521 junctions over a hole deeper than 1 m.

- Make a 2 m ground lattice per street tile. Leave it undug away from streets, hold it 0.05 m under the paved corridor only, and
  snap it to the paving edge. Elsewhere draw the coarse terrain.
- **Sags:** vertices below the road can still give a chord above it. Our reading of the fix: take the road height one cell
  diagonal before and after; if their mean is above the height here, lower the cap by that much. Grades and crests add nothing.

**Repair the triangulation.** Ear clipping drops boundary points on a straight edge (mouths, tile borders, kerb seams). On a
crowned road that opens cracks.

1. After triangulating, find ring vertices that no triangle uses and split the edge through them (at most 3 passes).
2. Split any unshared edge with a vertex within 2.5 mm, but never an edge that lies on a tile or sub-cell border.

## 7. Trees and roofs from lidar

**One crown** (on foliage height in 0.5 m cells, a 32 m window round a listed tree):

1. Smooth, and take maxima at least 3 m high and more than 1.5 m apart. Flood downhill from each.
2. Merge two basins when the saddle is at least 0.80 of the lower peak and the peaks are within max(2.5, 0.3 x height + 1) m.
3. Drop cells under 25 % of crown height. Ignore returns under 2.2 m.

**Reject by rule, not by eye.** The shape of 0.5 m voxel neighbourhoods marks wires (thin lines) and hard points (flat, single
returns). Reject a crown with over 5 % hard points, over 4 % wire, over 10 % over a building footprint, under 10 % split returns
(leaves split a pulse), under 120 points, plan elongation over 2.2, or over 15 % of its rim touching a neighbour.
Height must also fit the trunk diameter. No trunk may stand in a road, water, building or rail mask.

**Roofs** (from 0.5 m height cells):

- Stepped: two levels at least 2.2 m apart, each with little spread (Otsu's threshold).
- Pitched: accept a gable or hip model only if its squared error is under 0.68 of a flat roof's. Hip must beat gable by 8 %.
- Roof boxes: groups of 12 or more raised cells, none over about half the roof. Keep the 2 largest by area x rise.

## 8. Checks on the whole map

Screenshots miss these. Script them, and plant a fault (a doubled slab) to see the script fail.

| Fail on | Limit |
|---|---|
| Walkable surfaces overlapping on one level; streets or junctions empty or dropped | none |
| Lane width | under 2.03 m for cars, 2.59 m for buses |
| Markings outside the road; polygons inverted or self-crossing; open kerbs round a block | none |
| Unwelded mouths or tile borders | none |
| Ground above paving, sampled under the triangles and not only at vertices | over 1 cm |
| Unused ring vertex; vertex a few mm inside another edge; road triangle of negative area | none |
| A second build that differs | none |

The source's validator wants zero. Its city-wide gate is not there yet: it counts per km2 of paving and only lets limits go down.
It reports stacked paving at 8,255 against a limit of 2,400, and ground poking through at 8,148 against 330. A rewritten junction
generator cut both by far, but its tilted walk rose from 3,160 to 82,454 m2 (reported). Compare old and new count by count.

[Sources, one by one](../sources/README.md)
