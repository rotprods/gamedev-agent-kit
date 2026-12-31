---
title: Try the task without the skill before you publish the skill
programs: Claude Code, Blender 5.0.1 (module bpy)
evidence: measured
date: 2026-12-31
status: active
---

# Try the task without the skill before you publish the skill

## What happened

We wanted to publish three skills: one to test games, one to clean meshes from image-to-3D models and one to make slow
scenes faster. We hid known defects in a small game, a mesh and a Three.js scene, and gave each one to three agents
without the skill.

- All three found the three defects of the game.
- All three delivered a closed mesh with the right size and number of triangles.
- All three named the cause of the slow scene, 4,300 draw calls, and went from 83 ms to 33 ms a frame with
  the same picture.

There was almost nothing left for the skills to improve, so we did not publish them. Later we published a new one to test games,
`playtest-probe`, for a different reason: plans made without it called "I could not test it" a pass. One rule of the mesh test, where the
origin goes, was dropped after we saw the first results. That was a mistake of ours, even if both places are valid.

**A second case, with skills that were already published.** Six agents of one model got the same task: 20 m of an old street with a tree that has
a far version. Three read our skills for streets and plants first.

| | Without | With |
|---|---|---|
| Twelve points written before the first run | 8, 10, 8.5 | 10, 8.5, 9 |
| Realism from 0 to 10, by two judges who did not know which was which | 6.0 | 6.6 |
| Pairs of faces in one plane | 16, 32, 28 | 8, 1, 1 |
| Tokens for each run | 138,000 | 180,000 |

A skill needed two points more to win, so neither did. Only the faces changed clearly, and a program finds those. The skill also did harm: all
three agents who read it delivered a ground of 110 to 120 m with the 20 m street, probably because it asks for that ground for a check and did
not say to leave it out. We took out what everybody did well alone.

## Why

A skill that reads well can repeat what the model already does. Each skill also takes room in the context and has to
be kept up to date.

## How to avoid it

1. Write the task and the list of right answers before you start any agent. Do not show the list.
2. Run three agents without the skill. If all of them get everything right, stop: do not publish it.
3. If not, run three with the skill, with the same model and the same words, and compare.
4. Decide what counts, and by how much it must win, before you see a result. A small task proves little about a big one: write down its size.
5. One run of each proves nothing. In the second case one pair would have said 10 against 8.5, and another 8 against 10. Three show only a large
   effect.
6. When what helps can be measured, make it a program and not a paragraph.

## How to notice it

Nobody can say what goes wrong without the skill.
