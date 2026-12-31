# Art direction with agents

How to ask an agent to improve the look of a game, and how to know if it did.

**How far to trust it.** The method comes from reading sources and from small tests of our own (a crate in Blender, paint and wear).
The loop was never run on a game, and the prompts were never run. Marks:

| Mark | Meaning |
|---|---|
| **Measured** | we have a number of our own |
| **Read** | we saw it in the source code |
| **Reported** | its author says so, and we could not open the source to check it |
| **Idea** | our proposal, not tested |

See also what to look at
([Make it look real](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/make-it-look-real.md)), how to
take pictures
([game-visual-qa](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/game-visual-qa/SKILL.md))
and real places with photos
([real-place-modeler](https://github.com/rotprods/gamedev-agent-kit/tree/main/plugins/real-place-modeler)).

## Decide first

| Question | Write down |
|---|---|
| What does the player see? | camera, height, distance, screen size |
| What is the style? | one line, or one approved picture |
| What must not change? | a list, with everything somebody praised |
| What may it cost? | GPU milliseconds per frame on one device (a frame cap hides cost) |
| When does it stop? | passes, attempts per fault, time |
| What needs a person first? | style, scale, paid assets, installs |

## Order of work

### 1. Look first at what the player sees

Play, or walk a fixed route. Open the pictures before you open the code.

### 2. Save the baseline

- A way back: a commit, a branch or a copy.
- Three fixed cameras: normal play, the slowest place, one close view from the side.
- One moving route with the same input and random seed.
- GPU time: median and slow frames.

Capture it twice without changes. If the two differ, stop clouds, seeds and auto exposure first.
Then measure the noise that is left: [prove that visual work is done](prove-visual-work.md).

### 3. Write the faults

At most five. Each one says **where**, **what is seen**, **what the repaired picture shows** and **which camera
proves it**. "The side of the window frame hides none of the glass" is a fault. "Buildings need realism" is not.

### 4. Repair one fault at a time, in a fixed order

Sort by how often the player sees it. Between equal faults, use this order (idea):

| Order | Repair | Why here |
|---|---|---|
| 1 | Light and exposure | It changes how everything else is judged |
| 2 | Outline, proportion, depth | No texture repairs a wrong shape |
| 3 | Contact and shadows | Things float without them |
| 4 | Materials | Roughness first, then colour, then fine relief |
| 5 | Air and distance | It hides detail below it |
| 6 | Effects and grading | They can hide every fault above |

Change one thing, on one sample, from its source file. "Lighting" is not one thing: sky, tone curve and bounce light
are three. Put it behind a switch that gives the old picture back.

### 5. Same route, same frames

Capture the same cameras and route frames. Keep the change only if the fault is gone, it holds in motion, the budget
holds and nothing protected changed. An unchanged picture usually means the wrong file, an old build or a cache.

### 6. Compare blind, then stop

Stop when no fault is seen from normal play, or at a limit. After two attempts with no visible gain, stop and
say so. Make a third only if you change the method: a grey material, lights off or another angle first.

## Numbers to start with

| What | Value | Mark and source |
|---|---|---|
| Faults listed at once | 5 at most | idea |
| Attempts on one fault | 2, then change the method or stop | idea |
| Moving route | about 10 s, fixed input and seed | idea |
| Size of a fault that a judge must see | 5 pixels or more | idea, from our judge test below |
| Orders of a blind pair | 2 | read, [2] |
| Timer | GPU, not wall clock: ours swung from 6 to 11 ms | measured, one paint test in Three.js |

## Rubric

Answer **yes**, **no** or **cannot tell**. A "no" names a place in the picture. A "cannot tell" names the view that
would settle it. Do not add the answers into a mark. Every "no" is a candidate fault.

| Look | Question |
|---|---|
| First look | Do you know in one second where to look, and is it what matters in play? |
| Light | Do all shadows agree with the lights in the scene? |
| Light | Is there detail in the dark and bright areas that matter? |
| Shape | In grey, can you name each important object by its outline? |
| Contact | Does each thing near the camera rest on or hang from something, with no gap? |
| Material | With the same light, do stone, wood and metal answer differently? |
| Material | Does each mark have a cause, and is some surface still clean? |
| Repetition | From normal play, is no tile or copied object obvious? |
| Motion | On the route, does nothing pop, swim or flicker? |
| Play | Do player, threats and interface stay easy to read? |
| Identity | Would you know this game from the picture without its title? |

## Log of choices

The agent writes a line **when it makes** a visible choice that nobody asked for: the choice, one real alternative, why,
the cost to undo and who decided. A reason written at the end is a reconstruction, and a model's stated reason can leave
out what drove it (reported, [1]).
Cost high: ask before, with a recommendation. Cost low: decide, log, go on.

## Blind comparison and its limits

1. Name the pictures A and B at random. Keep the key in a file that the judge does not open.
2. Ask which one is worse, where, and what shows it. "No difference" is a valid answer.
3. Ask again with the sides swapped, in a new session. Count a win only if both agree.
4. If they disagree, this judge **cannot tell**. It does not prove that the pictures are alike. Measure the thing, move
   the camera closer, or ask a person.

A game evaluation tool records such a disagreement as position inconsistent, not as a tie (read, [2]). A random judge
still agrees with itself half of the time, so one swapped pair is weak proof.

### What our judge saw

Four agents of one model compared renders of one crate, a good one beside a faulty one (measured).

| Result | Number |
|---|---|
| Faults found (gaps of 2 to 20 mm, and missing parts) | 55 of 56 |
| False alarms on equal pairs | 0 of 24 |
| Gap where the judge starts to doubt | about 2 pixels; all 8 doubtful hits were real |
| The one miss | 2 mm gap under the crate, in the full view |

- **Use it:** make the fault at least 5 pixels wide, or move the camera closer. Give a good picture beside the bad one.
- **The test was almost too easy.** The judges knew the kind of fault and saw one object 20 times each. Sides were
  swapped between judges, but order effects were not tested on their own. Only construction faults were planted, so it says nothing about taste.
- For contacts under 2 mm, measure the distance between the parts in the mesh. Do not ask a picture.

### What others report

We could not open these papers, so read them before you lean on them. Models agreed with people more when choosing
between two answers than when scoring (reported, [3]). Some change their answer when two images swap (reported, [4]).
On Blender edits, the best model judge agreed with people 0.66, people with each other 0.79, chance 0.5 (reported, [5]).

Copies of one model are close to one vote. With four fair coins, at least three agree on one side or the other in 62 % of
tries (31 % for the side you hoped for), so "3 of 4 judges" is a hint.

## What makes a prompt for this work

- **Role as permissions:** may it edit or only look, and did it build what it judges?
- **Evidence:** the files it must leave: pictures, times, a fault list.
- **Limits and stop rule:** protected list, budget, passes, what to ask first, when to give up.
- **Honesty:** what it must report as not checked.

**Noise:** praise words, "the best possible", a long persona, a famous game to copy, a list of effects to apply. Keep
a line only if a file, a picture or a number can show that it was ignored. One study found no gain from personas on
factual questions (reported, [6]); it did not test taste. In one of our tests, an agent skipped four checks that its
instructions only advised (measured).

## Prompts to paste

Fill the brackets.

**1. Art review of a running game**
```text
Look at [game] as a player: [camera, screen]. Change nothing. Style: [line or picture].
Run [route], save [3] views and one clip, and open them before reading any code.
Report at most 5 faults, most seen first: place in the picture, what you see, what would look right, which view
proves it. Then answer [rubric file] with yes, no or cannot tell. Say what you could not run or see.
```

**2. One polish pass**
```text
Repair one fault: [fault, with its view]. Do not change: [list]. Budget: [ms] GPU on [device].
Save a way back and capture [views, route, GPU time] twice. They must match.
Make one change on one sample, from its source, with a switch for the old state. Capture the same again.
Keep it only if the fault is gone, it holds in motion, the budget holds and the protected list is unchanged.
After [2] failed attempts, stop and tell me what you ruled out.
Give me: before and after files, times, and the switch.
```

**3. Blind judge**
```text
You did not build this. Open only [folder]. Each pair has a left and a right picture; some pairs are equal.
Question: [one question]. For each pair answer LEFT, RIGHT or NONE is worse, the place, and sure or unsure.
Do not guess from file names and do not suggest repairs.
```
Run it twice with sides swapped. Add one equal pair and one pair with a fault you know. If the judge fails either,
drop its answers.

**4. Log of choices**
```text
When you pick something visible that I did not ask for, write it at once in [choices file]: the choice, one real
alternative, the reason, the cost to undo (low or high). If high, ask me before you do it, and recommend one.
At the end, list the [5] that change the picture most and how to reverse each.
```

**5. Plan for a short film**
```text
Plan a [15] s first person film in Blender: [what happens]. Reference: [files]. Do not build yet.
Give: a table per second with action and camera; which hand or foot holds what, from and to which frame; the light
in one line; assets with source and licence; how you will check contacts and jumps with numbers; time to render one
light and one heavy frame, or how you will measure it. Ask me in one message what you need approved.
```

## A second example: a first person film in Blender

Here the route is the film itself. The steps follow the structure of a public film prompt [7], rewritten by us.
Nothing here was run (idea).

| Method step | In the film |
|---|---|
| Baseline | Grey animatic of the whole length, then three styled stills; a person picks one |
| Order | Light, shapes, contacts, materials, effects |
| Numbers | Tones against the reference on the same kind of surface; slide of a planted hand or foot |
| Motion | List the largest frame to frame jumps of hands, feet and camera, and open those frames |
| Flicker | Watch a still surface. Raise samples first; averaging frames can ghost thin things |
| Judge and time | A fresh agent gets stills, corner crops and the clip. Save one file per frame |

On a ladder or a rope, the contact table, not a walking rule, decides which limb moves.

## When it looks wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| More effects, not better | Grading and bloom hide the fault | Turn them off, start from the top of the order |
| "Fixed", but no change | Old build, cache, edited export | Compare the files, edit the source |
| The style drifts | Compared only with the last pass | Compare with the baseline |
| Judges agree and are wrong | Same model | Add a person or a measure |
| The judge can find a side effect | A texture moved with the part | Fix textures to the part (we saw rust do this, and fixed it before judging) |

## How to check it

Each closed fault has a before and after from the same camera. A judge that passed the controls prefers the new one in
both orders, or a person does. GPU time is in budget. **Not done:** no loop or prompt was run on a game.

## Sources

| # | Source | State, licence |
|---|---|---|
| 1 | [Unfaithful explanations](https://arxiv.org/abs/2305.04388) | not opened; licence not checked |
| 2 | [genex-desktop](https://github.com/genex-games/genex-desktop), its file `pairwise.ts`, commit `26d6e8d` | read in part; MIT (LICENSE opened 2026-12-30) |
| 3 | [MLLM as a judge](https://arxiv.org/abs/2402.04788) | not opened |
| 4 | [PairBench](https://arxiv.org/abs/2502.15210) | not opened |
| 5 | [BlenderGym](https://arxiv.org/abs/2504.01786) | not opened |
| 6 | [Personas](https://arxiv.org/abs/2311.10054) | not opened |
| 7 | a public film prompt on X | not opened; no licence known, idea only |

One sample, a grey view and a sideways camera move also appear in
[game-model-detail](https://github.com/starwakelabs-sketch/game-model-detail)
(commit `bb7b777`; no licence file, idea only).
