# Procedural pipeline: Houdini to an engine

```mermaid
graph LR
    Houdini -->|baked mesh| Unity
    Houdini -->|baked mesh| Unreal
    Houdini -->|baked mesh| Blender
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Build the network | `create_node`, `connect_nodes`, `set_parameters` | Houdini |
| 2. Check it | `cook_node`, `find_error_nodes`, `get_geometry_info` | Houdini |
| 3. Export with a ROP | `execute_houdini_code` | Houdini |
| 4a. Import in Unity | `import_model_file` | Unity (CoplayDev) |
| 4b. Import in Unreal | by hand | Unreal |
| 4c. Finish in Blender | `execute_blender_code` | Blender |

The procedure stays in Houdini: the engine gets a baked mesh. To keep the controls in the engine, use
SideFX's Houdini Engine plugin, which this repository does not cover.
