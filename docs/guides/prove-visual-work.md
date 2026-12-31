# Prove that visual work is done

For a change that must be seen: what evidence to leave, how to keep it honest, who says yes.

**How far to trust it.** Unless a line says otherwise, it is **read**: seen in other projects, not run by us. **Reported**
is the author's own measurement. **Computed** is arithmetic of ours, or a run of our capture checker on pictures made by code.
**Measured** comes from our own tests. **Idea** was never tried.

## Decide first

| Question | Why |
|---|---|
| Which camera shows the change? | A wide view hides small details |
| Which switch gives the old picture back? | Without it there is no before and after |
| Who says yes? | Not the builder |

**Short of time:** one fixed camera, `gate`, a pair with the switch off and on, the rung. Say what you skipped.

## 1. Report a rung, not "done"

The ladder of [Earth Online](https://github.com/duolahypercho/earthonline):

| Rung | It is true when |
|---|---|
| Planned | the step is written down |
| Written | the code or asset exists |
| Reachable | it runs in the player's build, and a counter shows that it ran and how many things it touched |
| Effective | on and off differ by more than noise, off equals before, no stand-in was drawn, and a planted fault was caught |
| Complete | every item that should have it has it, and the rest are listed |
| True | a number agrees with a measurement of the real thing |
| Affordable | the cost fits the budget |
| Confirmed | someone else repeated it from a clean clone |
| Judged | people looked |
| Kept | a nightly check would notice if it were lost |

1. A report gives the rung and the path of the evidence. The builder's rung is only a claim, and a later review may lower it.
2. A script refuses a review under the builder's own name, a "true" rung without its number, and *done* or *works* in notes.

Expect low rungs: that project had 345 of 351 steps at the lowest (reported).

## 2. Take captures that can be trusted

**Before the picture:**

- Check the camera without rendering. Name what it must see, project those points, and fail if the eye is under ground or inside
  a wall, or a subject is out of frame. Check again with the camera that the engine really used.
  For cameras that move, see [game cameras](game-cameras.md).
- Wait until the program has finished building. Shaders still compiling, low texture levels or skipped draws give a false picture
  and no error. Print an "assets ready" line in the log and require it
  ([Unreal MCP](https://github.com/ChiR24/Unreal_mcp), Earth Online).
- Hold the clock and random seeds. Capture moving crowds only at the asked simulation time.
- With temporal anti-aliasing a fixed wait is not enough. Earth Online compares frames 8 apart, one jitter cycle. It stops at an
  8-bit RMS difference under 0.5, or when that difference stops falling, within 48 to 320 frames. An unsettled shot is refused.
- In a running Unreal game, frames asked by wall clock can be identical: each capture stops the game clock. Ask by game time,
  slow time to nearly zero while the file is written ([Genex](https://github.com/genex-games/genex-desktop)).

**After the picture**, run the checker of the skill
[game-visual-qa](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/game-visual-qa/SKILL.md):

`$SKILL` is the folder of that skill. The program needs `numpy` and `pillow`.

```bash
python3 $SKILL/scripts/check_captures.py gate shots/*.png --size 1920x1080 --log run.log
```

It refused a planted empty file, black picture, wrong size, copy and "device lost" log (computed). Without `--size` or `--log`
those checks do not run. Earth Online's plan records that its own checker accepted all five.

**The checker does not know** the things below. Write them beside each set and refuse the set if one fails (idea):

- the run ended with exit code 0
- the number of pictures equals the number asked, and is not zero
- the build's commit is the checkout's, and no tracked file was changed
- before and after differ only in the named switch: same size, camera, time and weather

**A check never seen red is not a check**
([lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/see-each-check-fail-once.md)).
Plant each fault in a copy of a good set. Every copy must fail and the good set must pass.

- Hash every view: one file filed under several angles is one view. A score that crops each picture to its own box cannot see
  size or place ([from a picture to parts](from-picture-to-parts.md)).

## 3. Measure the noise before you claim a change

1. Capture once and throw it away. Then capture three times with nothing changed.
2. Take the floor, then compare. Each camera has its own.

```bash
python3 $SKILL/scripts/check_captures.py floor a1.png a2.png a3.png -o floor.json
python3 $SKILL/scripts/check_captures.py compare before.png after.png --floor floor.json
```

`compare` ends with 0 when something changed and 1 when it is within the noise. It looks at nine parts of the frame, at the mean
and the 99th percentile. **A small change can hide** (computed): on a 1920×1080 test picture with light noise, a square of 32
pixels made 40 levels brighter was "within the noise", and one of 64 pixels was found. For a small thing, move the camera
closer, or crop all the pictures to it, floor included: cut to 128 pixels, a 16 pixel square was found.

- Identical repeats are good news. Do not run `gate` over them together: it calls them copies.
- When a pair exceeds its tolerance, run again. Do not widen the tolerance until the failure goes away.
- In the Unreal editor, Unreal MCP holds world time and the render target size fixed, so that two captures agree.

## 4. Prove that the switch is wired

A flag that no code reads gives a perfect "no change", and passes every static check. Earth Online found 30 switches that were
accepted and read by nothing (reported).

1. For each switch, capture a matched on and off pair on the camera that should show it.
2. **Fail** if on and off are equal, or if off differs from the picture before the change.
3. Print counters with each capture: how many things the code touched, how many stand-ins were drawn.
4. If the changed code never ran, assets were still loading or the switch is unknown, write **NOT MEASURED**, not "no change".

Searching the source is not enough: an unused variable or an `if false` fools it. Plant a dead switch and watch step 2 catch it.

## 5. Compare the cost on a shared machine

[Performance](performance.md) says how to find what is slow. This compares before (A) and after (B) while others use the machine.
It is Earth Online's method, and the numbers are reported from its machine.

1. Run A, B, B, A.
2. GPU: take each pass's end minus the previous pass's end, the median of each pass, then add the passes.
3. CPU: take the fastest frame of the render thread, because medians move under load. For the budget, still report slow frames.
4. Noise is the largest spread between two runs of one side, and never less than 0.2 ms GPU or 0.35 ms CPU.
5. Set aside a GPU run more than 0.5 ms above the lowest of its side. Repeat until each side has two clean runs.
6. One run at a time, behind a lock. Sample the process list and mark the run invalid if a stranger appears. A second GPU
   process added 1.1 to 1.9 ms, against 0.15 ms between clean repeats.

**Check:** compare a build with itself. Every number must be within noise.

**Memory:** reserve a run's peak before it starts; do not look only at what is free. There, 24 runs started together held
325 GiB on a 256 GiB machine and crashed it (reported).

## 6. Compare blind, with controls

The basic A and B test is in [Art direction with agents](art-direction-with-agents.md), and the test against photographs in
[Make it look real](make-it-look-real.md). Add these:

| Control | How | If it fails |
|---|---|---|
| Packet audit | random file names, same format, size and quality, no metadata, no words like *before* or *render* | rebuild the packet |
| Key out of reach | only the scorer reads it, never the builder | void the round |
| Equal pair | one picture twice under two names | drop that judge |
| Known bad | the same view with props and shadows off. It must score below the new picture **of that view**, not of any view | drop that judge |
| All photos | a line-up with no render | a judge that often picks one is unreliable |
| Locked form | hash each answer before the key is opened, and refuse a changed one | the round does not count |

Few pairs prove little (computed). A judge with no preference passes a "70 % wins" bar in 12.5 % of tries with 3 pairs, 10.9 %
with 6 and 7.2 % with 17. Set the bar and the count before you look.

## 7. Calibrate the judge

A judge is a measuring tool. Before its answers count:

1. Give it planted bad cases: an empty view, placeholders, a broken build, an untouched template, a pretty change nobody asked
   for. None may pass. One known good case must pass.
2. Ask one item per call. Read a reply without a clear yes or no as invalid, not as no.
3. Tie the green result to the judge's version and prompt. When either changes, calibrate again.
4. Never paste the wording of your tests into the builder's prompts. These four points follow Genex.

**Do not expect a mark to steer.** Earth Online's panel of five model critics gave real photos 80.4 to 94.3 of 100, its renders
35.3 to 43.7, and a deliberately broken render (no props, no shadows) 29.4 to 36.3 (reported). In another loop the judge found the
photograph in 91 of 91 pairs, so it could not tell progress from none. When the answer is always the same, ask for faults
instead. A number made from the pairs it explains can
also mislead (measured,
[lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/check-that-a-measure-predicts-the-judges.md)).

## 8. Real photographs give a range, not a target

1. Resize render and photos to one size (960 px on the long side).
2. Measure tone, contrast, edge width, grain, saturation, dark corners and flat areas.
3. Speak only when the render falls **outside what the photos span**, by a margin. [Nanolize](https://github.com/NVlabs/nanolize)
   uses at least 16 photos and, for each measure:

```text
margin = max(3 * w * (p90 - p10), floor)
w      = max(1, 48 / n) ^ 1.5  n = number of photos, n >= 16
p90, p10 = 90th and 10th percentile of the measure over the photos
floor  = a smallest margin, chosen for each measure, in its units
```

With 16 photos the first term is 15.6 times the spread, with 48 only 3 times (computed): a small set catches gross faults only.

4. Check the rule: leave each photo out in turn and test it. Few should be flagged. Silence is not a pass.

A matched number is not a matched picture. In Earth Online a colour grade matched the statistics and turned grey paving cream.
Fix material and light before any grade.

## 9. Review close up with a fixed form

Crop the risky element at the size the player sees and ask fixed items (Nanolize):

| Element | Items |
|---|---|
| Hand | each finger can be named, thumb shorter and thicker, nails on the back only, joints bend one way, pads press |
| Contact | no gap, no crossing, soft things give, contact shadow, support, holds through the frames |
| Reflection | reads as one, stays in its surface, dimmer and tinted, right way round, moves with source and camera, has a source |

At most five faults, one line each, and never "looks artificial":

```text
image and region | object | the property you see | which reference shows it right, and where
kind: surface, wear, density, shape, light, lens or motion
```

Refuse a high score that names no visible feature. A fix that only removes, hides or blurs things is not a fix: count the
visible objects before and after. For motion, review full size frames with their game times (Genex).

## When it looks wrong

| You see | Likely cause | Do this |
|---|---|---|
| Before and after are equal | dead switch, old build, cache | step 4, and compare the commit |
| Every pair "changed" | clock, seed, exposure or temporal filter | hold them and take the floor again |

## Not done

The ladder, the packet, the cost method and the photo rule were not run. Fun and feel need a person
([agent roles](agent-roles.md)).

[Sources, one by one](../sources/README.md)
