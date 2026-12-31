# Rooms you can enter, and an interface you can read

**How far to trust it.** Everything here is **read**: seen in the source code or documents of other projects, not run by us.
"Its author reports" marks a number that they measured. "Computed" marks our own arithmetic. "Idea" marks what nobody
tried. The numbers are one project's choices for metres and human size. Start from them, then check your own.

Sources: [Earth Online](https://github.com/duolahypercho/earthonline) (camera, doors, interaction, props, text),
[CodeWalker](https://github.com/dexyfex/CodeWalker) and [Sollumz](https://github.com/Sollumz/Sollumz) (rooms; ideas only, for
licence reasons) and [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (jumps).

## Decide first

| Question | It fixes |
|---|---|
| First person, third person or both? | Whether you need an indoor camera (step 3) |
| Player radius, height, jump and reach? | Door widths, gaps, ledges (see [scenes and levels](scenes-and-levels.md)) |
| Which buildings can be entered? | Where you pay for rooms; the rest can be [drawn behind a pane](cities-and-streets.md) |
| Do doors move, and can they hit the player? | Step 4 |
| Is the sky or a white wall ever behind the interface? | Step 7 |

**Short of time:** one interaction resolver (step 5), the swept door test (step 4), an indoor camera distance (step 3) and a
contrast check of each label (step 7).

## 1. Jumps, before you build any gap

Choose the height `h` and the time to the top `t`. Then:

```
g  = 2 * h / t^2      gravity while rising (units of h per s^2)
v0 = 2 * h / t        launch speed (units of h per s)
each tick of length dt (s):
    v = v - g*dt/2
    y = y + v*dt
    v = v - g*dt/2
```

The common order (all of gravity to `v`, then `v` to `y`) peaks about `v0*dt/2` too low. For a 56 px jump with `t` = 0.35 s
that is 2.7 px at 60 Hz and 5.2 px at 30 Hz (computed). Half before and half after stays within 0.13 px of `h` at 30 Hz
(computed). A fall gravity of 1.5 to 2 times `g` shortens the drop and keeps the height.

| Feel | Usual range |
|---|---|
| Time to the top | 0.25 to 0.5 s |
| Coyote time (jump still accepted after leaving a ledge) | 0.05 to 0.15 s |
| Jump buffer (a press just before landing is remembered) | 0.05 to 0.2 s |
| Height of a short tap, as a share of a full jump | 15 to 60 % |
| Fall in one tick | at most half a tile |

- **Count grace windows in whole ticks.** Store the tick number and compare integers. A float countdown depends on the order
  of "subtract" and "test", and rounding can add a tick: testing first, 0.1 s at 60 Hz lasts 7 ticks, not 6 (computed).
- **Check:** log `t,y` once per tick for one jump in the running game. Fail if the top is off by more than 5 % of `h`, or its
  time by more than the larger of 5 % of `t` and one tick. A log with gravity lowered on purpose must fail.
- After a teleport, reset the previous position, or interpolation slides the object or camera across the map.

## 2. Plan rooms and portals

A **room** is a box with its own objects and settings. A **portal** is a four-corner opening from one room to another.
Room 0 stands for outside.

| Holds | Fields worth having |
|---|---|
| Room | bounds, objects, light and fog settings, floor number, flags |
| Portal | room from, room to, four corners, opacity, sound occlusion, attached objects (door, window) |
| Optional set | a group of objects that one building switches on and another does not |

1. Put furniture in rooms, and doors and windows on portals.
2. Draw a room only if a chain of visible portals reaches it from the camera's room. A way to do it (idea): project the portal's
   corners, cut them by the rectangle you can already see through, and go on only if something is left.
3. Keep room 0 small: Sollumz warns above 12 objects.
4. Leave interior objects out of sun and moon shadows: the shell already blocks the sun. Where a window lets a sun patch in,
   look at it: the furniture there will cast nothing (idea).
5. Store a room number on each floor collision triangle. One ray down then gives the room, and the footstep material too.
6. If you light by vertex colour: sky occlusion in one channel and indoor fill in another, each scaled by its own light.
7. Compute portal counts and object lists from the objects' own links at export. Never type them.

**What fails:** a portal with its corners in the wrong order hides or shows the wrong room. Check the direction for every portal:

```
n = cross(c1 - c0, c2 - c0)       c0..c3 = portal corners in order, as 3D points
ok if dot(n, P - c0) > 0          P = a point inside "room to"
```

Use your own winding rule for the sign, but use one. **Check:** stand outside a closed room. Nothing inside may be drawn.

## 3. A second camera for indoors

An outdoor boom in a room rises into the ceiling, whips at doorways and swaps shoulders. Give third person its own indoor mode.

| Value | Outdoors | Indoors |
|---|---|---|
| Boom length, walking / running | 4.43 m / not given | 2.25 m / 2.55 m |
| Shoulder offset, lens height, field of view | not given | 0.24 m, 1.66 m, 56 to 59 degrees |

- Keep 0.34 m between the camera and the ceiling.
- Indoors, turn off the upward rise and sideways swing that the outdoor camera uses against walls. Keep one shoulder.
- Hide the body when the camera is closer than 0.48 m. Show it again only at 0.58 m, so it does not blink.
- Mark surfaces that the camera may pass through with a collision flag of their own (idea taken from the flags in Sollumz).

**Check:** walk through a door and down a narrow hall. The camera must not pass the ceiling, swap shoulder or blink the body.
For first person, see [hands, first person and characters](first-person-and-characters.md).

## 4. Doors that do not trap people

The leaf and its collider use one hinge transform. Earth Online turns 90 degrees in 0.45 s.

Testing only the new pose fails on a slow frame: 0.3 s moves the leaf 60 degrees (computed), past a person. Test the
whole swept arc before you move it. In the floor plan:

```
a  = angle of the person around the hinge, in the same zero as the leaf angle
a* = clamp(a, min(old, new), max(old, new))
d  = distance from the person to the leaf drawn at angle a* (a segment from the hinge)
block if d < r + e/2 + 0.015  and  d < distance at the old angle
r = capsule radius (m), e = leaf thickness (m), d in metres
```

The second condition lets a door that already touches someone move away. Keep the angles from wrapping at 180 degrees.

Doors and gates that open on approach:

| Rule | Value |
|---|---|
| Opens when the feet are within | 1.95 m (gate 1.85 m) |
| and a point 1.0 m above the feet is within this height of the handle | 1.35 m |
| Starts to close beyond | 2.40 m |

- Close by itself only what opened by approach, never what the player opened.
- A part waits while its next step would enter the body, and shows the player a way to step back.
- **Fails:** without the second radius the door flutters. Without the height test it opens from the floor above.
- **Check:** stand in the arc and step the door with a 0.3 s frame. Then stand on the threshold and on the storey above.

## 5. One resolver for every interaction

Doors, seats, lamps and people do not each listen for the key. They send candidates to one resolver.

1. Measure reach from the hand, 1.1 m above the feet. Never use the camera distance instead. Earth Online's doors
   have a reach of 2.15 m.
2. Keep a candidate only if both the hand and the camera have a clear ray to it. Stop each ray 0.16 m short of the target, so
   the object does not block itself.
3. It is aimed at if the ray through the centre of the screen hits it, or if the aim misses its centre by no more than its radius:
   0.31, 0.25 or 0.18 screen heights, by kind of object. What is not aimed at gets no prompt, and stays only as a possible dot.
4. Score it, and take the lowest: `score = miss + 0.008 * hand distance` (miss in screen heights, distance in m). A direct hit
   scores `-1 + 0.01 * ray distance`, so it always wins: without this, aiming at the edge of a large object finds nothing.
5. Show a prompt for the winner only, if it is aimed at, plus at most 3 small dots for other things to discover.

**Fails without it:** prompts through walls, actions from a far camera, two prompts fighting.
**Check:** a test with a wall between hand and lamp removes both action and dot. Pulling the camera closer adds no reach.

## 6. Props that are installed right

**Gate every file** with a script that reads the plan and the models, with no engine. It fails, with item and reason, if:

- a file is missing, or nothing reads a file;
- size in bytes or hash differs from the source record;
- the licence is not on your list (see [where to get assets](where-to-get-assets.md)), or a record holds a home folder path;
- a model differs from the size table by more than 5 mm;
- a moving part has no file, or a lamp's light point is outside the lamp;
- at rest, a separate part neither overlaps the body nor lies within 3 mm of it, directly or through another joined part;
- the origin misses its mount (floor, wall or ceiling) by more than 2 mm, or a screen or label faces the wrong way.

**Check the gate:** change one size by 1 cm and move one part by 5 mm. Both must fail.

| Fitting | Size used |
|---|---|
| Counter slab height | 0.876 to 0.914 m |
| Bottom of a wall cabinet | 1.372 m |
| Full mattress | 1.372 x 1.905 m |
| Coat hook height | about 1.65 m |
| Armchair, width x height x depth | 0.82 x 1.02 x 0.99 m |

**In the game:**

- **Colliders by height.** None if an item is under 0.05 m high, or under 0.25 m and standing on something. Otherwise rugs and
  books snag the capsule. Check: walk over a rug and past a loaded table.
- **True metres in a stretched plan.** If a house plan is stretched or skewed to fit a lot, give each furniture group the
  inverse about its own anchor, for meshes and collision boxes alike. Check that a chair keeps its size and right angles.
- **Loading.** Load a house's items at 16 m, drop them at 22 m, always keep those within 4 m, hold at most 2 houses. The keep
  radius is wider than the 3 m test of what you face, so turning the head swaps nothing.

## 7. Text that reads over a 3D scene

A fixed shadow is too weak over white and too heavy elsewhere. Solve its strength instead. Earth Online puts
a soft dark Gaussian halo behind the text (colour 4, 8, 14 of 255, sigma 6 px, padded by 2.5 sigma) and blends in linear light.

The formula below is ours, written from that description. All `L` are linear relative luminance.

```
Lmax = (Ltext + 0.05) / R - 0.05                    brightest background that still passes
a    = (Lbg - Lmax) / (c * (Lbg - Lhalo))           halo opacity, then round up to 1/255
Ltext = text, R = ratio wanted (4.5), Lbg = brightest possible background where you blend,
Lhalo = halo colour, c = smallest share of the halo reaching any point of the text's line box (0..1)
a <= 0: no halo needed.   a > 1: a halo cannot do it, use a solid panel.
```

| White text, R = 4.5, halo as above, `c` = 1 (computed) | `Lbg` = 1 | 4 | 16 |
|---|---|---|---|
| Opacity `a` | 0.82 | 0.955 | 0.989 |

With `c` = 0.95 the last two have no answer. 4 and 16 are bright HDR backgrounds, if you blend before tone mapping.

**Measure the result from pixels.** Theme colours say nothing about a moving scene. For light text, on a capture of each label
over the brightest frame you can make:

1. Text luminance: the median of the pixels in the text box at or above 0.98 times their 96th percentile.
2. Background: a ring 2 to 3 px outside the ink. Take its 90th percentile.
3. Pass only if `(Ltext+0.05) / (Lring+0.05) >= 4.5`, and no pixel in a 4 px margin is brighter than
   `(Ltext+0.05)/4.5 - 0.05`.

**Name tags** must not cover faces. Sort by depth. Try the home spot, then up to 4 rows with three sideways shifts, nearest
first. Take a spot free of other tags and other heads, else free of tags, else drop the tag. Give a moved tag a leader line.

**Frosted panels:** blur the background at quarter resolution, then tint by its brightness. In HDR, do not multiply the
interface by the scene exposure. The source aims at about 0.3 ms for this.

---

[Sources, one by one](../sources/README.md)
