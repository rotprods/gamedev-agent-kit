# From one picture to named parts that move

For an agent that has one picture of an object and must deliver a clean model with named parts, pivots and hinges.
Asset basics are in [model an asset](model-an-asset.md), mesh faults in [geometry checks](geometry-checks.md), generated meshes
in [AI meshes](ai-meshes.md) and capture evidence in [prove visual work](prove-visual-work.md).
To run img2threejs, use the skill
[img2threejs-pipeline](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/img2threejs-pipeline/SKILL.md).

## How far to trust it

Nobody has run this workflow from end to end. The part list checker ran on written examples only. Marks:

| Mark | Meaning |
|---|---|
| **measured** | we have a number from a test of our own |
| **read** | seen in the source code or documents of a project, at the commits listed at the end. Not run |
| **reported** | its authors say so |
| **idea** | a rule or a starting value that nobody has tested |

Some img2threejs rules are design text only.

## Decide first

| Question | If yes | If no |
|---|---|---|
| May you use this picture? | go on | stop and ask |
| Parts that open, turn or slide, and hard surfaces? | this page | one mesh is simpler |
| Hidden side seen from close up? | ask for a second photo | label it as a guess |
| One real dimension known? | write it | ratios; say "scale assumed" |
| A licensed mesh or scan that fits? | use it, then cut it into parts | build |
| Send the picture to a hosted service? | ask first: an upload, often paid | build from code |

**Short of time:** admit the picture, freeze the camera, list the parts, check critical ones in the ID pass, label guesses.

### Rights of the picture (idea, not legal advice)

Write down who made the picture, its licence, what is in it, the use, and whether it may leave your computer.

- Seeing a picture is not a right to use it. No stated licence means no.
- A free photo of a branded product does not free the design or the logo. Leave brand marks out without permission.
- Do not copy a game, film or book character. Make your own.
- Crop out people, number plates and addresses before any upload. For assets of others, see
  [third-party-game-assets](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/third-party-game-assets/SKILL.md).
- Private picture, measuring allowed but not viewing? Agree it before the first read; the result is then a draft at most.

## Admit the picture first

img2threejs rejects a picture, and says why, if it cannot be decoded, its
short side is under 64 px, the object covers under 0.05 or over 0.97 of the frame, the largest blob holds under 0.60 of the
object pixels (96-cell grid), or its perceptual hash is 6 or less from a picture already admitted (**read**). Check: a blank, a
cluttered and a duplicate picture must each be refused.

It also refuses a whole scene, a hidden, blurred or transparent main shape, a demand for exact dimensions, and smoke, liquid
or lace.

**The object mask.** A brightness threshold eats dark parts on a dark backdrop. Flood fill the background from the image corners
with a colour test, so enclosed dark parts stay. For black horns on navy, one rule called background `b - r >= 13`
and `max(r, g, b) < 78` (0 to 255) and saturation over 0.32 (**read**). Overlay the mask on the picture. A cast shadow taken as
feet moved a figure from 3.2 to 3.7 heads tall (**reported**).

## Order of work

| Step | Do | Done when |
|---|---|---|
| 0 Freeze | admit and copy the picture, check the object mask, list 3 to 5 features that must be right | saved |
| 1 Camera | match it on a rough block | the test below passes |
| 2 List | write `parts.json` | the checker has no fault |
| 3 Outline | grey shapes, no bevels | proportions pass |
| 4 Parts | root, fixed parts, moving parts, relief | each passes alone and assembled |
| 5 Motion | move each hinge and slider | nothing detaches or cuts |
| 6 Hidden sides | close them | every guess is labelled |
| 7 Material and light | only now | colour passes |
| 8 Export | load the file into an empty scene, measure that | names, parents, pivots, sizes match |

Change one part and one cause in each round.

### Camera

- Render at the exact pixel size of the picture.
- Use lens data if the file has it. If not, a first guess for the vertical field of view is 35° for landscape or
  square and 38° for a tall portrait (**read**: img2threejs, which calls it a guess).
- To solve it, give a first camera and 6 or more point pairs, spread out and not all on one plane (**read**: the same project).
- Or search: each 10° of azimuth and 5 elevations, with scale and offset, then halve the steps (**read**:
  image-to-sculpt).
