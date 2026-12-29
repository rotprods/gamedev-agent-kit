# Unity MCP (CoplayDev)

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

| | |
|---|---|
| Upstream | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) |
| Licence | MIT |
| Transport | stdio or HTTP to the client, a local connection to the Unity package |
| Files | `Server/src/services/tools/*.py`, `MCPForUnity/` |

Actions of the tools used most in this repository, as declared in the source:

| Tool | Actions |
|---|---|
| `manage_scene` | `create`, `load`, `save`, `get_hierarchy`, `get_active`, `validate` |
| `manage_prefabs` | `create_from_gameobject`, `get_info`, `get_hierarchy`, `modify_contents` |
| `manage_material` | `create`, `set_material_shader_property`, `set_material_color`, `assign_material_to_renderer`, `get_material_info` |
| `manage_asset` | `import`, `create`, `modify`, `delete`, `duplicate`, `move`, `rename`, `search` |
| `manage_editor` | `play`, `pause`, `stop`, `undo`, `redo`, `add_tag`, `add_layer` |
| `manage_profiler` | `profiler_start`, `profiler_stop`, `profiler_status`, `get_counters`, `get_frame_timing` |
| `manage_tools` | `list_groups`, `activate`, `deactivate`, `sync`, `reset` |

- Tools come in groups, and some are hidden until you switch them on with `manage_tools`.
- `run_tests` answers at once with a job id. Read the result with `get_test_job`.
- Several Unity editors can be open: choose one with `set_active_instance`.
