# Editor calls that say success and do nothing

For an agent that drives Unreal, Unity, Blender or Godot by script. Many calls return without an error and change nothing,
or something else. To limit what a server may do, see [editor servers](editor-servers.md).

## How far to trust it

All of it is **read** in open projects, not run by us. "They" marks what one project uses or reports. Versions differ, so
treat each fix as a test to do.

## Decide first

A success reply is not proof. Before the first edit, decide how you will prove each change.

1. **Read it back**: the value, and the flag that turns the value on.
2. **Count it**: components, instances, sprites, passed tests. Zero is a failure.
3. **Reload it**: save, open again, read again. Some values live only in the open editor.
4. **Look at it**, after the waits below.

Short of time: 1 and 2 for every change, 3 and 4 once at the end.

## Order of one edit

1. Check that you are on the right editor and project, and that it is not compiling or reloading.
2. If the asset is open in an editor tab, close it or stop. The tab keeps its own copy and can write it back on close.
3. Make one change, then read back or count.
4. Save. A failed save is a failed task.
5. Wait, capture and compare.

Commit first: [Undo is not enough](editor-servers.md#saving-and-undo).

## Build an Unreal world by script

These traps come from [Unreal_mcp](https://github.com/ChiR24/Unreal_mcp). Pass each check before the next step.

### 1. Landscape

1. Spawn it and set scale 100, 100, 100. A spawned actor keeps 128, 128, 256.
2. Set quads per component, subsections and the material.
3. Call `Import()` with a flat `uint16` height array, every value 32768, with this many vertices on each side:
   `components_per_side * quads_per_component + 1`. `Import()` asks for the quads of a **subsection**, which are
   `quads_per_component / subsections`.
4. On 5.5 and later, do not create the GUID or LandscapeInfo first. Before 5.5, do, and add the default edit layer after.
5. Set the label last.

`Import()` creates the components. Writing height data to a bare actor does not, and sculpt and paint calls on a landscape
with no components report success. **Check:** component count above 0, and sample one height.

Later height writes (edit data interface): keep the GPU upload on, scope the edit layer, then flush. If not, the drawn
ground and collision keep the old shape and the next layer merge overwrites your data.

```text
raw = 32768 + height_cm * 128 / scale_z
```

`raw`: stored 16-bit height. `height_cm`: height above the landscape's zero. `scale_z`: the actor's Z scale.
**Check:** trace a line to the collision at a point you changed.

### 2. Sun and sky

1. Directional light at pitch -45, marked as the atmosphere sun light.
2. One sky atmosphere. One sky light with real-time capture on, then mark its render state dirty.
3. If the level already has these, reuse them. Two of a kind is a Map Check error.
4. With Lumen, or with static lighting off, make the lights Movable. If not, shadows show "Preview" for ever.

A sky light alone captures an empty scene and lights nothing. Volumetric fog does not draw at Low shadow quality
(`r.VolumetricFog` is 0). **Check:** run Map Check and look at the shadows.

### 3. Water

A plain spawn skips what the editor's factory fills in: materials (water, static mesh, distant level of detail, underwater,
water info) and, for ocean and lake, a copy of the wave asset.

- A custom water body draws only its override mesh.
- A river without its river mesh asserts and closes the editor.
- To carve the landscape, the water brush needs its parameter collection. If not, set `bAffectsLandscape` to false.

**Check:** compare with a water body placed by hand.

### 4. Procedural foliage

- Scaling a spawned volume leaves zero bounds. Build a box brush with `CreateBoxBrushForVolume`.
- The simulation seeds from `InitialSeedDensity` (its square is the count per 10 x 10 m), not from the paint density.
- They start with tile size 1000 and 10 unique tiles. A volume smaller than the claim radius can hold nothing.

**Check:** resimulate, then `HasSpawnedAnyInstances` and a count.

### 5. PCG

1. Set the graph with `SetGraphLocal`. A new component has none and never schedules.
2. Generate with force on. The task id is invalid with no graph, bad bounds or a result already up to date.
3. Wait before you save (their limit is 20 s). Generation is asynchronous, so an early save stores an empty result.

**Check:** reload and count.

### 6. Materials and Nanite

- **Usage flags.** Instanced, spline, skeletal and Nanite meshes can look right in the editor and show the default grid in
  Play or a packaged build. The editor sets the missing flag while it draws and does not save it. Set the flag yourself on
  every such material, overrides too, and save. **Check:** read the flags from the saved asset.
- **Nanite** needs a mesh rebuild, `r.Nanite.ProjectEnabled` and an SM6 target (on Windows
  `+D3D12TargetedShaderFormats=PCD3D_SM6` in `DefaultEngine.ini`, then restart). It draws opaque and masked materials only,
  and runs no morph targets, cloth or deformers. Turn on preserve area for foliage. Skeletal Nanite needs 5.5 or later and
  `r.Nanite.AllowSkinnedMeshes=1`. **Check:** the Nanite view mode.

## Unreal: other silent failures

- **A post process value has no effect.** Its `bOverride_` flag is false. Set the flag with every value.
- **A Sequencer shot does not move.** A new section can be one frame long, so set its range. Convert display frames to tick
  resolution. The upper bound is exclusive: use end frame + 1. Call `AutoSetTangents`, or keys stay flat and the motion
  stops at each one. **Check:** read the actor transform between two keys.
- **A new section never plays.** Call `Modify()` on the track before you add it. An empty property name in a property track
  closes the editor, and `transform` must map to the 3D transform track.
- **Input compiles and never fires.** No `AddMappingContext` runs, or the project's default input classes are not the
  Enhanced Input ones. Add the context when the controller changes. **Check:** press the key in Play.

## Unity

From [unity-mcp](https://github.com/CoplayDev/unity-mcp).

- **"Ready" right after a compile request.** The compile starts on a later tick. Wait for the started event (they allow
  10 s), then poll for ready.
- **The reply is lost while scripts reload.** Do not send a change again. Wait, then look for its effect, such as a new
  file hash. Send again only if the editor said it refused because it was reloading.
- **A reference is assigned and stays empty.** A wrong type raises nothing. Apply, update, read the property back.
- **"Missing script" after a rewrite.** A deleted and recreated file has a new GUID. Edit in place and keep the `.meta`.
- **A console read shows no errors.** A script reader shares the Console window's filters and search box. Clear them for
  the read, then restore them.
- **Sprites are cut wrong.** Rectangles are in source pixels, not the imported size. They report a 4096 x 256 sheet at Max
  Size 2048 giving 8 sprites over the left half only. Set Sprite type and no power-of-two scaling, reimport, read the
  source size, then count the sprites: `columns * rows`.
- **A second slice does nothing.** Mark the importer dirty first. Renamed frames drop out of animation clips.

## Blender

From [blenderwright](https://github.com/HoldMyBeer-gg/blenderwright) and
[MCP for Blender](https://github.com/ahujasid/mcp-for-blender). See the lesson on
[telling Blender that a property changed](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/tell-blender-that-a-property-changed.md).

- **Sizes and places are old.** Update the view layer before you read `dimensions` or `matrix_world`.
- **A driver on a new custom property stays invalid.** Before adding it: `obj.update_tag()`, then `view_layer.update()`.
  Re-arm a failed one with `driver.is_valid = True`.
- **A new material leaves the object grey after a boolean.** Every face uses an empty slot 0. Fill that slot.
- **A generated image is black.** Set the colour space first, then write pixels, update and pack. Read one pixel back.
- **A constant on a Math node is ignored.** Both inputs are named `Value`. Address them by index.
- **Texture repeats come out inverted.** A Mapping node in Texture mode applies the inverse. Use Point mode.
- **A displacement map is flat.** The material's `displacement_method` must allow displacement.

## Godot

A headless run can exit with code 0 after a script error
([awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)). Pass a run only with exit
code 0, a completion line that your script prints, and no line starting `SCRIPT ERROR:`, `ERROR:` or `Parse Error:`.

## Wait before a capture

A frame taken too early shows default materials, blurry textures or missing objects, with no error.

**Unreal**

1. Finish shader and asset compilation, stream all resources, wait for pipeline (PSO) precache.
2. Capture the real-time sky light yourself: a scene capture does not update it.
3. For repeatable frames: world time 0 with a fixed step of 1/30 s, `r.SceneRenderTargetResizeMethodForceOverride 1`,
   `r.SceneRenderTargetResizeMethod 0`, sky capture time slice 0, sizes in multiples of 8.

To compare with a stored picture they use 512 x 288 EXR (32-bit), 8 warm-up frames, then captures until two differ by at
most 0.01 (4 tries). They score with a FLIP perceptual error map at about 67 pixels per degree and fail on a mean above
0.05, **or** one connected area with error above 0.5 covering 0.5 % of the frame (about 740 pixels, our arithmetic). The
area rule catches one missing object that the mean hides. Delete a small prop to see it fail.

A Movie Render Queue frame can differ from the editor capture by a stop or more through auto exposure. Fix the exposure in
both before you compare.

**Unity**

- Pale pictures in a Linear project mean the capture was encoded to sRGB twice. A grab of the editor's own pixels needs a
  linear render texture. Check with a grey card.
- A camera render does not show screen-space overlay UI. Capture the Game view at end of frame. A paused or unfocused
  editor may draw none: wait 2 s at most, fall back to the camera and say so in the reply.

**Blender**

- A window grab can be black when the window is not in front. Draw off screen, and report which path made the picture.
- Cycles draws nothing into an off-screen viewport. Render through a temporary camera instead.
- In Blender 5, with the scene set to video, set the media type to image before the file format, then restore it.

## Write an editor tool that an agent can trust

1. **Refuse unknown arguments.** Many validators drop them, so a misspelt name gives success and no change. Publish allowed
   values as lists. **Check:** send a made-up argument.
2. **Refuse sizes that hang.** For a voxel remesh, `cells = (dim_x / v) * (dim_y / v) * (dim_z / v)`, with the object's
   sizes and voxel size `v` in one unit. They stop above 40 million and suggest `v = cbrt(volume / 40000000)`.
3. **Return what was made**: counts, world bounds, the value read back. Return an error when the count is zero.
4. **Cancel queued work that never started**, and make that limit shorter than the client's (they use 20 s and 30 s). If
   not, it runs later and changes the scene twice.
5. **Restore what you touched** (render settings, filters, frame) in a `finally` block.
6. **All or nothing.** Snapshot the asset and restore on failure. A Blueprint compile clears the undo buffer.
7. **Make a rerun safe.** Tag what the tool creates and replace by tag. **Check:** run twice and count.
8. **Keep the session alive.** In Blender, catch `BaseException` in timer callbacks. A timer that raises is unregistered,
   and `sys.exit()` quits without asking to save.
9. **Spread heavy batches over frames.** They report 48 Nanite rebuilds in one call holding the editor for 4 minutes.

[Sources, one by one](../sources/README.md).