- A symmetric object has the same outline from two sides. Use a mark inside the outline to choose.
- Save position, rotation, lens and crop. **A round that changes them to gain score does not count.**
- Test it on points that you did not use. For scale: an img2threejs design note asks a finished model for landmark error
  within 1.5 % of the image diagonal at the median and 3 % at the worst critical point (**read**). It is no camera gate.

**"Converged" is not "fits".** The solver of img2threejs says `converged` when the RMS error is under 1e-6 px **or** when an
accepted step is tiny, and then gives confidence 0.95 whatever the error. It rejects only points on one line, so points on one
plane pass (**read**). Gate on the final reprojection error in pixels, never on status or confidence, and reject a flat point set
yourself.

**Small features.** Moving the camera closer changes the projection. Render a rectangle of the same projection into a larger
target instead (Three.js: `PerspectiveCamera.setViewOffset`). A feature that is 1 to 2 px in the source is beyond the
reference: say so (**read**: img2threejs design).

## The part list

`parts.json` is the only place with measures. It is the longer form of the one in
[model an asset](model-an-asset.md): a list, with `parent` in place of `on`, plus motion and doubt. The skill
`check-prop-geometry` has the checker, `check_parts.py`. Positions are in one object frame at rest. This example
passes it:

```json
{
  "object": "toolbox",
  "unit": "mm",
  "frame": "right +X, back +Y, up +Z, origin under the centre, on the floor",
  "parts": [
    {"name": "body", "parent": null, "size": [400, 200, 180], "at": [0, 0, 90],
     "from": ["observed", "inferred", "observed"], "critical": true,
     "unseen": "back and bottom are flat and plain"},
    {"name": "lid", "parent": "body", "size": [400, 200, 40], "at": [0, 0, 200],
     "from": ["observed", "inferred", "observed"], "critical": true,
     "unseen": "inside is an open shell with a 2 mm wall",
     "hinge": {"point": [0, 100, 180], "axis": [1, 0, 0], "limits_deg": [-110, 0], "from": "inferred"}},
    {"name": "latch", "parent": "body", "size": [40, 8, 50], "at": [0, -104, 180],
     "from": ["observed", "inferred", "observed"], "critical": true,
     "unseen": "the back of the latch is flat",
     "hinge": {"point": [0, -100, 160], "axis": [1, 0, 0], "limits_deg": [0, 90], "from": "inferred"}},
    {"name": "handle", "parent": "lid", "size": [160, 20, 40], "at": [0, 0, 240],
     "from": ["observed", "inferred", "observed"], "critical": true,
     "unseen": "same section front and back",
     "hinge": {"point": [0, 0, 220], "axis": [1, 0, 0], "limits_deg": [-90, 90], "from": "inferred"}}
  ]
}
```

- `from` says how you know each size: `observed`, `inferred` or `unknown`. A critical part may not be `unknown`.
- A part that does not touch its parent needs `no_touch` with the reason.
- The checker tests contact on boxes, not on meshes: a ring and the peg that misses it can pass.
- img2threejs also reads a `parts.json`, but it is a manifest of built parts (**read**). Keep the two apart.

**What is a part?** What moves, breaks off, is swapped, changes material in the game or repeats. A bevel, rib or groove
belongs to its host.

**Depth.** One picture fixes it badly. Use a visible side face with a solved camera, a contact on a solved ground plane,
a round section, a part it must hold or clear, or a range from similar objects. Then render the matched view with the
depth at 0.8 and 1.25. If no measure changes more than its noise, the picture says nothing about that depth (**idea**).

## Pivots and hinges

| Motion | Pivot | Axis |
|---|---|---|
| Lid, door, flap | on the crease, not the centre | along the crease |
| Wheel, dial, knob | centre of the real circle, not of the ellipse in the picture | normal of the rim |
| Drawer, slider | any point of the guide | direction of the guide |
| Lever, handle, limb | centre of the joint | the pin |

- On a skinned character, sort parts by whether they cross a joint: see [clothes and rigs](clothes-and-rigs.md), step 6.
- Put the origin of the part's mesh on the pivot. At rest, rotation is zero and scale is one.
- A hidden hinge goes where the motion does not cut the body. Mark it `inferred`.
- Test each moving part at both limits, rest and two angles between: a fold can be clear at the ends and cut in the
  middle. For the gaps between steps, see [geometry checks](geometry-checks.md).
- For a repeating clip of N frames, frame F+N must equal frame F: export F to F+N−1 and compare F+N apart. A brightness
  check at the seam flags jumps, not smoothness (**read**: blender-cinematic-loops).

