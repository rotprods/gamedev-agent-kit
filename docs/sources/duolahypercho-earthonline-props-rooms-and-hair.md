# duolahypercho/earthonline: props, rooms and hair

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Strong numbers and checks for rooms, props, hair and HUD; the engine is custom Rust/wgpu and the UE-derived shaders must not be copied.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 (own code); some hair/skin shaders adapted from Unreal Engine under its EULA; assets licensed per item |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 427 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Interaction resolver"]
  n1["House interactions"]
  n2["Door leaf"]
  n3["Furniture dimensions"]
  n4["Item streaming"]
  n5["Follow camera"]
  n6["Street furniture walk"]
  n7["Structure clearance"]
  n8["Item build scripts"]
  n9["Installed check"]
  n10["Groom export"]
  n11["Human verify"]
  n12["Strand renderer"]
  n13["HUD screens"]
  n14["Contrast meter"]
  n1 -->|feeds| n0
  n2 -->|feeds| n1
  n0 -->|draws| n13
  n3 -->|configures| n4
  n8 -->|feeds| n9
  n9 -->|checks| n4
  n4 -->|feeds| n1
  n5 -->|feeds| n0
  n7 -->|checks| n6
  n10 -->|streams| n12
  n11 -->|checks| n10
  n14 -->|checks| n13
