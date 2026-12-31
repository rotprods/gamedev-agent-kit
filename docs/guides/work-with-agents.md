# Split the work between agents

## Before you start

1. Fix what everybody shares: the plan, the measures, the headers. Then nobody changes them alone.
2. Give each agent one part, its own folder or git worktree, and the list of files that it may touch.
3. Write a limit of money or time, and a lower one at which it has to stop and ask.
4. Say what is out: publishing, deleting and paying are for a person.

## While they work

- Who builds does not approve their own work. Another agent tries to prove it wrong, with a file, a line and
  a case.
- Corrections are reviewed too.
- One session joins the parts, and runs tests that share a port or an editor one after the other.
  What it may change: [many agents, one scene](many-agents-one-scene.md).
- When the same defect is still there after two rounds, stop and say so.
- Turn each "no" from the person in charge into a written rule on the same day.

## The report, after each round and not at the end

```text
STAGE:
CHECK:          the exact output of the script
TRIANGLES:      now / limit
WORST PROBLEM:  the most serious one that you see. There is always one
NEXT CHANGE:    only one
NOT CHECKED:
RENDER:         path of the PNG
```

## Texts that you can copy

**Try the connection**
> List the objects in the open scene with their size in centimetres. Add a cube of 10 cm on the floor and
> tell me the height of its lowest point. Change nothing else.

If the answer is 0, the connection and the units work.

**Read a reference**
> This is the front view. The real width is [N] cm. Do not write code. List the parts that you see, give a
> size for each, and mark those that you are not sure of. Ask me at most five questions.

**Find what is false**
> You have not worked on this scene. Compare it with these photos, and tell me the three things that a
> stranger would notice first. Do not suggest changes to what is already right.

**Measure before you fix**
> The user says: "[complaint]". First measure what they say, and give me the number. If it does not confirm
> the complaint, say which other problem they may be seeing. Then propose one change, and how to check it.

**Fix one part**
> [Part] is wrong. Go back to the last good version, change only that part, look for gaps, and render with
> the same camera.

**A task for another agent**
> You may write only in [folder]. Limit: [N], stop at [M]. In each round: render, open the picture, fix the
> worst defect, update the report. If two rounds do not improve the worst defect, stop and say so.

**Prepare for the engine**
> The asset is approved. Go through the list "Before you deliver", export to `.glb`, import it again, and
> compare size, triangles and names. Report each difference.

**A first playable version**
> Use only this room. Add a character that walks, collisions and a camera. Measure frame rate and memory on
> [machine]. Add nothing else. Tell me what stops it from reaching [N] frames per second.
