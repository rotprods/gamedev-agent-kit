# One asset, several engines

| Step | Tool | MCP server |
|---|---|---|
| 1. Model once | `execute_blender_code` | Blender |
| 2. Export `.glb` and `.fbx` from the same file | `execute_blender_code` | Blender |
| 3a. Unity | `import_model_file` | Unity (CoplayDev) |
| 3b. Godot | `lab/bridges/godot-blender/roundtrip.py`, then `run_project` | Godot |
| 4. Compare | `manage_camera` (`screenshot`) in Unity; run the game in Godot | both |

Only assets are shared. Scenes, scripts and input are written once per engine.
