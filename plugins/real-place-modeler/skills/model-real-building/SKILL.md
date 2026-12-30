---
name: model-real-building
description: Use when modelling a real building in Blender that people can walk into (hotel, casino, mall, station, museum, housing) with rooms, furniture, car park or surroundings, or when rooms cannot be reached, interiors come out dark or empty, painted metal renders black, or renders look like a showroom. Also in Spanish - modelar un edificio real con interior, plantas, salas, muebles y aparcamiento.
---

# Model a real building, inside and out

**The plan is the law.** One data file holds rooms, doors and openings. A program checks it before any wall exists.
Walls, furniture, signs and tests all read from it.

It comes from two real buildings: an eight-floor leisure tower with 138 walkable rooms, and a shopping centre. All by
code, no GPU. Numbers are what worked there: a start, not a law. Data download, cameras and scene checks have scripts in
`model-real-place`. The outside of a statue, castle or ruin is in `model-monument`.

**Shops and shopping centres:** read also `references/shops-and-malls.md`. **Finish pass for any interior that looks like
a mock-up:** `references/finish.md`, with its program `finish.py`.

Tests and your own eyes decide the gates. Ask the owner **once**, at step 5. No answer: write down the assumption with
the other options, and go on. Stop only to spend, publish or delete.

## Order and gates

| # | Step | Go on only when |
|---|---|---|
| 1 | Look for what exists: plants, furniture, cars, materials, programs, in every branch | A list of what you will reuse |
| 2 | **Published plans and section**: the architect's site, architecture press, land registry. Plus footprint, terrain and aerial photo. Test **today** that your network opens those sites | Found, or the search is written down |
| 3 | Measurements in one file, each with its grade: measured, published, estimated, invented | Heights add up; written which source wins when two disagree |
| 4 | **Solve the camera of each photo** from known corners (least squares, robust loss, many starting points) | Error under 4 px in 1,600 on the main photo |
| 5 | One-page table: the use of every floor, rooms without a photo marked | The owner says yes, or the assumption is written |
| 6 | Plan as data (checker below) | 0 errors |
| 7 | Vertical openings on every floor up to the roof: stairs, lifts, voids, pool | They clash with nothing and block no photo view |
| 8 | Outside and rooms in grey, from the solved cameras | You recognise it, and a program walks all of it |
| 9 | Shared library, and **one pilot room** finished next to its photo | Palette, light and minutes per picture are fixed. Exported to GLB and imported back the same |
| 10 | Split: four builders at once at most, one file each, plus whoever puts it together | One-page brief (below) |
| 11 | Assembly, timed per module | The six tests pass **with furniture in** |
| 11b | Finish pass, moving nothing: `references/finish.md` | Before and after from the same camera |
| 12 | A judge who did not build it, on small renders | The worst thing is fixed |
| 13 | One final batch, only the views that changed | Every picture opened |

Save outside the machine from step 3 on. Check that images really reached the remote: many repos ignore them silently.

In the leisure tower we found the published plans at the end. The price: three invented floors, a pool 3 m short and turned 9 degrees, floors
up to 0.7 m too low.

## Check the plan before you model

```python
# pip install shapely      rooms in metres: (x0, y0, x1, y1)
import itertools
from shapely.geometry import box

FLOOR = {
    "facade": box(0, 0, 20, 12),
    "rooms": {"lobby": (0, 0, 8, 12), "bar": (8.2, 0, 20, 7), "wc": (8.2, 7.2, 12, 12), "stairs": (12.2, 7.2, 20, 12)},
    "doors": ["lobby-bar", "lobby-wc", "bar-stairs"],
    "exits": ["lobby", "stairs"],
}

def check(floor, wall=0.3, door=0.9):
    rooms = {k: box(*v) for k, v in floor["rooms"].items()}
    errors = [f"{k} leaves the facade" for k, r in rooms.items() if r.difference(floor["facade"]).area > 0.05]
    errors += [f"{a} overlaps {b}" for (a, p), (b, q) in itertools.combinations(rooms.items(), 2)
               if p.intersection(q).area > 0.02]
    links = {k: set() for k in rooms}
    for pair in floor["doors"]:
        a, b = pair.split("-")
        grown = [rooms[k].buffer(wall / 2 + 0.01, join_style=2) for k in (a, b)]
        shared = grown[0].intersection(grown[1])
        x0, y0, x1, y1 = shared.bounds if not shared.is_empty else (0, 0, 0, 0)
        free = max(x1 - x0, y1 - y0) - wall - 0.02      # shared wall, without the corners
        if free < door:
            errors.append(f"no room for door {pair}: {max(free, 0):.2f} m")
        else:
            links[a].add(b); links[b].add(a)
    reached, queue = set(floor["exits"]), list(floor["exits"])
    while queue:
        for nxt in links[queue.pop()] - reached:
            reached.add(nxt); queue.append(nxt)
    return errors + [f"{k} has no way out" for k in rooms if k not in reached]

if __name__ == "__main__":
    print(check(FLOOR) or "OK")
    broken = {**FLOOR, "rooms": {**FLOOR["rooms"], "wc": (8.2, 6, 12, 13)}}      # break it on purpose
    assert len(check(broken)) >= 2, "the checker does not catch faults"
```

Curved walls: use `shapely.geometry.Polygon` instead of `box`. One `FLOOR` per storey; a stair or lift keeps the same
rectangle on every floor it serves. Add the walking distance to the nearest exit (we used 50 m) and separate routes for public and service.

