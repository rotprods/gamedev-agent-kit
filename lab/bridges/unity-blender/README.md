# Unity and Blender

**Status: partial. The commands listed below work on plain data. Every other command answers `"success": false` with the reason. Nothing here talks to an editor.**

| Command | What it does |
|---|---|
| `convert_material` | Renames Unity Standard or URP Lit properties to Blender Principled BSDF inputs, and turns smoothness into roughness |

## Moving a model today

| Step | Tool | MCP server |
|---|---|---|
| Model and export `.fbx` | `execute_blender_code` with `bpy.ops.export_scene.fbx` | Blender |
| Import the file | `import_model_file` | Unity (CoplayDev) |
| Check the result | `find_gameobjects`, `manage_camera` (`screenshot`), `read_console` | Unity (CoplayDev) |

`import_model` is a different tool: it downloads from Sketchfab.

## Material names

| Unity | Blender Principled BSDF |
|---|---|
| `_MainTex`, `_BaseMap` | Base Color |
| `_Color`, `_BaseColor` | Base Color |
| `_BumpMap` | Normal, through a Normal Map node |
| `_MetallicGlossMap` | Metallic. The alpha channel holds smoothness, not roughness |
| `_Metallic` | Metallic |
| `_Glossiness`, `_Smoothness` | Roughness = 1 - smoothness |
| `_EmissionMap`, `_EmissionColor` | Emission Color |

`_OcclusionMap` has no Principled BSDF input.
