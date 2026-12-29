---
name: game-visual-qa
description: Use when checking renders, screenshots or captures of a game scene, before saying that a scene, material or import looks right.
---

# Check that it looks right

A call that returns without errors says nothing about the picture. Take one and look at it.

| Editor | Picture |
|---|---|
| Blender | `look` |
| Houdini | `render_quad_views` |
| Unity (CoplayDev) | `manage_camera` (`screenshot`, `screenshot_multiview`) |
| Unity (IvanMurzak) | `screenshot-game-view`, `screenshot-isolated` |
| Godot | `godot --path <project> --write-movie out.png --quit-after 30` |
| Unreal (local) | no tool: ask the user for a screenshot |

Open the image and answer each question in words, with what you see:

1. Is the subject in the frame, whole, and not seen from inside a mesh?
2. Is it the right way up and the right size next to something known?
3. Do materials show? Pink, black, white or an even grey often means that
   they are missing. In Blender it can also be the Solid view: switch to Material Preview first.
4. Are there holes, dark faces (flipped normals) or flickering surfaces?
5. Does the light come from where it should, and is anything pure black or pure white?
6. Does it match the reference, if there is one? Name one difference.

If you cannot tell, take another picture from another angle. If you could not take one, tell the user
that the look has not been checked.

For outdoor renders there is a quick automatic filter:

```bash
python3 scripts/gates/visual_doctor.py --path render.png
```

It needs `numpy` and `pillow`. Its limits were tuned on one project, and a PASS only means "not
obviously broken".
