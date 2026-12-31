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

## Before and after

To say that a change is better, take both pictures with the same camera, exposure, size and frame. Name the one
defect that you want to remove, change one thing, and keep or undo it. Then compare them without knowing which is
new, and again in the other order. If the choice changes, the judge cannot tell: measure it, move closer or ask a person.

Two captures of the same thing are never equal, so a difference can be noise. `check_captures.py`, in the folder `scripts` of this skill
(it needs `numpy` and `pillow`) refuses captures that prove nothing, and measures that noise:

```bash
python3 $SKILL/scripts/check_captures.py gate shots/*.png --size 1920x1080 --log run.log
python3 $SKILL/scripts/check_captures.py floor a1.png a2.png a3.png -o floor.json   # nothing changed between them
python3 $SKILL/scripts/check_captures.py compare before.png after.png --floor floor.json
```

A small change hides in the noise of a full frame: crop all the pictures alike, also the two for the floor.
`gate` finds pictures that do not open, are one flat colour, have another size or are a copy of another one. `compare` names the
parts of the picture that changed more than the noise. It says that something changed, not that it is better. Take the floor again
for each camera. Discard the first capture after a start: shaders and textures are still arriving.

## What one picture hides

- **Movement:** record a short clip that turns around the subject or walks past it. Look for shimmer, objects that
  appear at once, texture that swims and shadows that jump. If a picture is better and the clip is worse, undo the change.
- **Each light:** turn the lights off one at a time. A light that changes nothing can go. If a lamp seems to light the
  ground, turn bloom off: the ground must still be lit.

## When to stop

Stop when each defect that you named is gone and what is left is taste. If two changes did not remove the same
defect, the cause is another one: look at it with a grey material, with the lights off or from another angle before
you change anything else.

For outdoor renders there is a quick automatic filter:

```bash
python3 scripts/gates/visual_doctor.py --path render.png
```

It needs `numpy` and `pillow`. Its limits were tuned on one project, and a PASS only means "not
obviously broken".
