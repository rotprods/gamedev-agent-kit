# ChiR24/Unreal_mcp

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Deep, code-backed Unreal editor craft and picture checks; take the method and traps, not the server.

| | |
|---|---|
| Repository | [ChiR24/Unreal_mcp](https://github.com/ChiR24/Unreal_mcp), commit `e2cef09126` |
| Licence | MIT (LICENSE) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 1 %: 492 of 40243 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["TypeScript MCP server"]
  n1["Tool retrieval eval"]
  n2["EngineWire plugin"]
  n3["Safety wrappers"]
  n4["Landscape"]
  n5["Foliage"]
  n6["Nanite"]
  n7["Sky and light"]
  n8["Mood and fog solver"]
  n9["Water and buoyancy"]
  n10["PCG"]
  n11["Sequencer"]
  n12["MetaHuman"]
  n13["Behaviour recipes"]
  n14["Looks"]
  n15["Content audit"]
  n0 -->|calls| n2
  n1 -->|checks| n0
  n2 -->|calls| n3
  n13 -->|configures| n2
  n4 -->|feeds| n5
  n4 -->|feeds| n9
  n7 -->|draws| n14
  n8 -->|configures| n7
  n8 -->|checks| n14
  n11 -->|checks| n14
  n15 -->|checks| n6
  n15 -->|checks| n5
  n10 -->|calls| n2
  n12 -->|calls| n2
```

- **TypeScript MCP server**: gateway that exposes a small tool search surface (`src/tools`)
- **Tool retrieval eval**: golden intents scored without a model (`tests/eval`)
- **EngineWire plugin**: runs actions inside the editor (`plugins/EngineWire/Source/EngineWire`)
- **Safety wrappers**: guards saves, loads and open asset editors (`plugins/EngineWire/Source/EngineWire/Private/Safety`)
- **Landscape**: create, sculpt, paint, holes (`plugins/EngineWire/Source/EngineWire/Private/Domains/Landscape`)
- **Foliage**: paint and procedural spawn (`plugins/EngineWire/Source/EngineWire/Private/Domains/Foliage`)
- **Nanite**: enable, rebuild, usage flags (`plugins/EngineWire/Source/EngineWire/Private/Domains/AssetWorkflow/Optimization`)
- **Sky and light**: sun, atmosphere, sky light, Lumen settings (`plugins/EngineWire/Source/EngineWire/Private/Domains/Lighting`)
- **Mood and fog solver**: presets and measured exposure (`plugins/EngineWire/Source/EngineWireRendering/Private/Domains/Lighting`)
- **Water and buoyancy**: water body defaults and pontoons (`plugins/EngineWire/Source/EngineWireWorld/Private/Water`)
- **PCG**: graphs, settings and generation (`plugins/EngineWire/Source/EngineWirePCG/Private`)
- **Sequencer**: tracks, keys, audit (`plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence`)
- **MetaHuman**: rig, build, export, audit (`plugins/EngineWire/Source/EngineWire/Private/Domains/MetaHuman`)
- **Behaviour recipes**: JSON features applied to Blueprints (`plugins/EngineWire/Source/EngineWire/Private/Domains/BlueprintGraph/Behaviour`)
- **Looks**: stored pictures compared by perceptual error (`plugins/EngineWire/Source/EngineWire/Private/Domains/Inspect/Look`)
- **Content audit**: finds assets that will draw wrong (`plugins/EngineWire/Source/EngineWire/Private/Domains/ControlActor/Placement/Audit`)

## What we took from it

### Picture regression test that an editor agent can run

Keep a 512x288 32-bit EXR of each important view. Draw 8 warm-up frames, then capture again until two captures differ by at most 0.01 (4 tries). Score with a FLIP perceptual error map at about 67 pixels per degree. Fail when the mean error is above 0.05, OR when one connected area with error above 0.5 covers 0.5% of the frame. Trace a ray through the worst pixel to name the actor. [`McpLookJudge.cpp:239`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Inspect/Look/McpLookJudge.cpp#L239)

- Solves: It turns 'the scene looks right' into a number. The area rule catches one missing object that a mean score hides.
- Check: Store a look, delete one small prop, compare: the mean stays low and the region rule must still fail and name the place.

### Wait for the editor to finish building before any capture

Symptom: a screenshot shows the default material, blurry textures or missing objects, and no error. Cause: shaders are still compiling, textures hold low mips, and draws whose pipeline state is still precaching are skipped. Fix before capture: finish all shader and asset compilation, stream all resources, wait for PSO precache, and capture the real-time sky light (a scene capture never updates it). [`McpLookView.cpp:73`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Inspect/Look/McpLookView.cpp#L73)

- Solves: An agent judges its own work by screenshots. A half-built frame gives a false verdict.
- Check: Capture right after assigning a new material, then again after the waits, and compare.

### Scripted landscape: the order of calls that gives real components

Spawn the landscape, set scale 100,100,100 (a spawned actor keeps 128,128,256), set quads per component, subsections and material, then call Import() with a flat uint16 height array of value 32768 and (components x quads + 1) vertices per side. Import allocates the components; SetHeightData on a bare actor does not. On 5.5+ do not create the GUID or LandscapeInfo first; before 5.5 do, and add the default edit layer after. Set the label after Import. Check that the component count is above 0. [`McpLandscapeCreationTask.cpp:80`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Landscape/McpLandscapeCreationTask.cpp#L80)

- Solves: A landscape with zero components answers sculpt and paint calls with success and changes nothing.
- Check: After creation read LandscapeComponents.Num() and sample one height.

### Script-made materials draw in the editor and fail in the cooked game

Symptom: instanced, spline, skeletal or Nanite meshes show the default grid or a wrong surface in Play or a packaged build. Cause: the editor sets a missing material usage flag while drawing but never saves it. Fix: after assigning a material to foliage, ISMs, splines or Nanite meshes (and component overrides), set the usage flag yourself and save the material. [`McpContentAuditJudge.cpp:90`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/ControlActor/Placement/Audit/McpContentAuditJudge.cpp#L90)

- Solves: It passes every editor screenshot and breaks only after cooking.
- Check: List materials on instanced or Nanite components and read their usage flags from the saved asset.

### Make captures repeatable: hold the clock and the render-target size

Around each capture set world time to 0 with a fixed delta of 1/30, set r.SceneRenderTargetResizeMethodForceOverride 1 and r.SceneRenderTargetResizeMethod 0, set the real-time sky capture TimeSlice to 0, and use sizes that are multiples of 8. In the editor the scene textures only grow, so a capture smaller than the largest viewport can read leftover pixels. [`McpLookCaptureScope.h:50`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Inspect/Look/McpLookCaptureScope.h#L50)

- Solves: Without this, two captures of an unchanged scene differ and the regression test is noise.
- Check: Capture the same view ten times with and without these settings and compare the errors.

### Terrain writes that do not upload are silently lost

Symptom: a scripted sculpt or paint reports success but the drawn landscape and collision keep the old shape, and the next layer merge overwrites the data. Cause: FLandscapeEditDataInterface was told not to upload to the GPU, or the edit was not scoped to an edit layer. Fix: keep upload on, scope the edit layer, Flush. Raw height delta = cm x 128 / ScaleZ; 32768 is zero. [`McpLandscapeHeightmap.cpp:149`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Landscape/McpLandscapeHeightmap.cpp#L149)

- Solves: This is the normal way to write terrain from C++ and the failure is silent.
- Check: Sculpt, then line-trace the collision at the point.

### Procedural foliage from code needs a real brush and the seed density

Symptom: the spawner simulates and places nothing. Causes: scaling a spawned ProceduralFoliageVolume leaves zero bounds, so build a box brush with CreateBoxBrushForVolume; the simulation seeds from InitialSeedDensity (its square per 10 x 10 m), not from the paint Density. Tile size 1000 and 10 unique tiles work as defaults. Resimulate, then check that instances exist. A volume smaller than the claim radius can hold none. [`McpFoliageProcedural.cpp:136`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Foliage/McpFoliageProcedural.cpp#L136)

- Solves: Two hidden defaults give an empty forest and a success message.
- Check: Call HasSpawnedAnyInstances after resimulating.

### Nanite: what must be true before it really draws

Enabling Nanite on a mesh does nothing until a rebuild. It also needs r.Nanite.ProjectEnabled and an SM6 target: on Windows add +D3D12TargetedShaderFormats=PCD3D_SM6 to DefaultEngine.ini and restart. Only opaque and masked materials draw. Morph targets, cloth and deformers are not run. For foliage turn on preserve area. Skeletal Nanite needs UE 5.5+ and r.Nanite.AllowSkinnedMeshes=1. [`McpAssetNanite.cpp:141`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/AssetWorkflow/Optimization/McpAssetNanite.cpp#L141)

- Solves: Otherwise the mesh silently keeps drawing the old way or loses its glass and deformation.
- Check: View the Nanite visualization mode and check the shader platform.

### Sun, sky and sky light that actually light an empty level

Order: directional light at pitch -45, SetAtmosphereSunLight(true); add one SkyAtmosphere; add one SkyLight with bRealTimeCapture true and mark render state dirty. A sky light alone captures an empty scene and lights nothing. Reuse the level's own atmosphere and sky light; more than one is a Map Check error. In a Lumen or no-static-lighting project make the lights Movable, or shadows show 'Preview' forever. [`McpLightingLevelBootstrap.cpp:123`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Lighting/McpLightingLevelBootstrap.cpp#L123)

- Solves: The usual agent result is a black level or lights that wait for a bake that never runs.
- Check: Run Map Check and look for Preview text in shadows.

### Time-of-day presets as numbers

A mood = sun elevation, exposure key in stops from middle grey, lighting ratio (key+fill):fill, and haze. Dawn 2 deg, -0.5, 3:1, 0.035. Noon max, 0, 7:1, 0.008. Golden hour 6 deg, -0.3, 4:1, 0.025. Blue hour -5 deg, -1, 1:1, 0.02. Night -20 deg, -2, 3:1, 0.01. Overcast 35 deg, +0.3, 1.5:1, 0.06. [`McpLightingMoodModel.cpp:25`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireRendering/Private/Domains/Lighting/Mood/McpLightingMoodModel.cpp#L25)

- Solves: An agent asked for 'golden hour' gets targets it can set and measure instead of guessing colours.
- Check: Set the sun to the elevation, then measure log-average luminance and key/fill ratio from captures.

### Water bodies spawned from code miss the editor factory defaults

The editor factory fills materials and waves that a plain spawn does not: water, static mesh, HLOD, underwater post process and water info materials, plus a copy of the wave asset for ocean and lake. A custom body draws only WaterMeshOverride. A river without its river mesh asserts and ends the editor. To carve the landscape the water brush needs its parameter collection, else set bAffectsLandscape false. [`McpEnvWaterDefaults.cpp:172`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Environment/Runtime/McpEnvWaterDefaults.cpp#L172)

- Solves: A scripted lake can be invisible or crash the editor.
- Check: Compare the properties of a hand-placed water body with a scripted one.

### Sequencer keys from code: range, tick resolution and tangents

Three silent failures. A section from FindOrAddSection spans one frame, so set its range to the playback range. Frame numbers are display rate and must be converted to tick resolution; a key outside the playback range never evaluates. Keys added by code keep flat tangents until AutoSetTangents is called. The range upper bound is exclusive, so use EndFrame+1. [`McpSeqKeyframeHelpers.cpp:60`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/McpSeqKeyframeHelpers.cpp#L60)

- Solves: The API reports success and the shot does not move, or moves with stops at each key.
- Check: Scrub the sequence and read the actor transform between keys.

### Enhanced Input wired by script can compile and never fire

Keys do nothing and nothing warns when (a) no AddMappingContext runs, or (b) the project's DefaultPlayerInputClass and DefaultInputComponentClass are not the Enhanced Input ones (upgraded or UE 5.0 projects). Register on Controller Changed: cast to PlayerController, get the Enhanced Input local player subsystem, check valid, AddMappingContext(ctx, 0). [`AGENTS.md:345`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/BlueprintGraph/Behaviour/AGENTS.md#L345)

- Solves: Compile success gives false confidence; only play testing shows it.
- Check: Play in editor and inject the key.

### An open asset editor overwrites your script's save

Symptom: a script change to an asset disappears later. Cause: the asset editor tab holds its own copy and writes it back on close. Fix: check IsAssetEditorOpen and refuse or close before writing. Also: loading a missing level or a dirty-package dialog can crash or hang an unattended editor. [`AGENTS.md:19`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Safety/AGENTS.md#L19)

- Solves: Loses work while the user has the asset open.
- Check: Open a material editor, change the asset by script, close the tab.

### Test the agent tool search without a model

They keep a golden list of user intents with kinds (exact, collision, ambiguous, destructive, high cardinality, version or plugin negatives). A deterministic test scores top-1 and top-12 recall against floors (90% and 98%) that only move up, requires 95% precision when the ranker says it is confident, counts zero wrong auto-picks of destructive tools, and measures both false alarms and missed 'no tool can do this'. It does not measure any model. [`performance-and-evidence.md:33`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/docs/performance-and-evidence.md#L33)

- Solves: A cheap CI check for any tool or skill registry, including the hub's.
- Check: Add a deliberately wrong confident hit and see the measure fail.

### Batch rebuilds must trim memory and yield between frames

In the authors' run, a list of Nanite mesh rebuilds left 48 earlier meshes loaded, 13 GB of memory, and 48 meshes in one call held the editor for 4 minutes. Their fix: trim mesh sources after each mesh and spread the work over frames. [`McpAssetNaniteRebuild.cpp:24`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/AssetWorkflow/Optimization/McpAssetNaniteRebuild.cpp#L24)

- Solves: A bulk 'enable Nanite on everything' script can run the editor out of memory or look hung.
- Check: Watch editor memory while converting 50 meshes.

### Fog from visibility in metres

Unreal volumetric fog gives about 0.05 x FogDensity extinction per metre at extinction scale 1. With Koschmieder, FogDensity = 3.912 / (0.05 x visibility_m x scale). Presets: haze 8000 m (g 0.70), mist 2000 m (0.75), fog 300 m (0.85), smoke 150 m (0.60, albedo 0.5), dust 1000 m (0.65). Height falloff = 1000 / (100 x half_height_m). r.VolumetricFog is 0 at Shadow scalability Low, so nothing draws. [`McpVolumetricLightingModel.cpp:52`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireRendering/Private/Domains/Lighting/Volumetric/McpVolumetricLightingModel.cpp#L52)

- Solves: It replaces trial and error on an unitless density slider.
- Check: Set fog for 300 m and check that an object 300 m away is barely visible.

### Post process values need their override flag

Symptom: a value set on a PostProcessVolume from script has no effect. Cause: each setting has a bOverride_ flag that stays false. Fix: set the flag with every value. [`McpLightingPostProcess.cpp:63`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Lighting/McpLightingPostProcess.cpp#L63)

- Solves: Very common in generated code and silent.
- Check: Read the flag back together with the value.

### Buoyancy pontoons: a starting layout

Use 2, 4 or 6 pontoons at 0.7 of the hull half-extents, radius max(5, min(0.5 x half height, 0.2 x smaller half width)) cm. The plugin scales pontoon positions by the component scale but not the radius. Solve the buoyancy coefficient so the hull floats 50% submerged, and set the max force to 1.25 x what a fully submerged pontoon needs. The water body must overlap the floater and the root must have mass. [`McpWaterBuoyancyFit.cpp:113`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterBuoyancyFit.cpp#L113)

- Solves: Default buoyancy either sinks or launches objects.
- Check: Simulate and read the resting height.

### Call Modify on a Sequencer track before adding a section

Symptom: a new audio or other section never plays. Cause: the track caches its evaluation field and rebuilds it only when its signature changes. Fix: Track->Modify() before AddNewSoundOnRow or AddSection. An empty property name in a property track closes the editor; 'transform' must map to the 3D transform track, not the base transform track. [`McpSeqSections.cpp:121`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/McpSeqSections.cpp#L121)

- Solves: Invisible failure when building cinematics by script.
- Check: Play the sequence and confirm the section evaluates.

### Automatic continuity checks for cuts

At each cut between two cameras on the same subject: jump cut if the view angle changes by under 30 degrees and shot size stays within 25%; shot size = 1/(distance x tan(fov/2)). The 180-degree line is crossed when the sign of cross(line, camera).z differs before and after. Screen direction is the subject velocity dotted with camera right, only above 10 cm/s. [`McpSeqAudit.h:20`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/Audit/McpSeqAudit.h#L20)

- Solves: An agent can lint a cinematic for basic film grammar with cheap geometry.
- Check: Build two cameras 10 degrees apart on one actor and expect the jump cut finding.

### Editor capture and Movie Render Queue differ in exposure

Symptom: a render fails a perceptual comparison with the editor capture of the same camera. Cause: auto exposure meters differently, by a stop or more in the authors' note (FLIP 0.21 against 0.08 with exposure held). Fix: compare at the exposure that best explains the render (walk +/-4 stops), or fix exposure in both. [`McpSeqAuditRenderJudge.cpp:153`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/Audit/McpSeqAuditRenderJudge.cpp#L153)

- Solves: A naive screenshot-vs-render test fails for the wrong reason.
- Check: Compare with manual exposure and with auto exposure.

### MetaHuman by script: rig is a cloud gate before assembly

Order: create the character, request auto rig, poll until CanBuildMetaHuman passes, build, then export. Auto rig runs on Epic's cloud and needs a signed-in account; use the non-blocking mode because blocking parks the game thread. Optional content folders (Optional, TextureSynthesis, BodyTextures) come from the Core Data install and a partial install fails. [`McpMetaHumanBuild.cpp:35`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MetaHuman/McpMetaHumanBuild.cpp#L35)

- Solves: An agent otherwise retries Build on an unrigged character forever.
- Check: Query canBuild after each step.

### MetaHuman face and groom audit

Flag: face mesh with no DNA asset user data (RigLogic has nothing to evaluate), no post-process Anim Blueprint, LOD screen sizes out of order, LOD triangle counts that grow, unweighted vertices, more influences than the platform allows, groom with no binding (follows the root bone) or a binding made for another groom or mesh. [`McpMetaHumanAuditRules.cpp:45`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MetaHuman/Audit/McpMetaHumanAuditRules.cpp#L45)

- Solves: These give a frozen face or floating hair with no error.
- Check: Run on a MetaHuman after removing the groom binding.

### PCG from code: set the graph, force generate, wait, then save

A new PCG component has no graph and never schedules. Set the graph with SetGraphLocal, then generate with force true; the task id is invalid when already up to date, with no graph or with bad bounds. Generation is async, so wait (they use a 20 s limit) before saving the level. Changing the world partition grid size regenerates every partitioned component; keep it at 400 cm or more. [`McpPCGComponentActions.cpp:46`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWirePCG/Private/McpPCGComponentActions.cpp#L46)

- Solves: Saving too early stores an empty result.
- Check: Count generated instances after reload.

### Behaviour recipes: tagged, all-or-nothing, shared event hub

Gameplay features are stored as JSON recipes per domain. Applying one snapshots the Blueprint and restores on any failure (compiling clears the undo buffer, so editor undo is not used). Nodes carry an owner tag comment so a rerun replaces them. All hooks on one event go through one shared Sequence so no recipe steals another's wire. An exec node nothing runs is an error, and compile must succeed. [`AGENTS.md:299`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/BlueprintGraph/Behaviour/AGENTS.md#L299)

- Solves: A reusable pattern for agents that write Blueprint logic without duplicating or breaking it.
- Check: Apply the same recipe twice and count nodes.

## What nobody has read

- Most of the 31 MB plugin source: Core, MCP transport, GameplayAI, Character, combat, GAS, Niagara, material authoring, roads, zones, weather cycle, camera planners, Glass and Toon: packet asked for sampling; reading budget spent on world, rendering and checking code
- src/tools catalog records, most of the Resources recipes, add-on plugins, roadmap, API reference and security docs, the TypeScript ranker copies: repetitive records or outside the packet's want
- Anything run in Unreal: not allowed; all claims come from reading code, and crash or timing remarks are the authors' own report
