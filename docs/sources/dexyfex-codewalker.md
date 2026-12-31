# dexyfex/CodeWalker

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Working reader and renderer of a shipped open world's data; the design is visible, the code is not reusable.

| | |
|---|---|
| Repository | [dexyfex/CodeWalker](https://github.com/dexyfex/CodeWalker), commit `485d56bec0` |
| Licence | none found (no licence file; Notice.txt gives copyright only, plus third party MIT and GPL notices): learn the idea only |
| Verdict | **learn**: take the ideas, not the code |
| Read | 2 %: 240 of 12253 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["World space"]
  n1["Section quadtree"]
  n2["Map section"]
  n3["Object types"]
  n4["LOD manager"]
  n5["Interior"]
  n6["Grass batches"]
  n7["LOD and distant lights"]
  n8["Timecycle"]
  n9["Weather"]
  n10["Water quads"]
  n11["Collision"]
  n12["Navmesh build"]
  n13["Shaders"]
  n1 -->|feeds| n0
  n2 -->|feeds| n1
  n3 -->|configures| n2
  n0 -->|feeds| n4
  n4 -->|draws| n13
  n5 -->|feeds| n4
  n4 -->|configures| n7
  n6 -->|draws| n13
  n8 -->|feeds| n9
  n9 -->|configures| n13
  n10 -->|draws| n13
  n11 -->|feeds| n12
  n0 -->|calls| n11
```

- **World space**: picks visible map sections and collision (`CodeWalker.Core/World/Space.cs`)
- **Section quadtree**: finds sections by streaming or content box (`CodeWalker.Core/World/Space.cs`)
- **Map section**: entities, parent, two extents, flags (`CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs`)
- **Object types**: bounds, LOD distance, time flags, interiors (`CodeWalker.Core/GameFiles/MetaTypes/Archetype.cs`)
- **LOD manager**: swaps parents and children (`CodeWalker/Rendering/Renderer.cs`)
- **Interior**: rooms, portals, entity sets (`CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs`)
- **Grass batches**: quantised instances (`CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs`)
- **LOD and distant lights**: far lighting (`CodeWalker/Rendering/Renderer.cs`)
- **Timecycle**: time samples (`CodeWalker.Core/World/Timecycle.cs`)
- **Weather**: per weather tables (`CodeWalker.Core/World/Weather.cs`)
- **Water quads**: flat water, calming and wave areas (`CodeWalker.Core/World/Water.cs`)
- **Collision**: material bitfield per polygon (`CodeWalker.Core/GameFiles/Resources/Bounds.cs`)
- **Navmesh build**: polygon flags from materials (`CodeWalker/Project/Panels/GenerateNavMeshPanel.cs`)
- **Shaders**: wind, tint, terrain, grass (`CodeWalker.Shaders/BasicVS.hlsli`)

## What we took from it

### Swap parent for children only when all children are loaded

Each LOD node knows how many children it has. The renderer replaces a parent with its children only when every child is loaded AND (the camera is within the parent's child LOD distance OR any child is within its own LOD distance). Otherwise the parent stays on screen. Never draw both. [`Renderer.cs:4219`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Rendering/Renderer.cs#L4219)

- Solves: Streaming then shows no holes and no double draw while children arrive.
- Check: Throttle loading and fly towards a block: the coarse model must stay until the whole set swaps in one frame.

### Two boxes per map cell: content box and streaming box

Each map section stores two AABBs. The entities box holds the geometry. The streaming box is that geometry grown by each entity's LOD distance. A section is wanted when the camera is inside its streaming box; ray and box queries use the tight content box. [`YmapFile.cs:1478`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs#L1478)

- Solves: One load radius per tile cannot serve both a bench (short range) and a tower (long range).
- Check: Put one far-visible object in a small tile; the tile must load from that object's range, not from a global radius.

### Interiors are rooms joined by four-corner portals

An interior asset holds rooms (AABB, blend, two timecycle names, flags, floor id, exterior visibility depth, attached object indices) and portals (room from, room to, four corners, flags, opacity, mirror priority, audio occlusion, attached objects). Entity sets are optional groups that can be switched per instance. Doors and windows attach to portals, furniture to rooms. [`MetaTypes.cs:2452`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/MetaTypes/MetaTypes.cs#L2452)

- Solves: One data model drives visibility, lighting mood, sound occlusion and interior variants.
- Check: Stand outside a closed room: nothing inside is drawn unless a portal chain to it is on screen.

### Time of day is a table with hold then linear blend

The clock file is a list of samples, each with an hour and a duration. A sample holds unchanged for its duration and then blends linearly to the next: blend range = (next hour - this hour) - duration. Every look variable stores one value per sample. [`Timecycle.cs:85`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/World/Timecycle.cs#L85)

- Solves: Artists get flat plateaus (noon, night) and short transitions without curve editing.
- Check: Plot one variable over 24 h: flat segments followed by straight ramps, continuous at midnight.

### Weather and time are two nested lerps

Each weather type has its own table of variables by time sample, with separate regions (global, urban). The game first lerps between the two time samples inside a weather, then lerps between the current and the next weather by the change progress. [`Weather.cs:453`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/World/Weather.cs#L453)

- Solves: Any weather can change to any other at any hour with no authored transitions.
- Check: Force a weather change at sunset: no variable may jump.

### Far lights are a separate light system that yields to the real one

Distant lights are stored apart from the entities. When the high detail entity that owns a light is visible, the matching LOD light (found by hash) is switched off. [`Renderer.cs:4160`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Rendering/Renderer.cs#L4160)

- Solves: A city stays lit to the horizon with no double brightness up close.
- Check: Walk towards a street lamp: its brightness must not step up when the model streams in.

### Vertex colour drives wind: R sideways, G phase, B vertical

Foliage wind reads red as horizontal amount, green as phase (0..1 times 2 pi) and blue as vertical amount. The offset is sin(time + phase) times wind vector times (R,R,B). The shadow pass applies the same motion. [`Common.hlsli:88`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/Common.hlsli#L88)

- Solves: Per-leaf phase stops a tree moving as one block, and shadows stay attached.
- Check: Paint green flat and then random on one plant: flat moves as a block, random flutters. Shadows must move with it.

### Baked ambient in vertex colour, two channels

Static meshes carry natural (sky) occlusion in vertex red and artificial (interior or street light) ambient in green. Lighting multiplies the two ambient terms separately. [`Common.hlsli:142`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/Common.hlsli#L142)

- Solves: Interiors darken from the sky yet keep warm local fill at no texture cost, and the two follow time of day separately.
- Check: Set sky ambient to zero: only areas painted in green stay filled.

### Palette tint: vertex blue picks the column, the instance picks the row

Tinted shaders sample a small palette texture. U comes from vertex colour blue (which part of the mesh), V from a per-entity tint index (which variant). [`BasicVS.hlsli:353`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/BasicVS.hlsli#L353)

- Solves: One mesh and one material give many colour variants with no texture copies.
- Check: Place two instances with different tint index; only the painted zones change colour.

### Collision polygon material is a small bitfield

Each collision material entry is 8 bytes: material type (8 bits), procedural scatter id (8), room id (5), pedestrian density (3), 16 behaviour flags and a colour index. Material, room and crowd density are all read from the polygon under your feet. [`Bounds.cs:5178`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/Resources/Bounds.cs#L5178)

- Solves: Footstep sound, grip, spawn density and which room you are in come from one raycast.
- Check: Raycast down in each zone and print the decoded fields.

### Grass instance is 16 bytes, quantised inside its batch box

A grass instance stores position as three 16 bit values inside the batch AABB (scale 1/65535), terrain normal XY as two bytes, tint RGB, scale, baked AO and padding. The shader rebuilds position = batchMin + size*q. [`YmapFile.cs:2365`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs#L2365)

- Solves: Millions of blades fit in memory and follow terrain slope, colour and shading.
- Check: Precision = batch size / 65535: a 256 m batch gives about 4 mm.

### Grass batches are split by the longest axis until small

The editor splits a grass batch recursively along its longest horizontal axis until each part has a radius of at most 15 m. [`YmapFile.cs:2583`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/GameFiles/FileTypes/YmapFile.cs#L2583)

- Solves: Small batches can be culled and faded by distance.
- Check: Draw batch boxes: none should be long and thin or wider than the radius.

### Player pushes grass in the vertex shader

The grass vertex shader receives player collision parameters and offsets vertices in XY away from the player, weighted by a per-vertex channel. It picks one of 8 instance matrices by instance id and 7 to vary rotation and scale. [`BasicVS.hlsli:253`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/BasicVS.hlsli#L253)

- Solves: Grass reacts to the player with no physics, and repetition is broken with 8 variants.
- Check: Walk through a patch: tips bend away, roots stay.

### Terrain: four layers from two weights, mask chosen by vertex alpha

Four layers blend bilinearly: (L1,L2) by B and (L3,L4) by B, then the two results by G. Vertex alpha chooses between a mask texture on a second UV and the painted vertex colour. [`TerrainPS.hlsl:76`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/TerrainPS.hlsl#L76)

- Solves: Two numbers address four layers and always sum to one; painted and textured masks can mix on one mesh.
- Check: Paint G and B to the four corner values and see one pure layer each.

### Navmesh surface flags come from the collision material

When the navmesh is built, polygon flags such as road are set from the collision material of the source triangle, so AI data follows the collision paint and is not painted twice. [`GenerateNavMeshPanel.cs:778`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Project/Panels/GenerateNavMeshPanel.cs#L778)

- Solves: Keeps pathfinding and physics surfaces consistent.
- Check: Repaint a collision patch, rebuild, and check that the AI flag moved.

### Hour masks switch whole map sections and timed objects

A map section can carry a 24 bit hour mask and a weather list, and timed object types carry the same hour mask. The test is one shift and AND. [`Space.cs:1127`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/World/Space.cs#L1127)

- Solves: Lit windows, market stalls and night decals swap by time without scripts.
- Check: Scrub the clock through 24 hours and check each mask bit.

### Interior objects cast no sun shadow

Entities that belong to an interior are excluded from sun and moon shadow casting. [`Renderer.cs:3250`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Rendering/Renderer.cs#L3250)

- Solves: The building shell already blocks the sun, so furniture in shadow maps is wasted cost.
- Check: Compare shadow draw calls with an interior on screen before and after.

### Far light sprites grow with distance, then clamp

Distant lights are camera facing instanced quads of 16 bytes each. Size = intensity * min(distance, 50) and the quad offset is scaled by min(size*0.1, 3.0). [`DistantLightsVS.hlsl:43`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/DistantLightsVS.hlsl#L43)

- Solves: Keeps a far lamp at a visible pixel size without becoming huge.
- Check: Fly away from a lit area: points neither vanish below one pixel nor bloom into discs.

### A map section needs its parents loaded first

Visible sections are found by the streaming box, then the parent chain is followed and loaded as well. Children are not added until the parent section is available. [`Space.cs:1168`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Core/World/Space.cs#L1168)

- Solves: LOD links that cross files are never dangling.
- Check: Delay the parent file: the child must not appear.

### Grass batch culls by box grown by its LOD distance

A grass batch is skipped unless the camera is inside its AABB grown by the batch LOD distance (this viewer uses 0.75 of it), then it is sphere frustum culled. [`Renderer.cs:2673`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Rendering/Renderer.cs#L2673)

- Solves: A cheap box test drops far grass before any per instance work.
- Check: Count drawn batches while backing away.

### Low detail light file holds only position and colour; detail sits in a child

Far light positions and colours live in the parent map section. The child section holds shape, falloff and flags and indexes into the parent's arrays. [`Renderer.cs:2718`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker/Rendering/Renderer.cs#L2718)

- Solves: The far view loads a tiny file; full light data streams only when near.
- Check: A child without its parent must render nothing, not crash.

### Far trees are billboards expanded around one fixed up vector

Far tree LODs are points expanded in the vertex shader into quads that turn around a fixed up axis, with per tree size in a second UV set. [`TreesLodVS.hlsl:68`](https://github.com/dexyfex/CodeWalker/blob/485d56bec00262ed7fa472261cce7bbc6202b96e/CodeWalker.Shaders/TreesLodVS.hlsl#L68)

- Solves: Forests cost one quad per tree and never tip towards a high camera.
- Check: Orbit from above: trunks stay upright.

## What nobody has read

- CodeWalker/Project panels, Peds, Vehicles, Forms: editor UI
- GameFiles binary readers and writers beyond those cited: file format plumbing
- most .hlsl variants, WaterPS detail, shadow and deferred passes: viewer approximations, little design
- Ynd road nodes and audio, popzone, heightmap code: skimmed or skipped for budget
