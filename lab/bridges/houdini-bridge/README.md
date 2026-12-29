# Houdini and the rest

**Status: stub. Every command answers `"success": false` with the reason.**

VEX does not translate to HLSL or Niagara automatically, and neither do PDG graphs to Unreal PCG.
What does work is moving files:

| From Houdini | How | Then |
|---|---|---|
| Geometry | `create_node` for a ROP that writes `.fbx`, `.usd` or `.bgeo`, then `execute_houdini_code` to render it | `import_model_file` in Unity, or import by hand in Unreal |
| Heightfield | write a 16-bit image from the heightfield output node | import by hand as Unity Terrain or Unreal Landscape. No server here has a tool for it |
| Preview image | `render_single_view`, `render_quad_views` | any tool that reads PNG |

Check every node with `cook_node` before exporting.
