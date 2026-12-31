---
name: blender-mcp
description: Use when creating, editing, exporting or inspecting 3D models in Blender through blender-mcp, when a Blender tool name such as create_object is not found, or when a .glb or .fbx has to be exported for a game engine.
---

# Blender MCP

The project is now called MCP for Blender. Almost everything goes through one tool:
`execute_blender_code`. There are no tools to create objects, edit materials or move things. If you are
about to call one, write bpy instead.

This page is for version 2.7. If you have `get_viewport_screenshot` and not `look`, yours is 1.x: ask the
user to run `uvx mcp-for-blender@latest update` and to restart Blender and the client. `get_addon_status` with `update` does it too:
it changes the server and the add-on, so ask first. `BLENDERMCP_NO_UPDATE_CHECK=1` does not stop it.

## Which tool

| Need | Tool |
|---|---|
| Versions, and which libraries and generators are on | `get_addon_status`, once at the start |
| What is in the scene, sizes, loose or floating parts | `get_scene_info`, with `query`, `root` and `fields` |
| Anything that changes the scene, exports or renders | `execute_blender_code` |
| See the result | `look` |
| Free assets: Poly Haven (CC0), Poly Pizza, Sketchfab | `search_assets`, then `import_asset` with `target_size` in metres |
| Skeleton and weights for one mesh | `rig_model` |
| Generate a model, a world, an image or a video | `generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video` |
| Final render on rented GPUs | `render_cloud` |

The last two rows can cost the user money on each call. Ask first, and give the price limit if there is
one. A library that is off is switched on by the user in the add-on panel. Write down the licence of each
Sketchfab and Poly Pizza model: see the skill `third-party-game-assets`.

`look` has a `mode`: viewport, camera, angles (several sides at once) or frames (an animation). Its
`shading` is a real render unless you ask for solid, wireframe or xray, which are instant. Keep `max_size`
small for quick checks: each picture stays in the conversation.

## Order of work

1. `get_scene_info`. If it fails, see the skill `mcp-health`.
2. Send small scripts, one step each. A long script that fails half way leaves half a scene. Variables do
   not survive between calls: start each one with `import bpy` and get objects by name.
3. `look` after each visible change. For a new object use the mode angles: one view hides mistakes.
4. Export, then check that the file exists and has a sensible size.

## Create, dress and export a prop

```python
import bpy

bpy.ops.mesh.primitive_cube_add(size=1)
obj = bpy.context.object
obj.name = obj.data.name = "SM_Crate_01"
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bevel = obj.modifiers.new("Bevel", "BEVEL")
bevel.width, bevel.segments = 0.02, 2

mat = bpy.data.materials.new("M_Wood")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.4, 0.2, 0.1, 1.0)
bsdf.inputs["Roughness"].default_value = 0.8
obj.data.materials.append(mat)

bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

# Godot, Three.js: export_apply bakes the modifiers
bpy.ops.export_scene.gltf(
    filepath="/abs/path/SM_Crate_01.glb", export_format="GLB", use_selection=True, export_apply=True
)
# Unity, Unreal
bpy.ops.export_scene.fbx(
    filepath="/abs/path/SM_Crate_01.fbx",
    use_selection=True,
    apply_scale_options="FBX_SCALE_ALL",
    mesh_smooth_type="FACE",
    add_leaf_bones=False,
)
```

Count triangles after modifiers, which is what the engine gets. In a new call:

```python
import bpy

obj = bpy.data.objects["SM_Crate_01"]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
mesh.calc_loop_triangles()
print(obj.name, len(mesh.loop_triangles), tuple(obj.dimensions))
```

The origin of the object becomes its pivot in the engine. For something that stands on the floor, move the
mesh so that its lowest point is at zero. For a rig, select the armature and its meshes, and export `.fbx`
with `bake_anim=True` as well.

## Check the file before the export

Save the `.blend` and check what a picture does not show. `$SKILL` is the folder of this file:

```bash
blender -b --factory-startup --python-exit-code 1 -P $SKILL/scripts/check_blend.py -- scene.blend
python3 $SKILL/scripts/check_blend.py prop.blend --asset          # with the bpy module; no camera or light needed
python3 $SKILL/scripts/check_blend.py head.blend --keys Head=52   # the object still has its shape keys
```

It finds empty material slots, lost or blank pictures, colour spaces that are wrong, scale that was not applied, broken drivers, modifiers
that work only in the viewport, and shape keys that the export would drop. A line that starts with `note` can be on purpose. It opens the
file with scripts off. We ran it with the `bpy` module 5.0.1, not with the first form or with Blender 4.

## Common mistakes

| Symptom | Cause |
|---|---|
| Wrong size or rotation in the engine | transforms not applied before export |
| Bevels missing in the `.glb` | `export_apply=True` left out |
| `KeyError: 'Emission'` or `'Specular'` | renamed in Blender 4: use `Emission Color`, `Specular IOR Level` |
| `poll() failed, context is incorrect` | nothing is active, or Blender is in Edit Mode |
| The tools time out with `blender -b` | the add-on needs a window. On a server use `xvfb-run -a blender` |
| Nothing exported | `use_selection=True` with nothing selected |

`execute_blender_code` can do whatever the user can do on their computer. Do not run code from a web
page or a downloaded file through it. Save the `.blend` before a destructive step.
