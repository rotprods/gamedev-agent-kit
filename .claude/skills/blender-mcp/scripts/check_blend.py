#!/usr/bin/env python3
"""Find the faults in a .blend that a picture or an export shows too late. Needs bpy.

  blender -b --factory-startup --python-exit-code 1 -P check_blend.py -- scene.blend
  python check_blend.py scene.blend                 with the Python module bpy
  python check_blend.py prop.blend --asset          a model to export: no camera or light needed
  python check_blend.py head.blend --keys Head=52   the object must still have 52 shape keys

The file is opened with its scripts off. A line that starts with "note" is worth a look and does not
fail: it can be on purpose.

It does NOT check the mesh itself (holes, size, faces inwards: see check_prop.py), and reads only
the active scene and view layer. It cannot see: what a script driver returns; faces that geometry
nodes make as instances; what a modifier does only in the render; a wrong colour space behind a
Mix or other node, or across the border of a node group; roughness or metallic maps marked sRGB;
a picture with the wrong content; a shape key that was already removed, unless --keys says how
many there were; a modifier that runs and gives a bad result.

Exit code: 0 no fault, 1 faults found, 2 wrong use or the file cannot be read.
"""

import argparse
import math
import sys
from pathlib import Path

try:
    import bpy  # isort: skip
    import numpy as np
except ImportError as error:
    print(f"check_blend.py needs Blender or the Python module bpy, with numpy: {error}")
    sys.exit(2)

SHAPES = {"MESH", "CURVE", "SURFACE", "FONT", "META", "VOLUME", "POINTCLOUD", "GREASEPENCIL"}
SCALED = {"MESH", "CURVE", "SURFACE", "FONT", "META", "ARMATURE"}
NEEDS = {  # modifier type: the property without which it does nothing
    "ARMATURE": "object",
    "CURVE": "object",
    "DATA_TRANSFER": "object",
    "HOOK": "object",
    "LATTICE": "object",
    "SHRINKWRAP": "target",
}
COLOUR = {"Base Color", "Emission Color"}
DATA_SPACES = {"Non-Color", "Raw"}
MAX_PIXELS = 2**26
TOL = 1e-4  # scale that differs less than this from 1 is rounding
HUGE = 1e15


class Report:
    def __init__(self):
        self.faults, self.notes = {}, {}  # dictionaries keep the order and drop repeats

    def fault(self, code, what):
        self.faults[f"{code} {what}"] = None

    def note(self, code, what):
        self.notes[f"note {code} {what}"] = None


def scene_objects(scene):
    """The objects of the scene, and those that only come in through a collection instance."""
    own = list(scene.collection.all_objects)
    every, todo = set(own), list(own)
    for ob in todo:  # the list grows while it is read
        if ob.instance_type == "COLLECTION" and ob.instance_collection:
            new = [o for o in ob.instance_collection.all_objects if o not in every]
            every.update(new)
            todo += new
    return own, todo


def visibility(layer):
    """For each object of the view layer: (seen in the viewport, seen in the render)."""
    seen = {}

    def walk(node, view, render):
        coll = node.collection
        view = view and not (node.exclude or node.hide_viewport or coll.hide_viewport)
        render = render and not (node.exclude or coll.hide_render)
        for ob in coll.objects:
            old = seen.get(ob, (False, False))
            here = view and not (ob.hide_viewport or ob.hide_get(view_layer=layer))
            seen[ob] = (old[0] or here, old[1] or (render and not ob.hide_render))
        for child in node.children:
            walk(child, view, render)

    walk(layer.layer_collection, True, True)
    return seen