## Hidden sides

Fill `unseen` for every part, using in order: contact and function, mirror, revolution, the visible section continued,
a plain closed surface. Do not mirror text, latches or damage. Prefer plain to invented detail: an invented back gets
believed. Render the guessed faces once in magenta. A turntable shows holes, not whether the back is true.

## Silhouette and colour

Render an **ID pass** from the matched camera: each part a flat colour, no light, no smoothing, all parts present.

| Measure | How | Start limit |
|---|---|---|
| Critical part is there | its pixels, and share of its own mask | ≥ 64 px and ≥ 80 % (**read**: design note) |
| Part size and place | width, height, centre | 3 % of the object (**idea**) |
| Outline overlap (IoU) | shared ÷ combined mask | ≥ 0.85 (**read**: img2threejs gate) |
| Outline distance | mean gap, both directions | ≤ 0.5 % of the diagonal (**idea**) |
| Colour inside a part | median and 90th percentile ΔE (CIE76) | ≤ 12 and ≤ 20 (**read**: design note) |

None of these proves depth, and outline measures see nothing inside the outline.

**Measure a part only where the camera sees it.** A render of the part alone shows surfaces that the photo cannot contain.
In img2threejs, wings read a dark share of 0.436 that way against 0.224 in the reference, and their spars were thinned to 0.72.
The visible pixels read 0.189: never too thick (**reported**). Take the mask from the ID pass, or render the frame with and
without the part and keep the pixels that differ (shadows differ too: **idea**).

- A total IoU hides small parts: losing one with 14 % of the area still scores 0.86 if all else is perfect.
- A 4 px strip moved 1 px has an IoU of 0.60. Judge thin parts by centre, length and width.
- Measure outline distance both ways. Render to reference only, as image-to-sculpt does (**read**), misses a lost antenna.
- One photo does not give true colour. Compare under the matched light, then look under a second one.
- **Dark material or shade?** Histogram `min(r, g, b)` of the reference there. A dark material clusters near black (32.9 % of a
  wing); cavity shade spreads into mid grey (an ear: 14 %, peak 60 to 79) (**reported**). Do not paint a shaded hollow to match.
- Do not sample colours from a box-blur "de-light": it brightens dark hair and cloth too (**read**: img2threejs).

### What can fool the score

- **A fit for each view** hides a wrong length. Fix one shift and one uniform scale from the input view for all views.
  img2threejs reports that a cylinder 30 % too long, tilted 18° to hide it, then scored an IoU of 0.64 on the 90° side view,
  against 1.00 when right.
- **Crops to each image's own box** remove size, place and stretch. Check placement and height apart.
- **The model's own lights or exposure** can raise its score. Import only geometry and materials into the scorer's scene.

Check: the tilted part must fail; a bright light added to the model must change nothing.

## The held-out view

A view that you never fit to tells you if you learned the object or only the picture.

- With one picture you have none. Ask for a second photo, even a poor one. Fix its camera, then do not fit to it.
- A generated view is **not** held out: it shows what the generator thinks. image-to-sculpt holds out a generated view
  by default (**read**), and views asked at +45°, +90° and −90° fitted at +19°, −123° and +35° (**reported**).
- With no second photo, keep two landmarks out of the camera solve and write "no held-out view".
- If the fitted view improves and the held-out one gets worse, stop and return to the best held-out round.

## Turntable views: copied or false

A turntable gate of img2threejs passes **one PNG filed under four azimuth labels** (**read**). Hash every capture. Reject a
repeat unless each copy has its own recorded camera transform (a symmetric part can give equal pixels). A round that changes
exposure, light or framing to save a candidate does not count. Check: feed the gate the same file four times; it must fail.

## The critic: the reference, not its memory

The builder does not approve. Roles are in the
[improvement loop](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/model-real-place/references/loop.md).
In each round:

1. Open a new context. Give it the reference file, the renders from the frozen camera and the measured table.
2. Give it no builder notes, no old verdict, no score to reach and no number of rounds left.
3. Make it open the reference **in this call**. Ask for each difference: place, what the reference shows, what the
   render shows, and "cannot tell" where the picture is silent. Ask for the list of parts before you show yours.
4. Add one pair of equal pictures and one with a fault that you know. If it fails them, drop its other answers.
5. Make the fault that matters 5 px wide or more, or give a crop.

