# Stairs, doors and shop fronts where a building meets the street

For walls, windows and checks see [buildings by script](buildings-by-script.md), for ground and kerbs
[streets on real terrain](streets-on-real-terrain.md), and for districts [cities and streets](cities-and-streets.md).

**How far to trust it.** Nearly all of it is **read**: seen in the source of
[Earth Online](https://github.com/duolahypercho/earthonline), a game that builds a city with code. We read a small part and
ran none of it. **Computed** marks our arithmetic and **idea** marks a rule that nobody has tried.

**The code limits are Californian and US ones, as the source cites them.** We checked no code text. Other sizes are the
source's choices. For your place, use its rules or measured photos of it.

## Decide first

| Question | Why |
|---|---|
| Which place, and which rule book? | Riser, rail and clearance values change with it |
| Which data gives ground height at the wall? | Every door level and stair depends on it |
| Which buildings have shops? | It fixes bays, doors and what hangs over the pavement |
| What if nothing fits? | Refuse with a named reason. Do not squeeze a stair in |

Short of time: door levels, a door for each shop, then stairs with guards.

Keep all sizes in one table with their sources, and stop on a missing one ([how](buildings-by-script.md)).

## 1. Door level against the pavement

Take the floor and ground heights as in [buildings by script](buildings-by-script.md), step 2. Then, at each door:

```text
step = sill_height - pavement_height_at_door          # metres
```

| `step` | Do |
|---|---|
| up to 0.0127 | the door counts as flush (a vertical edge is allowed only up to 0.0064) |
| more, and there is length | a ramp, at most 8.33 % (1:12): run at least `12 * step`, plus a level top landing of 1.524 m |
| up to one riser | one step. A shop entry takes at most one |
| more, at a shop | move the entrance down to pavement level |
| more, at a house or flats | a stoop (step 3) |

**Computed:** with risers of 0.102 to 0.178 m, a rise under 0.102 has no legal step, and neither has one between 0.178 and
0.204 (two risers would be too low). Ramp it, or change the floor. **Check:** print `step` and its class for every door.

## 2. Bays and openings, storey by storey

Find a front rule for each wall by edge number, else by role (front, side, rear), else
the front rule for a second street front, else a default. A front with no rule gets plain windows. Any other wall is blind.

```text
count = max(1, floor((L - 2 * 0.6) / 3.6))   # bays on a wall L metres long; 0.6 m end piers; add 1e-9 before floor
```

**Computed:** a wall under 8.4 m gets one bay, however narrow; openings that are too small
are then dropped (below). An explicit list of bay widths also works. The source scales such a
list only down, when too long, and otherwise aligns it to the start, centre or end.

The window type comes from the most exact rule: bay and storey, then storey, bay, ground floor, default.

| Default in this grammar, metres | |
|---|---|
| Wall / reveal | 0.3 / 0.2 |
| Pier between openings | at least 0.8 |
| Plain window | 55 % of the bay wide, sill 0.9, top 0.5 under the ceiling, frame 0.07 x 0.08 |
| Entrance | 1.8 x 2.6, recessed 0.6 |
| Roller door, parapet | 4.9 x 4.2; 0.8 |

- Leave out an opening that gets too small: a plain window under 0.5 wide or 0.6 high, shop glass under 1.2 high, a roller
  door under 1.5 wide.
- Upper floors get plain windows instead of shop glass or roller doors.
- A wall shared with a neighbour is blind up to the neighbour's top plus 0.3 m.
- An entrance bay gets glass beside the door, to 0.12 m from it, where the strip is at least 0.5 m wide.

[Buildings by script](buildings-by-script.md) gives other window sizes from the same project: take one set per builder.
**Check:** walls of 2, 4 and 30 m: nothing outside the wall or under the minimum.

## 3. Stoops and door stairs

| Part | Public stair | House of one or two units |
|---|---|---|
| Riser | 0.102 to 0.178 m | up to 0.197, varying at most 0.0095 |
| Tread | at least 0.279 | at least 0.254 |
| Rise in one flight | at most 3.658 | not given |
| Landing | 1.219, or the stair width if less | not given |
| Width | not given | 0.914 |

**Solve it from the floor down.** The floor never moves.

```text
rise    = floor - foot_height                      # first guess: ground at the door
n       = ceil(rise / riser_max)                   # risers
flights = ceil(n / floor(flight_max / (rise / n)))  # share n between them as evenly as possible
riser   = rise / n                                 # refuse if under riser_min
depth   = landing + sum((k - 1) * tread for each flight of k risers) + (flights - 1) * landing
```

The foot now lands on other ground: read it and repeat, up to 6 times, until it stops moving. If a limit breaks, refuse and
name it. Computed: 1.5 m of rise at
public limits is 9 risers of 0.167 m and 3.45 m of depth.

**When the setback is short**, try in this order, and test each against other doors and stairs on the same front:

1. Straight out from the door, with the landing in the door recess.
2. Split, with the top risers inside a deep recess.
3. Parallel to the front, inside the setback, on whichever side is clear.
4. Refuse. No stair over the public walk without someone's decision.

Width is the larger of the door and the code minimum. If that is over a set share of the lot width, refuse.

**On a cross slope**, read the ground at both ends of the bottom riser. If the difference is at most 1:12 of the width, the
riser follows the ground. Else build a level pad at the higher end. If its exposed face is over one riser, split it into
`ceil(face / riser)` steps.

**Check:** foot on the ground, top at the sill, all risers equal and in range. Try 1 m of setback with 1.5 m of rise.

## 4. Guards and handrails

Sample each open edge of every landing and flight:

```text
drop = walking_height - min(ground at the edge, ground 0.914 m further out)
```

A run with `drop` over 0.762 m gets a guard. An edge against a wall or in a recess gets none.

| Part | Value |
|---|---|
| Guard | 1.067 m high; a ball of 0.102 m must not pass its openings |
| Handrail above the nosings (front tips of the treads) | 0.864 to 0.965 m; in a house only on flights of 4 risers or more |
| Grip, level end | 32 to 51 mm; 0.305 m |

**One line for the whole rail**, not one piece per step. For a flight of `k` risers `R` and treads `T`, with `x` measured
from the first riser and height from the lower floor:

```text
rail(x) = h + R * clamp(x / T + 1, 0, k)        # h = rail height above the nosings
```

It is level on landings, starts one tread before the first riser and passes `h` over every nosing (computed). A side wall
follows the same line. **Check:** a porch over 0.762 m gets a guard.

## 5. A shop front

**Cut the street front into shops.** Sort the glazed openings along the wall and draw a target width of 6.2 to 9.4 m. Start
a new shop at a gap over 1.4 m, or, once the shop has reached its target or 5 openings, at a gap over 0.2 m. Drop groups with
no shop window. Put piers at the ends, and merge piers closer than 1.4 pier widths into one. A 30 m front gives 3 to 5.

**Give each shop these parts**, or the ground floor reads as more windows.

| Part | Metres |
|---|---|
| Stall riser (solid base under the glass) | 0.48 to 0.62 high |
| Glass | set back 0.18 in a 0.24 reveal; frame 0.09 x 0.12; upright bars every 1.15 to 1.9 |
| Transom (top light) | 0.34 to 0.46, only if the glazing is at least 2.05 high |
| Fascia (sign band) zone | 0.46 to 0.78; a storey of 3.1 or more takes the upper half of the range, a lower one 0.46 |
| Piers | 0.30 to 0.44 wide, 0.09 to 0.14 proud of the wall |
| Cornice | 0.2 to 0.3 high, 0.14 to 0.22 proud |
| Door | 1.1 to 1.9 wide, recessed 0.56 to 0.9 |

**Every building needs a door that can be reached.** A bay takes a door only if it is shop glass, at least 1.4 m wide, with
free points 1.0 and 2.5 m out (test them against the neighbours' footprints). Door width is the bay less 0.4 at most. A
blocked door moves to the nearest clear bay or becomes a window. A building left without one gets a second pass over every
front bay. **Check:** count clear doors per building; zero fails.

**Fit signs and awnings into the room that is left**, never at a fixed size.

| Item | Rule, metres |
|---|---|
| Fascia sign | 0.02 over the opening to the lowest of cornice, floor, roof; wants 0.42 (two lines 0.72); none under 0.26 |
| Awning | valance (hanging edge) 0.22; fall `min(0.56, upper edge - 0.22 - 2.44)`; none under 0.18; reach 1.05 to 1.5 |
| Canopy; lamps | at most 1.6 deep; on 55 % of signs, 3 if the shop is over 5.5 wide, else 2 |
| Over the pavement | lowest point 2.44 or more; out at most: awnings 1.219, blade signs 1.981, pavement width less 0.46 |

The two awning reaches disagree (1.5 and 1.219): take the smaller unless your rule says more. **Computed:** the valance counts
in the 2.44, so an awning needs its upper edge 2.84 or more above the floor. The project's scripted buildings keep shop signs
higher, at [3.05](buildings-by-script.md).

**Behind the glass.** For a painted or shader room, step inward from 1 to 3 m by 0.25 and test points at 8, 50 and 92 % of
the window width. Keep the last depth where all three are 0.3 m or more inside the footprint.

## 6. Wall colour across a whole city

- **One cream owns every street.** Each painted finish had a warm base colour that multiplied every paint. Put painted
  finishes on a near white primer (sRGB 242, 242, 241). In linear light:

```text
base = texture * primer / mean_colour_of_texture
tint = target / primer                              # result averages to target
```

- **Candy blocks.** Hold wall paint to CIELAB chroma 25, keeping lightness `L*` and hue: if `C* = sqrt(a*a + b*b) > 25`,
  multiply `a*` and `b*` by `25 / C*`. Strong colour goes on trim, awnings and signs. The source reports that walls at
  C* 50 to 58 looked like a toy town from the air.
- For the distant level, keep these colours and the same storeys and bays ([cities and streets](cities-and-streets.md)).

**Check:** a white and a navy wall on two finishes.

## 7. Long public stairs on a hill

1. Along the path, take the highest of ground at centre and both edges.
2. Smooth 6 times with weights 0.25, 0.5, 0.25, then force it never to go down.
3. Aim each flight at 72 % of the maximum flight rise (2.63 m), but at least 4 maximum risers (0.71 m).
4. Use a riser near the middle of the range. While the mean tread would exceed `max(2.05 * tread_min, 0.54)`, add landings.
5. Start each flight where the ground reaches its height, then push flights apart until every landing has full depth.
6. Where the ground pokes through, sample every quarter of the shortest tread at left, centre and right. Where it already
   needs `k` risers, shorten the tread to `available_length / (k - 1)`, not under the minimum, and lengthen the upper landing.

Use stairs where the grade exceeds the ramp limit. Posts stand at most 1.45 to 1.85 m apart, sunk 4 cm into the side wall,
with a lower rail at 48 % of the way from wall top to top rail.

**Computed:** with 20 risers of 0.178, 19 treads of 0.279 and one landing, a flight climbs about 55 %. A steeper path cannot
meet these limits going straight: turn it or refuse. **Check:** no ground above a step.

## 8. Columns under a viaduct

Slide each support along the deck in 0.5 m steps and probe across the street every
0.25 m. Take column places in this order: off the paving; the street median; the parking lane, or the pavement strip for
poles and benches behind the kerb. Never a traffic or bike lane, junction, crossing or walking zone. If no place is legal,
use a straddle frame with columns on both sides. **Check:** print what each column stands on.

## Not done

We found no size for a house or flat door: measure one. Part of the source's style grammar is under
the Unreal Engine licence: we took method only.

[Sources, one by one](../sources/README.md)
