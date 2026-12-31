# Bevels, unwraps and files for 3D printing

For an agent that makes hard-surface parts with its own mesh code: a bevel that does not cross itself, UVs without folds,
and a file that prints at the right size. Checks on any mesh are in [geometry checks](geometry-checks.md).
Bevels on buildings are in [buildings by script](buildings-by-script.md). Reduced and
remeshed models are in [light meshes](light-meshes-from-heavy-ones.md).

**How far to trust it.** Unless marked, a line is **read**: seen in the source of
[Sculta](https://github.com/wrong-nebula/sculta) (MIT), not run by us. Its numbers are its choices, not laws. **Computed** is
our own arithmetic. **Idea** is ours and nobody has tried it.

## Decide first

| Question | Choice |
|---|---|
| What does "bevel width" mean? | chord, slide along the face, depth or percent (step 1) |
| Too wide: shrink or refuse? | shrink all edges together and report it, or return an error |
| Textures: tiling or own atlas? | tiling: box projection. Atlas: unwrap |
| Will it be printed? | then fix unit, printer, nozzle, material and which way up |

**Short of time:** one width clamped for all edges, the closed and self-crossing checks, box projection, the unit check.

## 1. Choose the edges and say what width means

Select edges by meaning (top rim, vertical, sharp), never by number. Groups chosen by face normal have gaps: in Sculta `top`
and `bottom` need `|normal z| > 0.7` and `sides` needs `|normal z| < 0.3`. A face tilted between about 17 and 44 degrees from
vertical is in none of them (computed).
**Check:** `sides` on a 30 degree cone is empty, and says so.

`d` is the distance the edge of a face slides, measured in that face at right angles to the old edge. `alpha` is the angle
between the two face normals (0 = flat, 90 on a cube).

```text
chord width w of the chamfer:        d = w / (2 * cos(alpha / 2))
depth from old edge to the chamfer:  d = depth / sin(alpha / 2)
percent:                             a fraction of each leg the corner slides along
slide along a neighbour edge (rail): length = d / sin(theta)      # theta: angle between bevelled edge and rail
```

Computed: `d = 1` gives a chord of 1.93 at 30 degrees, 1.41 at 90 and 0.52 at 150. So one "width" looks very different from
edge to edge. Treat angles near 0 or 180 as errors, and refuse a rail with `sin(theta) <= 1e-4`.

**Profile.** One number can cover the shapes: `x^r + y^r = 1` with `r = -2 ln2 / ln(shape)`, `0 < shape < 1`. A shape of
0.25 is a straight chamfer and 0.5 a circle arc (computed). Space the points by arc length.

## 2. Find the safe width

Each new corner moves in a straight line as the bevel grows: `p(t) = p0 + rate * t`, where `t` is the bevel amount.

```text
for each edge u -> v of each old face:
    e        = unit vector from corner u to corner v, at t = 0
    length   = distance from u to v, at t = 0
    approach = dot(rate_u, e) - dot(rate_v, e)        # length lost per unit of t
    if approach > 0:  t_edge = length / approach
contact = smallest t_edge
applied = min(wanted, contact * (1 - margin))         # margin: small, e.g. 0.01 (idea)
```

Apply `applied` to **all** selected edges together. Clamping edge by edge gives uneven widths. Report the applied value.
Computed: a 2 x 2 square inset on all four sides gives `contact = 1`, half its side, as it should.

**This limit is not enough on a concave face.** It sees only corners joined by an edge. Computed: a 10 x 4 plate with a
V notch 2 wide at the top, whose tip is 0.4 above the bottom edge, inset on all sides: the edge limit is 2.0, but the outline
first crosses itself at 0.08. So test for self crossing (step 3) even when nothing was clamped. Sculta runs that test only
when it clamped; we did not try whether its flip check catches such a case.

## 3. Build, then refuse a broken result

1. Bevel a copy.
2. No face triangle may flip or collapse (compare each normal with its old one).
3. A closed input must give a closed output with no edge of more than two faces.
4. A clean input must not now cross itself. See [geometry checks](geometry-checks.md), which also says what such tests skip.
5. On failure return an error that names a point and advises: smaller width, fewer edges, or bevel before fine detail.
   Never hand on a torn solid: the next boolean then fails with a misleading message.

**Checks.**

- Ask for a huge width on one box edge: the applied value is just under contact and the box stays closed.
- Bevel a gear three times with growing width: each run gives a closed mesh or an error.
- Count triangles for a box with `s` segments: `12 + 16 s` for its 4 vertical edges, `12 + 24 s + 8 s²` for all 12. The
  second formula assumes `s²` triangles in each corner patch (computed); another tool may build corners differently.
- Count again **in the exported file**, not in memory. A difference shows lost faces or a silent fallback.

**Silent fallbacks to catch** (Sculta): on some edge selections a failed non-circular profile falls through to a path with
no profile, and a width of 1e-7 or less returns the input as a success. Compare the cross-sections at shape 0.8 and 0.5.

## 4. UVs

UVs place a texture on the mesh. A chart (island) is one connected flat patch of them.

### Keep old UVs through a bevel

For each source face fit `uv = c0 + cx*x + cy*y` by least squares, with `x, y` in the face plane. Sample every new point from
**one** donor face. Never average UVs across a seam: it smears the texture over the new faces. Two faces are continuous only
if both shared endpoints agree within 0.0001. At a seam corner take the donor with the largest UV area.
**Check:** bevel a box whose faces are separate charts and look at a checker texture.

### Box projection, for tiling materials

Take each face's main normal axis (Newell's method) and project along it. Choose the sign of U so that text is never
mirrored seen from outside, with Z up (the four walls also computed):