With a good render beside the faulty one, four AI judges found 55 of 56 faults and raised no alarm in 24 equal pairs.
They began to doubt at gaps of about 2 px (**measured**). The judges were one model, on one box, and the good picture
was a render, not a photo. They were told what kind of fault to look for, and each saw 20 pairs in one call.

A critic's "yes" never cancels a failed measure.

## Limits on corrections, and when to stop

Set these before the first round. They are **idea**, except where marked.

| Condition | Action |
|---|---|
| Every check passes, every critical feature is right, critic finds nothing serious | stop and show it |
| Same part and same measure fail in 2 rounds | change the construction, not the number, once. It is the one exception to "stop after two tries" |
| A round breaks a check that passed | undo it |
| 2 rounds on the new construction still fail, or 6 rounds in total | stop (6 in total is the img2threejs default, **read**) |
| A fault is visible only in a zoom, or under twice the noise | write it down. It never opens a round |
| A needed view or measure does not exist | stop and ask |

Measure the noise first by capturing one scene twice. Hand over as **checked for the seen side**, **draft** or
**blocked**.

### What the projects enforce (read, not run)

Do not count on their state files to hold your limits.

| In img2threejs | What the code does |
|---|---|
| Ordered steps with evidence | order yes; evidence is any text, never opened (`workflow_state.py` 535-562) |
| 3 corrections per pass, 6 total | counts review entries only (`workflow_state.py` 601-650); changeable at start (`state.py` 67-68) |
| Visual pass | the score is typed on the command line (`append_review.py` 332-346) |
| Screenshot files | tested only with `--require-screenshot-files` (`append_review.py` 269-272) |
| 0.85 outline gate | can become a pass when its other scores are high enough (`divine_eye.py` 381-397) |
| Part coverage | matches names, not triangle counts (`check_part_coverage.py`) |
| Parts cutting each other | allowed pairs are skipped (`pairwise_penetration.py` 318-320) |
| Hinges | axis and rest angle, no limits (`validate_sculpt_spec.py` 1341-1377); none in the kit's pinned commit |

image-to-sculpt runs a fixed plan and only reports pass or fail (`i2s.py` 192-195, `report.py` 203-206). The judge
of dream-loop gets the previous verdict and has no round limit. In blender-agent-skills, "two revisions, then diagnose
again" is a sentence in a skill, not code.

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Score rises, picture does not | camera or light moved, or anchored critic | freeze both; new critic |
| All landmarks off the same way | the camera | solve it again before touching shapes |
| Lid turns around its middle | origin at the centre | move the mesh so the origin is on the crease |
| Camera "converged", bad fit | flat point set or tiny step | read the pixel error; add points off the plane |
| Outline passes, a part is gone | one total score | ID pass, part by part |
| Two fixes undo each other | camera or proportions | go back a step |

## How to check it

- [ ] The picture passed intake and the camera error is stated in pixels
- [ ] `check_parts.py parts.json` ends with code 0
- [ ] No two views are the same file without a reason of record
- [ ] Each critical part passes in the ID pass; each hinge renders well at five angles
- [ ] The exported file, loaded in an empty scene, has the same names, parents, pivots and sizes
- [ ] A new critic compared the final renders with the reference
- [ ] The hand over has the rights note and lists what is inferred, invented and not measured

## Not done

No real photo was run through this, and none of the five projects was installed or run. Pivot import in Unity, Unreal
and Godot, hosted model terms and prices were not checked.

## Sources

Read on 2026-12-30. Licence as found in the licence file of each repository.
Intake, mask, camera fit and scoring points come from a later reading
with no commit recorded.

| Project | Commit | Licence |
|---|---|---|
| [img2threejs](https://github.com/img2threejs/img2threejs) (the kit pins the older `48067c2`) | `16a211a` | Apache-2.0 |
| [image-to-sculpt](https://github.com/gokayfem/image-to-sculpt) | `0fc2e07` | MIT |
| [dream-loop](https://github.com/achimala/dream-loop) | `9bddb90` | MIT |
| [blender-agent-skills](https://github.com/digitalkeed/blender-agent-skills) | `98ce7f7` | MIT |
| [blender-cinematic-loops](https://github.com/amirmushichge/blender-cinematic-loops) | `917a4d7` | no licence file found: copy nothing |

[Sources, one by one](../sources/README.md)
