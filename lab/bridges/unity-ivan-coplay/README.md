# The two Unity servers

**Status: plan only. The connector builds a list of tool calls as Python dictionaries. It does not send them: your agent has to make the calls. `route_tool_call` says which server to use for a tool.**

| Task | IvanMurzak | CoplayDev |
|---|---|---|
| Run C# in the editor | `csharp-exec` | `execute_code` |
| Run tests | `tests-run` | `run_tests`, then `get_test_job` |
| Read the console | `rql-query` on the source `console` | `read_console` |
| Screenshot | `screenshot-game-view`, `screenshot-camera`, `screenshot-isolated` | `manage_camera` |
| Profile | `rql-query` and `rql-mutate` on the source `profiler` | `manage_profiler` |
| Scenes, objects and assets | `rql-query`, `rql-mutate` | `manage_scene`, `manage_gameobject`, `manage_asset` |
| VFX, animation, UI, builds | no dedicated tools | `manage_vfx`, `manage_animation`, `manage_ui`, `manage_build` |
| Run inside a finished game | yes, the plugin also works at runtime | no |

Pick one for editing a project. With both connected, two agents can change the same scene.
