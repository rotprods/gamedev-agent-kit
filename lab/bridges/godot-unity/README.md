# Godot and Unity

**Status: plan only. The connector builds a list of tool calls as Python dictionaries. It does not send them: your agent has to make the calls. `translate_concept` looks a name up in a table.**

| Godot tool | Unity (CoplayDev) tool |
|---|---|
| `run_project` | `manage_editor` (`play`) |
| `get_debug_output` | `read_console` |
| `create_scene` | `manage_scene` (`create`) |
| `add_node` | `manage_gameobject` (`create`) |
| `save_scene` | `manage_scene` (`save`) |
| `load_sprite` | `manage_asset` (`import`) |
| `export_mesh_library` | `manage_prefabs` (`create_from_gameobject`) |

| Godot | Unity |
|---|---|
| Node | GameObject |
| PackedScene | Prefab |
| GDScript | C# |
| Signal | UnityEvent |
| `_ready()` | `Start()` |
