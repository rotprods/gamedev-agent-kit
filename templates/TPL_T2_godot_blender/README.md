# TPL_T2_godot_blender

Starter layout for a game modelled in Blender and built in Godot 4.

```
Content/Props/            exported SM_*.glb files
Content/Textures/         T_*_BC, T_*_N, T_*_ORM
ThirdParty/               one folder per pack, each with a licence file and MANIFEST.json
01_CODE/GodotProject/     the Godot project
TAXONOMY.md               naming rules
```

## Use it

1. Copy this folder and rename it.
2. Model in Blender and name everything as in `TAXONOMY.md`.
3. Export `.glb` into `Content/Props/`, then copy it into `01_CODE/GodotProject/assets/props/`.
4. Import and run:

```bash
godot --headless --path 01_CODE/GodotProject --import
godot --path 01_CODE/GodotProject
```

The skills `blender-mcp`, `godot-mcp` and `game-asset-conventions` cover each step.