def check_visibility(objects, seen, out):
    operands = set()
    for ob in objects:
        for mod in ob.modifiers:
            operands.add(getattr(mod, "object", None))
    for ob in objects:
        if ob.type not in SHAPES | {"LIGHT"} or ob not in seen:
            continue
        view, render = seen[ob]
        # Cutters and collision shapes are hidden from the render on purpose.
        helper = (
            ob in operands
            or ob.display_type in {"WIRE", "BOUNDS"}
            or ob.name.startswith(("UCX_", "UBX_", "USP_", "UCP_"))
            or ob.name.endswith(("-colonly", "-convcolonly"))
        )
        if view and not render and not helper:
            out.fault("HIDDEN_IN_RENDER", f"{ob.name}: shows in the viewport but not in the render")
        if render and not view:
            out.fault("HIDDEN_IN_VIEWPORT", f"{ob.name}: hidden in the viewport but renders")


def check_scale(ob, out):
    # Blender stores infinity as the largest float, so a size limit is needed too.
    if not all(math.isfinite(x) and abs(x) < HUGE for row in ob.matrix_world for x in row):
        out.fault("BAD_NUMBER", f"{ob.name}: its position or scale is not a usable number")
        return
    if ob.type not in SCALED:
        return
    own = [s * d for s, d in zip(ob.scale, ob.delta_scale, strict=True)]
    world = ob.matrix_world.to_scale()
    if min(own) < 0 or ob.matrix_world.determinant() < 0:
        out.fault("SCALE_NEGATIVE", f"{ob.name}: mirrored by a negative scale (own or a parent's)")
    elif any(abs(abs(v) - 1) > TOL for v in [*own, *world]):
        text = f"{ob.name}: scale is {tuple(round(v, 4) for v in world)}, not applied"
        if ob.data and ob.data.users > 1:
            out.note("SCALE_NOT_APPLIED", text + " (linked duplicate: can be on purpose)")
        else:
            out.fault("SCALE_NOT_APPLIED", text)


def check_modifiers(ob, evaluated, out):
    for mod in ob.modifiers:
        name = f"{ob.name}: modifier {mod.name}"
        if not (mod.show_viewport or mod.show_render):
            continue
        zero = mod.type in {"SUBSURF", "MULTIRES"} and mod.levels > 0 and mod.render_levels == 0
        if mod.show_viewport and (not mod.show_render or zero):
            out.fault("VIEWPORT_ONLY", f"{name} works in the viewport but not in the render")
        elif not mod.show_viewport:
            out.note("RENDER_ONLY", f"{name} works in the render but not in the viewport")
        why = None
        if mod.type == "BOOLEAN":
            need = "collection" if mod.operand_type == "COLLECTION" else "object"
            why = None if getattr(mod, need) else f"has no {need}"
        elif mod.type == "NODES":
            if not mod.node_group:
                why = "has no node group"
            else:
                live = evaluated.modifiers.get(mod.name)
                warnings = getattr(live, "node_warnings", [])
                errors = [w.message for w in warnings if w.type == "ERROR"]
                why = f"reports: {errors[0]}" if errors else None
        elif mod.type in {"SURFACE_DEFORM", "MESH_DEFORM"}:
            why = None if mod.is_bound else "is not bound"
        elif mod.type in NEEDS and not getattr(mod, NEEDS[mod.type]):
            why = f"has no {NEEDS[mod.type]}"
        if why:
            out.fault("MODIFIER_FAILS", f"{name} {why}")


def check_keys(ob, out):
    keys = ob.data.shape_keys if ob.type == "MESH" else None
    if not keys or len(keys.key_blocks) < 2:
        return
    changing = [m.name for m in ob.modifiers if m.type != "ARMATURE" and m.show_viewport]
    if changing:
        out.fault(
            "SHAPE_KEYS_AT_RISK",
            f"{ob.name}: {len(keys.key_blocks) - 1} shape keys and the modifier {changing[0]}: "
            "an export that applies modifiers drops the keys",
        )
    for key in keys.key_blocks[1:]:
        a, b = (np.empty(len(key.data) * 3, np.float32) for _ in range(2))
        key.data.foreach_get("co", a)
        key.relative_key.data.foreach_get("co", b)
        if np.array_equal(a, b):
            out.note("EMPTY_SHAPE_KEY", f"{ob.name}: key {key.name} moves nothing")


