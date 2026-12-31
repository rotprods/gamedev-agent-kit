# Levels measured from the character, and proven finishable by a script

Metrics, blockout order, sight lines, guidance, pacing and reachability checks.

**Trust.** **Run**: our own small models in Node ([scripts and output](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/level-design/RESULTS.md)). **Read**: source code and
engine documents. **Computed**: arithmetic. **Idea**: never tried. No engine or person played any of it. Sight, guidance and
pacing below are mostly ideas: we could not open a first-hand text on them.

Base order: [scenes and levels](scenes-and-levels.md), jump formulas in [rooms and
interface](rooms-and-interface.md), proof of clearing in [rules, balance and levels](rules-balance-and-levels.md). This guide
adds numbers and the graph check.
## Order of work
1. Freeze the character: capsule, eye heights, step, slope, speed, jump, crouch. One file.
2. Build a **metrics room** that holds every standard piece; walk and jump it before any level.
3. Draw the level as a graph: places, links, and what each link needs (walk, jump, drop, key, ability).
4. Blockout from the file's numbers, main route first. Run the reach check. Only then side routes, encounters, art.
5. When a character number changes, re-run the metrics room and the reach check on every level.
## Metrics: two real sets
| Value (read) | Source SDK 2013, units | Godot defaults |
|---|---|---|
| Body width x height | 32 x 72 hull | set per shape |
| Crouched height | 36 | - |
| Eye height standing / crouched | 64 / 28 | - |
| Step climbed without a jump | 18 (25 % of height) | navmesh climb 0.25 m, agent 1.5 m high |
| Jump | about 21 (160 u/s at gravity 600, Half-Life 2 build) | yours |
| Steepest floor | normal up-part 0.7, about 45.6 degrees | 45 degrees (`floor_max_angle`) |

Source's units and code are under a non-commercial licence: take the **proportions**, not the code.

**Derived from the body (idea, check each in the metrics room):**

| Piece | Rule |
|---|---|
| Stair riser | below the step height |
| Door | wider than the navmesh needs ([NPC navigation](npc-navigation.md), step 1), higher than the body plus camera |
| Corridor | two bodies pass: 2 x width + margin; a third-person camera needs more |
| Low cover | above the crouched height, below the standing eye: in Source units, between 36 and 64 |
| Full cover | above the standing eye with a margin |
| Jumpable gap or ledge | at most 0.8 to 0.9 of the measured jump (idea, see the table below) |
| Impossible gap | clearly beyond it, 1.2 or more, so nobody keeps trying |
## Measure the jump in the controller
**Run:** with the constants of the published Celeste player code (jump 105, gravity 900), `v^2 / (2g)` says 6.1 pixels. The
controller (our rewrite of it) gives 28.5 pixels with the button held and 7 with a one-tick tap, at 60 Hz. The jump speed is
held for 0.2 s and gravity halves near the top. The held jump is 4.6 times what the formula says.

**Run:** integrator and tick rate change the height too. Speed 160, gravity 600: all gravity then move gives 18.7 at 30 Hz,
20.1 at 66 Hz, 20.7 at 120 Hz; half, move, half gives 21.3 at all three.

So record `t, x, y` of real jumps (standing, running, tap, held) and build the level metrics from the log. Forgiveness such as
0.1 s of coyote time and a 4 pixel corner correction (read, Celeste) widens what is possible: decide whether the level may
depend on it.
## Prove it can be finished
1. Nodes: every surface you can stand on. Links: `walk`, `jump`, `drop` (one way), `door needs key`.
2. A jump link exists if the arc, going down, crosses the landing height past the gap. Sweep between ticks, as collision does.
3. Search from the start. State is (place, keys, abilities), so a key behind its own door is found.
4. **Also search back from the goal.** A place reachable from the start but not able to reach the goal or a checkpoint is a
   soft lock (idea).
5. Check body clearance along the arc, not just at the ends (ours did not).
6. Fail the build with the positions that are lost, and draw them on a top or side view.

In 3D, use the navmesh for walking and add jump and drop links from the measured arc. Unity's surface can generate such links
(read, not run).

**Run:** 300 generated levels of 40 platforms, jumps placed within a share `fill` of the design jump.

| fill | exact jump | height 5 % low | 10 % low | 20 % low |
|---|---|---|---|---|
| 1.00 | 2 % unfinishable | 96 % | 100 % | 100 % |
| 0.95 | 0 % | 28 % | 96 % | 100 % |
| 0.90 | 0 % | 0 % | 38 % | 100 % |
| 0.80 | 0 % | 0 % | 0 % | 42 % |

- In this generator an error of half the margin lost nothing. An error equal to the margin broke 28 to 42 % of levels.
- The common integrator at 60 Hz (not the exact one) left 95, 25, 0 and 0 % of levels unfinishable at those fills. At 30 Hz it
  left 100, 94, 27 and 0 %. A frame-rate change can break a shipped level.
- A lost platform cuts everything after it: at 10 % error and fill 0.9, a mean of 8.5 of 40 platforms were lost.

## Sight lines
- List what must be seen from where: the goal or a landmark from each junction; the next step from each landing.
- **Check by script (idea):** every 2 m of the main route, cast rays from eye height to the landmark's points. Report the
  longest stretch with none visible.
- For combat, measure the longest clear ray per area against weapon range, and count directions that see each cover spot.
- Test from both eye heights and with the real camera, which in third person sees over walls the character cannot.

## Guidance
Ways to pull the eye (idea): light on the exit, one colour or material only for what can be used, a tall landmark, lines in
the floor, movement. Test with a person who has not seen the map: record where they go first and where they stop for 10 s. A
bot proves a route exists, not that anyone finds it. Keep the climbable marking consistent: one exception teaches players to
try every wall.

## Pacing
Write the route as segments with a kind (safe, travel, puzzle, fight, reward), an expected duration and an intensity 0 to 5.
Introduce a move alone and safe, then under risk, then combined with another (idea). **Check by script:** walk the route at
run speed, plot intensity against time, flag two peaks without rest or a long flat stretch. Then time real players.

## In each engine (not run)
**Unity:** ProBuilder for shapes; AI Navigation can generate jump and drop links. **Unreal:** documents not read. **Godot:**
CSG and GridMap for blockout; `CharacterBody3D` floor angle 45 degrees, floor snap 0.1 by default (read). **Web / own:** boxes
from data, so the reach graph comes from the same file as the level.

## Sources (opened 2026-12-31)
[source-sdk-2013](https://github.com/ValveSoftware/source-sdk-2013) (Source 1 SDK licence, non-commercial): `gamerules.cpp`,
`gamemovement.cpp`, `gamemovement.h`, `movevars_shared.cpp`; [Celeste](https://github.com/NoelFB/Celeste) (MIT):
`Source/Player/Player.cs`; [godot](https://github.com/godotengine/godot) (MIT): `doc/classes/CharacterBody3D.xml`,
`navigation_mesh.h`; [godot-docs](https://github.com/godotengine/godot-docs) (CC BY 3.0): `using_gridmaps.rst`,
`csg_tools.rst`; [ProBuilder documents](https://github.com/needle-mirror/com.unity.probuilder), [AI Navigation
NavMeshSurface](https://github.com/needle-mirror/com.unity.ai.navigation);
[Mario-AI-Framework](https://github.com/amidos2006/Mario-AI-Framework) README:
the latter ships search agents that play generated levels, another way to prove a level can be finished.
