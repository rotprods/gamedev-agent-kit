# Material pipeline: Blender to Unity or Unreal

```mermaid
graph LR
    Blender -->|values and textures| Unity
    Blender -->|textures| Unreal
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Build a Principled BSDF material | `execute_blender_code`, or `search_assets` and `import_asset` | Blender |
| 2a. Recreate it in Unity | `manage_material` (`create`, `set_material_shader_property`, `assign_material_to_renderer`) | Unity (CoplayDev) |
| 2b. Apply an existing material in Unreal | `get_available_materials`, then `apply_material_to_actor` or `apply_material_to_blueprint` | Unreal |

| Blender | Unity Lit | Unreal |
|---|---|---|
| Base Color | `_BaseMap`, `_BaseColor` | Base Color |
| Metallic | `_Metallic`, `_MetallicGlossMap` | Metallic |
| Roughness | `_Smoothness` = 1 - roughness | Roughness |
| Normal | `_BumpMap` | Normal |
| Emission Color | `_EmissionMap`, `_EmissionColor` | Emissive Color |