```

- **Interaction resolver**: picks one target from all providers (`native/eo-app/src/interaction.rs`)
- **House interactions**: doors, gates, seats, lamps, switches (`native/eo-app/src/house_interact.rs`)
- **Door leaf**: swept-arc blocking and collider (`native/eo-app/src/house/door.rs`)
- **Furniture dimensions**: undoes lot stretch per group (`native/eo-app/src/house/dimensions.rs`)
- **Item streaming**: loads household items and colliders (`native/eo-app/src/house_items.rs`)
- **Follow camera**: outdoor, indoor and elevator modes (`native/eo-player/src/camera.rs`)
- **Street furniture walk**: places items with refusal reasons (`native/eo-props/src/furniture/mod.rs`)
- **Structure clearance**: removes props that pierce decks (`native/eo-props/src/clearance.rs`)
- **Item build scripts**: Blender scripts making GLB, parts, collision, provenance (`scripts/assets/household-items/items/src-scripts/check.py`)
- **Installed check**: plain Python gate on installed items (`scripts/assets/household-items/check_installed.py`)
- **Groom export**: roots and guides for strand hair (`scripts/blender-humans/export_strand_grooms.py`)
- **Human verify**: morph, root and GLB assertions (`scripts/blender-humans/verify_original.py`)
- **Strand renderer**: LOD budget, sim and shading jobs (`native/eo-render/src/people_strands.rs`)
- **HUD screens**: labels, halos, pins over the 3D view (`native/eo-ui/src/screens.rs`)
- **Contrast meter**: measures text on rendered pixels (`native/eo-ui/src/contrast.rs`)

## What we took from it

### Give the third-person camera a separate indoor mode

Outdoors the walk boom is 4.43 m. Indoors it is 2.25 m walking and 2.55 m running, shoulder offset 0.24 m, lens height 1.66 m, FOV 56 to 59, and 0.34 m is kept under the ceiling. Indoor mode also turns off the upward rise and the sideways swing that the outdoor camera uses against walls, and keeps one shoulder side. The body is hidden when the camera is closer than 0.48 m and shown again at 0.58 m. [`camera.rs:130`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/camera.rs#L130)

- Solves: An outdoor boom in a room rises into the ceiling, whips at doorways and flips shoulders.
- Check: Walk through a door and along a narrow hall. The camera must not pass the ceiling, swap shoulder or blink the body.

### One resolver picks a single interaction target, measured from the hand

All providers (doors, seats, lamps, vehicles, people) submit candidates to one resolver. Reach is measured from the hand, 1.1 m above the feet, and the camera distance never replaces it. A candidate is kept only if both the hand and the camera have a clear ray to it; the ray stops 0.16 m short so the object does not block itself. The score is the aim miss on screen plus 0.008 times hand distance, with aim radii of 0.31, 0.25 or 0.18 screen heights by object size. Only the winner shows a prompt, plus at most 3 small discovery dots. [`interaction.rs:282`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/interaction.rs#L282)

- Solves: It stops prompts through walls, remote actions from a far third-person camera, and two prompts fighting.
- Check: Unit test: a wall between hand and lamp removes both action and dot; moving the camera closer does not extend reach.

### Compute the halo behind HUD text from the contrast it must reach

Text over a live 3D scene gets a soft dark gaussian shadow (colour 4,8,14, sigma 6 px, padded 2.5 sigma). Its alpha is not tuned by eye. It is solved from the brightest possible background, the luminance the text needs, the halo luminance and the gaussian coverage at the line box, then rounded up to 8 bits. Blending is in linear light. [`screens.rs:2793`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-ui/src/screens.rs#L2793)

- Solves: A fixed shadow strength fails over white walls and sky and is too heavy elsewhere.
- Check: Render the label over pure white and over HDR whites of 4 and 16, then measure it (next claim).

### Measure HUD text contrast from the rendered pixels

Take glyph luminance as the median of pixels in the text box at or above 0.98 times the 96th percentile. Take background from a ring 2 to 3 px outside the ink. Pass only if the ratio against the 90th percentile of the ring is at least 4.5 and no pixel in a 4 px margin is brighter than (Ltext+0.05)/4.5-0.05. [`contrast.rs:110`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-ui/src/contrast.rs#L110)

- Solves: A contrast formula on theme colours says nothing when the background is a moving 3D scene.
- Check: Run it on a capture of each HUD label over the brightest frame you can produce.

### Thinner strand hair at distance must get wider

Scalp keeps 100% of strands up to 6 m, falls to 50% at 11 m and 25% at 16 m, and is replaced by cards beyond. Beards and brows keep 100% to 4.5 m, fall to 35% at 9.5 m, then stop. The remaining strands are widened by 1/sqrt(kept share), capped at 2.2. [`people_strands.rs:1140`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/people_strands.rs#L1140)

- Solves: Dropping strands alone makes hair look thin and see-through as the camera moves away.
- Check: Capture one head at 3, 8 and 14 m and compare the covered area of the hair.

### Draw sub-pixel strands as coverage, not as thicker geometry

A strand is never drawn thinner than 0.54 px (0.40 for facial hair); its alpha is then scaled by (true radius / drawn radius)^0.72, clamped to 0.32 to 1. Facial hair uses the plain ratio with a floor of 0.06. A measured path uses a box filter instead: alpha is the overlap of the strand with the pixel, with no alpha floor. The file says parts are adapted from Unreal Engine code, so learn the idea and do not copy it. [`people_hero_strands.wgsl:537`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/people_hero_strands.wgsl#L537)

- Solves: Thin strands either shimmer or turn into thick wires.
- Check: Orbit slowly at 3 m and look for crawling; count brow pixels against a reference.

### Lash and brow roots must stay on the same skin point for every morph

For every shape key: each root stays within 0.2 mm of the skin and not above it; lash length drift stays under 0.02 mm; root motion equals the motion of the same skin triangle point, within 0.02 mm. Nearest-surface distance alone is not enough, because a detached upper lash can touch the closed lower lid and pass. [`verify_original.py:137`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/verify_original.py#L137)

- Solves: Blink is where lashes visibly detach.
- Check: Run over all keys in the build and fail on any slip.

### Check every installed prop against the sizes the level plan expects

One plain Python script reads the plan files and the GLBs without any engine. It fails with item and reason when: a needed file is missing or nothing reads a file; bytes or SHA-256 differ from the provenance; the licence is not CC0, CC-BY or own; a moving part has no file; a lamp point is outside its item; a model size differs from the maker table by more than 5 mm; or a record holds a home folder path. [`check_installed.py:39`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/check_installed.py#L39)

- Solves: It catches stale size tables, orphan files and licence holes at once.
- Check: Change one size by 1 cm and confirm it fails.

### Accept a triangle reduction only if distance and picture both pass

Limits: 99.9% of the surface within 0.5 mm and all within 1 mm in both directions; UV slide at most 1 texel of a 2048 map at the 99th percentile; same materials and names; renders at 0.5 and 1.5 m where any 12x12 px mean differs by at most 8 of 255. The author reports a coat inside all geometric limits still went 33 of 255 darker. [`THIN.md:13`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/things/thin/THIN.md#L13)

- Solves: Decimation tools report geometric error, which misses shading changes.
- Check: Render both and difference 12 px blocks.

### Place street furniture with ordered refusal tests and named reasons

Each kind has a zone (kerb, middle, building), radius, depth, minimum footway width, gap and height. A seat is refused with a named reason: in a kerb ramp, yield span, driveway or garage cut; past the kerb (0.05 m tolerance) or property line; blocking the through route; overlapping another item; on the road; inside a building. Wall items are probed back in 0.12 m steps until 0.02 to 0.55 m from the facade. [`mod.rs:2654`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-props/src/furniture/mod.rs#L2654)

- Solves: Counting reasons shows why a street is empty or cluttered.
- Check: Log reject counts per reason and place items on a narrow footway.

### Count stand-ins and unsourced placements so they can only fall

A generated table lists for each prop kind how many are placed, what draws it (measured model or code primitive) and where positions come from (survey record or rule). Two totals are tracked: instances drawn as stand-ins and instances placed by unsourced rules. The stated gate is that these counts only fall. [`PROPS-INVENTORY.md:4`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/Docs/PROPS-INVENTORY.md#L4)

- Solves: It turns "is this world real" into numbers an agent cannot talk around.
- Check: Regenerate the table in CI and fail if a total rises.

### Subsurface pass bleeds skin over hair fringes

Symptom: a skin-coloured smear along the hairline. Cause: semi-transparent strand pixels are present when the screen-space skin blur runs. Fix: draw hair twice. The opaque core (coverage above 0.28) writes depth before; the soft fringe is alpha blended after the subsurface pass. [`people_hero_strands.wgsl:394`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/people_hero_strands.wgsl#L394)

- Solves: It decides the pass order of a character renderer.
- Check: Toggle the skin blur and compare the hairline pixels.

### Simulate strand sway relative to the skin it grows from

Each root is re-skinned from the live morphed triangle with barycentrics. Sway is stored as an offset from the rest shape, so walking does not stretch or detach hair. Flex is (1-stiffness)*t^2, offset is capped at 18 mm, segment length is restored each step, and a head sphere pushes a point out only if its rest point was outside. A root jump over 0.35 m resets the history (teleport, respawn). [`people_hero_strands.wgsl:170`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/people_hero_strands.wgsl#L170)

- Solves: World-space sim lags behind a walking body and explodes on teleport.
- Check: Teleport the character and toggle a morph; no strand may streak or leave the skin.

### A white COLOR_0 silently drops skin shading in the exported GLB

Symptom: eye sockets, lip edges and ears look flat in another viewer. Cause: the export put a white colour set first and many viewers read only the first. Check after export that COLOR_0 of the skin has more than 100 different colours. The same script also re-reads the GLB and compares morph target names, skin joints against deform bones and texture byte hashes. [`verify_original.py:440`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/verify_original.py#L440)

- Solves: The Blender view stays correct, so nobody sees it until the engine.
- Check: Parse the GLB and count unique COLOR_0 values.

### Sample hair roots by the density at each root, not per triangle

Scatter 12 times more candidate roots than needed (at least 24000) uniformly over a padded triangle mask, evaluate the brow or beard density at every candidate point, then draw the roots from that. Deciding density once per 5 mm triangle gives jagged bites in eyebrow and beard edges. [`export_strand_grooms.py:133`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/export_strand_grooms.py#L133)

- Solves: Hairline edges are the first thing seen in close-up.
- Check: Render the brow mask as points and look for triangle-shaped steps.

### Push groom control points outside every morphed head, not one head

Scalp control points are kept at least 5.2 mm outside the neutral head and every morphed head mesh, using a BVH search up to 18 mm and pushes of at most 12 mm. Each morph is first moved to the same skull centre, so only shape differences lift hair, not height. [`export_strand_grooms.py:163`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/blender-humans/export_strand_grooms.py#L163)

- Solves: A groom fitted to one head leaves bald ovals on heads with a different cranium.
- Check: Count control points inside each head variant; it must be zero.

### Block a swinging door over the whole swept arc, not at the new pose

Before moving the leaf, take the angle of the person around the hinge and clamp it into the range from the old to the new angle. Test clearance at that angle. Block only if clearance is under capsule radius plus half leaf thickness plus 0.015 m and is getting smaller, so the door can still reverse away. The leaf and its collider use one hinge transform, 90 degrees in 0.45 s, reach 2.15 m. [`door.rs:149`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/house/door.rs#L149)

- Solves: On a slow frame the leaf jumps past a person and traps or clips them.
- Check: Step the door with a 0.3 s frame while a capsule stands in the arc.

### Auto-open parts on approach, with hysteresis and no crushing

A door or gate opens when the feet are within reach (1.95 m, gate 1.85 m) and within 1.35 m of handle height, and leaves at 2.40 m. It closes by itself only if it was opened by approach, not by the player. A moving part waits while its next step would enter the body, and reports a way for the player to step back. [`house_interact.rs:738`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/house_interact.rs#L738)

- Solves: Without the second radius the door flutters; without the vertical test it opens from the floor above.
- Check: Stand on the threshold and on the storey above; nothing may move or push the player.

### Keep furniture in true metres inside a skewed or scaled floor plan

The house is stretched to fit its map lot. Each furniture group gets the inverse of that stretch about its own anchor, applied to meshes and collision boxes alike. A test checks that a 0.50 x 0.57 m chair with a 0.454 m seat keeps exact size on rotated, skewed and scaled lots. [`dimensions.rs:39`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/house/dimensions.rs#L39)

- Solves: Fitting a plan to a real footprint otherwise makes wide chairs and leaning tables.
- Check: Transform a chair on a skewed lot and measure its world edges and right angles.

### Choose colliders by height so small clutter does not block walking

An item gets no collider if it is under 0.05 m high, or under 0.25 m high and standing on something. Items stream per house: load at 16 m, drop at 22 m, keep within 4 m, with at most 2 houses held. The keep radius is larger than the 3 m facing test, so turning your head swaps nothing. [`house_items.rs:898`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/house_items.rs#L898)

- Solves: Books on a table and rugs otherwise snag the capsule.
- Check: Walk over rugs and past a loaded table; turn on the spot and watch for reload.

### Fail a prop whose moving part floats off its body

At rest, each separate part must overlap or lie within 3 mm of the body, directly or through another joined part (a jointed lamp is a chain). The same script checks the origin fits its mount (floor, wall or ceiling) within 2 mm, that a screen or label faces the front axis, and that all files of one item carry identical maps per material name. [`check.py:150`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/items/src-scripts/check.py#L150)

- Solves: Split exports lose pivots and frames without anyone seeing it in a single render.
- Check: Move a part 5 mm away and run the check.

### Find holes and flipped faces by painting back faces red from 8 views

Replace all materials with a shader that shows back faces red and front faces green, render 8 directions at two elevations, and report mean and worst share of red pixels. Keep the worst image. [`check.py:67`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/items/src-scripts/check.py#L67)

- Solves: Normals math passes on some open meshes that visibly show their inside.
- Check: Delete one face of a box and see the share rise.

### Real sizes used for household and street fittings

Counter slab 0.876 to 0.914 m; wall cabinet bottom at 1.372 m. From the soft items: full mattress 1.372 x 1.905 m, coat hook about 1.65 m, armchair 0.82 wide x 1.02 high x 0.99 deep. Props keep 0.3 m from road structures. [`HARD.md:35`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/scripts/assets/household-items/hard/HARD.md#L35)

- Solves: Ready anchors for rooms.
- Check: Measure the exported bounds.

### Lay name tags so they never cover another face

Sort tags by depth. Try the home spot, then up to 4 rows times three horizontal shifts, nearest first. Take the first free of other tags and other heads, else free of tags, else drop it. A moved tag gets a leader line. [`screens.rs:232`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-ui/src/screens.rs#L232)

- Solves: Plain screen-space labels stack and hide faces.
- Check: Line up five people behind each other and capture.

### Cheap frosted glass: quarter resolution dual Kawase blur

Blur the backdrop at quarter resolution with a 5-tap down (/8) and 8-tap up (/12). Convert linear to sRGB only on the first read. The panel then tints by backdrop brightness, and UI output is multiplied by UI white only, not by scene exposure, in HDR. [`blur.wgsl:2`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-ui/src/blur.wgsl#L2)

- Solves: Full-resolution blur is too dear for a HUD budget of about 0.3 ms.
- Check: Time the UI pass with panels on.

### Far house mesh by vertex clustering at under one pixel

Far level merges vertices in 0.08 m cells, under 1 px at 120 m on 1080p. The cluster key includes coarse normal bits so hard edges stay. Objects under 36 indices are left out and interior-only objects cost nothing far away. [`lod.rs:36`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/house/lod.rs#L36)

- Solves: A simple level builder for authored rooms without a mesh simplifier.
- Check: Switch levels at 120 m and difference the two frames.

## What nobody has read

- native/eo-render/src/props_lib2: not sampled; prop sizes taken from placement code and item docs instead
- sandbox/characters: motion work already covered by another worker
- people_hero GPU shaders except hair, eye, strands: skin and eye basics already in digital-people.md
- house_interact.rs, camera.rs, signs, signals, overhead (most lines): read around the constants and branches only
- household-items Blender builders (hard, soft, floor, front .py): long modelling scripts; docs and check scripts read instead
- native/eo-ui widgets and menus: UI boilerplate
