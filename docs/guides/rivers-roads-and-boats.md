# Rivers, roads and boats

Rivers from the terrain, roads a vehicle could drive, and boats that float where the water is drawn. See also
[water](water.md) and [streets on real terrain](streets-on-real-terrain.md).

**How far to trust it.** We built and ran none of this. Unless a line says otherwise it was **read** in the code of
[Crest](https://github.com/wave-harmonic/crest), a Unity ocean system, or
[Unreal_mcp](https://github.com/ChiR24/Unreal_mcp), agent tools for Unreal. Their numbers are design choices,
not measurements. **Computed** means we did the arithmetic. **Idea** means nobody tried it.

## Decide first

| Question | Why |
|---|---|
| Which comes first? | Rivers: they change the ground, and roads must know where they are |
| Is a road planned, or does it exist on a map? | A planned road gets a grade limit. A real street keeps its real grade |
| Boats on the river? | Then game code needs height and flow too, not only the shader |

**When time is short:** steps 1, 3 and 5 for a river, 6 and 7 for a road, and the first point of step 8 for boats.

## 1. Let the terrain say where rivers go

Do not paint rivers over finished ground. Take them from the drainage of a height grid. Fill the hollows with **priority
flood** (always grow from the lowest cell reached so far, starting at the map edge), send each cell downhill, then add up
areas in reverse order. `A`, the catchment, is the area that drains through a cell.

```
q = all edge cells, each with fill = height, parent = none        a priority queue, lowest fill first
while q:  c = pop lowest;  add c to order
          for each of 8 neighbours n not yet seen:
              fill[n] = max(height[n], fill[c]);  parent[n] = c;  push n
down[c] = steepest lower neighbour by fill, else parent[c]        none for edge cells
A[c] = cell area;  for c in reversed(order):  if down[c]:  A[down[c]] += A[c]
```

- "Steepest" is the drop in `fill` per distance.
- The `parent` fallback matters: a filled hollow is flat, and "steepest lower neighbour" alone strands the water there.
- A channel is every cell with `A` over a threshold; the source's default is 2 % of the map.

This block is our writing of the method. We ran it on 40 small random grids: nothing drained uphill and no area was lost.

**Idea:** where `fill > height` there is a lake, with its surface at `fill`.

**Check:** colour the cells by `log(A)`: a tree of lines that reaches the edge, with no broken branches.

## 2. Width and depth grow with the catchment

```
width = 0.005 * sqrt(A)       metres, clamped to 1 .. 200          A = catchment area in square metres
depth = 0.005 * A^0.4         metres, clamped to 0.3 .. 50
```

Computed: a 4 x 4 km map at the 2 % threshold starts a river 2.8 m wide and 0.8 m deep; 100 km2 gives 50 m by 7.9 m. The powers
follow Leopold and Maddock's river measurements; the factors are the source's. To us large rivers look deep for their width:
lower the depth factor for broad shallow ones.

- Along a river the source uses `A = total A x share^(1/0.6)` (Hack's law), `share` at least 0.05. `share` is the flat distance
  from the source over river length. **Idea:** if you kept `A` from step 1, use that.
- The source puts the surface 10 cm above the filled ground. Carve the bed below it ([why](natural-places.md)).

## 3. One spline carries height, width and flow

Turn each channel into a curve whose points hold width, speed and height. Mesh, flow, foam and height queries all read it.

**Heights must never rise downstream.**

- After you move or thin points, set `z[i] = min(z[i], z[i-1])` (idea).
- Automatic curve tangents overshoot between falling points, and the river flows uphill there. Heights 10, 10, 6, 5.9, 5.9 m with
  Catmull-Rom tangents rise 0.30 m above the start (computed). In Unreal set every river point to `CurveClamped`. In your own
  code, use a monotone cubic: tangent 0 where the river is flat, else the mean of the two slopes, at most 3 times the smaller one
  (computed: no rise on 3,000 random falling profiles).

**The ribbon mesh** (Crest's recipe):

1. A cubic Bezier. Tangent direction: the mean of the two neighbour chords. Handle: 0.39 times the segment's chord. Four points in
   a diamond then give nearly a circle (computed: 0.5515 of the radius against 0.5523).
2. Sample every `16 / 2^(subdivisions + 1)` metres: 4 m at 1.
3. Offset left and right by **half** the radius (the radius is the full width) times a per-point factor, blended with smoothstep.
4. On each edge, where a point steps backwards against the spline direction, repeat the last good point. This stops folds on
   tight bends.
5. Smooth each edge 5 times: `p[i] = (p[i-1] + p[i+1]) / 2`, all read from the old list (the source). A point-to-point zigzag
   survives this (computed); to remove one use `p[i-1]/4 + p[i]/2 + p[i+1]/4` (idea).
6. Store per vertex: position across the river, a 1 to 0 fade across the ribbon for soft edges, and speed.

**A river above sea level** in an ocean system: draw the ribbon into a "base water height" channel as `ribbon y - sea level`,
with no blending. Waves, depth damping and hull clipping all add it. **Check:** on a river 20 m up, boats sit at 20 m.

**Closed loops:** Crest samples position and width over different segment counts, so on a loop widths and speeds slide away
from their points. Use one count and wrap the index.

**Check:** a tight bend in wireframe has no flipped triangles; on a loop, a point with 3 times the radius bulges at that point.

## 4. Flow from the same ribbon

- Flow is a two-channel velocity map in m/s. Each vertex writes `speed x the across-river direction turned 90 degrees`, faded
  near both banks. Default 2 m/s; a negative speed reverses it.
- Ribbons **add**. Where two overlap, the water runs twice as fast.
- Move a texture with the flow in two layers, half a period apart, so it never stretches for long:

```
P  = period in seconds = max(3 * texel width in metres, 1) for wave shape; 2 for fine normals
a  = frac(t / P)          b = frac(t / P + 0.5)          t = time, s
w(x) = 1 - abs(2*x - 1)                                  w(a) + w(b) = 1
result = w(a) * tex(pos - flow * (a - 0.5) * P) + w(b) * tex(pos - flow * (b - 0.5) * P)
```

The periods are Crest's (under 1 s pulsed visibly); the formula is the usual form of the method.
**Check:** show flow as colour: no bright patch at joins. Run 2 m/s for a minute: no smear, no fast pulse.

## 5. Check the river with a script

| Fail when | Limit |
|---|---|
| The surface rises in the flow direction | more than a small tolerance |
| The spline crosses itself | any |
| Ground stands above the surface (hidden water) | any |
| The surface stands high over the ground (floating water) | over 2 x depth + 3 m |
| The ground at a lake shore is far below the surface (a wall of water) | over 2 m |

Plant a fault to see each rule fail. In the Unreal Water plugin also check, before you spawn,
that the river mesh asset exists (without it the editor closes), then that a water zone and a material are there. After you edit
points, call `K2_SynchronizeAndBroadcastDataChange`.

## 6. Plan a road with limits of grade and turn

Search over **cell and heading** together (A*).

| Setting | Value |
|---|---|
| Cell size | at least `0.48 x turn radius` and 1 m; at most 400 cells a side |
| Grid direction | turned so that both ends are grid points |
| Headings | 16: the 8 neighbours and 8 knight moves (two cells one way, one the other) |
| Grade | reject a step that is steeper than the limit anywhere along it |
| Turn | allow it if `min(a, b) / (2 * tan(turn/2)) >= radius`, with `a`, `b` the two step lengths |
| Search margin round the ends | the largest of half their distance, 50 m, and half of `climb / grade` |
| Obstacles | grown by half the road width, except at the two ends |
| Defaults | grade 10 %, width 6 m, turn radius 15 m |

- At 0.48 radius per cell, a 26.6 degree turn from a straight step just passes and a 45 degree turn fails (computed), so bends
  are built from small turns.
- **Mark obstacles with a box the size of the cell**, 30 cm above ground to vehicle height. A ray per cell centre misses thin
  walls.
- **Cost function (idea):** length, plus a penalty for grade and for river cells, so that crossings are short and become bridges.
- **No road? Say why.** Search again with the grade limit at 1000 %. A path now means "too steep: this one climbs
  N %, raise the limit or lower the radius". No path means obstacles cut the ends apart. A search stopped by its budget claims
  neither.

## 7. Lay the road on the ground

Points that are right at grid nodes still sink into the crests between.

1. First straighten the searched path: merge points only if the run is clear and within the grade, the ground stays within
   25 cm of the straight line, and the turn radius holds. Look at most 64 steps ahead.
2. Trace the ground every 1 m between the route points.
3. For each stretch, lift it by 10 cm plus the largest rise of the ground above its straight line.
4. Raise the lower end of any stretch that is now too steep, and repeat until none is.

Fill the gaps this leaves under the road with a bank or a wall.

**Check:** trace down along the finished mesh: no point below ground. Measure grade and corner radius **on the laid points**, not
on the plan. **Idea:** then run the river checks again: a raised road can dam a river. Make each crossing a bridge or a ford
that you chose.

## 8. Boats that float at the drawn height

Height queries under sideways waves, buoyancy probes, drag and wakes are in [step 8 of the water guide](water.md), surf that
pushes in [surf and shore](surf-and-shore.md). In addition:

- **One function for the waves.** In one Crest path the shader scales gravity and chop and damps waves by depth, while the CPU
  height code uses a fixed 9.81, only the global chop and no damping. Boats then leave the water once somebody tunes the look,
  and the error grows with time. **Check:** set gravity scale 0.5 and chop 2, wait 60 s, compare the queried height with a ray
  cast on the drawn mesh.
- The query includes the river's base height, and drag is relative to water plus flow.
- **A cheap boat** for large numbers: one sample of height and normal, filtered to the boat's width. Only while `d > 0` (`d` =
  depth of the sample point, m), push up with `1.5 * d^3` m/s2, drag 3 up, 2 sideways, 1 forward, at 0.3 m below the centre of
  mass, and turn towards the water normal with torque `8 x cross(boat up, normal)`. A second sample a boat length away gives
  pitch. The push equals gravity only at `d` = 1.87 m (computed): offset the sample point to set the waterline.
- **Server without a GPU:** Crest's baked wave loop holds one sea level and no depth damping, so rivers at other heights and
  calm shallows will not match the clients.

## 9. Keep the water out of the hull

**Clip mask** (cuts a hole in the water), for open boats in waves. Draw a closed hull, lid included, from above into a
one-channel mask; Crest's shader is named for convex hulls.

1. Discard every fragment that is above the wave surface.
2. Back faces (the bottom) write 1. Then front faces (the deck) write 0.
3. The water shader cuts where the mask is over 0.5. So there is a hole only where the bottom is under water and the deck is not,
   and a swamped boat shows water again by itself.

Test each shape at the **displaced** water height (search 4 times, as for queries), or the rim drifts in choppy waves. The
mask has one value per map point, so a bridge or second hull above can cancel a hole. Ignore a shape whose bounds are more
than 1 m from the water under it (Crest itself calls this imperfect).

**Push down**, for calm water or low hulls. Draw the hull's back faces into the wave displacement with blend operation Min:
the hull height in the height channel, a huge value in the two sideways ones, at every level of detail. It ignores sideways
wave motion (an inference from the code).

**Check:** sink a boat slowly: the hole closes only when the deck goes under. A clipping object 5 m above a floating boat
changes nothing. Look into the hull as large waves pass.

[Sources, one by one](../sources/README.md)