def check_slots(ob, evaluated, out):
    """Faults of the material slots, and the materials that the object draws with."""
    materials = [s.material for s in evaluated.material_slots]
    if ob.type != "MESH":
        if len(materials) > 1 and materials[0] is None:
            out.fault("EMPTY_SLOT", f"{ob.name}: the first slot is empty")
        return [m for m in materials if m]
    mesh = evaluated.to_mesh()
    index = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("material_index", index)
    evaluated.to_mesh_clear()
    used, counts = np.unique(index, return_counts=True)
    for n, count in zip(used.tolist(), counts.tolist(), strict=True):
        if n >= max(len(materials), 1) or n < 0:
            out.fault(
                "MATERIAL_INDEX",
                f"{ob.name}: {count} faces use slot {n}, and there are {len(materials)} slots",
            )
        elif materials and materials[n] is None:
            out.fault("EMPTY_SLOT", f"{ob.name}: {count} faces use slot {n}, which is empty")
    if materials and materials[0] is None and 0 not in used:
        out.note("EMPTY_SLOT", f"{ob.name}: the first slot is empty, no face uses it")
    return [m for m in materials if m]


def source(link):
    """The node and socket that feed a link, looking through reroutes."""
    while link.from_node.type == "REROUTE" and link.from_node.inputs[0].links:
        link = link.from_node.inputs[0].links[0]
    return link.from_node, link.from_socket


def live_nodes(tree):
    """The nodes that lead to an output. The others draw nothing."""
    todo = [n for n in tree.nodes if n.type.startswith("OUTPUT") or n.type == "GROUP_OUTPUT"]
    live = set(todo)
    for node in todo:
        for socket in node.inputs:
            for link in socket.links:
                if not link.is_muted and link.from_node not in live:
                    live.add(link.from_node)
                    todo.append(link.from_node)
    return live


def check_tree(owner, tree, images, out, done):
    """Colour spaces in one node tree and its groups. Collects the images and where they go."""
    if tree in done:
        return
    done.add(tree)
    live = live_nodes(tree)
    for node in live:
        if node.type in {"TEX_IMAGE", "TEX_ENVIRONMENT"} and node.image:
            images.setdefault(node.image, set())
        if node.type == "GROUP" and node.node_tree:
            check_tree(owner, node.node_tree, images, out, done)
    for link in tree.links:
        if link.is_muted or link.to_node not in live or link.to_node.type == "REROUTE":
            continue
        node, socket = source(link)
        if node.type != "TEX_IMAGE" or not node.image or socket.name != "Color":
            continue
        to, port, image = link.to_node, link.to_socket.name, node.image
        space, what = image.colorspace_settings.name, f"{owner}: image {image.name}"
        images.setdefault(image, set()).add(port)
        colour = port in COLOUR or (to.type in {"BSDF_DIFFUSE", "EMISSION"} and port == "Color")
        if colour and space in DATA_SPACES:
            out.fault("COLOUR_AS_DATA", f"{what} goes into {port} and is marked {space}")
        if to.type == "NORMAL_MAP" and port == "Color":
            images[image].add("Normal")
            if space.startswith("sRGB"):
                out.fault("NORMAL_AS_COLOUR", f"{what} is a normal map marked {space}")
        if port == "Normal" and to.type.startswith("BSDF"):
            out.fault("NORMAL_UNCONVERTED", f"{what} goes into Normal without a Normal Map node")


