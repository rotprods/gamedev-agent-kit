# Terrain pipeline: Houdini to Unity or Unreal

```mermaid
graph LR
    Houdini -->|16-bit heightmap| Unity
    Houdini -->|16-bit heightmap| Unreal
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Build a heightfield | `create_node`, `set_parameters` | Houdini |
| 2. Check it | `cook_node`, `render_single_view` | Houdini |
| 3. Write a 16-bit heightmap | `execute_houdini_code` | Houdini |
| 4a. Create the Unity Terrain from the heightmap | `execute_code` | Unity (CoplayDev) |
| 4b. Import the Unreal Landscape | by hand, in Landscape mode | Unreal |

No server here has a terrain tool. Step 4a runs your own C#.
