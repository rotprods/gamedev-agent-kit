# Material pipeline: Blender to Unity or Unreal

```mermaid
graph LR
    Blender -->|values and textures| Unity
    Blender -->|textures| Unreal
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Build a Principled BSDF material | `execute_blender_code`, or `search_assets` and `import_asset` | Blender |
| 1b. If it uses nodes such as noise or ramps, [bake it to images](#bake-a-material-made-of-nodes) | `execute_blender_code` | Blender |
| 2a. Recreate it in Unity | `manage_material` (`create`, `set_material_shader_property`, `assign_material_to_renderer`) | Unity (CoplayDev) |
| 2b. Apply an existing material in Unreal | `get_available_materials`, then `apply_material_to_actor` or `apply_material_to_blueprint` | Unreal |

| Blender | Unity Lit | Unreal |
|---|---|---|
| Base Color | `_BaseMap`, `_BaseColor` | Base Color |
| Metallic | `_Metallic`, `_MetallicGlossMap` | Metallic |
| Roughness | `_Smoothness` = 1 - roughness | Roughness |
| Normal | `_BumpMap` | Normal |
| Emission Color | `_EmissionMap`, `_EmissionColor` | Emissive Color |

## Bake a material made of nodes

Noise, ramps and masks of dirt or worn edges exist only in Blender. Turn them into images before you export. The
object needs UVs that do not overlap. Work on a copy of the material.

```python
import bpy


def bake(ob, material, socket, name, folder, size=2048, colour=False):
    """Write what arrives at one input of the Principled BSDF, for example "Base Color"."""
    bpy.context.scene.render.engine = "CYCLES"
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    image = bpy.data.images.new(name, size, size)
    image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    target = nodes.new("ShaderNodeTexImage")
    target.image = image
    nodes.active = target  # Blender bakes into the active image node
    if socket == "Normal":
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", margin=16)
    else:
        source = shader.inputs[socket].links[0].from_socket
        light = nodes.new("ShaderNodeEmission")
        links.new(source, light.inputs["Color"])
        links.new(light.outputs[0], output.inputs["Surface"])
        bpy.ops.object.bake(type="EMIT", margin=16)
        links.new(shader.outputs[0], output.inputs["Surface"])
        nodes.remove(light)
    nodes.remove(target)
    image.filepath_raw = f"{folder}/{name}.png"
    image.file_format = "PNG"
    image.save()
    return image
```

- It bakes the value as light. The bake type Diffuse gives black where a material is metallic.
- Bake what belongs to the object: worn edges and dirt in corners. Rain, sun and dust depend on how the object stands, so
  compute them in the engine if it can be turned.
- Open the images on a plain material next to the original, under the same light.
- Blender writes normal maps with green up. Unreal expects green down: turn it over there.
