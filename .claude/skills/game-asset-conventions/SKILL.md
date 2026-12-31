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
| Packed occlusion, roughness, metal, in R, G and B | `T_Name_ORM` | `T_Wood_ORM` |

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

## Packed textures

The letters say the order of the channels. `ORM` is the order that glTF and Godot read: occlusion in red, roughness in green, metal
in blue. A project with `RMA` keeps it, but its material has to read the channels in that order. Unity is different: metal in red and
**smoothness** (1 minus roughness) in alpha. HDRP also reads occlusion in green, and URP keeps it in another file. Every map but colour is imported as data, not as sRGB.

An exporter can finish without an error and leave a blank, old or wrongly tagged file. Check it. It needs Python with numpy and
Pillow, and `$SKILL` is the folder of this file:

```bash
python3 $SKILL/scripts/check_texture.py T_Wood_ORM.png --kind orm --size 2048 --tile --from G=rough.png --from B=metal.png --flat B
python3 $SKILL/scripts/check_texture.py T_Wood_N.png --kind normal --height height.png --green up
```

It finds a wrong size, flat or swapped channels, a data map tagged as colour, a visible seam in any channel, normals that are not of
length 1, the green direction, and sprite cells that touch. `--flat B` says that a blue channel with one value is meant: wood has no metal.
With `--tile`, a strong line exactly on the border looks like a seam: it fails until you look and pass `--line-at-edge`. A seam
can still pass if more than one row or column in ten has a strong step, as with small bricks. Its self-test has 23 cases. It was not tried on the export of a real
project.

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
