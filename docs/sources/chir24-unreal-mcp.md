# ChiR24/Unreal_mcp

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Deep, code-backed Unreal editor craft and picture checks; take the method and traps, not the server.

| | |
|---|---|
| Repository | [ChiR24/Unreal_mcp](https://github.com/ChiR24/Unreal_mcp), commit `e2cef09126` |
| Licence | MIT (LICENSE) |
| Verdict | **learn**: take the ideas, not the code |
| Read | 2 %: 898 of 40243 KB of text, on 2026-12-31 |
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
  n16["Weather cycle model"]
  n17["Weather cycle compiler"]
  n18["Weather cycle audit"]
  n19["Surface weather"]
  n20["Gameplay camera probe"]
  n21["Camera measure"]
  n22["Spring arm tuner"]
  n23["Camera path planner"]
  n24["Camera path judge"]
  n25["Niagara audit"]
  n26["Road planner"]
  n27["River generator"]
  n28["Water checks"]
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
  n16 -->|feeds| n17
  n18 -->|checks| n17
  n20 -->|feeds| n21
  n22 -->|calls| n20
  n24 -->|feeds| n23
  n28 -->|checks| n27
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
- **Weather cycle model**: Sun position, Markov states, samples (`plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherModel.cpp`)
- **Weather cycle compiler**: Keys a looping level sequence (`plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleCompile.cpp`)
- **Weather cycle audit**: Samples the sequence against rules (`plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleAudit.cpp`)
- **Surface weather**: Exposure, snow and wetness maps, overlay (`plugins/EngineWire/Source/EngineWirePhysics/Private/Weather/McpWeather.h`)
- **Gameplay camera probe**: Fixed input script in PIE (`plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraProbe.cpp`)
- **Camera measure**: Pops, jitter, occlusion, score (`plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraMeasure.cpp`)
- **Spring arm tuner**: Coordinate descent on the score (`plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraTune.cpp`)
- **Camera path planner**: Toric grid and dynamic programming (`plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpCameraPathPlan.cpp`)
- **Camera path judge**: Clearance, sight, frame (`plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpCameraPathScene.cpp`)
- **Niagara audit**: Bounds, effect type and channel rules (`plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraAuthoring/Audit/McpNiagaraAudit.cpp`)
- **Road planner**: Grid traces, heading A*, smoothing, lift (`plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Roads/McpRoadRoute.cpp`)
- **River generator**: Drainage to Water plugin rivers (`plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterRivers.cpp`)
- **Water checks**: Shape, flow, ground, zone, material (`plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterChecks.cpp`)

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

### Gameplay camera test an agent can run

In a running Play session, reset the pawn, tick the world 1 s at 60 Hz to settle (World.Tick plus ++GFrameCounter), then drive a fixed script: stand 0.5 s, forward 1.5, turn 180 deg/s while walking 1.0, strafe 1, back 1, pitch +60 deg/s 0.5, -120 0.5, +60 0.5, stand 0.5. Each step sample the camera manager's view. Flag: player outside 0.9 of the frame; camera move minus pawn move (as vectors) over 30 cm in one step; turn over 720 deg/s; FOV step over 2 deg; all three sight lines to the pawn (centre and +-0.8 half height) blocked for 0.2 s or more; near-plane sphere overlapping ECC_Camera. [`McpGameCameraProbe.cpp:35`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraProbe.cpp#L35)

- Solves: 'The camera feels bad' becomes numbers that can be compared before and after a change.
- Check: Run twice from the same place: same samples. Put a pillar behind the start: 'occluded' appears.

### Two-subject camera that holds screen positions (toric space)

With alpha the angle between the camera-space rays to the two screen points and d the subject distance, the camera is A + T*d*sin(alpha+beta)/sin(alpha), T = cos(beta)*u + sin(beta)*(cos(phi)*side + sin(phi)*up). The rotation that maps the two rays onto the directions to the subjects puts both exactly on their screen points. Search only beta share 0.12..0.88 of (0, pi-alpha) and phi -25..80 deg, on one side of the line: the other side needs an upside-down camera. [`McpToric.cpp:54`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpToric.cpp#L54)

- Solves: Framing is exact by construction while the subjects move; no look-at smoothing to tune.
- Check: Project both subjects per frame: they sit on the asked screen points.

### Bind light and fog float tracks to the component, never via RootComponent.X

A float track on the actor binding with path RootComponent.Intensity resolves through an object property, and playing it writes the keyed float over the RootComponent pointer. Bind the component itself and add the property track there. When re-running, remove old tracks by property name on both bindings, or each run adds another. [`McpWeatherCycleCompile.cpp:59`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleCompile.cpp#L59)

- Solves: Corrupted actor pointer during play; duplicate tracks fighting.
- Check: List track paths; none may start with an object property of the bound class.

### GPU Niagara with the default fixed box vanishes

A GPU emitter's particles cannot be read back, so it is culled by a fixed box. Left as made the box is -100..100 cm (a 2 m cube): the effect disappears when that cube leaves the view. Set FixedBounds to the real extent (and boundsMode fixed) on each GPU emitter or system. [`McpNiagaraAudit.cpp:56`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraAuthoring/Audit/McpNiagaraAudit.cpp#L56)

- Solves: Rain, waterfalls and sparks pop out of view when the camera turns.
- Check: Script: GPU emitter and (dynamic bounds or box == +-100) is a defect.

### Road planner: A* with heading, grade and turn radius

Grid cell >= 0.48 x turn radius (also >= 1 m, at most 400 cells a side), turned so both ends are grid points. A* state is (cell, heading) with 16 headings (8 neighbours plus 8 knight moves). Reject an edge steeper than the limit anywhere or crossing closed cells; a turn needs min(|a|,|b|)/(2 tan(turn/2)) >= radius. Margin = max(half distance, 50 m, half the climb/grade). Grow obstacles by half road width except at the ends. Defaults: grade 10 %, width 6 m, radius 15 m. [`McpRoadPlan.h:11`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Roads/McpRoadPlan.h#L11)

- Solves: Roads over terrain with switchbacks, found by script.
- Check: Measure grade and corner radius on the laid points.

### Rivers from the terrain's own drainage

Fill depressions (Priority-Flood), send each cell to its steepest lower neighbour, take channels over a catchment threshold (default 2 % of the map). Width = 0.5*sqrt(A) clamped 100..20000, depth = 0.5*A^0.4 clamped 30..5000 (A m2 upstream, result cm), with A along the river = total x share^(1/0.6), share = flat distance from the source / river length, floor 0.05 (Hack's law). Put the surface 10 cm above the filled bed. Leopold and Maddock exponents. [`McpWaterRivers.cpp:169`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterRivers.cpp#L169)

- Solves: Rivers that run downhill where water would, with growing width.
- Check: Run the river checks: no uphill, no buried points.

### Script replies before shaders compile

Material translation errors show at PostEditChange, but HLSL errors in a Custom node appear only at the next draw. Call ForceRecompileForRendering, wait with a ticker until the FMaterialResource says compilation is finished, then read GetCompileErrors; a missing game-thread shader map also counts as failed. Under -nullrhi nothing is compiled: report that, not success. [`McpMatCompileMat.cpp:41`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MaterialAuthoring/Properties/McpMatCompileMat.cpp#L41)

- Solves: 'Compiled' is reported and the default grey material renders.
- Check: Put a syntax error in a Custom node: it must be reported in the reply.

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

### Camera jitter from the third difference

d = p3 - 3p2 + 3p1 - p0 over four steps. For a step-to-step zig-zag |d| is 8 times the amplitude; for smooth motion it is near 0. Count jitter only when three values in a row exceed the limit (|d|/8 > 0.5 cm or 0.25 deg) and each points against the one before. A single start, stop or arm reaching its length gives only two, so it is not flagged. [`McpGameCameraMeasure.cpp:4`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraMeasure.cpp#L4)

- Solves: Separates real shake from smooth fast motion and from single kinks, with no filter to tune.
- Check: Add +-1 cm alternating noise to a path: flagged. A sharp stop: not flagged.

### Tune the spring arm by coordinate descent on the probe

Score = problem counts (clipping, pop, lost_player weighted 3) + 0.25 per hidden sample + 10 x (1 - seen share) per target + 20 x |ln(player height / wanted)|; wanted height is 0.3 of the frame. Each round try: collision on, arm length fitted as L + d*(h/want - 1) clamped 50..3000, x1.25, x0.8, socket +40 cm, position lag on/off/double speed, rotation lag on/off. Keep the best change only if the score drops; 3 rounds by default. [`McpGameCameraTune.cpp:110`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraTune.cpp#L110)

- Solves: An agent can tune a third-person camera without looking at pictures.
- Check: Start with a 1500 cm arm and no collision: the score must fall and both faults go.

### Calm camera route by dynamic programming over time

Grid 13 beta x 15 phi per time layer (0.25 s). A cell is unsafe if it clips, leaves the frame, is too occluded or rolls over 5 deg. Cell cost = 4*(distance from preferred beta share 0.5, phi 12 deg in radians)^2 + 6*occluded share + 0.5*(1 - clearance/1000 cm, clearance clamped 0-1000); step cost = squared angular speed in rad/s, summed over both angles; max 30 deg/s per angle. If no cell survives a layer, report the time instead of cutting through geometry. [`McpCameraPathPlan.cpp:17`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpCameraPathPlan.cpp#L17)

- Solves: One continuous shot with no whip and no clipping, deterministic, with a reason when impossible.
- Check: Block the line with a wall: the error names the time.

### Weather cycle on a level sequence: the order and the settings

Make the sun and sky light Movable, set bUseTemperature on the sun and bRealTimeCapture on the sky light. Key on one looping sequence: a rotation-only transform section (pitch = -elevation, yaw = azimuth + 180), float tracks for sun Intensity and Temperature, sky Intensity, FogDensity, and visibility tracks for rain and snow. Keys every 30 min plus segment edges. Play with a LevelSequenceActor: bAutoPlay, LoopCount -1, StartTime = day length x startHour/24. Display rate 30 fps, default day 600 s. [`McpWeatherCycleCompile.cpp:198`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleCompile.cpp#L198)

- Solves: A day with weather without Blueprint Tick code.
- Check: Audit the sequence (see the next check).

### Weather state numbers and the Markov walk

(sun share, sky share, fog density): clear 1, 1, 0.01; overcast 0.25, 0.7, 0.02; rain 0.1, 0.5, 0.04; storm 0.03, 0.3, 0.06; fog 0.3, 0.6, 0.25; snow 0.2, 0.8, 0.05. 3 h segments keep the state with p=0.6, else step to a neighbour (clear-overcast-rain-storm; fog and snow beside overcast). Blend 1 h with smoothstep about each boundary, including midnight. [`McpWeatherModel.cpp:54`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherModel.cpp#L54)

- Solves: A believable seeded weather sequence that never jumps from clear to storm.
- Check: Same seed gives the same day.

### Sun, colour and sky curves against elevation

Sun lux = noon value x smoothstep(E/10) x state share, 0 when E&lt;=0. Temperature = lerp(2000, 6500, smoothstep(E/45)). Sky = base x (0.03 + 0.97*smoothstep((E+6)/16)) x state share. Elevation E from declination 23.44*sin(360/365*(284+day)) and hour angle 15*(h-12). [`McpWeatherModel.cpp:125`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherModel.cpp#L125)

- Solves: Dawn and dusk look right without hand keys; the sky stays dimly lit after sunset.
- Check: At E=0 sun is 0 and sky is about 0.3 of base times the smoothstep.

### Key sunrise and sunset exactly, linear for light, unwrapped yaw

With cubic keys an intensity can dip below zero between keys, and a light can stay on after sunset. Bisect each horizon crossing (30 halvings) and add a key on both sides; use linear interpolation for scalar channels, cubic only for rotation. Unwrap yaw with a delta-angle sum, or the sun spins back a full turn at north. [`McpWeatherCycleCompile.cpp:109`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleCompile.cpp#L109)

- Solves: Negative light, light at night, a sun that whirls once a day.
- Check: Sample 97 points across the loop: no direct light below -0.5 deg.

### Audit a day sequence: jumps and loop seam

Sample each channel 97 times. Where a step exceeds 5 % of the channel range, bisect 10 times toward the larger half; if the step is still over half the original, it is a real jump. Loop: angle seam &lt;= 0.5 deg, scalar seam &lt;= 1 % of range. Sun path within 1 deg elevation and 2 deg azimuth of the formula. Say 'inconclusive' when there is no sun track. [`McpWeatherCycleAudit.cpp:174`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Weather/McpWeatherCycleAudit.cpp#L174)

- Solves: Finds pops that sampling alone cannot tell from a fast ramp.
- Check: Key a step on fog: flagged. A steep linear ramp: not flagged.

### Snow and wetness as a translucent overlay from a baked map

Bake per mesh over lightmap UVs (else UV0): R snow depth / scale, G wetness; texture without sRGB, VectorDisplacement compression, no mips. Overlay material: translucent, DefaultLit, translucency lighting SurfacePerPixelLighting (volumetric gives no highlight). cover = saturate(R*scale/1 cm); opacity = lerp(0.45*G, 1, cover); colour lerps wet (0.01,0.012,0.015) to snow (0.86,0.9,0.95), roughness 0.06 to 0.85. Set with SetOverlayMaterial (5.1+). [`McpWeatherLook.cpp:69`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWirePhysics/Private/Weather/McpWeatherLook.cpp#L69)

- Solves: Any mesh gets wet or snowed on without editing its own materials.
- Check: Cover half a floor with a roof: the covered half stays dry.

### Insert a Niagara module by its dependencies, not at the end

Appending a force after Solve Forces and Velocity gives 'The module has unmet dependencies'. Walk the stack back along the parameter-map pins and insert before the first module that provides one of the new script's PostDependencies, or needs one of its PreDependencies. [`McpNiagaraModuleOrder.h:46`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraGraph/McpNiagaraModuleOrder.h#L46)

- Solves: Scripted stacks compile with errors or the force does nothing.
- Check: Add a drag force to a fountain: no stack issue.

### Say why no road exists

If the search fails, run it again with the grade limit set to 1000 %. A path then means 'too steep, this one climbs N %: raise the limit or lower the radius'. No path means obstacles cut the ends apart. A stopped search says so and claims neither. [`McpRoadRoute.cpp:96`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Roads/McpRoadRoute.cpp#L96)

- Solves: An agent can fix its own request instead of retrying blindly.
- Check: Put a site on top of a mesa: the reply names the grade.

### Road slabs sink into crests between grid points

First straighten: merge points only if the run is clear and within the grade, the ground stays within 25 cm of the straight line and the corner radius holds, looking at most 64 steps ahead. Then trace the ground every 1 m between route points; lift each point by 10 cm plus the largest rise above the straight line, then raise the lower end of any stretch now steeper than the limit until none is. [`McpRoadGround.cpp:102`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Roads/McpRoadGround.cpp#L102)

- Solves: Roads buried in bumps or cut 1 m into a hillside.
- Check: Trace down along the road mesh: no point below ground.

### Water splines need clamped tangents and the mesh content

Set every river spline point to CurveClamped: auto curves overshoot between two falling points and the river flows uphill there. Before spawning, check the Water plugin's river mesh exists: without it the engine asserts and the editor closes. After editing points and RiverWidth/Depth metadata, call K2_SynchronizeAndBroadcastDataChange. [`McpWaterRivers.cpp:191`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterRivers.cpp#L191)

- Solves: Uphill stretches and an editor crash from a script.
- Check: Sample Z along the spline; it must never rise.

### Checks for water bodies placed by script

Sample the spline: self-crossing; rivers rising more than a tolerance in flow direction (direction from the sign of WaterVelocityScalar); ground above the surface (hidden water); surface more than 2 x depth + 3 m above ground (floating); lake shore with ground over 2 m below (a wall of water); no WaterZone containing it (not rendered); no water material. [`McpWaterChecks.cpp:149`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Water/McpWaterChecks.cpp#L149)

- Solves: Catches invisible or floating water without a screenshot.
- Check: Each rule has a one-line fixture: move one point.

### Post effects that read depth after TSR or TAA shake

SceneDepth, normals and stencil are drawn at render resolution and jittered each frame. A post-process material placed after temporal AA that reads them flickers at every edge. Move BlendableLocation before the smoothing (the input is then linear scene light). [`McpMatCompileMat.cpp:132`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MaterialAuthoring/Properties/McpMatCompileMat.cpp#L132)

- Solves: Outlines or edge effects made the whole picture flicker.
- Check: List post materials with SceneDepth/SceneTexture and their location when AA method is 2 or 4.

### Thin translucent glass: opacity 0, shadow by pass switch

Translucent, ThinTranslucent shading, per-pixel forward lighting, base colour 0, roughness 0.02, IOR 1.5, colour through the thin-translucent Transmittance output. Opacity must be 0 when drawn (it is coverage of an opaque layer: at 1 the glass renders black); use ShadowPassSwitch with 1 and bCastDynamicShadowAsMasked to get a shadow. Under Substrate use the coloured-transmittance blend mode. [`McpGlassMaterial.cpp:82`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireRendering/Private/Domains/Glass/McpGlassMaterial.cpp#L82)

- Solves: Black or shadowless glass from script-made materials.
- Check: Render a glass ball over a checker floor.

### Camera envelope audit: replay the spring arm everywhere, no Play

Take reachable stand points (up to 400) and, per pitch and many yaws, sweep a probe sphere from the arm origin to its end as SpringArm does. Count: arm crushed below a minimum fraction; head (0.8 half height) hidden; camera sphere (half near clip) overlapping; arm length jumping over a limit between neighbouring yaws. [`McpCamEnvelopeModel.cpp:27`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireGameplayAI/Private/Domains/Character/Envelope/McpCamEnvelopeModel.cpp#L27)

- Solves: Finds the corners of a level where the third-person camera will fail, before anyone plays.
- Check: Place the start in a narrow alcove: crush and pop faults name it.

### Camera shake: numbers and a headless test

Perlin shake: pitch and yaw at angle A, roll A/2, frequencies f, 1.13f, 0.87f per axis, single instance, then compile the Blueprint. Test by stepping it on a zeroed view with a fixed seed for 3 s: it moves over 0.05 deg, finishes, the last 0.1 s is at most half the peak, and at scale 0.25 the peak is 0.25 of full (2 % tolerance). [`McpJuiceShake.cpp:94`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireRendering/Private/Domains/Effect/Juice/McpJuiceShake.cpp#L94)

- Solves: Shakes that never end, stack or ignore scale are caught without playing.
- Check: Set blend-out to 0: the tail rule fails.

### Niagara component setters accept any parameter name

SetVariableFloat and friends add whatever name they are given, so a typo reads as success. Check the name against the system's exposed User.* parameters and its type first, and use SetVariablePosition for position-typed ones. Call Component->Modify, or the override is lost at the next start. [`McpEffectNiagaraRuntimeParams.cpp:63`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Effect/McpEffectNiagaraRuntimeParams.cpp#L63)

- Solves: Parameter 'set' and nothing changes.
- Check: Set a misspelt name: the tool must list the real ones.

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

### Write tuned values to the Blueprint's arm template, not the live arm

Values set on the live component vanish with the Play session. Write them to the SCS node's component template; if the arm is inherited, create an override in the child's InheritableComponentHandler so the parent Blueprint shared by other pawns is not changed. Do not compile during Play: compiling replaces the live pawn. A spring arm made in C++ has no template to write into. [`McpGameCameraTune.cpp:8`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireCinematics/Private/Camera/McpGameCameraTune.cpp#L8)

- Solves: Tuning that looks applied is lost, or changes every pawn of the parent class.
- Check: Stop Play, start again, read the arm length.

### Clearance must count meshes that have no collision

A camera sphere test misses meshes with no collision, though they are drawn. Measure distance to the drawn static meshes (winding number: inside only above 0.75, because a flat sheet reads up to 0.5 near it), use a collision sphere for landscape and brushes, and report what was not measured (spline-bent meshes, beyond the nearest 96). [`McpCameraPathScene.cpp:192`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpCameraPathScene.cpp#L192)

- Solves: Camera goes through foliage or walls that pass every collision test.
- Check: Put a NoCollision wall on the path: the sphere test passes, the mesh test fails.

### Sample the last frame inside the playback range

A Sequencer playback range excludes its end. A track evaluated at the upper bound gives nothing, so a check of 'the last frame' reads a default. Use upper bound minus one display frame. [`McpCameraPathScene.cpp:81`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/Sequence/CameraPath/McpCameraPathScene.cpp#L81)

- Solves: False failures or silent zeros at the end of a shot.
- Check: Evaluate at upper bound and at upper bound - 1 frame.

### Exposure by particles traced both ways

For each surface site (50 cm, cut down to 6 cm where exposure inside one piece varies by over 0.2) shoot 192 directions in a flutter cone (half-angle 15 deg snow, 3 deg rain; fall 1 and 6.5 m/s plus wind). Count a flake only if the trace down from the sky plane AND the trace up from the site are clear: a one-sided mesh only stops a trace on its face, so an interior ceiling with no roof is caught only by the upward trace. Skip sky domes. [`McpWeather.h:21`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWirePhysics/Private/Weather/McpWeather.h#L21)

- Solves: Puddles and snow under roofs, in blockouts and interior kits.
- Check: A lone downward-facing plane above a floor must keep it dry.

### A sky sphere shelters the whole level in a sky trace

A one-sided sky dome with collision blocks upward traces, so every point reads as covered. Treat as dome an actor whose footprint holds all others, rises above them, is hit from below over the middle but not from above, and is hit by level traces on all four sides; ignore it in the sky test. [`McpWeatherSky.cpp:102`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWirePhysics/Private/Weather/McpWeatherSky.cpp#L102)

- Solves: Rain, snow or sun-exposure analysis returns zero everywhere.
- Check: Trace up from open ground and print the hit actor.

### Niagara scalability audit

For each system flag: no Effect Type (nothing culls it); Effect Type whose settings have no distance cull; no instance cap. Create an Effect Type with cullByDistance, maxDistance, maxInstances and maxSystemInstances, then assign it to the system. [`McpNiagaraAudit.cpp:109`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraAuthoring/Audit/McpNiagaraAudit.cpp#L109)

- Solves: Effects simulate at any distance and in any number.
- Check: Iterate the asset registry under /Game for NiagaraSystem.

### Niagara stock module paths and their stages

SpawnRate = emitter update; SpawnBurst_Instantaneous = emitter spawn; InitializeParticle (use Spawn/Initialization/V2 when the package exists) and AddVelocity[InCone|FromPoint] = particle spawn; forces (GravityForce, Drag, WindForce, CurlNoiseForce, VortexForce, PointAttractionForce), ScaleSpriteSize, Color, Collision, KillParticles, CameraOffset = particle update. Drag replaces DragForce on 5.7. Refuse unknown names: a typo must not become gravity. Inputs go by the name the stack returned. [`McpNiagaraParticleModules.cpp:43`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraAuthoring/McpNiagaraParticleModules.cpp#L43)

- Solves: Correct stage and path first time.
- Check: Read the stack back and list module names.

### Niagara edits need compile and save

Marking the package dirty is not enough: compile after each stack edit (until then a new module's inputs cannot be listed or set) and save, or the edits vanish at the next editor start. A system built in code without the factory must be initialised and compiled too, with RF_Transactional. [`McpNiagaraContext.h:136`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/NiagaraAuthoring/McpNiagaraContext.h#L136)

- Solves: Silently lost or inert effect edits.
- Check: Restart the editor and read the stack.

### One trace per cell misses walls

A single ray at each cell centre lets a 4 m wall between two centres through. Overlap a box of the cell size from 30 cm above ground to vehicle height, ignoring volumes and anything that does not block WorldStatic. [`McpRoadGround.cpp:56`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireWorld/Private/Domains/Environment/Roads/McpRoadGround.cpp#L56)

- Solves: Roads or paths planned through walls.
- Check: Put a thin wall between two cell centres.

### Validate a whole edit batch before the first write

A material graph batch (max 200 steps, aliases $id) is checked for unknown edits and ids before anything runs, offers dryRun, stops at the first failure and returns the ids already made, and compiles once at the end. Auto layout: columns of 5 left of existing nodes, 400 px apart, 48 px gap. [`McpMatGraphBatch.cpp:54`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MaterialAuthoring/McpMatGraphBatch.cpp#L54)

- Solves: A typo at step 10 left steps 0-9 applied.
- Check: Send a batch with a bad id last: nothing changes.

### Guard senses computed outside the game, matching the Blueprint

Light at a point: directional lux unless a trace to the sun is blocked; point and spot candela/d^2 with the engine's radius window and cone, unless blocked; plus an ambient; body light is the mean over points up the body. Sound: L - 20 log10(d/1 m), and the louder of that less a loss per wall or the path length round along the navmesh. [`McpStealthSenses.cpp:14`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWireGameplayAI/Private/Domains/AI/Stealth/McpStealthSenses.cpp#L14)

- Solves: A stealth level can be audited (which routes are dark and quiet) without playing it.
- Check: Compare the value with the guard Blueprint's own at the same spot.

### Edge wear and dirt from two baked masks

With mask r = openness, g = edge, b = crack and height 0..1: worn = smoothstep(0.87,0.96,edge + (speckle-0.5)*0.12) + 0.3*sat((edge-0.76+(speckle-0.5)*0.4)*3); dirt = sat((1-open^1.3)*1.5 - 0.12 + 0.35*crack + 0.3*(1-height)^3 + 0.35*(coarse-0.5)). Add world-space noise for colour so copies differ; roughness +0.3 in dirt, -0.12 on worn. [`Finish.hlsl:30`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Resources/Materials/Finish.hlsl#L30)

- Solves: Script-made props stop looking flat and identical.
- Check: Render two copies side by side.

### UE 5.9 Custom node picks a loop variable as the SceneTexture id

In SceneTextureLookup(UV + At[i]*Px, 14, false) UE 5.9 takes the first whole-number name (i) as the texture id and reports a SceneColor lookup error. Compute float2 P first and pass P. [`McpMatCompileMat.cpp:29`](https://github.com/ChiR24/Unreal_mcp/blob/e2cef09126bf816593f2cbd0ebe8491d5eca9b34/plugins/EngineWire/Source/EngineWire/Private/Domains/MaterialAuthoring/Properties/McpMatCompileMat.cpp#L29)

- Solves: A confusing compile error an agent cannot guess.
- Check: Compile the two forms on 5.9.

## What nobody has read

- MaterialAuthoring node, connect and usage handlers; McpMatPrivate.h: budget
- Niagara curves, param values, stack issues, renderers, graph handlers; Juice burst/shake effects: budget
- GameplayAI: tactics, combat, boss, companion, racing line, flow field, crowd solver, playtest; ZoneGraph lanes: budget
- EngineWireCharacter (rig, ragdoll, locomotion, facial); camera envelope audit and compile: budget
- Resources/Recipes JSON, landscape erosion, interiors, floor plans, buildings, underwater: budget
- weather surface sites, snow settling, probe, bake: budget
