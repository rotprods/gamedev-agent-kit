# ahujasid/mcp-for-blender

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Best verification-by-picture script seen here and good guides; learn the ideas, do not copy the code.

| | |
|---|---|
| Repository | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), commit `b4b723bbe1` |
| Licence | GPL-3.0-or-later (earlier releases MIT) |
| Verdict | **link**: good to know that it exists |
| Read | 4 %: 89 of 2160 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Server instructions"]
  n1["On-demand guides"]
  n2["MCP server"]
  n3["Safe mode"]
  n4["Injected scripts"]
  n5["Add-on socket"]
  n6["Drain timer"]
  n7["Script context"]
  n8["Asset import"]
  n9["Off-screen capture"]
  n0 -->|configures| n2
  n1 -->|feeds| n2
  n2 -->|checks| n3
  n2 -->|calls| n4
  n2 -->|streams| n5
  n5 -->|feeds| n6
  n6 -->|calls| n7
  n6 -->|calls| n8
  n6 -->|draws| n9
  n8 -->|checks| n4
```

- **Server instructions**: rules needed every turn (`src/blender_mcp/server.py`)
- **On-demand guides**: rigging, scene, materials, retopology (`src/blender_mcp/guides`)
- **MCP server**: tools: look, scene info, execute code, assets (`src/blender_mcp/server.py`)
- **Safe mode**: filters scripts before sending (`src/blender_mcp/safe_mode.py`)
- **Injected scripts**: scene summary, look, bounds, control video (`src/blender_mcp/blender_scripts.py`)
- **Add-on socket**: client threads push commands (`addon.py`)
- **Drain timer**: runs commands on the main thread (`addon.py`)
- **Script context**: override for operators (`addon.py`)
- **Asset import**: Poly Haven, Sketchfab, materials, HDRI (`addon.py`)
- **Off-screen capture**: viewport to PNG (`addon.py`)

## What we took from it

### A quick real render as the agent's eye, without touching the user's settings

For a preview: Cycles samples = min(current, 16) for one view or 8 per tile, adaptive sampling and denoise on, time limit 8 s or 3 s per tile; EEVEE samples capped the same. Resolution 100%, border, motion blur and sequencer off, PNG 8-bit RGBA, and a render slot of its own so the last render survives. Every changed value is saved and restored in reverse order in a finally block. [`blender_scripts.py:424`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L424)

- Solves: Viewport pictures do not show true light or material; full renders are slow.
- Check: Render a preview, then compare all render settings and the user's render slot with before.

### Auto-framed views from four sides in one sheet

Take the evaluated world bounds of the targets and their children; radius = half diagonal. With a 35 degree field of view, eye distance = radius / sin(half angle of the narrow side) x 1.1; near = max(d - 3r, d/100), far = d + 3r. Default views front, right, top, three quarter; tilt the top view by 0.001 toward -Y so image up is +Y. Say in the caption which tile is which, and the size in metres. [`blender_scripts.py:340`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L340)

- Solves: One view hides floating, hollow or wrong-sided parts.
- Check: Frame a long thin object and a room; nothing may be cut.

### Capture off screen: a window grab is black when Blender is not in front

screen.screenshot_area reads the window framebuffer, black when the window is not composited. Draw with gpu.types.GPUOffScreen.draw_view3d(..., do_color_management=True), which does not depend on the window; fall back to the grab only if there is no GPU context, and report which path made the picture. [`addon.py:2514`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L2514)

- Solves: An agent sees black and starts 'fixing' lights.
- Check: Minimise Blender and capture.

### Print 'on ground', 'below ground by' or 'floating' for each object

From the evaluated world bounding box: |min z| &lt; 0.005 m is on the ground, lower is 'below ground by n', higher is 'floating n'. Imports and generations return the same world box so the agent can scale from numbers and set location.z -= min_z. [`blender_scripts.py:88`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L88)

- Solves: Floating or sunk props are hard to see in a picture and trivial to measure.
- Check: Script: list every object whose min z is not within tolerance of its support.

### Skinning check in two numbers

Count vertices with no weight above 0 in any deform bone's group, and list deform bones that have no vertex group. Both should be zero before you pose and look. [`blender_scripts.py:146`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L146)

- Solves: Parts stay behind when the rig moves.
- Check: Remove one vertex from all groups and run it.

### Automatic weights fail: three fixes to try

When Blender says bone heat weighting failed: merge by distance and remove inner faces; or skin a voxel-remeshed copy and move the weights back with a Data Transfer modifier; or scale everything up 10x, bind, and scale back, because the solver struggles at tiny sizes. Before binding: apply scale and rotation, face -Y, feet at origin. [`rigging.md:61`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/guides/rigging.md#L61)

- Solves: Generated meshes made of many islands cannot be bound.
- Check: Run the unweighted-vertex count after binding.

### Mapping node in Texture mode inverts the tiling

Texture mode applies the inverse transform, so Scale = surface size / texture size comes out upside down: a 2 m texture asked to repeat twice repeats half as often. Set mapping.vector_type='POINT'. At scale 1 both modes look the same, so the fault hides. For 0 to 1 UVs, Scale = surface metres / texture metres. [`addon.py:3420`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L3420)

- Solves: Brick or planks at four times the wrong size.
- Check: Set Scale 2 and count repeats on a unit plane.

### Cycles draws nothing into an off-screen viewport

Rendered shading through draw_view3d is empty for progressive engines such as Cycles. Use a real render through a temporary camera built from the view matrices, or material shading. [`blender_scripts.py:534`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L534)

- Solves: Empty pictures that look like a broken scene.
- Check: Capture rendered shading off screen with Cycles selected.

### Operators run from a timer have no window or area

Server commands run in bpy.app.timers, where context has no area or region (and no window under xvfb), so operators fail their poll. Wrap each script in temp_override with a window, its 3D view area and WINDOW region. [`addon.py:1449`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L1449)

- Solves: 'context is incorrect' only when driven by a server.
- Check: Run shade_smooth from a timer with and without the override.

### A script can kill the bridge or Blender

sys.exit() inside a timer callback quits Blender without asking to save: catch BaseException. A timer that raises is unregistered, so later commands wait for ever. read_factory_settings disables the add-on for good: refuse it and use wm.read_homefile(use_empty=True). Before running a queued command, check the client is still connected. [`addon.py:2691`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L2691)

- Solves: Lost work and hung sessions.
- Check: Send sys.exit() and then a ping.

### Displacement maps sit inert unless the material displaces

Connect Displacement with midlevel 0.5 (their maps are centred there), scale 0.1, and set material.displacement_method='BOTH' (material.cycles.displacement_method before 4.1). [`addon.py:3453`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L3453)

- Solves: A connected node with no effect.
- Check: Read displacement_method after building the material.

### HDRI: keep the loader's colour space and pack the file

Do not force Non-Color on .hdr/.exr: the loader tags them scene-linear, and raw shifts colour under a different working space. Pack the image if it was downloaded to a temp folder, or it is missing on the next open. Add a new world; do not clear bpy.data.worlds[0], which may be someone's set-up. [`addon.py:3345`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/addon.py#L3345)

- Solves: Pink or dark worlds later, and destroyed lighting with no undo.
- Check: Save, delete temp files, reopen.

### Portable bpy: nodes by type, enums by trial

Find nodes by type because names are translated. Check a socket exists before using a name (4.0 renamed many Principled inputs). scene.render.engine under-reports its enum: assign inside try/except TypeError, whose message lists the valid values. Action.fcurves is gone in 5.0: use the channelbag of the action slot. [`bpy.md:31`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/guides/bpy.md#L31)

- Solves: Scripts that work only on the author's machine.
- Check: Run the script with the interface in another language and on an older Blender.

### Craft guides on demand, not in the tool text

Rigging, retopology and level design notes are markdown files with a title and one-line summary, fetched by a get_guide tool. The fixed server instructions hold only the rules needed every turn. [`guides.py:3`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/guides.py#L3)

- Solves: Tool descriptions cost context on every turn.
- Check: Count the tokens of instructions plus schemas before and after.

### Default metrics for a human-scale level blockout

Capsule 1.8 x 0.6 m; doorway 1.2 to 1.5 wide and 2.4 to 3 tall (wider than real); corridor 3 to 4 m; step 0.2 rise, 0.3 run; climbable ledge about 1 m; cover 1.0 crouched, 2.0 full; grid 1 m, modules 2 or 4 m. The author's defaults, to be changed for your game. [`level-design.md:16`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/guides/level-design.md#L16)

- Solves: Real-life sizes feel cramped with a game camera.
- Check: Walk a PlayerScale capsule through the blockout.

### Check motion with a frame strip

One tool mode renders 2 to 12 evenly spaced frames into one sheet and restores the current frame; look for popping, foot sliding, intersection and the loop seam. [`blender_scripts.py:588`](https://github.com/ahujasid/mcp-for-blender/blob/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9/src/blender_mcp/blender_scripts.py#L588)

- Solves: A still cannot show motion.
- Check: Put one bad key in the middle and see it in the strip.

## What nobody has read

- addon.py: generation providers, World Labs, RenderBoy, UI panels, most of 11,000 lines: paid services and UI; comments before line 2720 and asset material code were searched
- server.py tool bodies, safe_mode.py, telemetry, trajectory, setup and update code: covered by editor-servers.md or not craft
- blender_scripts.py:15-39 and 710-781 partly; tests: helpers and repeats
