# Asset pipeline: Blender to Unity, Unreal or Godot

```mermaid
graph LR
    Blender -->|.fbx| Unity
    Blender -->|.fbx| Unreal
    Blender -->|.glb| Godot
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Check the connection | `get_scene_info` | Blender |
| 2. Model, name and apply transforms | `execute_blender_code` | Blender |
| 3. Look at it | `look` | Blender |
| 4. Export `.fbx` or `.glb` | `execute_blender_code` | Blender |
| 5a. Import in Unity | `import_model_file`, then `manage_prefabs` | Unity (CoplayDev) |
| 5b. Import in Unreal | by hand, then `set_static_mesh_properties` and `apply_material_to_actor` | Unreal |
| 5c. Import in Godot | `lab/bridges/godot-blender/roundtrip.py`, then `run_project` | Godot |
| 6. Check for errors | `read_console`, `compile_blueprint` or `get_debug_output` | the engine you used |

`.glb` carries PBR materials and suits Godot. `.fbx` suits Unity and Unreal.