def check_image(image, ports, out):
    name = f"image {image.name}"
    if image.source == "GENERATED" and not image.packed_file:
        out.fault("IMAGE_BLANK", f"{name}: generated and never saved, painted pixels are lost")
        return
    if image.source not in {"FILE", "SEQUENCE", "MOVIE", "TILED"}:
        return
    if not image.packed_file:
        path = bpy.path.abspath(image.filepath, library=image.library)
        tiles = [t.number for t in image.tiles] if image.source == "TILED" else [1001]
        for file in (path.replace("<UDIM>", str(n)) for n in tiles):
            if not Path(file).is_file():
                out.fault("IMAGE_MISSING", f"{name}: no file {Path(file).name}")
                return
    if image.source != "FILE":
        return
    width, height = image.size
    if width * height > MAX_PIXELS:
        out.note("IMAGE_NOT_READ", f"{name}: too large to look at")
        return
    pixels = np.empty(width * height * image.channels, np.float32)
    try:
        image.pixels.foreach_get(pixels)
    except RuntimeError:
        pixels = pixels[:0]
    if not pixels.size:
        out.fault("IMAGE_MISSING", f"{name}: the file cannot be read as a picture")
        return
    pixels = pixels.reshape(-1, image.channels)
    one = pixels[0]
    empty = not one[:3].any() or (image.channels == 4 and one[3] == 0)
    if empty and (pixels == one).all():
        report = out.fault if ports & (COLOUR | {"Normal"}) else out.note
        report("IMAGE_BLANK", f"{name}: every pixel is black or transparent")


def check_drivers(out):
    owners = []
    for attr in dir(bpy.data):
        block = getattr(bpy.data, attr)
        if isinstance(block, bpy.types.bpy_prop_collection):
            for item in block:
                owners += [(item.name, item), (item.name, getattr(item, "node_tree", None))]
    for name, owner in owners:
        data = getattr(owner, "animation_data", None)
        for curve in data.drivers if data else []:
            driver = curve.driver
            what = f"{name}: {curve.data_path}[{curve.array_index}]"
            why = None
            try:
                owner.path_resolve(curve.data_path, False)
            except ValueError:
                why = "drives a property that is not there"
            for var in driver.variables:
                if var.type == "CONTEXT_PROP":
                    continue
                count = 2 if var.type in {"ROTATION_DIFF", "LOC_DIFF"} else 1
                for target in list(var.targets)[:count]:
                    if target.id is None:
                        why = f"variable {var.name} has no target"
                    elif var.type == "SINGLE_PROP":
                        try:
                            target.id.path_resolve(target.data_path, False)
                        except ValueError:
                            why = f"variable {var.name} reads a property that is not there"
                    elif target.bone_target:
                        pose = getattr(target.id, "pose", None)
                        if not pose or target.bone_target not in pose.bones:
                            why = f"variable {var.name} reads a bone that is not there"
            if not why and not (driver.is_valid and curve.is_valid):
                script = driver.type == "SCRIPTED" and not driver.is_simple_expression
                if script:
                    try:
                        compile(driver.expression, "driver", "eval")  # compiles, never runs
                        out.note("DRIVER_UNPROVEN", f"{what}: needs Python, which is off here")
                    except (SyntaxError, ValueError):
                        why = "has an expression with a syntax error"
                else:
                    why = "is marked invalid"
            if why:
                out.fault("DRIVER", f"{what} {why}")


def emits(material):
    for node in live_nodes(material.node_tree) if material.node_tree else []:
        if node.type == "EMISSION":
            return True
        if node.type == "BSDF_PRINCIPLED":
            colour, power = node.inputs["Emission Color"], node.inputs["Emission Strength"]
            if (power.is_linked or power.default_value > 0) and (
                colour.is_linked or any(colour.default_value[:3])
            ):
                return True
    return False


def world_shines(world):
    if not world:
        return False
    if not world.node_tree:
        return any(world.color)
    for node in live_nodes(world.node_tree):
        if node.type == "BACKGROUND":
            colour, power = node.inputs["Color"], node.inputs["Strength"]
            lit = power.is_linked or power.default_value > 0
            if lit and (colour.is_linked or any(colour.default_value[:3])):
                return True
        elif node.type in {"EMISSION", "GROUP"}:
            return True
    return False


