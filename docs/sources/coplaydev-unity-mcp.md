# CoplayDev/unity-mcp

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

The comments record measured Unity faults: sprite import, sRGB captures, console filters, compile timing.

| | |
|---|---|
| Repository | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp), commit `68b733d685` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | 6 %: 645 of 10024 KB of text, on 2026-12-31 |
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
  n13["manage_vfx router"]
  n14["Particle writers"]
  n15["VFX Graph ops"]
  n16["Renderer material guard"]
  n17["Pipeline detector"]
  n18["Volume ops"]
  n19["Renderer feature ops"]
  n20["Animation ops"]
  n21["Physics ops"]
  n22["UI Toolkit ops"]
  n23["Texture ops"]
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
  n13 -->|calls| n14
  n13 -->|calls| n15
  n14 -->|calls| n16
  n16 -->|calls| n17
  n17 -->|configures| n18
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
- **manage_vfx router**: normalises keys and routes particle_, vfx_, line_, trail_ actions (`MCPForUnity/Editor/Tools/Vfx/ManageVFX.cs`)
- **Particle writers**: write Shuriken modules (`MCPForUnity/Editor/Tools/Vfx/ParticleWrite.cs`)
- **VFX Graph ops**: set parameters, send events (`MCPForUnity/Editor/Tools/Vfx/VfxGraphWrite.cs`)
- **Renderer material guard**: replaces missing or wrong-pipeline materials (`MCPForUnity/Editor/Helpers/RendererHelpers.cs`)
- **Pipeline detector**: names the active pipeline and default shaders (`MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs`)
- **Volume ops**: post-processing volumes and profiles (`MCPForUnity/Editor/Tools/Graphics/VolumeOps.cs`)
- **Renderer feature ops**: edits URP renderer data (`MCPForUnity/Editor/Tools/Graphics/RendererFeatureOps.cs`)
- **Animation ops**: clips, controllers, blend trees, layers (`MCPForUnity/Editor/Tools/Animation/ControllerCreate.cs`)
- **Physics ops**: bodies, joints, queries, simulate, validate (`MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs`)
- **UI Toolkit ops**: writes UXML, attaches and renders panels (`MCPForUnity/Editor/Tools/ManageUI.cs`)
- **Texture ops**: patterns, gradients, noise, import settings (`MCPForUnity/Editor/Tools/ManageTexture.cs`)

## What we took from it

### Sprite sheets: measure the source size, not the imported texture

