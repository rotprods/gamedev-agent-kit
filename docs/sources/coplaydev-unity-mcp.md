# CoplayDev/unity-mcp

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

The comments record measured Unity faults: sprite import, sRGB captures, console filters, compile timing.

| | |
|---|---|
| Repository | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp), commit `68b733d685` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 2 %: 171 of 10024 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["SKILL.md guide"]
  n1["Python MCP server"]
  n2["Preflight"]
  n3["Reload recovery"]
  n4["batch_execute"]
  n5["Editor tools"]
  n6["Editor state cache"]
  n7["RefreshUnity"]
  n8["ExecuteCode"]
  n9["Screenshot helpers"]
  n10["Sprite setup"]
  n11["Model import pipeline"]
  n12["ReadConsole"]
  n0 -->|configures| n1
  n1 -->|calls| n2
  n2 -->|checks| n6
  n1 -->|calls| n3
  n1 -->|streams| n5
  n4 -->|calls| n5
  n5 -->|calls| n7
  n7 -->|feeds| n6
  n1 -->|calls| n8
  n1 -->|calls| n9
  n5 -->|calls| n10
  n5 -->|calls| n11
  n1 -->|calls| n12
```

- **SKILL.md guide**: tells the agent to read state, act, then check console and a screenshot (`unity-mcp-skill/SKILL.md`)
- **Python MCP server**: tool schemas, preflight, retries (`Server/src/services/tools`)
- **Preflight**: answers busy while tests run or compiling; refreshes if files changed outside (`Server/src/services/tools/preflight.py`)
- **Reload recovery**: sends a change once and verifies it after a lost connection (`Server/src/services/tools/refresh_unity.py`)
- **batch_execute**: runs commands in order on the main thread, max 25 by default (`MCPForUnity/Editor/Tools/BatchExecute.cs`)
- **Editor tools**: scenes, objects, assets, scripts (`MCPForUnity/Editor/Tools`)
- **Editor state cache**: ready, compiling, focus, play mode (`MCPForUnity/Editor/Services/EditorStateCache.cs`)
- **RefreshUnity**: asset refresh and compile with start detection (`MCPForUnity/Editor/Tools/RefreshUnity.cs`)
- **ExecuteCode**: compiles C# snippets, caches them (`MCPForUnity/Editor/Tools/ExecuteCode.cs`)
- **Screenshot helpers**: camera, composited and Scene view captures, contact sheets (`MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs`)
- **Sprite setup**: importer changes with read-back and rollback (`MCPForUnity/Editor/Tools/Sprite2D/SpriteImportSetup.cs`)
- **Model import pipeline**: allow-listed unzip, importer settings, scale (`MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs`)
- **ReadConsole**: reads log entries with filters neutralised (`MCPForUnity/Editor/Tools/ReadConsole.cs`)

## What we took from it

### Sprite sheets: measure the source size, not the imported texture

texture.width/height is the imported size. Max Size shrinks it, but sprite rects are cut in source pixels. Measured by the authors: a 4096x256 sheet at Max Size 2048 gave 8 sprites over only the left half, each half a frame, reported as success. Use TextureImporter.GetSourceTextureWidthAndHeight. [`SpriteImportSetup.cs:303`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Sprite2D/SpriteImportSetup.cs#L303)

- Solves: Wrong frames with no error.
- Check: Slice a sheet wider than 2048 and compare the sprite rects with the file size.

### Editor screenshots washed out in Linear projects: a second sRGB encode

GUIView.GrabPixels copies pixels that are already sRGB. A RenderTexture with RenderTextureReadWrite.Default encodes them again, so the capture looks pale. Grab into a RenderTextureReadWrite.Linear target. When downscaling, match the render texture's read/write mode to the source texture's format (GraphicsFormatUtility.IsSRGBFormat), not to the project default. [`EditorWindowScreenshotUtility.cs:238`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/EditorWindowScreenshotUtility.cs#L238)

- Solves: An agent judges colour from a false picture and then 'fixes' correct lighting.
- Check: Capture a mid grey card in a Linear project; the file value must equal the value on screen, before and after downscaling.

### Sprite sheets: set Sprite type and no NPOT scaling first, then count what was made

Set textureType=Sprite and npotScale=None and reimport before measuring. A Default import rescales a 96 px sheet to 128 px, and NPOT scaling makes Unity refuse to make sprites with only a console line. After the import, count the Sprite sub-assets and compare with cols x rows; if they differ, restore the old importer settings. A grid that leaves spare pixels gets a warning, a frame bigger than the sheet or of size zero is refused. [`SpriteImportSetup.cs:394`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Sprite2D/SpriteImportSetup.cs#L394)

- Solves: The importer accepts metadata and produces nothing.
- Check: LoadAllAssetsAtPath(path).OfType&lt;Sprite>().Count() equals cols*rows.

### Sprite re-slice needs SetDirty, and can empty animation clips

Assigning spritesheet on an importer that is already Multiple does not mark it dirty, so SaveAndReimport brings back the old grid: call EditorUtility.SetDirty(importer) first. A sprite's ID follows its name, so a new grid keeps only frames whose names it reuses; clips silently lose the others until the old grid and base name return. [`SpriteImportSetup.cs:382`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Sprite2D/SpriteImportSetup.cs#L382)

- Solves: A second slice does nothing, or clips show missing frames.
- Check: Slice twice with different grids and read the frame names; open a clip after it.

### A camera render does not show the overlay UI: the picture must say what it is

Camera.Render() into a render texture omits Screen Space - Overlay canvases and UI Toolkit panels. Capture the composited Game view at end of frame; wait at most 2 s, because a paused or unfocused editor and batch mode may draw no frame; then fall back to a camera render and put the reason and camera name in the reply. [`ScreenshotUtility.cs:306`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Runtime/Helpers/ScreenshotUtility.cs#L306)

- Solves: A UI looks missing and gets 'repaired', or a fallback passes as the real view.
- Check: Pause the game, capture, and read the fallback text in the result.

### Console readers inherit the Console window's filters

The internal LogEntries filter state is shared with the Console window: a severity toggle off or text in its search box silently hides entries from a script. Force the flags and clear the filter text for the read, then restore them. Take the severity from the entry's mode bits, not from the message, because full stack traces contain the word 'Exception' in any log. [`ReadConsole.cs:364`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ReadConsole.cs#L364)

- Solves: 'No errors' while the project has errors, or false errors.
- Check: Type junk in the Console search box, raise an error, read the console: it must still appear.

### RequestScriptCompilation only queues: 'idle' right after it is a lie

The compile starts on a later editor tick, so a state read at once says ready. Wait for the compilationStarted event (or a changed compile counter) with a 10 s grace before you poll for ready. In Unity 6000.3 a request with no change still reloads the domain in about 100 ms. On Unity 6 their server does not wait inside the editor across a reload; the client polls editor state. [`RefreshUnity.cs:93`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/RefreshUnity.cs#L93)

- Solves: Tools run against old assemblies and report success.
- Check: Edit a script, request a compile, read state at once, then after the start event.

### Never resend a change whose reply was lost in a domain reload

Writing a script reloads the domain and can cut the connection after the command already ran. If the editor refused because it was reloading, the command did not run: wait and send once more. If the line dropped after sending, do not resend: wait for ready, then check the effect, for example that the file's SHA-256 changed. [`refresh_unity.py:98`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/Server/src/services/tools/refresh_unity.py#L98)

- Solves: Duplicate objects and doubled code edits from blind retries.
- Check: Kill the connection after an edit and confirm the client reads the hash, not repeats the edit.

### An object reference can be set and not stick

After ApplyModifiedProperties, call Update and read the property back; if objectReferenceValue is null, report a failure. Wrong type or missing object gives no exception. [`ComponentOps.cs:470`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/ComponentOps.cs#L470)

- Solves: Unwired fields that fail only at play time.
- Check: Assign a Texture to a GameObject field and expect an error.

### Replace the class, do not delete and recreate the script

A recreated script file gets a new GUID, so every component that used it loses its reference. Edit the class in place (keep the .meta file). [`workflows.md:112`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/unity-mcp-skill/references/workflows.md#L112)

- Solves: 'Missing script' on prefabs after an agent rewrite.
- Check: Compare the guid in the .cs.meta before and after the rewrite.

### Unpack downloaded model archives with an extension allow-list

From a provider zip, write only model and texture files (.gltf .glb .bin .fbx .obj .mtl, common image and compressed texture types). Scripts, DLLs and asmdefs are skipped, because Unity compiles and loads what lands under Assets. [`ModelImportPipeline.cs:20`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs#L20)

- Solves: A downloaded asset can run code in the editor.
- Check: Put a .cs file in a test zip; it must not appear under Assets.

### Auto-scale on import measures mesh bounds only

Their importer sets useFileScale=false and multiplies globalScale by target / largest mesh.bounds side. mesh.bounds ignore child transforms, so for a model built from several placed or scaled parts the result can be far off (our reading of the code, not run). Measure world bounds of an instance instead. [`ModelImportPipeline.cs:210`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs#L210)

- Solves: Imported props at the wrong size although 'normalised'.
- Check: Import a two-part model with the parts apart; measure Renderer.bounds of an instance.

### renderer.materials makes copies; prefabs lose them

Writing through renderer.material(s) creates a runtime copy that Undo cannot fully revert and that is not an asset. Before saving a prefab, find materials where EditorUtility.IsPersistent is false, save them as .mat files and assign them. [`ManagePrefabs.cs:289`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Prefabs/ManagePrefabs.cs#L289)

- Solves: Prefab saves with empty or pink material slots.
- Check: Change a colour on an instance, save the prefab, reopen it.

### Snippet compilers leak one assembly for each run

Mono cannot unload an in-memory assembly. Running the same C# snippet in a loop grows memory until the next domain reload. Cache the compiled result by the exact source (they keep 64). [`ExecuteCode.cs:53`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ExecuteCode.cs#L53)

- Solves: Editor memory grows in long agent sessions.
- Check: Run one snippet 500 times and watch the loaded assembly count.

### Switch off editor throttling for unattended test runs

A background editor sleeps. During a run set EditorPrefs ApplicationIdleTime=0 and InteractionMode=1, call the internal UpdateInteractionModeSettings by reflection, keep the old values in SessionState so they survive a reload, and restore them on finish and on error. The operating system can still slow an unfocused editor. [`TestRunnerNoThrottle.cs:100`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Services/TestRunnerNoThrottle.cs#L100)

- Solves: Tests hang until someone clicks the window.
- Check: Run play mode tests with Unity unfocused, with and without it.

### Screenshot around the object to judge it

For six-view captures they take the bounds of all active renderers under the target, use radius = max(2.5 x extents length, 5), place a temporary camera, and return one labelled contact sheet at 480 px per tile without writing assets. The 5 m floor makes small props tiny; set your own distance for them. [`ManageScene.cs:918`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageScene.cs#L918)

- Solves: One view hides broken backs and floating parts.
- Check: Capture a 20 cm prop and check that it fills enough of the tile.

## What nobody has read

- Editor tools beyond the ranges cited (ManageScript, ManageScene, ManageUI, ManageTexture, Graphics, Animation, Physics, VFX): size; searched by comment words only, most files not opened
- Server/src transport, CLI, telemetry; Editor windows, client configurators: plumbing and UI
- unity-mcp-skill/references/tools-reference.md, resources-reference.md and most of workflows.md: parameter catalogue and examples
