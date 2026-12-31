# Buildings by script

Walls, windows, bevels, levels of detail and checks for buildings and interiors that code builds. For real measures start
with [real places](../real-places.md), for one whole case see [a real monument](real-place-example.md), and for districts,
streaming and rooms behind glass see [cities and streets](cities-and-streets.md).

**How far to trust it.** Nearly all of it is **read**: seen in the source of
[Earth Online](https://github.com/duolahypercho/earthonline), a game that builds a city with code. We did not run it. Its
numbers are its choices, not laws or building codes. **Computed** marks our arithmetic and **idea** marks a rule that nobody
has tried.

## Decide first

| Question | Choice |
|---|---|
| Landmark or ordinary building? | A landmark gets cited measures and a test of its own. The rest share one builder |
| How close does the camera go? | It decides reveals, bevels and interiors |
| Seen from inside too? | If not, close the doors and make the glass opaque |
| Triangle budget | The source allows 60k outside and 40k inside for a hand-made hero, instances counted |
| Frame | Fix it once. The source: +X along the front, +Z out, Y up |

Short of time: grid walls, window depth, the file checks, then one render from the street. Leave bevels and ornament.

## Order of work

1. Measures in a file, each with its origin.
2. Envelope from the map footprint and height.
3. Walls and openings.
4. Trim: frames, sills, copings.
5. Bevels and shading.
6. UVs, materials, collision.
7. Levels of detail.
8. Checks, then export, then [checks on the file](geometry-checks.md).

## 1. Measures before code

- Each dimension is **cited** (source and quote), **inferred** (with the reasoning) or a **design choice**.
- A missing value stops the build. No fallback number in the code: an agent fills a gap with a number that looks measured.
- Derive what you can. The source does not type station depths: it works them out from mapped escalator runs at 30 degrees.
- **Keep one published value out** and use it only as a test on the result (there, a platform 16.46 m below the street).
  Search the build code for its key: only tests may read it.
- A measured height is a ceiling. The source lets nothing rise more than 0.6 m over the median laser height, takes fewer
  storeys if they do not fit at 2.6 m each, and reports how far a roof fell short of the style.

## 2. Envelope and ground

- Nothing passes the footprint's box plus 0.45 m, except awnings, canopies and signs (2.5 m).
- A band that runs all round a turned building grows that box by up to `p * (|cos h| + |sin h|)` on each side, for a
  projection `p` and heading `h` (computed).
- Refuse a file whose frame differs from the footprint by more than 5 cm.
- On a slope, take the ground at the foot of the door as the base. The measured floor rise **replaces** the style's floor
  band. Adding both lifts the floor twice and the door floats. **Check:** print sill height minus pavement height.
- A footprint with a notch: a rectangle can have all four corners inside and still cross the notch. Test its edges against
  the polygon too. **Check:** a U shape with a room across the gap.

## 3. Walls and openings without booleans

1. Along one wall, make a cut line at every opening edge, in length and in height.
2. Emit only the cells that are not in an opening, on the outer and the inner face.
3. Add a reveal face only where a solid cell meets an open one.
4. Merge double vertices at 0.1 mm.

No boolean can fail, and no hidden face is left. Cut lines run the whole wall, so cells share their corners. How two walls
meet at a corner needs its own code (idea).

Window places in the source, all in metres:

```text
usable   = length - 2 * pier
count    = max(1, round(usable / bay)) if usable > window_width else 0
centre_i = pier + usable * (i + 0.5) / count              # i = 0 .. count-1, from one end
pier = 0.9 (kept at each end)   bay = 2.3   window width = 1.05   sill = 0.8   head = 2.35
```

Computed: with these values the edge of the last window stays at least 0.9 m from the end. With other values, check it.

**Check:** a wall with 12 windows is one closed piece with 12 holes through it, and its volume is the wall minus 12 boxes
(computed). A door down to the floor is a notch, not a hole. The script in [geometry checks](geometry-checks.md) takes
`--pieces`, `--holes` and `--volume`.

## 4. Windows and trim

Depth and a drip line are what make a window read as a window.

| Part | Value, metres |
|---|---|
| Reveal in the near model | at least 0.28, never more than wall thickness minus 0.02 |
| Meeting rail | at 0.54 of the height, only if height ≥ 1.25 and width ≥ 0.65 |
| Glass | 0.012 thick, at half the frame depth |
| Casing | 0.095 wide, 0.048 proud of the wall |
| Sill | 0.055 further out than the casing, with a drip 0.032 below |
| Coping on top of a wall | chamfer 0.02, drip 0.03, fall 0.025 |

**Check:** render with and without the reveal, with a low sun.

## 5. Bevels and shading

**Bevelling every box cuts grooves.** Walls built from boxes then show grooves 2 to 4 cm wide with a pale line at each
joint. Bevel only **free** edges. For each edge, probe the three quarters around it 0.01 m out. If another box touches the
edge there along more than 0.04 m, do not cut it. Glass panes do not count as neighbours.

| Rule | Value |
|---|---|
| Which boxes get a small bevel | smallest side ≥ 0.22 m and largest ≥ 0.80 m |
| Never | mullions, rails, frames, doors, windows, glass |
| Width | `clamp(0.08 * smallest_side, 0.018, 0.036)` m |
| Upper limit, in another builder of the source | 0.45 of the smallest side |
| Which edges | face angle 30 degrees or more |
| Mark sharp | above 25 degrees, after the bevel |

- On a square corner the faces of a bevel with `s` segments meet at `90 / (s + 1)` degrees (computed): 45 for one segment,
  30 for two. A sharp limit of 25 keeps both hard. A limit of 35, as in
  [modelling engines](modelling-engines-for-agents.md), smooths a two-segment bevel into a round edge. Choose which you want.
- Do not repair normals on open shells by ray length alone. The source found thin chamfers and slats flipped that way, and
  excludes them. Render with back faces in red after any such pass.
- **Check:** two boxes that touch: the shared edge stays sharp.

## 6. Levels of detail by kind of part

Reducing triangles destroys window grids. Give each part a **kind** and drop whole kinds instead.

| Level | From | What it keeps |
|---|---|---|
| 0 | 0 m | everything |
| 1 | 65 m | drops mullions, transoms, dentils, jambs |
| 2 | 170 m | also drops frames and sills |
| 3 | 470 m | the footprint pushed up, a painted window wall, and only what draws the skyline: bays, roof crown, penthouse, chimney, cornice, roof, bulkhead |

Merge the bands of each storey along one edge. Give every part its kind when you create it: it cannot be guessed later
(idea). For the switch without a pop, see [cities and streets](cities-and-streets.md). **Check:** a picture at each distance,
and compare the outlines.

## 7. UVs, glass, collision

- Before you join meshes, give every active UV layer the same name. Otherwise the join keeps separate layers and UVs
  vanish. **Check:** one UV layer and no all-zero UVs.
- Signs and screens: compare width over height of the quad (metres) and of its texture tile (pixels). Fail above 0.5 %
  difference. Keep both sizes in one table.
- An outside-only model must not show a hollow box: close door openings with a panel 0.2 m inside, and swap see-through
  panes for opaque ones with the same tint.
- Collision is a separate list of boxes. A shop front is four pieces that leave the door gap free (door width plus 0.03 m).
  A box turned by `h` has half width `w/2 * |cos h| + d/2 * |sin h|` in world axes. **Check:** walk a capsule through each door.
- Door levels, front steps and shop fronts on a slope: [stairs and shop fronts](stairs-and-shop-fronts.md).

## 8. Checks before the export

Each gate stops the build. Keep one broken input per gate that must fail.

| Gate | Rule in the source | Try it with |
|---|---|---|
| Faces that will flicker | among faces that look up (`normal.z ≥ 0.96`, flat within 2 mm): two materials under 2.2 mm apart in height that overlap more than 15 x 15 mm | a plate 1 mm over a floor |
| Stray vertex | any vertex over 50 m outside the plan, or outside the expected heights (-2 to +12 m in one station) | one vertex with two axes swapped |
| Interior inside its building | every vertex inside the footprint. Outside fails; within 0.24 m of the edge warns (0.34 m wall less 0.1) | a shelf pushed 0.3 m out |
| Nothing blocks the way | oriented boxes with a height range. No furniture on ramps or landings, or over a lift door | a bench on a landing |
| Room over heads | suspended items ≥ 2.70 m, shop signs ≥ 3.05 m, platform signs ≥ 2.62 m | lower one sign |
| Room for characters | at least 0.35 m on the floor around each point where a character stands to use something | move a shelf there |

- For the flicker test, turn the faces into the building's own axes first, or a building at 45 degrees gives false
  overlaps. If you group by height in 3 mm bands, compare neighbouring bands too (idea).
- A single vertex 1.7 km under the ground, from swapped axes, stretched the far shadow map of the whole scene (read).
- Ramps count as 10 slices with 2.55 m of headroom, and stair and lift mouths keep 2.5 m of landing. Curved parts stand off
  their ideal section: pad clearances by 0.1 m in plan and 0.25 m in height.

## 9. A landmark in code, with a test

Turn "looks like it" into numbers that run after each edit. The test of one landmark in the source asserts:

| Assertion | Limit |
|---|---|
| Corners against the map footprint | 0.25 m |
| Heights against cited values | 0.05 to 0.1 m |
| Bay count against the surveyed pitch | within 1 |
| Length of every normal | within 0.001 of 1 |
| Triangles | under 150,000 |
| Feature turned off | the plain box comes back |

The held-out value of step 1 belongs here. **Check the test:** move one height by 0.3 m. It must fail.

## When it looks wrong

| You see | Cause | Fix |
|---|---|---|
| Grooves and pale lines at wall joints | every box bevelled | bevel free edges only |
| Diagonal creases on chamfers | smoothing across them | lower the sharp angle |
| Windows look painted on | no reveal, no sill | depth, then a drip |
| Door floats over the pavement | floor rise added twice, or wrong ground | ground at the door, replace the band |
| Flickering patch on a floor | two faces almost in one plane | the flicker gate |
| Coarse, stretched far shadows | one stray vertex | compare the mesh box with the expected box |
| Texture gone after a join | UV layers named differently | one name before the join |
| Furniture shows through the facade | no containment test | test every vertex |
| Far building loses its windows | reduced by triangle count | drop by kind |

## Not done

- None of this was built or run by us. Unreal, Unity and Godot import of such a building was not checked.
- The source's grammar of styles is partly under the Unreal Engine licence: we took no code and no grammar.
- Lighting baked to vertices and textures made from baked maps are left to other guides.

[Sources, one by one](../sources/README.md)
