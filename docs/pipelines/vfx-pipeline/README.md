# VFX pipeline: Houdini to Unity

```mermaid
graph LR
    Houdini -->|flipbook or mesh sequence| Unity
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Write the VEX | `create_wrangle`, `set_wrangle_code` | Houdini |
| 2. Read the compile report | returned by the same calls, or `find_error_nodes` | Houdini |
| 3. Render a flipbook or export a mesh sequence | `execute_houdini_code` | Houdini |
| 4. Play it in the engine | `manage_vfx` | Unity (CoplayDev) |

VEX does not convert to VFX Graph or Niagara: bake the result to a texture or a mesh. The local Unreal
server has no Niagara tool.