def check_light(scene, objects, seen, materials, out):
    if not scene.camera or scene.camera.type != "CAMERA" or scene.camera not in objects:
        out.fault("NO_CAMERA", f"scene {scene.name}: no camera is set for the render")
    lamps = [o for o in objects if o.type == "LIGHT"]
    shared = {}
    for lamp in lamps:
        shared.setdefault(lamp.data, []).append(lamp.name)
    for names in shared.values():
        if len(names) > 1:
            out.note("SHARED_LIGHT", f"{', '.join(names)}: one light data, a change hits them all")
    if any(seen.get(o, (0, True))[1] and o.data.energy > 0 for o in lamps):
        return
    if world_shines(scene.world):
        out.note("NO_LAMP", f"scene {scene.name}: only the world gives light")
    elif not any(emits(m) for m in materials):
        out.fault("NO_LIGHT", f"scene {scene.name}: no lamp, glowing material or world light")


def check(asset=False, keys=()):
    scene, out = bpy.context.scene, Report()
    for library in bpy.data.libraries:
        if not Path(bpy.path.abspath(library.filepath, library=library.parent)).is_file():
            out.fault("MISSING_LIBRARY", f"{library.name}: the linked file is not there")
    own, objects = scene_objects(scene)
    if not any(o.type in SHAPES for o in objects):
        out.fault("EMPTY_SCENE", f"scene {scene.name}: nothing to draw")
    if len(bpy.data.scenes) > 1:
        out.note("OTHER_SCENES", f"only the scene {scene.name} was checked")
    graph = bpy.context.evaluated_depsgraph_get()
    materials = {}
    for ob in objects:
        evaluated = ob.evaluated_get(graph)
        check_scale(ob, out)
        check_modifiers(ob, evaluated, out)
        check_keys(ob, out)
        if ob.type in SHAPES:
            materials.update(dict.fromkeys(check_slots(ob, evaluated, out)))
    images, done = {}, set()
    for block in [*materials, scene.world]:
        if block and block.node_tree:
            check_tree(block.name, block.node_tree, images, out, done)
    for image, ports in images.items():
        check_image(image, ports, out)
    seen = visibility(bpy.context.view_layer)
    check_visibility(own, seen, out)
    check_drivers(out)
    if not asset:
        check_light(scene, own, seen, materials, out)
    for name, count in keys:
        ob = bpy.data.objects.get(name)
        data = getattr(ob.data, "shape_keys", None) if ob else None
        found = len(data.key_blocks) - 1 if data else 0
        if not ob or found < count:
            has = f"has {found} shape keys" if ob else "is not in the file"
            out.fault("SHAPE_KEYS_LOST", f"{name}: {has}, expected {count}")
    return out


def key_count(text):
    name, sep, count = text.rpartition("=")
    if not sep or not name or not count.isdigit():
        raise argparse.ArgumentTypeError(f"{text!r} is not OBJECT=NUMBER")
    return name, int(count)


def main(argv):
    parser = argparse.ArgumentParser(
        prog="check_blend.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file")
    parser.add_argument("--asset", action="store_true", help="no camera or light needed")
    parser.add_argument("--keys", action="append", default=[], type=key_count, metavar="OBJECT=N")
    args = parser.parse_args(argv)
    if not Path(args.file).is_file():
        print(f"{args.file}: no such file")
        return 2
    try:
        bpy.ops.wm.open_mainfile(filepath=args.file, load_ui=False, use_scripts=False)
    except RuntimeError as error:
        print(f"{args.file}: cannot be opened: {str(error).strip()}")
        return 2
    try:
        out = check(args.asset, args.keys)
    except Exception as error:  # an odd file must not look like a pass
        print(f"{args.file}: the check did not finish: {type(error).__name__}: {error}")
        return 2
    for line in [*out.faults, *out.notes]:
        print(line)
    print(f"{len(out.faults)} faults, {len(out.notes)} notes in {Path(args.file).name}")
    return int(bool(out.faults))


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]))