## The six tests

See each one **fail** on a fault you put in.

1. Scene sizes against the measurements file.
2. Walk: 5 cm grid, body 0.40 m wide, obstacles between 0.42 and 1.85 m high. Every room is reached.
3. Stairs end to end: 1.95 m of headroom and no jump over 0.25 m. That is the limit of the test; design
   steps of 0.17 to 0.18 m.
4. No furniture in a doorway.
5. No gap to the void: rays in all directions from each room.
6. Nothing floats more than 3 cm. No mesh without UV or material. No real brands.

Renders do not replace this: a flight of stairs shifted by its full width passed every picture.

## Shared library, before you split

- One module per zone with one `build()`. Every object carries its module name, to hide, export and test by parts.
- Many pieces joined in one object, UV in metres, materials by name, copies share the mesh.
- An opening is defined **once**, in the plan.
- Furniture: origin on the floor, front towards -Y. Each room keeps its taken rectangles, doorways included; what
  overlaps is not placed.
- **A table of finishes by use** (public, office, wet, service, technical): wall, skirting, floor, ceiling, height,
  light. Rooms with character change it in one line. Sixty rooms come out coherent without sixty decisions.

## Recipes

**Textures.** CC0 photos for natural surfaces (wood, concrete, grass). Code for drawings (carpet, tile, tapestry,
signs). Always images: colour, ORM, normal. Metres per repeat: fabric 0.25, velvet 0.8, tile 1.2, carpet and marble 1.6,
wood 2.2, asphalt and concrete 3. Each slab has its own tone. Dirt is small, has a cause, and lives in the image.

**Materials.** Painted metal: metallic 0.25 to 0.5. Pure metal only on small pieces near a light. Velvet: sheen 0.6.
Polished floor: coat 0.15 to 0.4. Water: flat surface, alpha 0.46, roughness 0.03, and something to reflect.

**Light.** LED strips are dim and saturated; hidden lamps do the lighting. Hide area lights from the camera and from
transmission. Walls and ceiling give light back: lighten their colour before you add watts. A perfect sky gradient
gives the render away: add very faint clouds.

**Furniture.** Upholstery needs seams, piping and a dent. Three or four variants of what repeats most (chair, plate,
bottle). Turn things a few degrees, drop one, leave one out. Never random scale.

**A room without a photo.** Work it out from its use and its neighbours. One architectural idea per room ("walls lined
with clocks"). Objects that tell what happens there. No empty wall. Mark it as invented.

**Signs and mosaics** are built as in the real building: lit pieces inside each fin, mirror tiles each at its own angle.

**Surroundings.** Footprints, streets and heights from open data. The buildings next door deserve their own facade.
Subtract surfaces; never leave two faces in the same plane.

**Downloads.** Author, link, licence and date the same day. Cars: delete what rays from outside never hit, then badges
and plates, then reduce (we used 60,000 triangles). If the licence forbids sharing the file, keep it out of public places.

## Ready for a game

Fix the triangle budget at step 5, **counting copies**. We did not: 6.5 million unique became 89.5 million with copies,
mostly plants and grass. For scale: a whole small restaurant, 450,000; a car, 60,000.

- Collision from convex pieces; where there are openings, the simplified mesh. Run the walk test on it too.
- Two levels of detail for meshes over 2,000 triangles.
- One GLB per zone, imported back and compared. Lights go in a JSON file.

## Brief for one agent

> **File:** only `[zone].py`, with `build()`. Do not touch the library, the measurements, the plan or other modules.
> **Read:** plan, measurements, library signatures, these photos: [paths]. Mark each size: photo or invented.
> **Rounds:** 4 to 7, at 640 x 400. Render, **open the picture**, write the three falsest things, fix the worst. Two
> rounds without improving it: change method or stop.
> **Limits:** [triangles]; a time limit on every command; your turn to render. On 4 cores, two Blenders at once in
> the whole machine. No people, no brands.
> **Hand in:** the module, a report updated each round (worst defect, invented, not checked), its tests with one fault caught.

Give hard shapes, and anything that copies a real place, to a capable model.

## If you see this, do this

| Symptom | Cause | Fix |
|---|---|---|
| Black metal | Metallic 1, nothing to reflect | 0.25 to 0.5 |
| White LED | Too strong | Lower it, add a hidden lamp |
| Room still dark with more watts | Black walls or ceiling | Lighten them; ceiling emission 0.13 |
| Orange ceiling | Bounce from the floor | Correct the ceiling tint |
| White rectangles in the glass | Area lights visible | Hide from transmission, and from reflections if needed |
| Black or flickering floor | Two faces in one plane | Subtract one |
| Mosaic looks painted | Tiles too big and flat | Smaller, more tilted |
| Looks like a mock-up with the right shape | Flat colour, sharp edges, no contact dirt | `references/finish.md` |
| Looks like a showroom | Clones, order, empty walls | Variants, disorder, use |
| Assembly never ends | Something recomputes the scene per piece, often 3D text | Do it in a separate scene |
| Each part works and you cannot get in | Two files decide the same opening | Define it in the plan |

## When to stop

Three rounds of judge at most. If the judge always wins with the same clues, the limit is the method, not the settings:
say so and stop. Ours picked the renders out of the photos every time (8 of 8, 10 of 10, 10 of 10).

**Not proven yet:** nobody has used this page whole on a new building. Only the shop guide was tried by modelling.
