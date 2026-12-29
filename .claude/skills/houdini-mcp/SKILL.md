---
name: houdini-mcp
description: Use when building node networks, writing VEX wrangles, checking geometry, rendering or exporting from Houdini through houdini-mcp, or when a Houdini node cooks with errors.
---

# Houdini MCP

Use the dedicated tools first: they check their input and report errors. `execute_houdini_code` is for
what they do not cover, mostly exporting.

## Which tool

| Need | Tool |
|---|---|
| What is in the scene | `get_scene_info` |
| Build a network | `create_node`, `connect_nodes`, `disconnect_node_input`, `delete_node`, `layout_network` |
| Find a parameter's real name | `get_parameter_schema` |
| Set parameters | `set_parameters` |
| VEX | `create_wrangle`, `set_wrangle_code` |
| Did it work | `cook_node`, `find_error_nodes` |
| Look at the data | `get_geometry_info`, `get_geometry_data` |
| Look at the picture | `render_single_view`, `render_quad_views`, `render_specific_camera` |
| Choose what is displayed | `set_node_flags` |

## Order of work

1. `create_node` with `node_type` `geo` under `/obj`, then the SOPs inside it.
2. `get_parameter_schema` before you set anything you are not sure of.
3. `set_parameters`, and read the `failed` list in the answer. The call can succeed in part.
4. For VEX, read `validation` in the answer. It holds the compile errors.
5. `cook_node` on the last node, then `get_geometry_info`. No errors with 0 points is still a failure.
6. Render only after that.

## Colour points by height

`create_wrangle` with `parent_path` `/obj/rock`, `input_node` the SOP before it, `run_over` `points` and
this `vex_code`:

```c
float h = relbbox(0, @P).y;
@Cd = set(h, 0, 1 - h);
```

`run_over` is one of points, primitives, vertices, detail or numbers. To be sure that it did something, read
`Cd` with `get_geometry_data` and check that the values differ.

## Export

The FBX node exports the SOP with the display flag. Check that the file exists afterwards. Some Houdini
licences, such as Apprentice, do not export `.fbx`.

```python
import hou

rop = hou.node("/out").createNode("filmboxfbx", "export_rock")
rop.parm("startnode").set("/obj/rock")
rop.parm("sopoutput").set("/abs/path/SM_Rock_01.fbx")
rop.parm("execute").pressButton()
print(rop.errors())
```

Houdini works in metres with Y up, as Unity and Godot do. Unreal uses centimetres with Z up.

## Common mistakes

| Symptom | Cause |
|---|---|
| Connection refused, or answers that look like Blender's | Houdini and Blender both use port 9876. See `mcp-health` |
| The render fails on macOS or Linux | `render_path` defaults to `C:/temp/`. Always pass it |
| Attribute missing downstream | wrong `run_over`: points, primitives, vertices and detail are different classes |
| Unexpected charges | the tools that start with `opus_` call a paid service. Ask the user first |

VEX does not convert to HLSL, VFX Graph or Niagara. Export geometry, textures or a flipbook.
