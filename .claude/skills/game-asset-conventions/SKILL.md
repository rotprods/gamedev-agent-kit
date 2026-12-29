---
name: game-asset-conventions
description: Use when naming, exporting, importing or committing game assets such as meshes, textures and materials, or when a repository with .glb, .fbx, .blend or .png files is growing too large.
---

# Asset names, scale and Git LFS

Names, before the first import. Renaming later breaks references in the engine.

| Asset | Pattern | Example |
|---|---|---|
| Static mesh | `SM_Name_NN` | `SM_Crate_01` |
| Skeletal mesh | `SK_Name` | `SK_Guard` |
| Material | `M_Name` | `M_Wood` |
| Material instance | `MI_Name_Variant` | `MI_Wood_Dark` |
| Base colour texture | `T_Name_BC` | `T_Wood_BC` |
| Normal map | `T_Name_N` | `T_Wood_N` |
| Packed roughness, metallic, occlusion | `T_Name_RMA` | `T_Wood_RMA` |

Use letters, numbers and underscores. A project that already has its own convention wins over this one.

## Units and axes

| Program | Unit | Up |
|---|---|---|
| Blender | metre | Z |
| Houdini, Unity, Godot, Three.js | metre | Y |
| Unreal | centimetre | Z |

Exporters convert this for you if transforms are applied. A `.fbx` from Blender can arrive in Unity with a
rotation of -90 on X in its root: that is the conversion, not a mistake. Check with a cube of 1 m before you
add a rotation or a scale by hand.

Normal maps: Unity, Godot and Blender use OpenGL (green up). Unreal uses DirectX (green down).

## Git LFS

```bash
git lfs install
git lfs track "*.blend" "*.fbx" "*.glb" "*.psd" "*.exr" "*.wav" "*.mp4"
git add .gitattributes
git lfs ls-files
```

Do this before the first commit of a large file. LFS does not shrink files that are already in the
history. Taking them out needs a history rewrite, so ask the user first.

## Before a commit

- [ ] No `Cube`, `Material.001` or `Untitled` in the names
- [ ] Triangle count and size in metres written down
- [ ] Third-party files have a licence: see the skill `third-party-game-assets`
