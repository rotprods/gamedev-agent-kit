#!/usr/bin/env python3
"""Haze painted in the materials: each one fades to the colour of the sky with the distance.

It costs almost nothing in Cycles without a graphics card, where a volume is not possible.

In your build script, after the materials:      haze.add_to_all()
Before each view, with its sky and camera set:  haze.set_for(scene, range_km=18)

Range: 9 km thick, 18 normal, 30 to 40 clear. For leaves with transparency put it only in the
opaque part.
"""

import os
import tempfile

import bpy
import numpy as np

NAME = "HAZE"


def group():
    if NAME in bpy.data.node_groups:
        return bpy.data.node_groups[NAME]
    g = bpy.data.node_groups.new(NAME, "ShaderNodeTree")
    n, links = g.nodes, g.links
    for side in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Shader", in_out=side, socket_type="NodeSocketShader")

    def node(kind, *inputs, name=None, out=0, **props):
        x = n.new(kind)
        for k, v in props.items():
            setattr(x, k, v)
        for i, v in enumerate(inputs):
            if isinstance(v, bpy.types.NodeSocket):
                links.new(v, x.inputs[i])
            elif v is not None:
                x.inputs[i].default_value = v
        if name:
            x.name = name
        return x.outputs[out] if len(x.outputs) else None

    def math(op, a, b=None):
        return node("ShaderNodeMath", a, b, operation=op)

    colour, reach, top = (
        node("ShaderNodeRGB", name="COLOUR"),
        node("ShaderNodeValue", name="RANGE"),
        node("ShaderNodeValue", name="TOP"),
    )
    distance = node("ShaderNodeCameraData", out=1)
    z = node("ShaderNodeSeparateXYZ", node("ShaderNodeNewGeometry"), out=2)
    thin = math(
        "MULTIPLY",
        math("ADD", math("EXPONENT", math("DIVIDE", math("MULTIPLY", z, -1.0), top)), 1.0),
        0.5,
    )  # less haze higher up
    f = math(
        "SUBTRACT",
        1.0,
        math(
            "EXPONENT",
            math("MULTIPLY", math("DIVIDE", math("MULTIPLY", distance, -1.0), reach), thin),
        ),
    )
    f = math("MULTIPLY", f, node("ShaderNodeLightPath"))  # only what the camera sees
    node(
        "NodeGroupOutput",
        node(
            "ShaderNodeMixShader",
            f,
            node("NodeGroupInput"),
            node("ShaderNodeEmission", colour, 1.0),
        ),
    )
    n["COLOUR"].outputs[0].default_value = (0.6, 0.7, 0.8, 1)
    n["RANGE"].outputs[0].default_value = 18000
    n["TOP"].outputs[0].default_value = 600
    return g


def add_to_all(materials=None):
    g = group()
    for m in materials or bpy.data.materials:
        if not m.node_tree:
            continue
        for o in [
            x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL" and x.inputs[0].links
        ]:
            source = o.inputs[0].links[0].from_socket
            if source.node.type == "GROUP" and source.node.node_tree == g:
                continue
            x = m.node_tree.nodes.new("ShaderNodeGroup")
            x.node_tree = g
            m.node_tree.links.new(source, x.inputs[0])
            m.node_tree.links.new(x.outputs[0], o.inputs[0])


def set_for(scene, range_km=18, strength=0.92, top=600):
    """Measure the colour of this sky above the horizon, where the camera looks, and use it."""
    from mathutils import Vector

    look = scene.camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    look.z = 0
    look = look.normalized() if look.length > 1e-6 else Vector((0, 1, 0))
    look.z = 0.035
    s = bpy.data.scenes.new("haze_probe")
    s.world = scene.world
    c = bpy.data.cameras.new("haze_probe")
    o = bpy.data.objects.new("haze_probe", c)
    s.collection.objects.link(o)
    s.camera = o
    c.angle = min(scene.camera.data.angle, 1.05)
    o.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    s.render.engine = "CYCLES"
    s.cycles.samples = 16
    s.cycles.use_denoising = False
    s.render.resolution_x, s.render.resolution_y = 64, 8
    s.render.image_settings.file_format = "OPEN_EXR"
    path = os.path.join(tempfile.mkdtemp(), "sky.exr")
    s.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=s.name)
    im = bpy.data.images.load(path)
    sky = np.array(im.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
    bpy.data.images.remove(im)
    bpy.data.scenes.remove(s)
    bpy.data.objects.remove(o)
    bpy.data.cameras.remove(c)
    n = group().nodes
    n["COLOUR"].outputs[0].default_value = (*(float(q) * strength for q in sky), 1)
    n["RANGE"].outputs[0].default_value = range_km * 1000
    n["TOP"].outputs[0].default_value = top
    return sky
