# The improvement loop

It is a way of working, not a program. One agent can play all the roles, in order. With several agents,
each one gets only what it needs.

| Role | Who | Gets | Gives |
|---|---|---|---|
| **Planner** | you, in the main conversation | everything | the next task: one stage or one defect |
| **Builder** | you, or the agent `builder` | the task, the data, `TASTE.md`, its files | the changed files and a render |
| **Art director** | the agent `art-director` | renders, photos, `TASTE.md` | answers to ten questions and the worst defect |
| **Judge** | the agent `judge` | renders, photos and `check_scene.py` only | pass or fail, with proof |
| **Asset scout** | the agent `asset-scout`, in the background | a list of assets | candidates with licence |

The one who builds never approves. The judge does not see the builder's explanation, only the result.
If you are alone, judge in a separate step: open only the renders, the photos and the check, and write
the defects before you look at your code. Then say in the hand over that nobody else judged it.

## One round

1. Planner: write the task in `PROGRESS.md`. One defect, how it will be seen, from which camera.
2. Builder: change it and render the same cameras as before.
3. Run `check_scene.py`. If it fails, back to 2 without spending a judge.
4. Art director: yes, no or cannot tell to two questions for each of the five looks below, the worst defect and
   what to do about it. The questions are in its own file. To know if the change helped, give it the old and
   the new render of the same camera as A and B, without saying which is which, and then again in the other
   order. If its choice changes, the judge cannot tell: measure it, move closer or ask a person.
5. Judge: put the render next to the photo of the same view. Which one is the render, and what gave it
   away? That is the next defect. Without a photo of that view, judge it against the data and the taste
   file, and do not call it a likeness.
6. Planner: write the numbers of the questions that got a "no", keep or undo the change, and add what was learnt to `TASTE.md`.

## The five looks (5D)

1. **Shape**: outline, proportions, depth of the openings.
2. **Surface**: materials, joints, scale of the texture.
3. **Light**: sun, sky, bounce, exposure.
4. **Wear and detail**: where the water runs, where hands touch, what is near the camera.
5. **Place**: plants, ground, distance, signs of life. Would someone who lives there know it?

## When to stop

Set the limits before you start and write them in `BRIEF.md`. The user's limits win. If there are none:
five rounds for
each stage and three agents at the same time.

- **Done:** `check_scene.py` passes, no question has a "no", and the judge has no serious defect. List each
  "cannot tell" in the hand over. The questions need photos: without them the end is the limit of rounds, and the result is a draft.
- **Change the method:** two rounds have not improved the same defect. Do not turn the same knobs again:
  use a scan, another asset, real geometry in place of a texture.
- **Stop and tell:** the limit is reached. Hand over the best version with the defects that are left.

"Satisfied" means that the numbers and the judge agree. The builder's opinion does not count.

## Working with several agents

- One owner for each file. Split by part: outside, ground floor, garden. Not by "you do materials".
- Agree the shared numbers first: origin, floor heights, thickness of walls, names of materials.
- One Blender render at a time on a small machine. Wait for it with one call: do not keep asking.
- Save each step to disk, so that a stop costs one step.
- If the tool has its own workflows or loops, use them for these roles. Do not write another engine.

## What the project teaches

At the end, read `DECISIONS.md` and the corrections of the user. What would also be true for another
place goes to the user as a proposed line for the taste files of this skill. Do not write it there
yourself. A wrong rule costs more than a missing one.
