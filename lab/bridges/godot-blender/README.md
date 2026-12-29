# Blender to Godot

**Status: works. `roundtrip.py` copies a `.glb` into a Godot project and writes a scene that shows it.**

```bash
python3 lab/bridges/godot-blender/roundtrip.py --glb SM_Crate_01.glb --project path/to/godot-project
godot --headless --path path/to/godot-project --import
godot --path path/to/godot-project res://scenes/SM_Crate_01.tscn
```

It needs neither MCP server. To export the `.glb` from Blender, see the skill `blender-mcp`.

It refuses to overwrite an existing scene unless you pass `--force`.
