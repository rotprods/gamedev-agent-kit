---
name: picture-to-game-asset
description: Use when a photo, drawing or concept image has to become a 3D model for a game, by code or with an image to 3D model such as TRELLIS or PartCrafter, or when a generated mesh has to be cleaned, split, given bones or made light. For a human character use make-a-game-person.
---

# From a picture to a game asset

## 1. May you use it?

Write who made the picture, its licence and whether it may leave this computer. No licence means no. If you have to look for a picture, give it ten
minutes: Wikimedia Commons slows down a program that asks often. Leave logos out. A real person
needs written consent: use `make-a-game-person`.

## 2. Choose the route

| The object | Route |
|---|---|
| A licensed model that fits exists | Use it: [where to look](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/where-to-get-assets.md) |
| Hard surfaces, exact size, or parts that move | **A.** Build it from parts, by script |
| Organic, one piece, seen from some distance | **B.** Generate it, then clean it |
| Both | A for what moves, B for the rest |

We did not study Tripo, Meshy or Hunyuan3D: for them only the cleaning applies. Before B, check licence, territory and machine in [AI meshes](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/ai-meshes.md). At our reading, HY-Motion did not cover
the EU, the UK or South Korea, PartCrafter carried a notice with the same kind of limit, and TRELLIS.2 used parts for research only. An
agent does not accept a licence, install or upload without a yes.

## A. Build from parts

1. **Freeze the reference:** a copy of the picture, the object mask, and 3 to 5 features that must be right. On a busy background draw the mask by
   hand, before you model, and say so.
2. **Match the camera** on a rough block. Then never move it to win likeness. With six or more points whose place you know,
   [`photo_camera.py`](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-real-place/scripts/photo_camera.py)
   finds it. If the sizes are unknown too, fit them together with the camera, on 10 or more points.
3. **Write the part list before modelling:** name, parent, size, place, and if each size is observed, inferred or unknown. One real
   measure gives the scale; without it, say "scale assumed". A part is what moves, breaks off, changes material or repeats.
   The format, with a checker, is in `check-prop-geometry`.
4. **Grey shapes** until the outline agrees. Judge it part by part: a total score hides a lost part. From the matched camera, the outline shared
   by both over the outline of both is at least 0.85.
5. **Pivots on the real joint:** a lid on its crease, a wheel on its centre. Turn each at both limits and between them, and look: no program
   tests the turn. A wheel that turns freely has the limits -180 and 180.
6. **Hidden sides** plain and closed, and marked as a guess.
7. **Material and light last.**

## B. Generate, then clean

1. One whole object, soft light, three-quarter view, on a real transparent background.
2. Generate. Keep the raw file, the settings, the seed and the versions.
3. Clean a copy, in this order: size in metres and origin at the base; loose pieces; holes and normals; fewer triangles, or new loops
   if it bends; new UVs; bake colour, roughness, metal, normal and occlusion from the raw file; shadows painted in the colour;
   back and underside; simple collision.
4. Parts from PartCrafter: count the triangles of each. One that failed is written as a single point, with no error.
5. Skeleton (UniRig or by hand): check and repair the bones **before** the skin. Then pose it: arms up, elbows and knees at 120°, a
   deep crouch.

## Accept it

- [ ] Load the exported file in an empty scene: names, parents, pivots and size are right
- [ ] In `check-prop-geometry`, `check_prop.py` ends with code 0 with the size and the pieces given (`--open` for cards or cloth). For
  route A, `check_parts.py` and `check_gaps.py` too
- [ ] Eight views in grey clay, then a moving light
- [ ] An agent that did not build it compared it with the picture, opened in that same call. With no other agent, write NOT DONE and put photo and
  render side by side for the person
- [ ] The licence, the source and the list of guesses are beside the file

Stop when all pass, or after 6 rounds. The same fault twice: change the construction, not the number.

Limits, camera solving and thresholds: [from picture to parts](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/from-picture-to-parts.md). Fewer triangles:
[light meshes from heavy ones](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/light-meshes-from-heavy-ones.md). To run the img2threejs program, use
`img2threejs-pipeline`.

## Status

It joins what the authors of eight projects do. We read their code and did not run their models. We dropped an older skill that only
cleaned generated meshes: three agents without it already delivered a closed mesh with the right size and number of triangles. What
this one adds is the choice of route, the rights and the acceptance list.

One agent has used route A, for a wooden wheelbarrow from a museum photo: 7 parts, 1,436 triangles, outline 0.855 on a mask that it drew itself. From the camera
of the photo it is clearly the same object. Up close the wood is plain. Route B has not been used.
