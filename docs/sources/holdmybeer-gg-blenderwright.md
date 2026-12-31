# HoldMyBeer-gg/blenderwright

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small typed handlers whose comments record real Blender 5.x faults; good rules for writing safe tools.

| | |
|---|---|
| Repository | [HoldMyBeer-gg/blenderwright](https://github.com/HoldMyBeer-gg/blenderwright), commit `04b10e5bd6` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 7 %: 143 of 2100 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["MCP tool layer"]
  n1["Strictness"]
  n2["Prompt workflows"]
  n3["Add-on socket server"]
  n4["Main-thread queue"]
  n5["Render guard"]
  n6["Handlers"]
  n7["Hang limits"]
  n8["Viewport capture"]
  n9["Raw Python"]
  n10["Live tests"]
  n1 -->|configures| n0
  n2 -->|configures| n0
  n0 -->|streams| n3
  n3 -->|checks| n5
  n3 -->|feeds| n4
  n4 -->|calls| n6
  n6 -->|checks| n7
  n6 -->|calls| n8
  n6 -->|calls| n9
  n10 -->|checks| n6
```

- **MCP tool layer**: typed tools, strict args, enum hints (`src/blenderwright/tools`)
- **Strictness**: forbids unknown arguments (`src/blenderwright/strict.py`)
- **Prompt workflows**: cleanup, lighting, self-critique guides (`src/blenderwright/prompts/workflows.py`)
- **Add-on socket server**: signed local protocol (`addon/server.py`)
- **Main-thread queue**: timer drains work, cancels unstarted (`addon/thread_safety.py`)
- **Render guard**: says busy during renders (`addon/render_guard.py`)
- **Handlers**: one per tool, restore state (`addon/handlers`)
- **Hang limits**: refuse costly values (`addon/handlers/sculpting.py`)
- **Viewport capture**: OpenGL or full render, settings restored (`addon/handlers/camera.py`)
- **Raw Python**: off unless ticked (`addon/handlers/code_exec.py`)
- **Live tests**: call every tool against real Blender and read pixels (`tests_live`)

## What we took from it

### Set an image's colour space before writing pixels

In their Blender 5.x code, changing colorspace_settings.name invalidates the image buffer: set it after pixels.foreach_set and everything goes black, and pack() stores nothing. Order: new image, set Non-Color, write pixels, update, pack. [`raster.py:167`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/raster.py#L167)

- Solves: Black generated masks and normal maps with no error.
- Check: Create, write, read one pixel back after packing.

### A boolean leaves an empty material slot 0 that every face uses

After a boolean, slot 0 can be empty while all faces point to it. Appending a material puts it in slot 1 and the object still renders grey. Fill the first empty slot; if there is a single material, replace it; only add a slot when several exist. [`materials.py:58`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/materials.py#L58)

- Solves: The material is 'assigned' and nothing changes.
- Check: Read polygon material_index and the slot it names after assigning.

### A driver on a new custom property is marked invalid for ever

A new ID property does not reach the evaluated copy of the object until the depsgraph runs. A driver that looks for it sooner is marked invalid and never retried. After creating it: obj.update_tag(), view_layer.update(), then add drivers. When setting the value from code, also update_tag every driven data block and set driver.is_valid=True to re-arm failed ones. [`animation.py:661`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/animation.py#L661)

- Solves: Sliders that do nothing from a script and work by hand.
- Check: Set the value, then read the driven property and driver.is_valid.

### Make unknown tool arguments an error

Pydantic drops unknown fields by default, so a misspelt parameter gives success and no change. They set extra='forbid' on every tool's argument model. A sister file publishes each allowed value list as a JSON Schema enum so the model does not guess. [`strict.py:3`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/strict.py#L3)

- Solves: Silent no-ops that an agent reads as done.
- Check: Call a tool with a made-up parameter and expect a refusal.

### Merge split vertices before you judge an imported mesh

GLB, FBX and OBJ split vertices at every UV or normal seam, so non-manifold counts from an import are mostly false. Order: measure; merge by distance; remove loose and degenerate; measure again; fill holes only for print or boolean use; decimate (0.1 to 0.3 for scans); recalculate normals; fix scale and apply it; auto smooth; UVs; look. [`workflows.py:347`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/prompts/workflows.py#L347)

- Solves: Hole filling invents geometry on a mesh that was fine.
- Check: Compare the non-manifold count before and after the merge.

### Refuse values that hang Blender instead of failing

Voxel remesh accepts any size: a 2 m object at 0.001 is 2000^3 cells. They estimate cells = product(dimension / voxel_size), refuse above 40,000,000 and suggest the cube root of volume / 40,000,000. Subdivision levels and path sweeps are capped the same way. [`sculpting.py:145`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/sculpting.py#L145)

- Solves: A frozen editor and a timeout that explains nothing.
- Check: Ask for a too small voxel and expect a refusal with a workable size.

### Cancel a queued command that never started

Socket threads push work to a queue drained by a main-thread timer every 10 ms. A command not started in 20 s is removed and answers 'busy, not run', below the client's 30 s socket timeout; once started it is waited for. A render_pre/complete/cancel flag answers busy during renders. The timer catches BaseException, so SystemExit cannot end it. [`thread_safety.py:14`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/thread_safety.py#L14)

- Solves: Abandoned commands run later and change the scene twice.
- Check: Start a long bake, send a create, and confirm nothing appears afterwards.

### Set the view transform before the look

Changing the view transform resets the look. AgX and False Color name looks with a prefix ('AgX - Punchy'), other transforms use the bare name; setting a missing one raises TypeError, so try both. [`rendering.py:200`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/rendering.py#L200)

- Solves: The look silently goes back to none.
- Check: Read view_settings.look after setting both.

### In Blender 5 image formats are refused while media type is video

Set image_settings.media_type='IMAGE' before file_format, and restore media_type, file_format, color_mode and color_depth after a capture. save_render writes in the scene's format whatever the file extension says. [`rendering.py:81`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/rendering.py#L81)

- Solves: Screenshot code fails on a scene set up for video, or writes wrong data in a .png.
- Check: Set the scene to FFmpeg and run the capture.

### Update the view layer before reading sizes

dimensions and matrix_world are stale right after a transform, modifier or node change. Call view_layer.update() first, and read the evaluated object for the place after parents and constraints. [`objects.py:429`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/objects.py#L429)

- Solves: An agent places the next part from old numbers.
- Check: Set scale and read dimensions with and without the update.

### Do not pass scale to primitive operators

In Blender 5.1 primitive_plane_add and primitive_circle_add ignore scale while primitive_cube_add bakes it into the mesh. Create at unit size, then scale the mesh data yourself. Every create reply returns dimensions and world bounds, because a model assumed a 1 unit cylinder (it is 2). [`objects.py:96`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/objects.py#L96)

- Solves: Planes of the wrong size and parts placed halfway inside each other.
- Check: Read dimensions after creation.

### Math node inputs share a name: address them by index

Both inputs of a Math node are called 'Value'. Lookup by name returns the first, so a constant meant for the second lands on the linked socket and is ignored. [`procedural.py:289`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/procedural.py#L289)

- Solves: Procedural materials with no effect from a parameter.
- Check: Print inputs[1].default_value after setting it.

### Sweeps: rotation-minimising frames and a curvature test

Carry the profile normal along the path by the smallest rotation between tangents (parallel transport), not a fixed up vector, which can flip up to 90 degrees. Radius of curvature from three points is |ab|*|bc|*|ca| / (4*area). Where it is under the profile radius the rings cross inside the bend, although the mesh is still manifold. [`sweep.py:190`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/sweep.py#L190)

- Solves: Twisted cables and hidden self-intersections that mesh checks miss.
- Check: Sweep a tight bend and compare min curvature radius / tube radius with 1.

### Overlap solids before a union; do not let them touch

Their thread ridge sat exactly on the core's surface and the union left edges shared by four faces. Sinking the inner corners a little into the core fixed it. A helix from the Screw modifier needs an edges-only profile: a filled face adds inner walls at every step. [`objects.py:229`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/objects.py#L229)

- Solves: Non-manifold, unprintable results from 'clean' booleans.
- Check: Count edges with more than two faces after the union.

### Pair zone nodes before linking them

Simulation, repeat and for-each zone inputs get their sockets only from pair_with_output. Create all nodes, apply settings (they can change sockets), pair, then set values and links. [`geometry_nodes.py:548`](https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/addon/handlers/geometry_nodes.py#L548)

- Solves: Links fail on sockets that do not exist yet.
- Check: Build a repeat zone from a script.

## What nobody has read

- Most of src/blenderwright/tools, ollama_chat.py, toolsets.py, validators.py, connection.py: argument wrappers and chat client
- Handlers for physics, curves, collections, gpencil, deform, compositor, sequencer, lighting: only comment lines or nothing
- tests, tests_live/cases.py, installer scripts, README: tests repeat the code; README covered by the kit