texture.width/height is the imported size. Max Size shrinks it, but sprite rects are cut in source pixels. Measured by the authors: a 4096x256 sheet at Max Size 2048 gave 8 sprites over only the left half, each half a frame, reported as success. Use TextureImporter.GetSourceTextureWidthAndHeight. [`SpriteImportSetup.cs:303`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Sprite2D/SpriteImportSetup.cs#L303)

- Solves: Wrong frames with no error.
- Check: Slice a sheet wider than 2048 and compare the sprite rects with the file size.

### Editor screenshots washed out in Linear projects: a second sRGB encode

GUIView.GrabPixels copies pixels that are already sRGB. A RenderTexture with RenderTextureReadWrite.Default encodes them again, so the capture looks pale. Grab into a RenderTextureReadWrite.Linear target. When downscaling, match the render texture's read/write mode to the source texture's format (GraphicsFormatUtility.IsSRGBFormat), not to the project default. [`EditorWindowScreenshotUtility.cs:238`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/EditorWindowScreenshotUtility.cs#L238)

- Solves: An agent judges colour from a false picture and then 'fixes' correct lighting.
- Check: Capture a mid grey card in a Linear project; the file value must equal the value on screen, before and after downscaling.

### VolumeProfile.Add by script does not save the effect in the asset

Symptom: Bloom or Vignette set by a tool works, then is gone or 'missing' after a restart or domain reload. Cause: the tool calls VolumeProfile.Add on a profile asset and only SetDirty; the new VolumeComponent is never added as a sub-asset (AssetDatabase.AddObjectToAsset). The same code base does add sub-assets for blend trees and renderer features. Fix (from Unity knowledge, not in this code): AddObjectToAsset(component, profile) after Add, then SaveAssets. [`VolumeOps.cs:181`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/VolumeOps.cs#L181)

- Solves: A look that vanishes on reload passes every check in the same session.
- Check: Open the .asset text: each entry of components must point to a document in the same file. Restart the editor and list the effects.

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

### A wrong enum name writes index 0 and reports success

Symptom: a setting becomes its first enum value after a typo. Cause: the generic SerializedProperty writer tries the name against enumNames, then coerces the string to int with default 0, writes it and returns true. Booleans and numbers use the same coerce-with-default, so bad text becomes false or 0. An int is also taken as the index into enumNames, not the enum's numeric value. [`GraphicsHelpers.cs:197`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/GraphicsHelpers.cs#L197)

- Solves: A tool can change a render pipeline asset to a wrong value and list it under 'changed'.
- Check: Send a nonsense enum name: the call must fail. Read every written property back and compare.

### A wrong vector shape becomes zeros, a wrong colour white

The VFX tools parse with 'or default' helpers. A Vector4 needs 4 elements, so a 3-element value sent to a Vector3 or Vector2 VFX Graph parameter parses to null and becomes (0,0,0), and the call answers 'Set'. A bad colour becomes white, a bad curve a constant, an unknown MinMaxCurve mode its default. No call checks that the VFX parameter exists (HasFloat and the like), so a misspelt name is silent too. [`VfxGraphWrite.cs:122`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Vfx/VfxGraphWrite.cs#L122)

- Solves: The agent tunes an effect that never receives the value.
- Check: Set a Vector3 with three numbers and read it with GetVector3. Call HasVector3 before every set.

### Scripted transitions wait for exit time

Transitions are created with hasExitTime true, exitTime 0.75 and duration 0.25 unless the caller says otherwise, even when it adds conditions. Symptom: a jump or hit reacts only after three quarters of the clip has played. Also, an unknown condition mode falls back to Greater, and the parameter name of a condition is not checked. Fix: for input-driven transitions set hasExitTime false and verify each condition parameter exists. [`ControllerCreate.cs:167`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ControllerCreate.cs#L167)

- Solves: Input lag that looks like a game code bug.
- Check: Dump the controller: any transition with conditions and hasExitTime true is suspect; every condition parameter must be in the parameter list.

### Assigning a clip can turn it into a legacy clip

If the target has no Animator, the tool adds the old Animation component and writes m_Legacy = true into the clip asset itself. That clip can then no longer be used in Animator states or blend trees. Looping also differs: legacy playback reads wrapMode (m_WrapMode), which clip.wrapMode does not serialise, while Mecanim reads the clip setting loopTime. [`ClipCreate.cs:413`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ClipCreate.cs#L413)

- Solves: One 'assign' call changes a shared asset and breaks another character.
- Check: Grep .anim files for 'm_Legacy: 1' after an agent session. For Mecanim, add the Animator first.

### Preset clips overwrite the object's own scale and rotation

Position presets take the target's localPosition as offset so the object does not jump to the origin. Scale and rotation presets get no offset: pulse, blink, elastic, grow and shrink key scale around 1, and sway or wiggle key Euler angles around 0. An object with scale 0.3 or a turned object snaps when the clip starts. [`ClipPresets.cs:177`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ClipPresets.cs#L177)

- Solves: Animation curves are absolute values, not additions.
- Check: Apply each preset to an object with scale 0.3 and rotation 90 and sample time 0: the transform must not change.

### Adding a URP renderer feature by script takes four steps

There is no public add call. Create the feature ScriptableObject, AddObjectToAsset it to the renderer data, append it to the serialised list m_RendererFeatures, append its local file ID to m_RendererFeatureMap, then SetDirty and SaveAssets. Removing needs a second DeleteArrayElementAtIndex when the first only nulls the slot, plus the map entry and RemoveObjectFromAsset. The renderer to edit comes from m_RendererDataList at m_DefaultRendererIndex. [`RendererFeatureOps.cs:122`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/RendererFeatureOps.cs#L122)

- Solves: Lets an agent add full-screen passes such as outlines without the inspector.
- Check: Restart the editor: the feature list has no 'missing' entry and the pass shows in the Frame Debugger.

### A UI Toolkit render to texture is one call late, then can be stale

In Edit mode, a PanelSettings.targetTexture assigned in a call is still blank when read in the same call. The tool keeps one RenderTexture per PanelSettings, leaves it assigned after the first call (the on-screen UI is redirected), reads it on the second and detaches it. The third call re-attaches the old texture and reads it at once, so it can return the previous picture with content present. In Play mode it instead queues a WaitForEndOfFrame screen capture and returns 'pending'. [`ManageUI.cs:850`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageUI.cs#L850)

- Solves: An agent judges a UI picture that does not show its last edit.
- Check: Change a label colour, render twice, and take only the call with no 'just assigned' note; check PanelSettings.targetTexture is null afterwards.

### Scene load guards only the active scene

Before OpenScene in Single mode the tool refuses when the active scene is dirty. Single mode closes every loaded scene, and the tool also opens scenes additively, so unsaved edits in a non-active scene can be lost. Fix: loop over SceneManager.sceneCount and refuse if any scene isDirty. [`ManageScene.cs:393`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageScene.cs#L393)

- Solves: Silent loss of an agent's or a person's edits.
- Check: Dirty an additive scene, then load another: the call must refuse.

### Settle props by stepping physics in Edit mode

SyncTransforms, set Physics.simulationMode to Script, call Physics.Simulate(fixedDeltaTime) 1 to 100 times, restore the mode in a finally block, then report position and velocity of awake non-kinematic bodies (50 at most). The moved poses stay in the scene and this code records no Undo, so save or copy transforms first. [`PhysicsSimulationOps.cs:38`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Physics/PhysicsSimulationOps.cs#L38)

- Solves: Drop rocks or crates into a natural rest without entering Play mode.
- Check: Step until no awake body remains; compare with saved transforms.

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

### new Keyframe(t,v) eases; linear motion needs tangents

A Keyframe made from time and value has zero in and out tangents, so speed falls to zero at every key. A spin or slide that must be constant needs outTangent of the first key and inTangent of the second set to (v1-v0)/duration; the preset code does this for rotate, spin and slide_in only. Effect tools default missing curve tangents to 0 as well. [`ClipPresets.cs:168`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ClipPresets.cs#L168)

- Solves: Looping spins stutter once per cycle.
- Check: Sample the curve at 10 points: equal steps for linear motion.

### Animator parameters and layers are copies

AnimatorController.parameters and .layers return arrays by value. Changing an element does nothing until the whole array is assigned back. The tools read the array, edit the last element and write it back for default values and layer weight. [`ControllerCreate.cs:284`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ControllerCreate.cs#L284)

- Solves: Silent no-op when setting a default value or layer weight by script.
- Check: Re-load the controller and read defaultFloat and defaultWeight.

### Outside Play mode, Animator calls do not do what they report

The tool notes that SetFloat, SetBool and SetInteger do nothing in Edit mode and instead edits the default value in the controller asset, which every user of that controller shares. A trigger returns success with nothing done. Play and crossfade call the Animator in either mode and report success. Assigning a clip to an object that has an Animator also returns success while only giving advice. [`AnimatorControl.cs:92`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/AnimatorControl.cs#L92)

- Solves: An agent believes it tested a state it never saw.
- Check: Require Application.isPlaying for play checks; read the state hash after a frame.

### Find the Animator on the model root, never guess among several

Imported models keep the Animator on a child. Use the one on the named object; else search children including inactive ones, and accept only if exactly one exists; otherwise fail and list their names. Say in the answer which object was really changed. [`AnimatorResolver.cs:37`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/AnimatorResolver.cs#L37)

- Solves: Exact-object lookup fails on the normal rig setup; first-child search picks the wrong rig.
- Check: Wrapper with two rigs: the call must refuse and name both.

### A blend tree is an asset inside the controller

Create the BlendTree, hide it in the hierarchy, call AssetDatabase.AddObjectToAsset(tree, controller), then set state.motion. Children go in by threshold (1D) or Vector2 position (2D). Note: this code never turns off useAutomaticThresholds, which by Unity's documented default spreads 1D thresholds evenly and can override the values passed (not run here). [`ControllerBlendTrees.cs:52`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Animation/ControllerBlendTrees.cs#L52)

- Solves: Without the sub-asset the tree is lost on reload.
- Check: Read children[i].threshold back after adding all clips; restart and reopen.

### Stats read from a recorder started this instant

Rendering counters are read by starting a ProfilerRecorder and reading CurrentValue on the next line, then disposing it; an invalid recorder is reported as 0. A recorder has had no frame to sample, so zeros or stale numbers can pass as a measurement (inferred from the code; not run). [`RenderingStatsOps.cs:46`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/RenderingStatsOps.cs#L46)

- Solves: A performance budget check that always passes.
- Check: Draw calls of a non-empty scene must be above zero; keep the recorder alive across at least one rendered frame.

### Pipeline shader swap: the rule and its blind spot

Active pipeline is read from the type name of the pipeline asset. A material counts as wrong when its shader name marks another pipeline (URP, HDRP, or Built-in by 'standard', 'legacy shaders/', 'mobile/', 'particles/', 'unlit/'). Before any particle, line or trail edit the tool silently replaces a wrong or missing material with a default one. Custom and Shader Graph names match none of the patterns, so an incompatible one passes. [`RenderPipelineUtility.cs:278`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs#L278)

- Solves: Pink or invisible effects after switching pipeline; and also your material being replaced.
- Check: Diff sharedMaterial before and after a VFX edit; render and look for magenta.

### Legacy blend keys do not make a URP particle transparent

The fallback particle material gets renderQueue 3000, _Mode 2, _SrcBlend, _DstBlend and _ZWrite 0. These are Built-in property names; URP particle shaders also need _Surface and their transparency keyword, which the code does not set (inference from Unity, not run), so a new default material may draw opaque squares. It is also made with new Material and never saved as an asset, so a prefab cannot keep it. [`RenderPipelineUtility.cs:337`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/RenderPipelineUtility.cs#L337)

- Solves: Particles look like solid cards.
- Check: Create a particle in a URP project, render it against a dark wall and check soft edges; check the material has an asset path.

### Small particle defaults, and why nothing may play

Unity's raw particle system (size 1, speed 5, lifetime 5, 1000 max) makes a huge cloud. The tool starts with size 0.1, speed 1, lifetime 2 s, max 100, rate 20/s, shape radius 0.25, world space. It also sets playOnAwake false, so the effect does not start in the game unless something calls Play. [`RendererHelpers.cs:310`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/RendererHelpers.cs#L310)

- Solves: Oversized effects, then effects that never start.
- Check: Check playOnAwake before a Play-mode capture; rate x lifetime plus bursts must stay under maxParticles.

### A UI that renders nothing: the PanelSettings that was picked

With no path given, attach takes the first PanelSettings found anywhere in the project, else creates a bare one with no theme style sheet. Symptom: invisible or unstyled text, or the scale and sort order of some unrelated UI. Fix (Unity knowledge): pass the PanelSettings explicitly and assign a theme style sheet. [`ManageUI.cs:352`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageUI.cs#L352)

- Solves: UI Toolkit fails with no error in the call.
- Check: The PanelSettings asset has themeStyleSheet set; no 'No Theme Style Sheet' warning in the console.

### Linear gradient uses only the upper half of the palette

The generator takes nx and ny in 0..1, projects on the angle direction, then maps t = (dot + 1) / 2. At angle 0 dot is in 0..1, so t runs 0.5..1: a black to white gradient starts at mid grey. Fix: project the four corners and remap from their min to max. [`ManageTexture.cs:642`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageTexture.cs#L642)

- Solves: A generated ramp or mask with half the range.
- Check: Read the first and last pixel: they must equal the first and last palette colour.

### A physics audit script, and its blind spot

Flag: non-convex MeshCollider on a non-kinematic Rigidbody; collider with no Rigidbody under an Animator; lossy scale axes differing by more than 0.01; Discrete detection on objects named bullet, projectile or fast; 2D and 3D physics on one object. The convex test looks only at the Rigidbody's own object, so child mesh colliders of a compound body pass. Fix that with GetComponentsInChildren. [`PhysicsValidationOps.cs:114`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Physics/PhysicsValidationOps.cs#L114)

- Solves: Cheap gate after an agent builds a scene.
- Check: A concave MeshCollider on a child of a dynamic body must be flagged.

### Screenshot around the object to judge it

For six-view captures they take the bounds of all active renderers under the target, use radius = max(2.5 x extents length, 5), place a temporary camera, and return one labelled contact sheet at 480 px per tile without writing assets. The 5 m floor makes small props tiny; set your own distance for them. [`ManageScene.cs:918`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageScene.cs#L918)

- Solves: One view hides broken backs and floating parts.
- Check: Capture a 20 cm prop and check that it fills enough of the tile.

### Stop a playing particle system before changing duration

The writer stops with StopEmittingAndClear when the request contains duration and the system is playing, writes, then plays again. Unity rejects a duration change on a playing system. [`ParticleWrite.cs:28`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Vfx/ParticleWrite.cs#L28)

- Solves: An error or ignored value during live tuning.
- Check: Change duration while playing and read it back.

### Reading lighting settings can throw; bake only in Edit mode

Lightmapping.lightingSettings throws when the scene has no settings asset. Catch it, then assign a new LightingSettings. Refuse baking in Play mode and start BakeAsync, polling isRunning every 2 s, so the editor connection does not time out. [`LightBakingOps.cs:401`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/LightBakingOps.cs#L401)

- Solves: A lighting script that fails on every new scene.
- Check: Run on an empty new scene.

### Volume effects added with overrides on all parameters

VolumeProfile.Add(type, true) marks every parameter as overriding, with its default value. A local or higher priority volume added this way also replaces the settings you did not mean to touch. Add with false and set overrideState only on the values you write. [`VolumeOps.cs:175`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Graphics/VolumeOps.cs#L175)

- Solves: A grade that flips when the camera enters a box.
- Check: List overridden parameters per effect: only the intended ones.

### Validate UXML before writing, then load it

Parse the text as XML with the prefixes ui, uie, engine and editor pre-declared, and refuse to write on error. After import, load it as VisualTreeAsset and warn if null. Add editor-extension-mode="False" to the root, which UI Builder needs. [`ManageUI.cs:1912`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageUI.cs#L1912)

- Solves: A broken file on disk that only the console reports.
- Check: Write a file with an unclosed tag: nothing must change on disk.

### Noise textures have no seed and no tiling

The Perlin generator adds a random offset on every call and sums octaves with halving amplitude and doubling frequency. The same request gives a different image, and the edges do not wrap. [`ManageTexture.cs:699`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/ManageTexture.cs#L699)

- Solves: A rebuild changes the art; a ground texture shows seams.
- Check: Generate twice and compare hashes; put the tile 2x2 and look at the joins.

### Pixel arrays land bottom row first

The writer maps row y of the array to SetPixel row y. Unity's texture origin is bottom left (Unity knowledge), so data written top row first comes out upside down. [`TextureOps.cs:102`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Helpers/TextureOps.cs#L102)

- Solves: Flipped icons, decals and masks.
- Check: Send an asymmetric 2x2 pattern and view the file.

### Sync transforms before a scripted query

Objects moved by script are not seen by the physics scene until Physics.SyncTransforms (Physics2D for 2D). The raycast tool calls it before every cast. [`PhysicsQueryOps.cs:58`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Physics/PhysicsQueryOps.cs#L58)

- Solves: A ground-snap ray that misses or hits the old pose.
- Check: Move a collider and raycast in the same call.

### Joint properties that do not exist are dropped in silence

Joint settings are applied by reflection over property and field names. A name that matches neither is skipped, a failed conversion only logs a warning, and the add call still returns success with no list of what was set. [`JointOps.cs:470`](https://github.com/CoplayDev/unity-mcp/blob/68b733d68514d50341924193990691908e6e70ea/MCPForUnity/Editor/Tools/Physics/JointOps.cs#L470)

- Solves: A hinge with default anchor and no limits, reported as configured.
- Check: Read every requested property back; report unmatched names as errors.

## What nobody has read

- ManageScene.cs (hierarchy paging, templates, validate/repair, screenshots), about 75% of it: budget
- ManageUI.cs UXML edit actions, stylesheet linking, modify visual element, PanelSettings property map: budget
- ManageTexture.cs create/modify paths and sprite settings: budget; sprite traps already reported
- JointOps.cs lines 200-420, PhysicsQueryOps.cs after raycast, PhysicsMaterialOps, PhysicsSettingsOps, PhysicsForceOps, Rigidbody add/get: budget
- ManageGraphics.cs router, ManageAnimation.cs router, Line/Trail write and read files, VfxGraphRead: routing and thin wrappers
- workflows.md apart from short ranges; Server/src failure handling (transport, retries, plugin_hub, unity_connection): budget; not reached
- ManageScript.cs, ManageProBuilder.cs, ManageAsset.cs, ManageScriptableObject.cs, ProBuilder, prefab tools: outside this packet
