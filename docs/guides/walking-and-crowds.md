# Feet that do not slide, crowds that look alive, and a camera held by a hand

Walk clips that do not skate, a street full of walkers, and numbers to check both. For the body and its skeleton, see [game
characters](game-characters.md).

**How far to trust it.** Nothing here was run by us in a game. We made one walk by script, in Blender: what it showed is marked
**tried**. Rules and numbers are **read** from
[duolahypercho/earthonline](https://github.com/duolahypercho/earthonline) (walking, crowds),
[genex-games/genex-desktop](https://github.com/genex-games/genex-desktop) (motion checks) and
[NVlabs/nanolize](https://github.com/NVlabs/nanolize) (camera shake). **Reported** is an author's own measurement, **computed**
is arithmetic we checked, **idea** was never tried. Each threshold comes from one project: plant a fault and see it found.

## Decide first

- **Are the feet seen from close?** If not, step 2 may be enough, with no foot lock.
- **Who moves the body?** This guide assumes the game code does, and the clip stays in place.
- **May you ship the motion data?** Read [where to get assets](where-to-get-assets.md) first.

**Short of time:** do step 2, finish the step when stopping (step 3), and run the slide check (step 6).

## 1. Make clean loops from captured motion

1. **Retarget with rest poses aligned.** Per bone, take the rotation from the target's rest direction to the source's, and
   apply it on top of the source rotation (the source leaves feet unrotated). Without it, an A-pose character on T-pose capture
   has its arms about 45 degrees wrong. Scale hip travel by the ratio of leg lengths (0.55 to 1.35). The floor is the 5th
   percentile of sole height, not the minimum.
2. **Score every cycle, do not pick by eye.** Cut at touchdowns. Penalise wrong or uneven speed, turning, a bad seam and
   uneven sides. The source refuses left/right asymmetry over 0.12, a walk with over 8 % of the cycle airborne, and a turn
   over 26 degrees (42 for a run).
3. **Close the loop** by spreading the seam error over the cycle, `u` from 0 (first frame) to 1 (last):

```text
c(u)  = 0.5 - u
d     = x(last) - x(first)            positions relative to the root
x'(u) = x(u) + c(u) * d
e     = q(last) * inverse(q(first))   rotation error quaternion, shortest way
q'(u) = power(e, c(u)) * q(u)         power(e, p): same axis, p times the angle
```

   First and last pose are then equal. The **speed** jump at the seam stays as it was, since the ramp adds the same slope to
   both ends (computed). So step 2 must reject cycles whose end speeds differ.
4. **Resample** so that phases 0 and 0.5 are the two touchdowns.
5. **Keep the sway.** The root is the hips' ground path and heading, smoothed (Gaussian sigma 5.5 and 4.5 frames at 60 fps).

## 2. Advance the walk by distance, not by time

```text
phase = fraction_of(phase + metres_moved / stride)
```

- `phase` is 0 to 1. `stride` is metres travelled in one full cycle (two steps).
- **Measure the stride offline,** per body and clip: in the in-place clip, add up the backward travel of the planted foot
  over one cycle.
- **Cap what you feed in.** Use the distance really moved, at most `(1.35 * speed + 0.25) * dt` (speed in m/s, `dt` in s), and
  ignore moves of 3 m or more. Otherwise a teleport or a network correction spins the legs.
- **Check:** walk 10 m at several speeds. The cycle count must be 10 / stride within 0.03.

With no measured clip yet, the source starts from this:

```text
steps_per_second = (1.02 + 0.62 * v) * (reference_leg / leg), kept within 0.70 and 3.20
stride           = 2 * v / steps_per_second, at most 3 * leg
leg              = 0.526 * body height
```

`v` is in m/s. At the reference leg, 1.4 m/s gives 1.89 steps/s and a 1.48 m stride (computed). The reference leg is
0.92 m, of a body of 1.75 m.

**Slopes** (`g` = rise over run, positive both ways): uphill over 0.04, multiply speed by `1 / (1 + 1.80 * (g - 0.04))`,
floor 0.55. Downhill over 0.06, by `1 / (1 + 0.65 * (g - 0.06))`, floor 0.78.

## 3. Change speed, stop and turn

**A speed the clip was not captured at.** Share the mismatch between play rate and stride length:

```text
ratio  = wanted speed / clip speed, kept within 0.62 and 1.55
rate   = ratio ^ 0.42,              kept within 0.78 and 1.26
reach  = ratio / rate,              kept within 0.78 and 1.24
play the clip at `rate`, and scale the fore and aft travel of the feet by `reach`
```

`rate * reach` equals `ratio` only from 0.65 to 1.45 (computed). Outside that, feet slide: add a clip.

In the source (read):

- **Start and stop:** ease the shown speed, rise 0.11 s, fall 0.22 s.
- **Stopping** (wanted under 0.12 m/s, shown under 0.65): go on to the next passing pose (phase 0.25 or 0.75) at 0.85
  cycles/s or more, then idle. **Check:** stop at random phases, never ending in a split.
- **Turning on the spot** (under 0.28 m/s, over 0.70 rad/s): drive the phase with a false speed of yaw rate x 0.22 m, at
  most 0.55 m/s. **Check:** turn 180 degrees, the feet lift.

## 4. Lock the planted foot to the ground

1. A foot is **planted** when its height in the clip is under 5.5 mm, and **lifted** again only over 15 mm. These fit clean data.
2. On planting, store the ankle's world position and solve the leg to reach it.
3. **Force a release** when the stored point is, **measured on the ground plane only**, 0.30 m from where the clip puts the
   foot (0.24 m above 3.2 m/s, 0.18 m on a sharp pivot), or farther from the hip than half the leg length. With the height
   included, a standing leg is always over half its length and the lock never holds. Then wait for a real swing before locking again.
4. On a normal release, fade the lock weight with a time constant of 95 ms, at most 0.085 per frame. That cap makes the fade
   depend on the frame rate: down to 5 % takes 0.47 s at 30 fps and 0.33 s at 60 fps (computed).
5. **A snap drops both locks at once, with no fade:** the body moved over 0.30 m or turned over 0.35 rad in one frame.
6. If both feet stay planted while the body turns, release the one that drifted more.
7. **Soften the knee.** Two bone IK (solving hip and knee from where the ankle must go) pops the leg straight at full reach.
   First compress the hip to ankle distance `d`, as a share of leg length:

```text
a = 0.976,  b = 0.994
if d > a:  d = a + (b - a) * tanh((d - a) / (b - a))
```

   With equal thigh and shin the knee then stops near 167 degrees, 180 being straight (computed). Keep IK on both legs always and
   change only the lock weight.
   Compressing the leg alone lifts the planted foot (tried: up to 24 mm). Lower the pelvis first, until `d` stays under `a`.

**Check:** one stance change per step. Teleport a walker 1 m and turn it 90 degrees in one frame: no leg reaches back.

### A walk with no capture (tried)

It loops and holds the ground, but it looks careful, not alive. Use it as a stand-in.

- Each foot is down for 0.62 of the cycle, the two half a cycle apart.
- From touchdown to flat, turn the foot about the back edge of the sole. From heel rise to lift, turn it about the toe joint. With
  the ankle as the only fixed point the sole drifted 17 mm, with these two 1.5 mm.
- Lower the pelvis as in step 4.7. Then add its rise and sway, and swing the arms against the legs.
- Check that the frame after the last equals the first, and that no contact is cut by the seam (`--loop`).

## 5. Switch clips without a blurred pose

Do not cross-fade. Play only the new clip and add the old pose difference, which dies away (inertialization), per joint
relative to its parent:

```text
y         = 2 * ln(2) / h
offset(t) = (x0 + (v0 + y * x0) * t) * exp(-y * t)
```

`x0` is the offset at the switch, `v0` its speed, `t` seconds since, `h` the half life in seconds. With `v0 = 0`, 8 % is left
after `3h` (computed). The source sets 68 ms for starts, stops and pivots, 115 ms in cruise and 145 ms to idle, but its code decays
with `4 * ln(2) / h`, twice as fast. For the same motion, put 34, 58 and 73 ms in the formula above.

## 6. Limits that a script can check

Stills miss sliding. Record every frame: ankle and root positions, contact flags, joint rotations, time. Measure the **final**
pose, after smoothing and IK. The author's limits, for walking (read); report the worst and the 95th percentile:

| Check | Limit |
|---|---|
| Drift of the point of the sole that is down (heel, then toe) | 1.5 cm |
| Sole to ground while planted | 1.5 cm |
| Change of bone length | 1 mm |
| Joint speed | 900 degrees/s |
| Knee | never bends backwards |

Do not measure the ankle for this: in a right step the heel rises over a still toe. In our walk the sole drifted 1.5 mm and the
ankle 4.4 cm (tried). Give `check_motion.py` of the skill make-a-game-person the toe joints as `feet`.

**A coarser check, with no contact flags.** While the body moves at 0.50 m/s or more, divide each frame the ground speed of the
slowest grounded foot by the body's speed, and report the median. Grounded: within 6 cm of that foot's floor height (10th
percentile of its height under the body). **Above 0.30 is sliding**, but a walk
drawn 30 % too fast gives only 0.23 (tried), so measure the drift per contact as well. Skip frames over 0.15 s apart. Its author reports 0.14 to
0.23 on a repaired fight, 1.0 with the fault put back, and 0.49 with a run animation restarted every frame.

| Other fault (read) | Rule |
|---|---|
| Body slides as a statue | went 1.5 m in 1.2 s while every foot moved under 6 cm relative to the body |
| T pose | both shoulder to hand lines 35 cm or more, rise / length at most 0.25, pointing sideways |
| Floating or sunk | lowest foot over 25 cm from the ground found by a ray, for 1 s |
| Pose pop | a bone jumps 12 cm in a frame, 4 times its nearby median speed, and half undoes it within 0.1 s |
| One shot animation stuck | active 0.5 s or more, advanced under 20 % of what its play rate allows |

Measure pops in the body's own frame. Too few frames means "cannot tell".

**Prove the checks:** switch off the foot lock, or play by time at a wrong speed. They must fail.
An in-place clip needs more: a checker that takes the ground speed from the feet cannot see a ground drawn at another speed. Give
it the speed (`--in-place --ground-speed 1.2`).

## 7. Crowds that look alive

Daily rhythm, walking speeds, drawing budget and where people may appear are in [cities and streets](cities-and-streets.md). Add:

| Part | Rule | Check |
|---|---|---|
| Passing | same way: queue. Opposite: early, give each a lane, body width + 0.10 m apart | two streams on 2 m: no dance |
| Deadlock | blocked 1.2 s: shrink up to 34 % over 3 s; 3.8 s: creep, not through the player; single file | log waits |
| Walls | test the whole step against walls grown by body radius, not the end point | diagonal over a corner: hit |
| Activities | shares per walkway role and hour; window browsing only at a real window | each gaze hits a window |
| Reactions | weighted random; each neighbour already doing it lowers its score, up to 4 | 30 people: no one reaction wins |
| Far walkers | beyond 60 m step every 2nd tick with the missed time; full again inside 55 m | same positions after 60 s |
| Drawing tiers | a count cap per tier, filled near to far | 500 in a square: triangles stop rising |
| Refill | keep people on a crossing; after a viewer jump past the radius, refill | teleport: street not empty |

Also (idea): random starting phases, and no two neighbours with the same body, clothes and clip.

## 8. Camera shake that reads as a hand

A sum of sines reads as a machine. Add noise on top of the authored camera move.

| Part | Make it from |
|---|---|
| Slow wander, most of the size | Gaussian noise through two one pole low passes, about 0.35 to 0.8 Hz |
| Fast tremble | 2 to 6 Hz noise in smooth gusts about every 1.6 s, 0.25 strength between them |
| Bumps | damped sine, 1.5 to 2.8 Hz, decay 0.12 to 0.2 s, about every 3.5 s |
| Operator | subtract a low pass of the path, delayed 0.2 s: it re-centres the view |

Size it as a share of picture width, so it survives a lens change. The handheld slow part has an RMS of 0.16 % in pitch and
0.13 % in yaw. Angle in radians is about `2 * share * tan(hfov / 2)`, `hfov` being the horizontal field of view: 0.11 degrees
for 0.16 % at 60 degrees (computed). Keep pitch and yaw correlation under 0.5. In a game, use a fixed time step and let the
player turn it off (idea).

**Check.** Take pitch or yaw per frame, subtract a running mean of about 1 s (ends mirrored). All three must pass:

| Measure | Pass | One sine (reported) |
|---|---|---|
| Share of the power at 2 Hz and above held by its strongest frequency | 1/3 or less | 0.86 to 0.99 |
| Largest self correlation within 12 frames, after it first turns negative | 0.4 or less | 0.96 |
| Spread / mean of the RMS in quarter second windows | 0.35 or more | 0.1 |

Its author reports 0.2 to 0.8, 0.45 to 0.83 and 0.14 for hand written sums of sines, and trusts the test from about 40 frames.
In our own version of test and recipe (no bumps, 100 seeds) only about half of the noise paths passed at 2 s, and over 90 % at
5 s (computed). The source expects that: it draws again with another seed, up to 24 times, until one passes. Do the same, or use 5 s
or more. 12 frames is half a second at 24 fps; at 60 fps it did not catch a sine, so resample
to 24 fps first (computed). The kit's `check_motion.py` has looser limits and catches only the plain
machine kinds. Framing, routes and jitter: [game cameras](game-cameras.md).

## Not done

Running, stairs, ladders and engines' own locomotion systems are not covered. For hands, see
[hands and first person](first-person-and-characters.md).

[Sources, one by one](../sources/README.md)
