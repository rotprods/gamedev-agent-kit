# Navmeshes and crowds that do not strand characters

Bake settings, links, local avoidance and streaming for characters that walk a large world, with checks a script can run.

**Trust.** **Run**: ours, `recast-navigation` 0.44.0 ([scripts and output](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/npc-navigation/RESULTS.md)). **Read**: documents
and source. **Idea**: never tried. No editor was run. Unreal's documents could not be opened: nothing here is about Unreal.

**Decide first:** radius, height, step and slope per character size (each needs its own mesh or agent type). Also the
narrowest door, the longest path, the links and how many move at once. A navmesh is where the character's
**centre** may be, already shrunk by the radius (read, Godot). Lanes on roads are another layer: [walking and
crowds](walking-and-crowds.md).
## 1. Choose the cell from the narrowest door
Recast draws the world in cells, marks any cell a triangle touches, then removes `ceil(radius / cs)` cells from each side. So
a door loses more than `2 * radius`.

- **Unity's default** cell is `radius / 3`, cell height half the cell; its page says this captures doors. Big open areas: 1 or
  2 cells per radius. Tight interiors: 4 to 6. Over 8 rarely helps. Tile 256 cells (read).
- **Godot** defaults: cell 0.25 m, radius 0.5 m, height 1.5 m, climb 0.25 m, slope 45 degrees (read, source).
- **Recast demo** defaults: cell 0.3, cell height 0.2, radius 0.6, height 2.0, climb 0.9, edge error 1.3 (read).

**Run:** three cells per radius is no promise about doors. A 0.9 m door closed at all 20 grid positions for radius 0.35 and
0.4, with 3 cells and with 4. One wall, square to the grid. Smallest width open at every position (cell height 0.1 m):

| radius (2r) | cs 0.05 | cs 0.1 | cs 0.15 | cs 0.2 | cs 0.3 |
|---|---|---|---|---|---|
| 0.3 (0.6) | 0.70 | 0.80 | 0.90 | 1.20 | 1.20 |
| 0.4 (0.8) | 0.90 | 1.00 | 1.20 | 1.20 | 1.80 |
| 0.5 (1.0) | 1.10 | 1.20 | 1.50 | 1.60 | 1.80 |

A working rule from these rows (idea): door width at least `2 * ceil(r/cs) * cs + 3 * cs`, then test it. Coarse cells also
make the result depend on where the door falls on the grid: the same door opens in one house and not in the next.

- **Climb is rounded down, radius up** (read, Recast demo and Godot). Both divide 32-bit floats, where 0.3 / 0.1 gives 3 cells.
  A tool of yours in double precision gets `floor(0.3 / 0.1)` = 2 and loses the step (computed). Set cells directly.
- **A box has no inside.** A tall hollow mesh keeps a walkable floor inside it: an island that "nearest point" can pick (read,
  Godot: baking has no concept of inside). Fill it, or delete regions no path reaches (step 6).
- **Bake from collision shapes or simple stand-ins**, not the drawn meshes, and never from scaled source geometry (read,
  Godot).
## 2. Build in tiles, and know the ceilings
Read in the source: under 65535 vertices per tile, 6 per polygon, at most 65535 A* nodes per query. The demo splits 22 bits of
a polygon reference into tiles (up to 14) and polygons per tile, and pads each tile by `walkableRadius + 3` cells.

**Run**, one solo mesh, from `cs` 0.4 to 0.1: build time went from about 0.2 to 1.6 s on a 200 m map, and from 0.9 to 8 s on a
400 m map. There the polygons grew from 4700 to 7821. At 800 m the builds at 0.133 and 0.1 failed. Plan tiles early. Unity
does not remove a small region that straddles a tile edge (read).
## 3. Long paths fail quietly
**Run:** the JavaScript library's defaults are 2048 search nodes and 256 path polygons. Our routes were 1.4, 2.9 and 5.8 km long
(maps of 200, 400 and 800 m). `computePath` returned `success=true` for paths that stopped up to 166, 298 and 703 m short of the
goal (straight line). On success it returns no status flags: call `findPath` to read them.

Flag bits: `0x10` path array too small (raise the polygon limit), `0x20` out of search nodes (raise them, or path region by
region), `0x40` partial, goal not reached (a failure unless you want partial paths).

