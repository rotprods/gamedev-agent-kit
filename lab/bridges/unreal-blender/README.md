# Unreal and Blender

**Status: stub. Every command answers `"success": false` with the reason.**

## Moving a model today

1. Blender: export `.fbx` with `execute_blender_code`.
2. Unreal: import the file by hand. The local Unreal server has no import tool.
3. Unreal: `set_static_mesh_properties` to use the mesh in a Blueprint, then `apply_material_to_actor`.

Blender works in metres and Unreal in centimetres. The FBX file carries the scale, so apply
transforms in Blender before you export and leave Unreal's import scale at 1.
