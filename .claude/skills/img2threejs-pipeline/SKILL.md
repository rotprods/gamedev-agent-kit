---
name: img2threejs-pipeline
description: Use when turning a reference image into a procedural Three.js model with img2threejs, or when getting an img2threejs model into Blender, Unity, Unreal or Godot.
---

# img2threejs

It is a set of Python scripts, not an MCP server. The full guide is `upstream/mcp-img2threejs/SKILL.md`: read it
before you start. This page covers starting, and getting the result into an engine.

## Start

Work inside `mcp-img2threejs`. This prints the next step and the exact command, at any time:

```bash
python3 forge/next.py path/to/spec.json
```

Go one step at a time and compare a render with the reference after each one.

## Into an engine

The result is TypeScript that builds a `THREE.Group`, not a model file. Export it once in a browser:

```js
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

const data = await new GLTFExporter().parseAsync(group, { binary: true });
const link = document.createElement("a");
link.href = URL.createObjectURL(new Blob([data], { type: "model/gltf-binary" }));
link.download = "SM_Model_01.glb";
link.click();
```

| Target | Next |
|---|---|
| Blender | `bpy.ops.import_scene.gltf(filepath=...)` through `execute_blender_code` |
| Godot | the skill `godot-mcp` |
| Unity | the skill `unity-mcp` |
| Unreal | import the `.glb` by hand in the editor |

## Common mistakes

| Symptom | Cause |
|---|---|
| Materials are plain after export | custom shaders do not fit in glTF. Bake them to textures first |
| Export is empty | the group was exported before it was built |
| The back looks invented | it is: one image does not show it. Tell the user |
