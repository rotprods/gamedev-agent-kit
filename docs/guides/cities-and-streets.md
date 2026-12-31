# An open world city and a street that looks alive

Tiles, far levels, windows, facades, people, traffic, budget and precision. For one building or square start with
[real places](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/real-places.md) and
[scenes and levels](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/scenes-and-levels.md). This guide
begins where a district needs streaming. Trees are in [foliage](foliage.md), ground and junctions in
[streets on real terrain](streets-on-real-terrain.md), walls and windows in [buildings by script](buildings-by-script.md).

**How far to trust it.** We built and ran none of this. The main source is Earth Online (a San Francisco game in Rust and
wgpu). Its values are its choices, not laws.

| Mark | Meaning |
|---|---|
| **Read** | a rule or number we saw in source code or an engine's documentation |
| **Reported** | the author of a source says it measured it |
| **Idea** | a starting point of ours that nobody has confirmed |

## Decide first

| Question | Choice |
|---|---|
| How much map? | One street of 150 to 250 m at full quality before wider coverage (the source's own next milestone) |
| Exact or inspired? | Exact needs survey data, its credits and checks. Inspired can use a layout generator |
| Cameras | Street walk, drive, quick turn, high overview, night, water. Each breaks in its own way |
| Frame budget | In milliseconds, before effects. 16.6 for 60 fps; the source aims at 10 |
| Furthest point from the start? | Under a few km, absolute float positions work. Beyond, plan an origin that moves |
| Engine streaming or your own? | If the engine has it (Unreal World Partition), use it first |

## Order of work

Sources and licences; ground, streets and buildings in grey; tiles and far levels; fixed cameras and a cost
measurement; look passes one at a time; people and traffic as boxes; art. Late streaming forces a rebuild of materials
and lights (idea).

## Data

- Beside each file keep address, date, licence, credit line and digest. The source uses OpenStreetMap (ODbL: visible credit; a changed database stays ODbL,
  and if you ship anything made from it you may also have to offer that database: read sections 4.4 to 4.6), city open data (PDDL) and ESA WorldCover (CC BY 4.0) (read).
- Do not extract geometry or textures from commercial map services.
- One unit is one metre, one vertical datum, random seeds from stable ids. Project with UTM, or with a scale for the latitude:
  see [streets on real terrain](streets-on-real-terrain.md).
- Check data: the source reports 292 streets in the wrong direction and aerial tiles off by up to 154 m.

## Tiles and streaming

| Layer in the source | Unit | Mark |
|---|---|---|
| Near buildings, streets, props | 128 m tiles | read |
| Middle buildings | 256 m cells, one merged mesh and facade atlas each | read |
| Far buildings | 2,048 m districts, one merged mesh, flat facade colours | read |
| Nothing loaded yet | footprint box, only then | read |

How its far layer streams (read, `hlod.rs`):

| Rule | Default |
|---|---|
| Load a cell when its rectangle is this close | 1,500 m |
| Drop it past | 1,800 m (the gap stops loading and unloading at one border) |
| Order | nearest first, on 6 worker threads (cache or bake) |
| Districts | built once from their cells, then kept in memory |
| Upload per frame | 1.5 MB, split by buffer ranges and texture rows |
| Evictions per frame | at most 16 |
| Switch to the new level | only after its data is on the GPU |
| Eviction | clear the "resident" flag first; reuse the memory only by later writes |
| Hand placed models | load at 360 m, drop at 420 m |

- Start the upload budget low and raise it while you watch the worst frame.
- Cache generated tiles on disk. The key holds the inputs and a hash of that stage's code only.
- Launch time must grow with the view, not the world. The project reports about five minutes at launch when five stages
  rebuilt the whole city with no cache.

**Check:** drive straight across ten tile borders, then turn 180 degrees fast. No holes, no pop, no frame above twice the
median (idea).

## Far levels without a pop

| Switch | Band in the source | Mark |
|---|---|---|
| Building to its cell | 470 to 508 m | read |
| Hand placed model to its cell | 320 to 380 m | read |
| Cell to district | 1,050 to 1,150 m by default in code; a comment in the same file says 1,350 to 1,450 | read |

- In a band draw **both** levels with complementary screen door dithering. The far side's share grows with distance, so
  nothing pops in either direction and no switch hysteresis is needed. Hysteresis is still needed for **loading**.
- Never drop the near level before the far one is resident.
- Choose the level on the GPU per building. No CPU work per building.
- Compare mean colour and window light on both sides. A colour jump shows more than a shape change.
- Engines: Godot visibility ranges have begin and end margins that act as hysteresis or as a fade (read). Three.js
  `LOD.addLevel` takes a hysteresis (read).

## Windows with depth

A window is a flat pane whose shader draws a room behind it (interior mapping).

1. Give each pane: position inside its window, window size in metres, a room seed. The source packs these into unused
   vertex bytes of the glass (read).
2. Follow the view ray into a virtual box and take the first wall, floor or ceiling. Make the box wider than the glass, or
   its side walls hardly show (done: 0.3 m more on each side, 0.4 m below, 0.25 m above, 1.5 m deep). Curtains and one
   piece of furniture are planes inside the box: test them on the same ray and keep the nearest hit.
3. Split wide glass into rooms and tall glass into storeys (the source splits over 4.8 m wide and 4.6 m high).
4. **By day, scale the room by glass transmittance squared**: light goes in and comes back. The room is already dim before
   that: its colours times 0.6 near the window and times 0.25 at the back. Done so, a room had 0.26 of the luminance of
   the sunlit wall, and 0.37 without the square.

   Read values: clear double 0.79 (room shows 0.62), low-e 0.64 (0.41), grey or bronze tint 0.40 (0.16), reflective
   about 0.25 (0.06, an estimate there).
5. Add the street reflection with Fresnel. Two surfaces reflect about 8 % head on, not 4 % (read: the source adds both and
   sets a floor of 0.075). At grazing angles the reflection wins.
6. Tilt each pane very little: about 0.13 degrees, a slight pillow bow near 0.2 degrees at the edges. With up to
   0.8 degrees each pane's reflection jumped 1 to 3 m on a facade 50 m away and made a checker (read, shader comment).
7. Fade the drawn joinery with distance (the source: 75 to 120 m). Fade blind slats to their mean below a pixel.
8. One window is one window at every distance: the same function gives lamp, blind and use to near and far versions.
9. At night decide by room or office floor, never by pane. Leave many rooms dark.

- Near ground floors can use a real room: a box of about 88 triangles plus one furniture group, instanced, within 58 m
  (read; its document says 56). Culled on the GPU into a fixed set of 17 indirect draws.
- **Check:** walk past. Back wall and side wall move at different speeds. No room crosses a floor. At noon the room is
  darker than the street. To test the shader, build the same room as a real box behind clear glass: in three views their
  corners fell on the same pixel.

## Facades: one cause for each mark

First give the shape something to say: a different ground floor with doors at pavement height, recessed windows,
cornices, floor heights that vary by use, roof objects. Light cannot save a box with a window grid.

Give each building one record (seed, wear, paint age, orientation, ground height at the wall, storey height, first sill).
Every mask reads it, so a building ages as one thing.

| Mark | Cause, then place |
|---|---|
| Soot | shelter from rain, by rays 10 to 45 degrees off the vertical: under eaves and ledges. Count only what stands out 6 cm or more, or every window frame gets a dirty outline (seen with frames of 3.5 cm) |
| Sun fade, repaint patches | orientation and paint age: sunny sides against shaded ones (on one facade alone it changed luminance by 4.5 % and did not show); square patches on render |
| Rust, cavity dirt | fixings and joints, with a short bleed below, beside the pipe and not behind it; inner corners |
| Run-off | a real sill or coping above: below its ends, fading down |
| Foot splash, damp | height over the real ground, step or pavement: splash fades in about 0.2 m; damp ends in a tide line near 0.5 m, where the coat falls off (our values, one house). Give fallen coat a hard edge about 1 cm deep: flat, a judge took it for paint; sea distance |

- **No streak without something above it that sheds water.** Find the ledge in the mesh and start its random numbers from
  its own position: then a sill that goes takes its streaks away and moves no other. Change roughness with each layer. Turn each noise lattice
  off the wall's axes, or soft rectangles line up with the windows (read).
- The source cannot yet draw sill drips on all buildings: one mesh family has no per face coordinates (read,
  `facade_age.wgsl`). Plan those coordinates when you build the mesh.
- **Check:** clay view with masks only. Hide the sills: their streaks must go too.
- [`wall_wear.py`](../../plugins/game-studio/skills/build-city-block/scripts/wall_wear.py) does this table in Blender for one
  flat wall: it finds sills, pipes and brackets by their shape and writes colour, roughness, normals and one mask for each mark.
  Tried on one house of six openings, in 3 seconds.

## People and traffic as simple rules

Cheapest strong effect (idea): the same number of people, moved from an even spread to stops, crossings, shop doors and
the hour of the day.

| Rule | Value in the source | Mark |
|---|---|---|
| People by hour, share of the peak | 0.05 at 02:00, 0.52 at 07:00, 1.0 at 12:00 and 17:00 | read |
| Cars per lane km at the busiest hour, with the density option on | primary 39, secondary 29 (the source's estimate, not a count) | read |
| Walking speed | 0.95 to 1.65 m/s, most often 1.31; turn rate 2.6 | read |
| Where to cross | only at a signal or a junction, and not where no crossing exists | read |
| Start a crossing | walk light only if the time left covers crossing length / walking speed plus a buffer | read |
| Car acceleration and braking | 2.6 and 5.2 m/s²; comfortable approach 0.8 of braking; emergency 9.0 | read |
| Gap between bumpers | at least 1.8 m | read |
| Signal green | 6 to 26 s, base 14 s plus 2 s per lane | read |
| Signal state | a pure function of the simulation clock, so any thread can ask | read |
| Choices of a walker | keyed random of its own id and leg number: same result in any update order | read |
| Following a stranger | pace from their position at the previous step | read |

**Draw only a few of them.** The crowd budget per quality level (read, `consts.rs`):

| Level | Bodies at most | Instanced to | Far figure to |
|---|---|---|---|
| High | 116 | 52 m | 88 m |
| Medium | 40 | 38 m | 55 m |
| Low | 14 | 30 m | 42 m |

**Never create anyone in view.** The newest rule in the source (read, `region.rs`): behind a wall, 24 m or more; outside a
cone of 68 degrees each side of the view, 36 m or more; inside the cone, 115 m or more. A spawn that is far out walks
towards the player, or the near street empties. Cars have a guard of 34 m.

**Check:** top view with coloured boxes, before art. No overlaps, no start against the signal, no two crossing paths green
together, no jam that never clears. Then run twice with the same seed and compare.

## Budget: time, triangles, draws

| Line, ms at 1080p (the source's split of 10 ms; a target) | Budget |
|---|---:|
| Culling; static world draw | 0.2; 2.0 |
| Cars and props; skinned people | 0.6; 0.8 |
| Sun shadows; sky and water | 1.5; 0.6 |
| Post; interface | 1.5; 0.2 |
| Render thread submit; uploads; main thread | 0.5; 0.4; 0.5 |
| Reserve | 1.0 |

- The target is not met everywhere. One section of the project's plan reports 9.5 to 13.6 ms on five paths; its README says a median of
  11 to 16 ms.
- Far city memory: a pool of 4 million vertices and 12 million indices, against measured peaks of 3.0 and 9.1 million
  (read, comment).
- We found no city wide limit on draw calls. Count yours: a merged mesh per cell, instancing for repeated objects, and
  indirect draws for rooms keep the number low.
- Measure in matched runs off, on, on, off, at fixed resolution with V-Sync off. Report median, 95th percentile and worst.
  A difference inside the spread of one side is noise.

## Precision far from the origin

A 32 bit float steps in larger jumps as positions grow (read, Godot's large world coordinates page).

Steps are about 0.2 mm at 2 to 4 km, 1 mm at 8 to 16 km and 4 mm past 32 km. Godot recommends single precision up to
2 to 4 km for first person, 4 to 8 km for third person and 16 to 32 km top down.

- Earth Online's newer planet path has a moving origin in code: double positions and a local frame that moves after 1,024 m (read).
  We did not check whether its street city uses it.
- The plan is a good checklist: keep vertices relative to their tile; move the origin when the eye is 1,024 m away; move
  by whole tiles; shift history buffers, shadow caches and physics at the same step; feed noise and wind from tile local
  coordinates, never from the moving frame.
- **Check:** teleport to the far corner, look at a thin rail and your own hands, and drive across an origin move.

## Raising the look in passes

The project's method, in our words (read: its plan, agent guide and quality gate).

1. **Look before you build:** read what exists, adjust it, extend it, create only if missing.
2. **One change behind one switch.** Off gives the old picture.
3. **Matched captures:** same camera, time, weather, settings and build, a fresh start each side.
4. **Blind judges** with a sealed side: one against a target image, one against a real photo.
5. **A verifier** repeats the proof and tries to break it. Unconfirmed counts as refuted.
6. **Stop** on a pass or after three rounds; a round that barely gains gets a fresh diagnosis.
7. **Name the level of done:** written, reachable in the player's build, effective, true to a measurement, affordable,
   confirmed, judged by people.

Machine judges only steer; image statistics only catch regressions. The project's own verdict is still **reject**, so
the method is not proof of a result.

## When it looks wrong

| You see | Cause | Fix |
|---|---|---|
| City of boxes | No facade depth or ground floor | Shape first |
| Windows glow at noon | Room at full brightness | Transmittance squared, then reflection |
| Reflections in a checker | Panes tilted too much | About 0.13 degrees |
| Buildings pop | Near dropped early, or no dither band | Keep both until resident; dither |
| Stutter while driving | Uploads and evictions in one frame | Byte budget, eviction cap |
| Slow every start | Whole world rebuilt | Cache per stage, tiles near the camera |
| Streets busy but dead | Even random spread | Gather at causes; use the hour |
| People appear in front of you | Spawn by distance only | Rule by view cone and walls |
| Empty street with many agents | They walk out of range at once | Aim far spawns inward |
| Far objects tremble | Float precision | Tile relative data, moving origin |
| Dirt floats above the pavement | Wall foot taken from wrong ground | Sample ground at the wall |

## Licences of the main source (files opened 2026-12-30; not legal advice)

Its own code is Apache-2.0. Nanite pages, Lumen, vegetation assembly, building grammar and MetaHuman parts are adapted
from Unreal and are under the Unreal Engine EULA, also in binaries. The files cited here are not named in those licence
maps: an absence, not a clearance. Map data is ODbL; assets are mixed. Learn the method and write your own code.

## Not done

- Nothing built or timed by us. Near tile streamer, car following and crossing safety code not read line by line.
- Unreal and Unity not checked.

## Sources

| Source | Commit | Licence |
|---|---|---|
| [Earth Online](https://github.com/duolahypercho/earthonline): `native/eo-render/src/` (`hlod.rs`, `rooms.*`, `hybrid_rooms.rs`, `facade_age.wgsl`), `native/eo-sim/src/` (`consts.rs`, `region.rs`, `pedestrians.rs`, `signals.rs`, `standards.rs`), `native/README.md`, `Docs/` | `0293a06` | above |
| [Godot docs](https://github.com/godotengine/godot-docs): large world coordinates, visibility ranges | `c8f2332` | see its `LICENSE.txt` |
| [three.js](https://github.com/mrdoob/three.js): `src/objects/LOD.js` | `88a99ef` | MIT |
