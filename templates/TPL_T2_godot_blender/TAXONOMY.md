# Naming rules

## Meshes
| Prefix | Use | Example path |
|--------|-----|--------------|
| `SM_` | Static mesh / prop | `Content/Props/SM_Barrel_01.glb` |
| `SK_` | Skeletal (characters) | `Content/Props/SK_Hero_01.glb` |

## Textures
| Suffix | Map | Example |
|--------|-----|---------|
| `_BC` | Base Color / Albedo | `Content/Textures/T_Barrel_BC.png` |
| `_N` | Normal | `Content/Textures/T_Barrel_N.png` |
| `_ORM` | AO, roughness and metallic pack, in R, G and B | `Content/Textures/T_Barrel_ORM.png` |

## Materials
- `M_` master · `MI_` instance

## Rules
1. PascalCase after prefix; numeric suffix `_01`.
2. No spaces; ASCII only.
3. Rename before Godot import.
4. Large binaries go through Git LFS (skill `game-asset-conventions`).
