---
name: godot-mcp
description: Use when creating or editing Godot 4 scenes, importing a .glb into a Godot project, running a Godot game and reading its errors, or using godot-mcp tools.
---

# Godot MCP

The server is small: it starts Godot, builds simple scenes and runs the game. For anything more, edit
the `.tscn` and `.gd` files directly. They are text.

## Which tool

| Need | Tool |
|---|---|
| Is Godot found | `get_godot_version` |
| Look at a project | `list_projects`, `get_project_info` |
| New scene, simple node, sprite | `create_scene`, `add_node`, `load_sprite`, `save_scene` |
| Run and read errors | `run_project`, `get_debug_output`, `stop_project` |
| Tiles for GridMap | `export_mesh_library` |
| Broken UID references (4.4 or later) | `update_project_uids`, `get_uid` |
| Scripts, signals, materials, instancing a model | no tool: edit the files |

`run_project` returns at once. Wait a few seconds, call `get_debug_output`, then `stop_project`.

## Import a model and check it

```bash
python3 lab/bridges/godot-blender/roundtrip.py --glb SM_Crate_01.glb --project path/to/project
godot --headless --path path/to/project --import
godot --headless --path path/to/project res://scenes/SM_Crate_01.tscn --quit-after 60
```

Without this repository, copy the `.glb` into the project, run the import line, and instance it:

```
[gd_scene load_steps=2 format=3]

[ext_resource type="PackedScene" path="res://assets/props/SM_Crate_01.glb" id="1_model"]

[node name="Main" type="Node3D"]

[node name="Crate" parent="." instance=ExtResource("1_model")]
```

Leave `uid="uid://..."` out of files you write by hand. Godot adds real ones, and an invented one
breaks references.

## Common mistakes

| Symptom | Cause |
|---|---|
| `No loader found for resource` | the `--import` step was skipped |
| Clean exit but errors in the log | Godot returns 0 after script errors. Read the output, not only the exit code |
| Black window | no current camera, or no light |
| `load_steps` mismatch | only used for the progress bar. Not an error |
| Godot not found | set `GODOT_PATH` for the server |

`--headless` renders nothing. For a picture run with a window:
`godot --path <project> --write-movie out.png --quit-after 30`.
