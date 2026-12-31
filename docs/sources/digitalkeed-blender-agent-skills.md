# digitalkeed/blender-agent-skills

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Sound short advice and a small audit script; few numbers, one trial.

| | |
|---|---|
| Repository | [digitalkeed/blender-agent-skills](https://github.com/digitalkeed/blender-agent-skills), commit `98ce7f7d4d` |
| Licence | MIT (gallery excluded) |
| Verdict | **link**: good to know that it exists |
| Read | 86 %: 70 of 81 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["art director"]
  n1["modeling"]
  n2["materials"]
  n3["lighting"]
  n4["composition"]
  n5["rendering"]
  n6["review"]
  n7["export"]
  n8["scene audit"]
  n9["example scenes"]
  n0 -->|calls| n1
  n0 -->|calls| n2
  n0 -->|calls| n3
  n0 -->|calls| n4
  n0 -->|calls| n5
  n0 -->|checks| n6
  n0 -->|calls| n7
  n9 -->|calls| n8
```

- **art director**: brief to image loop (`skills/3d-art-director/SKILL.md`)
- **modeling**: shape and topology (`skills/3d-modeling/SKILL.md`)
- **materials**: surface response (`skills/3d-materials/SKILL.md`)
- **lighting**: reflections and separation (`skills/3d-lighting/SKILL.md`)
- **composition**: camera and framing (`skills/3d-composition/SKILL.md`)
- **rendering**: settings and delivery (`skills/3d-rendering/SKILL.md`)
- **review**: evidence based critique (`skills/3d-review/SKILL.md`)
- **export**: handoff checks (`skills/3d-export/SKILL.md`)
- **scene audit**: read-only JSON (`shared/blender-scripts/scene_audit.py`)
- **example scenes**: three generators (`shared/blender-scripts/build_examples.py`)

## What we took from it

### Required feature checklist against the final camera

Keep a table: required feature, the view that shows it, evidence from the preview. Object in the scene list is not evidence. In the trial a portafilter handle merged with a steam wand only in the camera view; a small turn fixed it. [`SKILL.md:33`](https://github.com/digitalkeed/blender-agent-skills/blob/98ce7f7d4d5b9eea79782736cf08e671e0a7e87c/skills/3d-art-director/SKILL.md#L33)

- Solves: Features exist but cannot be recognised.
- Check: Each row has a crop.

### Source-off render proves a light does something

When a brief asks for warm inside and cool outside light, name the surfaces that must receive each, then render cheaply with that source off (camera, exposure and materials fixed) and compare. A blue window rectangle or a blue RGB value proves nothing. [`SKILL.md:25`](https://github.com/digitalkeed/blender-agent-skills/blob/98ce7f7d4d5b9eea79782736cf08e671e0a7e87c/skills/3d-lighting/SKILL.md#L25)

- Solves: Agents claim lighting intent from settings.
- Check: The difference image is non-zero on the named surface.

### Read-only scene audit for headless Blender

For each mesh report vertices, faces, boundary, non-manifold and loose counts from the source mesh, world bounds, modifiers, non-finite transforms; flag missing unpacked images (skipping tiled UDIM) and no active camera; open the output with mode x so it never overwrites. [`scene_audit.py:44`](https://github.com/digitalkeed/blender-agent-skills/blob/98ce7f7d4d5b9eea79782736cf08e671e0a7e87c/shared/blender-scripts/scene_audit.py#L44)

- Solves: A repeatable evidence file before and after an edit.
- Check: Delete a texture and run: missing_external_image.

### Symptom table: what to inspect before adding lights

Flat subject: key direction and fill ratio. Dark metal: what it reflects. Blown highlight: source size, roughness, view transform. Lost outline: background value and rim. Muddy glass: background contrast, shell thickness, bounces. Noisy glints: tiny bright sources. [`SKILL.md:31`](https://github.com/digitalkeed/blender-agent-skills/blob/98ce7f7d4d5b9eea79782736cf08e671e0a7e87c/skills/3d-lighting/SKILL.md#L31)

- Solves: Agents add lamps to every problem.
- Check: One group changed per test render.

## What nobody has read

- install.py, tests, openai.yaml, gallery, CONTRIBUTING: installer and interface files
