# duolahypercho/earthonline: facades, stairs and shop fronts

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Rules and numbers are reusable as facts; write own code.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 (root LICENSE); kit notes part of the style grammar (native/eo-kit/src/grammar) is under the Unreal Engine licence |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 384 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Standards rows"]
  n1["Frontage typology"]
  n2["Floor levels"]
  n3["Frontage planner"]
  n4["Stoop solver"]
  n5["Shop entry and drive"]
  n6["Shop ground floor"]
  n7["Wall paint"]
  n8["Far facade"]
  n9["Facade clutter"]
  n10["Public stairway"]
  n11["Elevation grammar"]
  n12["Bents and walls"]
  n0 -->|configures| n3
  n11 -->|feeds| n6
  n3 -->|configures| n11
  n1 -->|feeds| n3
  n3 -->|calls| n2
  n3 -->|calls| n4
  n3 -->|calls| n5
  n0 -->|configures| n10
  n6 -->|feeds| n9
  n7 -->|feeds| n8
  n6 -->|feeds| n8
  n0 -->|configures| n9
  n0 -->|configures| n12
```

- **Standards rows**: cited sizes; missing row holds the element (`scripts/world-data/sources/california-street-standards.json`)
- **Frontage typology**: first matching rule picks the building type (`native/eo-frontage/src/typology.rs`)
- **Floor levels**: floor rise, sills, whole risers (`native/eo-frontage/src/levels.rs`)
- **Frontage planner**: orders drives, stairs, yards, walls, base (`native/eo-frontage/src/planner.rs`)
- **Stoop solver**: stair, landing, guards at a door (`native/eo-frontage/src/stair.rs`)
- **Shop entry and drive**: recess floor, ramp, driveway (`native/eo-frontage/src/entry.rs`)
- **Shop ground floor**: tenancies, doors, fascia, awnings, piers (`native/eo-kit/src/shop_ground.rs`)
- **Wall paint**: primer, palettes, chroma cap (`native/eo-kit/src/wall_paint.rs`)
- **Far facade**: summary of the spec for the far shader (`native/eo-kit/src/far_facade.rs`)
- **Facade clutter**: fire escapes, signs, meters, roof items (`native/eo-kit/src/clutter.rs`)
- **Public stairway**: flights and rails along a hill path (`native/eo-streetscape/src/stairway.rs`)
- **Elevation grammar**: edge role, bays, openings, trim (`native/eo-kit/src/elevation.rs`)
- **Bents and walls**: columns in legal street space, retaining walls (`native/eo-structures/src/bents.rs`)

## What we took from it

### A stair size table that a builder can read

Public stair (California code, as the source cites it): riser 0.102-0.178 m, tread at least 0.279 m, at most 3.658 m of rise per flight, landing 1.219 m (or the stair width if that is less). One- or two-unit house: riser up to 0.197 m, tread from 0.254 m, width 0.914 m, riser variation up to 9.5 mm. Handrail 0.864-0.965 m above the nosings (house: only where a flight has 4 or more risers), grip 32-51 mm, level end 0.305 m. Guard where the drop passes 0.762 m within 0.914 m of the edge: 1.067 m high, openings under a 0.102 m sphere. [`california-street-standards.json:3694`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/world-data/sources/california-street-standards.json#L3694)

- Solves: Scripted stairs get guessed riser and rail sizes.
- Check: Assert every generated flight against the table.

### Solve a stoop: fixed floor, whole risers, foot moves, iterate

The door's floor height is never moved. n = ceil(rise / max riser); flights = ceil(n / floor(max flight rise / (rise / n))) with the risers shared as evenly as possible; depth = landing + sum((k-1) * tread) + landings between flights. The foot of the stair lands on new ground, which changes the rise, so the solver repeats up to 6 times until the foot height stops moving. If a limit breaks, it returns a named refusal. [`stair.rs:276`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-frontage/src/stair.rs#L276)

- Solves: A stair sized from the ground at the door floats or sinks where it actually lands on a slope.
- Check: Foot height equals ground under the foot; top equals the sill; every riser equal and in range.

### Shop front recipe with sizes

Per shop front, drawn once per seed: stall riser 0.48-0.62 m, fascia zone 0.46-0.78 m (tall storey 3.1 m or more takes the upper half, a lower one 0.46), transom 0.34-0.46 m only if glazing is at least 2.05 m, mullion spacing 1.15-1.9 m, glass set back 0.18 m in a 0.24 m reveal, frame 0.09 x 0.12 m, piers 0.30-0.44 m wide and 0.09-0.14 m proud, cornice 0.2-0.3 m high and 0.14-0.22 m proud, door recess 0.56-0.9 m, one shop every 6.2-9.4 m. [`shop_ground.rs:62`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L62)

- Solves: A generated ground floor reads as a window grid without these parts.
- Check: Street view: each shop has riser, glass, fascia, piers and a door.

### Paint every wall through a neutral primer

Symptom: one cream colour owns the whole city whatever paint is picked. Cause: each painted finish had a warm base colour that multiplied every paint. Fix: draw painted finishes on a near white primer (sRGB 242,242,241) by scaling the material by primer / own colour, keep its maps, and write tint = target / primer. [`wall_paint.rs:63`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/wall_paint.rs#L63)

- Solves: Tints over a coloured base cannot reach whites, navy or teal.
- Check: Render one white and one navy wall on two finishes and compare colours.

### Columns under a viaduct: probe the street for legal room

Slide bents along the deck in 0.5 m steps and probe across it every 0.25 m. Rank column sites: off paving, then street median, then parking lane or the sidewalk furniture zone (past the kerb top, short of throughway and frontage). Never in a travel or bike lane, junction, crosswalk or walking zone. Else use a straddle bent with columns both sides. [`bents.rs:322`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-structures/src/bents.rs#L322)

- Solves: Evenly spaced bridge piers land in the middle of roads.
- Check: For each column, look up what its footprint stands on.

### Facade grammar: edge role, then bays, then openings per storey

A spec is found per wall: by edge number, else by role (front, side, rear), else front for a second front, else default; a front with none gets punched windows, any other wall is blind. Bays: take end piers (0.6 m) off the length, count = max(1, floor(rest / 3.6)), or an explicit list of widths that is scaled down only if too long and otherwise aligned start, centre or end. Window type resolves bay+storey, then storey, then bay, then ground, then default. [`elevation.rs:799`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/elevation.rs#L799)

- Solves: One small data spec covers every footprint without per-building code.
- Check: Feed walls of 2, 4 and 30 m: no opening outside the wall, short walls stay plain.

### Stair placement ladder when the setback is short

Try in order: straight out from the door, using the door recess for the landing; split, with the top risers inside a deep recess; parallel to the facade inside the setback, either side that is clear; otherwise refuse (no stair over the public walk without a decision). Each candidate is tested against other doors and stairs on the same front. Stair width = max(door width, code minimum) and if that is over a set share of the lot width it is refused. [`stair.rs:201`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-frontage/src/stair.rs#L201)

- Solves: Houses close to the walk have no room for a straight stair.
- Check: Give a 1 m setback and a 1.5 m rise: the result must be parallel or refused, not across the walk.

### Stair foot on a cross slope

Read the ground at both ends of the bottom riser. If the difference is at most the allowed cross slope times the width (1:12), the bottom riser follows the ground. Else put a level pad at the higher end; if its exposed face is over one max riser, split it into ceil(face / riser) steps. [`stair.rs:245`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-frontage/src/stair.rs#L245)

- Solves: A level bottom step on a sloping pavement leaves a gap or buries one end.
- Check: Stair on a 10 % cross slope: no gap under either end.

### Guards come from a drop test along each open side

Sample each open edge of landings and flights. Drop = walking height minus the lower of the ground at the edge and at 0.914 m outward. Every run of samples with drop over 0.762 m gets a guard line. A side against the wall or inside a recess gets none. [`stair.rs:458`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-frontage/src/stair.rs#L458)

- Solves: Rails placed by taste are missing where a character can fall and present where not needed.
- Check: Raise one porch above 0.76 m: a guard must appear only on its open sides.

### Long stairways: split rise into flights and follow the hill

Ground along the path (max of centre and both edges) is smoothed 6 times with weights 0.25/0.5/0.25, then forced non-decreasing from both ends. Flight count aims at 72 % of the max flight rise (at least 4 max risers), and more landings are added while the mean tread would exceed max(2.05 * min tread, 0.54 m). Each flight uses riser near the middle of the range, and flight starts are placed where the ground reaches each height, then pushed apart so every landing keeps its full depth. Stairs are used where grade exceeds the ramp limit. [`stairway.rs:596`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/stairway.rs#L596)

- Solves: Outdoor hill stairs made as one even ramp of steps leave the ground and have no rests.
- Check: No flight over the max rise, landings at least 1.2 m, stair never below terrain.

### Handrail and cheek wall line: one continuous function

The rail line is level over landings and a straight ramp over each flight, and the ramp starts one tread before the first riser. So rail and side wall pass the same height over every nosing with no vertical jump. Posts at most 1.45-1.85 m apart, a lower rail at 48 % of the way from wall top to top rail, post feet sunk 4 cm into the wall. [`stairway.rs:217`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/stairway.rs#L217)

- Solves: Rails built per step make a saw line and jump at landings; posts float.
- Check: Sample rail height minus step height at each nosing: constant.

### Cut a street front into tenancies

Sort glazed openings along the wall. Draw a target width 6.2-9.4 m. Start a new shop when the gap exceeds 1.4 m, or when the current one has reached the target (or 5 openings) and the gap exceeds 0.2 m. Drop groups with no shop window. Piers go at the ends; pier places closer than 1.4 pier widths are merged to their mean. [`shop_ground.rs:857`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L857)

- Solves: Gives each shop its own name, colour and awning instead of one long front.
- Check: A 30 m front yields 3 to 5 shops, no doubled piers.

### Fascia sign and awning fit by clearance, not by fixed size

Fascia runs from 2 cm over the opening head up to the lowest of the cornice, the floor line and the roof; it is at least 0.42 m (0.72 for two lines) and is skipped under 0.26 m. Awning: valance 0.22 m, fall min(0.56 m, upper edge - 0.22 - 2.44 m clearance), skipped if fall is under 0.18 m, projection drawn 1.05-1.5 m and capped by the wall's fitting allowance; a canopy is at most 1.6 m deep. Gooseneck lamps on 55 % of signs: 3 if the shop is over 5.5 m, else 2. [`shop_ground.rs:1010`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L1010)

- Solves: Signs cross cornices and awnings hit heads.
- Check: Assert every part over the walk is at least 2.44 m up.

### Cap wall chroma, keep strong colour for trim

Wall body paint is held to CIELAB chroma 25 with L* and hue kept; strong accents go on trim, awnings and signs. Fronts with C* 50-58 on whole walls looked like a toy town from the air. [`wall_paint.rs:108`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/wall_paint.rs#L108)

- Solves: Random paint palettes turn a city into candy blocks.
- Check: Compute C* of every wall tint; none above 25.

### Far building facade from the record, without a mesh

From the same spec the near builder uses, keep only: storey heights, bay width, window width share, sill and head, lights per window, one of 8 facade classes, glass kind, wall, trim and roof colours. A shader draws it on the footprint box, about 30 microseconds of CPU per building. Narrow lots (short side under 16 m, sides 1.5 times longer) get blind side walls. [`far_facade.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/far_facade.rs#L15)

