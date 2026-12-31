# Many agents, one scene

How several agents build one scene, film or game without destroying each other's work, with plain files, git and small checks.
See also [Split the work between agents](work-with-agents.md) and [agent roles](agent-roles.md).

**How far to trust it.** Unless a line says otherwise, it is **read**: seen in the source code and instructions of
[Nanolize](https://github.com/NVlabs/nanolize), not run by us. **Reported** is a source's own number. **Computed** is a sum or a
small test of ours. **Idea** was never tried. Nanolize puts 40 to 80 sessions on one scene. That is costly, and we saw no proof
that so many give a better scene. The guards below also serve two or three agents.

## Decide first

1. Is there a part that one agent can finish without seeing the others? If not, use one agent.
2. Who joins the parts: one session that is not a builder.
3. What must no later step change: camera, blur, focus, praised things, fixed sizes.
4. Who says that a new version is worse: a script first, then judges who built nothing.
5. Which step costs real money or hours, and waits for a person.

**Short of time:** steps 2, 3, 5 and 6.

## 1. Fix in numbers what must match

Give every builder the same three things:

- **A short bible:** hour, sun azimuth and elevation, wetness, five to eight named sRGB colours, lamp colour in kelvin, exact
  sizes of things that recur.
- **A shared module:** one function per recurring thing. It changes nothing when imported, and a test render shows it.
- **Its own scene text,** with each cut described by what both frames share. Shared positions are constants that it only reads.

Also list, where they apply:

| List | Fields | It catches |
|---|---|---|
| Contacts | parts a and b, frames, touch, clear or slide, gap and depth in mm | joints broken by another part |
| One-way readings (clock, liquid level) | run, from, to, per shot | a clock that goes back across a cut |
| 3 to 8 moments the edit must keep | scene, frame, slack 1 frame, no-cut span | a reveal trimmed away |

A tolerance comes from the request or a reference, never from what the builder made. After each assembly, an old overlap may
stay at its old depth; a new or deeper one is a finding, and a pair that cannot be measured is "unobserved", not a pass.

Before anybody builds, render the shot list as named grey boxes. A reader who never saw the brief retells the film. Each
mismatch with what you meant is a picture that must say more.

## 2. One owner per file, group and name

1. Each builder writes one module, `region_<id>.py`, and helpers with the same stem.
2. All its objects go in the group `<ID>` (a Blender collection; a folder or layer elsewhere) and their names start with `<ID>_`.
3. Lights are `<ID>_LAMP_...` and glowing materials `<ID>_EMIT_...`. A lighting agent finds them by name each time it runs,
   never counts on one existing, and has a default for lamps it has never seen.
4. **Only the owned files are collected.** An edit to the base or to another package is dropped by construction.

**Check:** a script lists every object whose prefix does not match its group. With one git worktree per builder, also fail if
`git diff --name-only main...HEAD` names a file that the builder does not own (idea).

## 3. Stand-ins, and rollback of a failed part

The base puts a grey box in `PROXY_<ID>` for each package, at the right place and size. The assembler then does this for each
package, in a fixed order:

1. Record the names of all objects.
2. Run the module.
3. On success, delete the stand-in.
4. On any error, delete every object that was not in the record. Keep the stand-in.
5. Write status, seconds, objects, polygons and the traceback to a report.

The gap stays visible. **Fails:** only objects are removed. New
materials, images and edits to other objects stay. Also treat a module that runs but adds no object with its prefix as failed
(idea). **Check:** raise an error after a module adds an object. The object is gone, the box is there, and the report names it.

## 4. Integrate: make it load, never tidy

- A session that built nothing edits modules only so that they load. It cuts a failing part out and does not rewrite it.
- Fixes between packages go in one `finish.py`, which looks objects up by name and skips missing ones.
- It moves or removes a thing only if it intersects, floats or blocks a camera. Disorder is often deliberate.
- It times one frame and lists, per package, what looks weak through the cameras.

**Check:** compare object transforms before and after. Each changed one has one of those three reasons.

Passes over the whole set (materials, small motion) may run while builders still edit. They find things by name or property,
never by an exact list, move no set piece or camera, and can be switched off. Keep one only if the set wins blind with it.

## 5. Values that must not change

**Read them back.** List per shot the camera position, lens and sensor, all motion blur settings, aperture, focus and any other
data path you name. After a later step saves, evaluate each value **on every frame** of the source and of the new file. One
difference rejects the version. Evaluated values catch a change made through a driver. **Check:** add a driver on the lens in a
copy.

**Guard against calm by removal.** Agents "improve" by deleting or hiding. Render an ID pass (one flat colour per
object) and count, per package, the pieces of 64 pixels or more and the package's share of the picture.

| Case | Refuse when |
|---|---|
| Second round by the builder | pieces **and** share both fall below 0.8 of the earlier value |
| Fix session (another setting of that project) | pieces in the middle frame drop by more than 10 % |

A wanted reduction is declared by a first line `less: <ID>` in the notes file, and recorded. The words of a note never lift it.

**Revision notes.** Camera, motion blur, aperture and focus stay held unless a line of the note unlocks them by name. So "walk
towards the camera" moves the figure only. Ask for one or two changes per shot: what is wrong as seen, what must be there, what
must stay. Tell the builder that doing nothing and saying why is an acceptable result.

## 6. Every finding ends in a state

All checks write to one `findings.json` through two functions, `add` and `settle`. Lock the file, write a new one beside it and
replace it in one step. If the file is damaged, keep it and refuse to write.

- The id is `source:shot:key@place`. The same finding on a later version reopens, with its history.
- States: `open`, `note`, `repair`, `dismissed`, `explained`, `left`. At the end none is `open`, and each `left` says why.
- A check that could not be made (no answer, object outside the planned frames, probe measured nothing) becomes an
  **unverified** item. Unverified is never a pass.

**Check:** stop one judge on purpose. Its element must appear as unverified.

**Explain from the plan before you fix.** The contract lists sudden events and their kind: switch, flash, flicker, impact, cut,
hold, silence or dark. A finding is `explained` if an event of a fitting kind lies within 2 frames. One instant explains one
finding of each kind. A flicker longer than 24 frames explains single flashes only at its two ends. Missing or unreadable frames
are never explained. **Check:** plan a flash at frame 40 and plant another at 80. Only the second stays open.

## 7. Judges that can be trusted with a veto

The blind packet and the planted controls are in [prove that visual work is done](prove-visual-work.md). For agents that reject
each other's versions, add:

1. **Equal pictures are a tie, and no judge is asked:** mean difference under 0.10 and largest at most 2 (0 to 255, weighted by
   luma). No coin-flip winner.
2. **Hidden twins:** 1 pair seat in 20 shows one picture twice. The answer goes to a log that no decision reads. It gives a live
   rate of invented differences, per model and side.
3. **"Worse than before" needs two judges:** at least 2 fewer pass it **and** at least 2 more reject it. A silent judge counts as
   neither.
4. **Receipt:** all pictures travel inside the one message and the judge has no tools. Store name, hash and size of each. No vote
   without seeing, and no other files read.

For rule 3 the author fitted a model to ten delivered scenes (reported, not a count). With a margin of 1, an unchanged shot of
ten elements is refused every second time; with 2, one time in eight.

A revision is compared blind with the shot as delivered, on two questions: where is the request done, and which fits the film
better. It is rejected if the request is not found done, the judges find that it fits the film less, a held value changed, a
check that passed now fails or, in one setting, over 10 % of the visible pieces are gone. **Check:** submit the unchanged shot.
It must be rejected.

## 8. The cut and the master of a film

### Cut lint, from camera numbers only

```text
W = d * 36 / lens      width in the frame at the subject, metres; d = camera to subject, m; lens in mm, 36 mm sensor
```

| Flag | Rule |
|---|---|
| Cut too alike | subjects under 1.0 W apart, **and** W ratio under 1.4, **and** view angle under 30 degrees |
| Crosses the axis | cameras on opposite sides of the line of action, both 15 degrees or more off it |
| Still risk | 6 s or more, at most one move, sweep under 3 degrees, not marked as a hold |

The first rule divides the distance between the subjects by the smaller of the two W; the ratio is larger over smaller (read).
**Check:** two nearly equal cameras and a mirrored pair must both be flagged.

### Freeze the sources, then edit

Fix the frame count per shot and ignore late extras. Save the list of sources with a hash per frame. Keep an old edit only if the
same shots come in the same order, every frame it uses has the same hash and every range fits. **Check:** change one used frame,
then one unused frame. Only the first makes the edit invalid.

### Read the finished file back

After encoding, decode the file and fail unless these hold: picture count, a sound stream, sound length, size, range, matrix,
primaries and transfer tags, first picture at time 0, and not silent if the source was not.

- Nanolize asks for exactly 2000 sample pairs per picture (48 kHz, 24 fps). Our AAC test gave back 48,128 samples for 48,000
  sent, so decide how encoder padding is trimmed before you compare (computed).
- A 16-bit read shows a peak over full scale as 0.0 dBFS. Ours read +4.9 dBFS as float (computed). Decode peaks as float.
- If the peak is too high, lower the track by the excess plus 0.1 dB, at most 2 tries and 3 dB in all. Keep a new encode only if
  its peak is lower.
- ffmpeg reads YUV into RGB about one 8-bit code dark. Scale with `flags=area+accurate_rnd+full_chroma_int`. The author reports
  -0.9, -1.5, -0.8 in R, G, B with default scaling. With ffmpeg 6.1 on flat colour patches we got -0.9, -1.5, -1.0, and under
  0.1 with the flags (computed). **A flat grey showed no difference**, so check with colours.

## 9. Before the expensive step

- Stop once for a person. Show the low resolution reel, the frame count and the hours, from timed frames. Tie the yes to hashes
  of the versions and the reel, so that a changed shot asks again.
- Give "waiting for a person" its own exit code and a file with the reason and the command to resume.
- On a login or quota message, or when 6 tasks of one kind in a row die within 10 minutes without a model step, hold
  that kind and probe. Do not get round a cap with another account.
- Store each screenshot and review with a hash of every file it covers. A changed file makes the evidence stale; file times can
  lie ([Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)).

## Not done

We ran none of the assembly, guards, findings file or cut lint. Our only tests are the two ffmpeg read-backs above.
For sound faults see [game audio](game-audio.md).

[Sources, one by one](../sources/README.md)
