---
name: img2threejs-pipeline
description: Use when turning a reference image into a procedural Three.js model with img2threejs, or when getting an img2threejs model into Blender, Unity, Unreal or Godot.
---

# img2threejs

It is a set of Python scripts, not an MCP server. The full guide is `upstream/mcp-img2threejs/SKILL.md`: read it
before you start. This page covers starting, and getting the result into an engine.

## Start

Work inside `upstream/mcp-img2threejs`. A new job has no spec file yet, so do not start with `next.py`. Run these
one by one:

```bash
python3 forge/preflight.py
```

```bash
python3 forge/state.py init --state .img2threejs/state.json --reference ref.png --profile procedural-generic --spec object-sculpt-spec.json
```

```bash
python3 forge/next.py --state .img2threejs/state.json
```

- **Always name the profile.** Without `--profile`, a configured generator server selects the textured route, which
  spends paid credits. `procedural-generic` builds the model from code. Use `textured` only if the user agreed to pay.
- `preflight.py` ends with code 1 when optional plugins are missing. Tell the user which rows are blocked. For
  `procedural-generic` they do not stop the job. For another profile, stop.
- `next.py` prints the next step and the exact command, at any time. **Code 3, or `status=stopped`, means stop and
  ask the user.** Do not start a new state to get more rounds.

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

## Do not trust its state file as proof

Read in its source, not tried:

- The evidence of a step is any text. Open the files that it names.
- Whoever records the visual score types it. Take it from a separate judge.
- Add `--require-screenshot-files` to each call of `append_review.py`. Without it, nobody checks that the captures exist.
- Do not raise `--max-per-pass` or `--max-total` unless the person agrees.
- Its `parts.json` lists parts already built. It is not the list of measures of
  [this guide](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/from-picture-to-parts.md).

## Common mistakes

| Symptom | Cause |
|---|---|
| Materials are plain after export | custom shaders do not fit in glTF. Bake them to textures first |
| Export is empty | the group was exported before it was built |
| The back looks invented | it is: one image does not show it. Tell the user |