- Solves: Far boxes with their own palette change colour and rhythm at the LOD switch.
- Check: Switch distance and compare window count and mean colour.

### Opening sizes and the rule that drops a bad opening

Defaults: wall 0.3 m, reveal 0.2 m, pier at least 0.8 m, punched window 55 % of the bay, sill 0.9 m, 0.5 m under the ceiling, frame 0.07 x 0.08 m; entrance 1.8 x 2.6 m, recess 0.6 m; roller door 4.9 x 4.2 m; parapet 0.8 m. An opening is omitted when too small: punched under 0.5 m wide or 0.6 m high, shop glass under 1.2 m high, roller under 1.5 m wide. Ground-only types are turned into punched windows upstairs; party walls are blind below the neighbour's top plus 0.3 m. [`elevation.rs:149`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/elevation.rs#L149)

- Solves: Scaled grammar otherwise makes slivers, shop windows on upper floors and windows into a neighbour.
- Check: Count openings below the minimum sizes: zero.

### Door threshold, ramp and shop entry limits

A door counts as flush if its sill is within 12.7 mm of the walk. A level change up to 6.4 mm may be vertical. A ramp is at most 8.33 % (1:12). A shop entry takes at most one step; a higher door gets an entrance at walk level instead. [`california-street-standards.json:3770`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/world-data/sources/california-street-standards.json#L3770)

- Solves: Decides between flush door, ramp and steps.
- Check: Print sill minus walk height at every door and classify it.

### Treads must not let the hill poke through

Symptom: ground shows through the steps at a crest. Cause: the hill rises faster than the flight. Fix: sample the flight every quarter of the shortest tread at left, centre and right; where the ground needs k risers already, shorten the tread to available length / (k-1), not below the minimum, and give the freed length to the upper landing. [`stairway.rs:169`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-streetscape/src/stairway.rs#L169)

- Solves: Even treads ignore convex terrain.
- Check: Count samples where ground is above the step under them; it must be zero.

### Every shop gets a reachable door, with a last resort

A bay may take the door only if it is shop glass, at least 1.4 m wide and not blocked: probe points 1.0 and 2.5 m out from the bay against neighbour footprints. Door width 1.1-1.9 m (bay minus 0.4 at most). A blocked planned door moves to the nearest clear bay or becomes a window. If a whole building ends with no clear door, one more pass tries every bay of its fronts; a blocked bay is still refused (a code comment says otherwise). [`shop_ground.rs:286`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L286)

- Solves: Doors open into the neighbouring building on tight lots.
- Check: For each building count doors whose probes are free; it must be at least 1.

### Room depth behind a shop window from the footprint

Step inward from the glass in 0.25 m steps from 1 m to 3 m. At each depth test three points (8 %, 50 %, 92 % across the window) to be at least 0.3 m inside the footprint. The last depth that passes is the room's depth for the interior shader. [`shop_ground.rs:1443`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L1443)

- Solves: Fake interiors on corner or thin buildings poke out of the other side.
- Check: A 2 m deep wing gets a shallow room.

### Check generated sign text against a hashed denylist

Normalise text to lower case letters and digits, hash it with a prefix, and look it up in a list of digests. Also test every run of 1 to 3 words. Refuse text with trademark symbols or over 64 characters. The repository then never holds the brand names it forbids. [`shop_ground.rs:808`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/shop_ground.rs#L808)

- Solves: Generated or map-derived shop names can carry real brands.
- Check: Plant a banned name inside a longer one; it must be refused.

### Roof plant counts and sizes

One rooftop unit per 170 m2, at most 9, 1.2 m from the edge; unit 1.3-2.3 x 1.8-3.5 x 1.0-1.4 m. Stair bulkhead 2.7 x 5.2 x 2.8 m from 4 storeys; lift overrun 2.5 x 2.6 x 3.6 m from 6 storeys. [`far_facade.rs:628`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/far_facade.rs#L628)

- Solves: Empty flat roofs read as boxes from above.
- Check: Count units against roof area; none past the edge.

### Fire escape and hanging-clutter sizes with sidewalk limits

Fire escape: landing 1.07 m deep, rail 0.99 m, stair 0.5 m wide at 60 degrees with 0.215 m rise, slats 28 mm at 56 mm pitch, pickets 16 mm at 160 mm, drop ladder foot 2.9 m up. Awnings at most 1.219 m out, blade signs 1.981 m, clear height 2.44 m, and nothing past the narrowest sidewalk width minus the 0.46 m kerb offset. The source marks most of these as inferred. [`clutter.rs:179`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/clutter.rs#L179)

- Solves: Gives life to a facade at real scale without clipping traffic.
- Check: Test each piece against reach, height and earlier pieces.

### Retaining walls where a street leaves its ground

Read the paved edge 5 cm inside and the bare ground 0.6 m out, at most every 3 m. Street under the ground by more than a kerb face: cut wall with parapet and coping (0.15 m deep, 6 cm proud). Street above by more than a bank can hold: fill wall with barrier parapet. Small gap under a kerbless edge: a 0.3 m edge beam. Runs under 1 m are dropped, and no wall where paving or a building is just beyond. [`walls.rs:42`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-structures/src/walls.rs#L42)

- Solves: Sunken or raised roads stretch terrain into steep grass or show their underside.
- Check: View ramps from below and beside: no gaps, no grass cliffs.

### Suspension bridge from a few numbers

Cable: y(t) = y0 + (y1-y0)t - 4*sag*t(1-t) per span, side span sag = main sag * (side/main)^2. Suspenders at a fixed spacing centred in the span, none within 6 m of the ends or under 0.5 m long, in pairs. Cable drawn in 12 m segments near and 60 m far at twice the thickness; a far deck strip every 20 m keeps a 3 m crown within 1 cm. [`suspension.rs:437`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-landmarks/src/suspension.rs#L437)

- Solves: A landmark bridge from data with little code.
- Check: Cable meets tower tops; suspender count matches spacing.

### Every generated size comes from a table with refusals

Dimensions live in one table with value, unit, source, section and confidence. An unverified entry has no number and returns an error. Departures from a standard are listed as deviations that work only after the owner approves. A planner element whose row is missing is HELD with the reason, and the old geometry stays. [`CALIFORNIA-STREET-STANDARDS.md:39`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/CALIFORNIA-STREET-STANDARDS.md#L39)

- Solves: Stops an agent from inventing sizes that look measured.
- Check: Delete one row: the element is held, not defaulted.

### Orient a lofted tube by vote, not by face order

After joining rings into faces, sum for each face the dot of its unit normal with the direction from the nearest ring centre, weighted by area (Newell normal length). If the sum is negative, reverse all the new faces. Duplicate ring points are removed first so poles make triangles. [`build_city_heroes.py:424`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-landmarks/build_city_heroes.py#L424)

- Solves: Scripted lathe and sweep parts come out inside out depending on profile direction.
- Check: Build the same profile top-down and bottom-up; both face outward.

### Tint a scanned texture without losing its grain

Convert the scan's albedo to linear, divide by its mean colour (floor 0.05), clamp the ratio to 0.35-1.85, and multiply the paint colour by it. Roughness is used as a difference from its mean in the same way. [`build_city_heroes.py:173`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-landmarks/build_city_heroes.py#L173)

- Solves: Multiplying paint over a coloured scan shifts the hue and darkens it.
- Check: Mean of the baked albedo equals the paint colour closely.

### Side lights beside a shop entrance

An entrance bay also gets shop glass on each side of the door, from the bay pier to 0.12 m from the door, only if that strip is at least 0.5 m wide. [`elevation.rs:1639`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-kit/src/elevation.rs#L1639)

- Solves: A lone door in a wide bay leaves a blank wall in a shop front.
- Check: A 4 m entrance bay shows glass on both sides of the door.

### Light a fake shop room with real photometry

Sales floor 300 lux, lobby 100; ceiling 0.8, walls 0.65, floor 0.3 reflectance; ceiling light = floor reflectance x floor lux; shelf faces get half the floor lux. Ceiling lamp luminance = E / (0.6 x pi x lens area share) for 0.61 x 1.22 m lamps on a 2.44 m grid. Room depth = 2 x area / perimeter of the plan. [`shopfront.rs:60`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-landmarks/src/shopfront.rs#L60)

- Solves: Interior shaders with guessed emission glow or go black against daylight.
- Check: At noon the shop is darker than the street; at night it lights the front.

## What nobody has read

- rest of eo-kit elevation.rs (frames, roof layout) and eo-landmarks/shopfront.rs after line 200: budget
- eo-landmarks large files (ferry_building, fillmore_geary_detail, skyline, filbert_steps, golden_gate, palace, vegetation, parks): budget; hand-built one-off landmarks
- eo-kit/archetypes (stucco_row, parking_structure, edwardian_flats, downtown_tower, victorian_row), grammar, elevation.rs, most of clutter.rs: budget; archetype facade grammar is still the biggest gap
- eo-streetscape mesh.rs, contract.rs, network.rs, section.rs, switchback.rs: budget; mostly streets already covered
- eo-structures solve.rs, tunnel.rs, sweep.rs, joins.rs: budget
- eo-frontage yard.rs, mesh.rs, survey.rs; supermarket and gas-station scripts beyond their first lines: budget; sizes there are for one site
