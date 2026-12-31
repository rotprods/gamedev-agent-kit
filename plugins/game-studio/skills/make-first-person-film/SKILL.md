---
name: make-first-person-film
description: Use when somebody wants a short film, trailer or shot made in Blender by code, in first person or in one take, or when a clip rendered in Blender flickers, slides, jumps or looks like 3D. For a trailer cut from game captures use davinci-resolve-mcp.
---

# Make a first person film

One take, made in Blender with code, so that one change gives a new version. No AI video inside unless the person asks.

## 1. Agree

What happens in one sentence, length, size and frame rate, one reference clip or photo, and a limit of time. List what the computer has and
what is missing, with sizes and official sources. Install nothing without a yes.

## 2. Plan before building

1. A table with one row for each second: what is seen, the camera, and what each hand and foot does. Something new every 6 to 8 seconds (idea).
2. A contact table: which hand or foot holds what, from which frame to which.
3. A grey version of the whole length.
4. Three stills: the start, the most dangerous moment and the end. **Wait for the person to approve them.** If the style is open, first
   show three looks of one moment to choose from.

## 3. Build in this order

| Step | Rule | Check |
|---|---|---|
| Light | One low warm sun from the side and a cooler sky. No light on the camera | Darkest, middle and brightest tones close to the reference, on the same kind of surface |
| Shapes | Real data: scanned surfaces, terrain from public surveys, base meshes of people. Licence beside each | Sizes in metres |
| Body | All motion is a function of time in one file. A planted foot stays. A holding hand is locked. The camera is a head on that body | Slide of each contact, in millimetres |
| Material | Hands first, then the ground near the camera, then far away | A close crop beside the reference |
| Effects | Dust, breath and snow come from an action | Remove the action and they go |

Before the long render, compare hands, arms, legs and camera in each frame with the frames beside it. Repair the largest jump first: a sheet
of stills does not show it. For feet and loops, `make-a-game-person` has a program.

## 4. Render

1. Render one light and one heavy frame. Say how long the film will take, and wait for a yes.
2. One file for each frame, so that a stopped render goes on where it was.
3. Every second frame first (idea): that is a complete film at half the rate. Then the rest.
4. Flicker: compare neighbours after lining them up (idea), and do the same with the reference. Raise the samples first. Averaging frames can leave
   ghosts on thin things. Do not hide it with grain.
5. Sound: `make-game-audio`. Then check size, frame count and that the sound is as long as the picture.

## 5. The critic

After each large step, a fresh agent gets the reference and the frames at full size, corners too, and says what looks like 3D and what looks
like a photo. Repair the worst first. If time runs out, make the film shorter, not worse.

At the end say what is still weak and what you did not check.

## Status

The steps come from a public prompt, rewritten with our checks. We had its text, and did not see the film of its author. We have not made a film with this skill.
More: [art direction with agents](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/art-direction-with-agents.md) and
[prove visual work](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/prove-visual-work.md).
