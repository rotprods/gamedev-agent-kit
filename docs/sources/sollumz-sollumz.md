# Sollumz/Sollumz

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Best single list of validators and limits for this map format, from the authoring side.

| | |
|---|---|
| Repository | [Sollumz/Sollumz](https://github.com/Sollumz/Sollumz), commit `7a349a075f` |
| Licence | GPL-3.0-or-later (README): link, do not reuse code |
| Verdict | **link**: good to know that it exists |
| Read | 6 %: 190 of 3326 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Drawable export"]
  n1["Shader definitions"]
  n2["Vertex paint"]
  n3["Collision materials"]
  n4["Collision export"]
  n5["Type export"]
  n6["Portal tool"]
  n7["Partitioner"]
  n8["Extents"]
  n9["Map export"]
  n10["Light baker"]
  n11["Grass split"]
  n12["Occluders"]
  n2 -->|feeds| n1
  n1 -->|feeds| n0
  n3 -->|configures| n4
  n6 -->|feeds| n5
  n7 -->|feeds| n9
  n8 -->|feeds| n9
  n10 -->|feeds| n8
  n11 -->|feeds| n9
  n12 -->|feeds| n9
  n5 -->|feeds| n8
  n9 -->|checks| n7
```

- **Drawable export**: meshes, LOD levels, 16 bit splits (`ydr/ydrexport.py`)
- **Shader definitions**: preview of game materials (`ydr/gta5/shader_materials.py`)
- **Vertex paint**: terrain and channel painting (`editor_tools/vertex_paint/terrain.py`)
- **Collision materials**: table and flags (`ybn/collision_materials.py`)
- **Collision export**: validates and writes bounds (`ybn/ybnexport.py`)
- **Type export**: object types and interiors (`ytyp/ytypexport.py`)
- **Portal tool**: four corners from vertices (`ytyp/operators/portal.py`)
- **Partitioner**: splits map into sections (`ymap_next/partitioning.py`)
- **Extents**: content and streaming boxes (`ymap_next/extents.py`)
- **Map export**: links, counts, warnings (`ymap_next/ymapexport.py`)
- **Light baker**: far light files (`ymap_next/lod_lights/bake.py`)
- **Grass split**: lists within limits (`ymap_next/grass/__init__.py`)
- **Occluders**: box or mesh occluders (`ymap_next/occluders/box.py`)

## What we took from it

### A parent's child distance overrides the child's own LOD distance

Effective LOD distance = parent's child_lod_dist if non zero, else the entity's lod_dist, else (0 or below) the object type's lod_dist. Streaming boxes must be computed with this effective value. Using the entity value instead should make sections load late (inferred). [`extents.py:38`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/extents.py#L38)

- Solves: Gets streaming ranges right for hierarchical LOD.
- Check: Set child distance on a parent only and recompute: the child section's streaming box must change.

### Split a map into cells by role and range, then by KD tree

Auto partition keeps LOD and SLOD levels in the parent, gives each interior its own section, separates grass, and splits the rest at LOD distance 150 into long range and streamed groups. Each group is cut by a KD tree on the longest axis to at most 512 items, then small leaves are merged. [`partitioning.py:33`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/partitioning.py#L33)

- Solves: Long range objects do not force the streaming box of small props to be huge.
- Check: Script: every section has at most 512 items and no short range section has a streaming box inflated by a long range item.

### A LOD parent must be in the same file or the direct parent file

An export pass allows a parent link only inside one section or into the section's direct parent. Other links are written unlinked, are left out of the parent's child count, and are listed in a warning. [`ymapexport.py:253`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/ymapexport.py#L253)

- Solves: In the CodeWalker renderer a child count higher than what can load keeps the parent on screen for ever.
- Check: Script: for each entity with a parent, assert parent section is self or parent; assert child counts match.

### Link a far light to its near light by a hash of the quantised box

No shared id is stored. Both sides hash the world AABB of the object times 10, truncated to integers (a 0.1 m grid), plus the light index. Trap: moving or rotating the object after baking breaks the link, so bake last. [`bake.py:123`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/lod_lights/bake.py#L123)

- Solves: Lets two separately streamed files refer to the same lamp.
- Check: Move a lamp 0.2 m without rebaking: the far light no longer switches off and doubles.

### Far lights in three size classes with own range and cell size

Small, medium and large lights have far ranges 450, 950 and 2700 m; a section holds at most 1000 small, 3500 medium or 100 large. Medium needs falloff >= 10 and intensity >= 1. Lights with their own fade distance are not baked. [`bake.py:159`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/lod_lights/bake.py#L159)

- Solves: Few strong lights are visible very far; the many weak ones drop early.
- Check: Count lights per class and section after baking.

### Grass lists: at most 1023 instances and 256 m

Grass is split per type, recursively at the centroid of the longest horizontal axis (median if that fails), until a list has at most 1023 instances and spans at most 256 m. [`__init__.py:110`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/grass/__init__.py#L110)

- Solves: Bounds the draw batch and the 16 bit position precision.
- Check: Script: assert both limits on every list.

### The limbo room should hold at most 12 objects

Every interior has a room 0 (limbo) that stands for outside the rooms. Export warns when more than 12 entities are attached to it. [`mlo.py:16`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ytyp/properties/mlo.py#L16)

- Solves: Likely because limbo objects get little benefit from portal culling (the reason is not in the code).
- Check: Script: count entities per room and warn above the limit.

### Occluders are yaw-only boxes, walls or slabs, and checked by triangles

A mesh island becomes a box occluder only if it has 8 unique corners (upright box, rotation about Z only) or 4 (vertical wall or flat rectangle), and each face has two triangles meeting on a diagonal. Anything else is exported as a mesh occluder. [`box.py:218`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/occluders/box.py#L218)

- Solves: Box occluders are very cheap, and the triangle test stops an open shell hiding what it should not.
- Check: Delete one face of the source cube: it must not be accepted as a box.

### Occluders and LOD data use their own streaming distance

Occluder boxes extend the streaming box by a fixed 100 m, grass by the largest type LOD distance, and car spawns and timecycle boxes not at all. [`extents.py:170`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/extents.py#L170)

- Solves: Each data kind has its own useful range.
- Check: Recompute boxes with one kind at a time.

### Portal corner order depends on the view when it was made

The tool orders the four picked vertices by angle around their centre in screen space, so creating the portal from the other side reverses its direction. A flip action reverses the corner order. [`portal.py:96`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ytyp/operators/portal.py#L96)

- Solves: A reversed portal would likely cull or show the wrong room.
- Check: Script: compute the portal normal from the corner order and check it points from room_from to room_to.

### Per polygon collision behaviour flags

Collision materials carry 16 flags: stairs, not climbable, see through, shoot through, no cover, walkable path, no camera collision, no decal, no navmesh, no ragdoll, no particles, too steep, no network spawn and others. One wheel flag is runtime only and is cleared on export. [`properties.py:53`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ybn/properties.py#L53)

- Solves: Designers change AI, camera, bullets and decals by painting collision, without new physics layers.
- Check: Toggle one flag on a test wall and observe the one behaviour.

### Terrain parallax blends height first and fades at grazing angles

Heights, scales and biases of four layers are blended with the layer weights, then one UV offset is computed. View z is clamped to at least 0.1 and the effect is scaled by saturate(|z|/0.25). [`shader_materials.py:835`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ydr/gta5/shader_materials.py#L835)

- Solves: One offset for all layers, no swimming or stretching at grazing view.
- Check: Look along the ground: no smearing.

### Diffuse alpha as a palette index in a reserved range

For some materials, diffuse alpha values 32..160 index a column of a small palette that multiplies the colour; other values pass through and keep their alpha meaning. The palette is sampled with no filtering and clamped. [`shader_materials.py:1033`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ydr/gta5/shader_materials.py#L1033)

- Solves: Recolours selected texels without a separate mask texture.
- Check: Alpha 31 and 161 must be untouched; 32..160 tinted.

### Collision geometry limits worth a validator

Export warns above 32767 vertices per geometry and errors on geometry with no primitives, which can crash the game. Vertices are merged only when position and colour both match; missing colours default to white. [`ybnexport.py:38`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ybn/ybnexport.py#L38)

- Solves: Catches broken collision before runtime.
- Check: Script: count unique (position, colour) pairs and primitives per bound.

### Painted terrain needs two colour attributes

Layer 0 of vertex colours uses alpha to blend with the lookup texture; layer 1 selects the four texture layers with presets black, blue, green and cyan. [`terrain.py:18`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/editor_tools/vertex_paint/terrain.py#L18)

- Solves: Separates which layer goes where from how much the mask texture overrides it.
- Check: Paint each preset and see one pure layer.

### Interior data is derived at export, not typed

Room portal counts and the lists of objects attached to each room and portal are computed from the objects' own links. A set object with no room stores the portal index with the top bit set. [`ytypexport.py:214`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ytyp/ytypexport.py#L214)

- Solves: Hand-kept counts drift and break portal traversal.
- Check: Script: recount and compare.

### Far light values have packing ranges

Intensity is stored as a byte fraction of 48, cone angles of 180, corona of 32 and capsule extent of 140. Values above are clamped. [`bake.py:218`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ymap_next/lod_lights/bake.py#L218)

- Solves: A bright source silently looks dimmer at range.
- Check: Script: warn on values above the range.

### Tilted interior objects need a full rotation flag

Interior entities get a full rotation flag automatically when their rotation is not only about Z. Without it, only yaw would be honoured. [`ytypexport.py:140`](https://github.com/Sollumz/Sollumz/blob/7a349a075f8558a7253219981f7b14a6ca4ed2b9/ytyp/ytypexport.py#L140)

- Solves: Tilted props would stand upright in game.
- Check: Script: flag any non-yaw rotation without the flag.

## What nobody has read

- ydr LOD bake operators, cloth, vehicle and ped code: outside the packet or UI
- most of shader_materials.py and import code: Blender preview graphs
- tests, presets, properties UI: boilerplate