| Face | U | V |
|---|---|---|
| +X | y | z |
| -X | -y | z |
| +Y | -x | z |
| -Y | x | z |
| top | x | y |
| bottom | -x | y |

V is Z on all walls, so brick courses line up. **Trap:** if each face is then stretched into an atlas rectangle by its own
box, texel density (texture pixels per metre) differs from face to face. **Check:** a text texture on all four walls.

### Exact unroll, when you know the surface

Tag faces with their true surface as you create them.

```text
cylinder: u = r * angle,  v = height
cone:     polar map, radius = slant distance to the apex,  angle = sin(half_angle) * turn
```

Keep a partial arc as one chart. With any folded triangle, use the solver instead.

### A solved chart: accept it only if it is better

LSCM is a common solver that keeps angles. It needs two pinned points and can fold on bad input.

1. First project the chart flat along its mean normal. This is the baseline.
2. For a curved chart, pin the two boundary points farthest apart (about 48 samples). Keep their flat positions unless
   that gap is under 25 % of the gap in 3D. Start the solve from the flat result.
3. Take the solve only if it has fewer folded triangles, or no folds and no more stretch.
4. **Folded still?** Find two faces far apart, give each face to the nearer one, split into connected parts and solve again.
   A step costs `centroid_distance * (1 + 2 * (1 - n1·n2))`, so cuts follow creases. A single face laid on a circle by arc
   length (no arc under 2 %) ends the recursion.
5. **Uneven density?** Only if there are no folds, at most 8,000 triangles and a density spread over 0.08: run 5 passes of
   as-rigid-as-possible relaxation (keeps each triangle near its true shape) with damping 0.65, stopping at any flip. Keep it
   only if spread falls below 0.95 of before and stretch rises by 0.004 at most.

**Check:** unwrap slivers, a sphere cap and a torus with no seams set: no negative UV area, and no chart worse than flat
projection. Spread and stretch are defined in [geometry checks](geometry-checks.md).

### Charts and packing

- One long strip sets the scale for the whole atlas. Cut a chart longer than `sqrt(total_area) * k` (`k`: your choice) into
  `ceil(long / limit)` bands.
- L and ring shapes pack badly. Try straight cuts in 4 directions at 7 places, solve only the best 3, and keep a cut only
  if the packed rectangles shrink by a set ratio and nothing folds.
- **Check:** compare used atlas area with and without each step, on a long thin tube and an L plate.

## 5. Files for 3D printing

### Keep clearance and printer correction as two numbers

Clearance is designed: the gap you want. Correction is measured: how much smaller this printer makes a bore.

```text
D_cut = D_shaft + 2 * c_radial + u
# D_cut: diameter of the cutter; c_radial: gap on each side; u: measured undersize of a bore's diameter. All in mm.
```

Store `u` by printer, nozzle, material and bore direction: vertical if `|axis z| >= 0.996`, horizontal if `<= 0.087`, and angled
(a third entry) between them. A missing entry is reported as missing, never borrowed from another direction. **Check:** ask for
a horizontal bore when only vertical data exists. The answer must be "missing".

### A round hole made of N flats is too small

The corners lie on the radius, so the flats sit inside it. Across the flats the hole is `D * cos(pi / N)`.

```text
clear diameter = D_cut * cos(pi / N)
N for an allowed sag tol on radius R:   N = ceil( pi / acos(1 - tol / R) )
```

Computed: a 5 mm hole with 32 sides is 4.976 mm clear, a 10 mm one 9.952. Divide by `cos(pi / N)` to make up for it (idea),
unless `u` was measured on holes with the same `N` and so already contains the loss. Record `N` with the measurement.

### Refine facets at export only

Slicers print the facets they get, but the working mesh can stay light. On tagged curved faces, split edges, with new points on
the true surface, until the gap to it is at most `max(0.01 mm, longest side of the whole part's box * 0.0001)` (0.75 of that on
spheres and tori), with at most 12 rounds and 500,000 triangles. Split a shared edge once so the mesh stays closed, pin a split
that would fold, and write the original if refinement adds a self crossing. Computed: a cylinder 40 mm across needs 100 sides
for 0.01 mm; 24 sides are 0.17 mm off. **Check:** export it, count facets and test that the file is closed.

### Two colours must not open the part

Sculta's print exporter writes each material of a part as its own 3MF object. A closed part with two colours becomes two
**open** meshes, and slot numbers over the printer's count wrap round silently (`slot % slots`). Keep one closed mesh and put
the material on each triangle. **Check:** open a two-colour cube: every object has no boundary edge, and the number of
materials fits the printer.

### Units

| Format | Unit |
|---|---|
| 3MF, STEP | declared in the file, coordinates unchanged |
| glTF | metres |
| OBJ, STL, PLY, OFF | none: the reader guesses |

Metres written to STL arrive 1000 times too small. Pass the unit; read the **file's** box in mm. A guess by size (Sculta:
largest side 2.0 or more is mm, less is metres) misreads a 1.5 mm part and a 3 m model. On STEP **import**, take the unit of the
geometry's context, not the first one in the file (idea: Sculta takes the first), then measure a known side. Use a part only if
the importer reports no skipped faces and no open solids.

## When it looks wrong

| You see | Cause | Do this |
|---|---|---|
| Spikes or crossed faces after a bevel | width past contact, or a notch | steps 2 and 3 |
| Smeared texture on the new faces | UVs averaged across a seam | one donor face |
| Shaft does not fit | flats, or one "tolerance" for all | two numbers and `cos(pi / N)` |
| Part is tiny in the slicer | STL in metres | state the unit |

## Not done

We built and printed nothing. No slicer or engine read a file made this way. Wall thickness and required holes are in
[geometry checks](geometry-checks.md). Print orientation and screw hole sizes are not covered.

[Sources, one by one](../sources/README.md)