- With 65535 nodes and 4096 polygons every route arrived: 0.2 to 1.6 ms up to 400 m, 3 to 5 ms at 800 m (**run**).
- Raising only the nodes did not help: the 256 polygon limit still cut the path.
- An unreachable goal is the dearest query, since the search must exhaust the mesh (read, Godot). Cache "no route".
- **Check:** for each path, the distance from its last point to the goal is under one radius. Log the flags.
- Unity's agent goes to the closest reachable point when there is no full path, and may retry if Auto Repath is on (read).
- Do not re-path every frame. Re-path when the goal has moved past a threshold, and spread agents over frames (read, Godot).

## 4. Links: jumps, ladders, doors
A link only says that a route exists. **Nothing animates the character through it** (read, Godot: without your own code it
walks the straight line, over the gap). Unity: turn automatic traversal off where there is an animation.

- **Detour:** two points and an end radius, one bit for both directions, set when the tile is built.
- **Unity:** NavMesh Link with width, cost override, area type and an activated switch; surfaces can generate jump and drop
  links.
- **Godot:** an end snaps to the nearest polygon within 1.0 m by default, else the link is disabled.

**Check:** for every link, path from one end to the other and assert the path contains the link. Do it both ways when two-way.
Generate jump links from the character's metrics, not by eye: see [level design](level-design.md).

## 5. Local avoidance is not pathfinding
Avoidance moves agents apart for the next seconds. It cannot solve a dead end or a blocked route (read: Unity says carve).
Walls differ: Unity's and Detour's crowds also steer off navmesh edges (read). Godot's avoidance "has no information" from the
navmesh or physics, so give it obstacles.

**Detour crowd** (read, source): 6 neighbours per agent, 4 corners ahead, 100 path-search iterations per update shared by all,
look-ahead 2.5 s, weights for desired velocity 2.0, current 0.75, side 0.75, time to impact 2.5.

- **Long queues for paths:** with 100 iterations per update, many new targets at once make agents wait some frames (idea).
- **Two agents head on** with exactly opposite speeds cannot choose sides (read, Godot). Add a small per-agent bias.
- Godot: shorter time horizons make agents slow down less; lower `neighbor_distance` and `max_neighbors` cost less.
- Unity priority runs 0 to 99, lower is more important; an agent ignores less important ones.
- Obstacles that stop for good belong in the navmesh (carving or a tile rebuild), moving ones in avoidance (read, Unity).
- **Check:** send two streams through the narrowest door and count agents that move less than 0.1 m in 3 s.

## 6. Verify a whole map
1. Put a point at every door, spawn, shop counter, bench and job place.
2. Path from one hub to each and back. Fail on a missing path, the partial flag, or an end more than a radius away.
3. Take 1000 random navmesh points; each not reachable from the hub is an island. List their positions (idea).
4. Draw the failures from above and look at the picture.
5. Run it after every bake; keep the polygon and tile counts to spot a sudden change.

## Streaming in an open world
- Load and drop navmesh tiles with the terrain cells, with a ring of margin around every walking agent (idea).
- A path can only cross loaded tiles. Keep a coarse always-loaded graph of roads and doors for far travel, and ask the navmesh
  only for the next stretch (idea). The limits of step 3 are a second reason.
- **Godot chunks:** bake with a bounding box wider than the chunk plus a border size, so the radius shrink does not leave gaps
  at the seams (read).
- **Check:** path across every tile seam in both directions.
## Sources (opened 2026-12-31)
[recastnavigation](https://github.com/recastnavigation/recastnavigation) (zlib): demo `Sample*.cpp`, `RecastArea.cpp`,
`DetourCrowd.cpp`, `DetourNavMeshQuery.cpp`, `DetourNavMeshBuilder.cpp`, `DetourNavMesh.cpp`, headers; [recast-navigation on
npm](https://www.npmjs.com/package/recast-navigation) 0.44.0 (MIT), installed type files and code; Unity AI Navigation package
documents, mirrored at [needle-mirror](https://github.com/needle-mirror/com.unity.ai.navigation) (`NavMeshSurface`,
`NavInnerWorkings`, `NavMeshLink`, `CreateNavMeshLink`, `NavMeshAgent`); Godot documents, `tutorials/navigation/` of
[godot-docs](https://github.com/godotengine/godot-docs) (CC BY 3.0): navigation meshes, agents, links, optimizing performance;
[godot](https://github.com/godotengine/godot) (MIT): `scene/resources/navigation_mesh.h`,
`servers/navigation_3d/navigation_constants_3d.h`.
