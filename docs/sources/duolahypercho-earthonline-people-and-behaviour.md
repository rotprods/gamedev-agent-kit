# duolahypercho/earthonline: people and behaviour

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Good mechanisms with numbers; mixed licences, so reimplement and do not copy.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for own code; parts adapted from Unreal Engine 5.9 (incl. MetaHuman collection port) are under the Unreal EULA; mocap data keeps its own licence (100STYLE and HOLD CC BY 4.0 as reported) |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 406 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Motion capture takes (BVH)"]
  n1["Cycle extraction and scoring"]
  n2["Retargeter"]
  n3["Baked joint tables"]
  n4["Distance odometer"]
  n5["Locomotion controller"]
  n6["Motion matching search"]
  n7["Inertializer"]
  n8["Foot lock and leg IK"]
  n9["Biomechanics gates"]
  n10["Pedestrian step"]
  n11["Activities and places"]
  n12["Walk barriers and detours"]
  n13["Reaction choice"]
  n14["Crowd bubble"]
  n15["GPU tier assignment"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n2 -->|feeds| n3
  n2 -->|feeds| n6
  n3 -->|configures| n4
  n10 -->|feeds| n4
  n10 -->|feeds| n5
  n5 -->|configures| n4
  n6 -->|calls| n7
  n4 -->|feeds| n8
  n7 -->|feeds| n8
  n9 -->|checks| n8
  n11 -->|configures| n10
  n12 -->|checks| n10
  n13 -->|configures| n10
  n14 -->|configures| n10
  n14 -->|feeds| n15
  n15 -->|draws| n3
```

- **Motion capture takes (BVH)**: source clips (`native/eo-agents/src/npc_gait.rs`)
- **Cycle extraction and scoring**: finds touchdowns, picks and closes loops (`native/eo-agents/src/npc_gait.rs`)
- **Retargeter**: bind alignment, leg scale, stance IK (`native/eo-agents/src/cmu_retarget.rs`)
- **Baked joint tables**: clip frames and measured stride per body (`native/eo-agents/src/motion.rs`)
- **Distance odometer**: phase from distance over stride (`native/eo-agents/src/motion.rs`)
- **Locomotion controller**: speed easing, stop, turn steps, lean (`native/eo-agents/src/locomotion.rs`)
- **Motion matching search**: regime buckets and stay bias (`native/eo-agents/src/hero_locomotion.rs`)
- **Inertializer**: decays pose offsets after a switch (`native/eo-agents/src/hero_locomotion.rs`)
- **Foot lock and leg IK**: world anchors, release rules, soft knee (`native/eo-agents/src/npc_live_motion.rs`)
- **Biomechanics gates**: slide, ground error, bone drift, joint speed (`native/eo-agents/src/npc_live_motion.rs`)
- **Pedestrian step**: follow, pass, squeeze, cross (`native/eo-sim/src/pedestrians.rs`)
- **Activities and places**: hours, roles, visits, groups (`native/eo-sim/src/pedestrians.rs`)
- **Walk barriers and detours**: swept clip and visibility graph (`native/eo-sim/src/navigation.rs`)
- **Reaction choice**: softmax with peer penalty (`native/eo-sim/src/behavior.rs`)
- **Crowd bubble**: spawn and retire round the viewer (`native/eo-sim/src/region.rs`)
- **GPU tier assignment**: radius and cap per tier, shadow floors (`native/eo-render/src/agents_cull.wgsl`)

## What we took from it

### Advance the walk cycle by distance, with stride measured from the baked clip

Each walker has a phase from 0 to 1. Add distance actually moved divided by that body's stride. Do not add time times rate. Measure the stride offline, per body and per clip, as the travel of the planted foot over one cycle. A faster walker then steps faster and longer without skating. [`motion.rs:2075`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/motion.rs#L2075)

- Solves: Time-driven clips slide as soon as sim speed differs from capture speed.
- Check: Move a walker 10 m at several speeds. The count of cycles must equal 10 / stride within 0.03.

### Gate foot slide, ground error, bone length and joint speed on the final pose

Record where each ankle touched down. On every planted frame measure its horizontal drift from there. The author's limits are: slide at most 1.5 cm, sole to ground at most 1.5 cm, bone length change at most 1 mm, joint speed at most 900 deg/s, no knee hyperextension. Report the maximum and the 95th percentile. Measure after all smoothing and IK. [`npc_live_motion.rs:47`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_live_motion.rs#L47)

- Solves: It turns 'the walk looks right' into a test an agent can run on a recorded rollout.
- Check: Dump ankle world positions and contact flags per frame, run the script, then break the foot lock and see it fail.

### World-space foot lock: easy to leave, hard to enter

A foot enters stance when its lift in the clip is under 5.5 mm and leaves over 15 mm. Entering stores a world anchor. Force release if the anchor is 0.30 m from the animated foot (0.24 above 3.2 m/s, 0.18 on a sharp pivot) or farther from the hip than half the leg, both on the ground plane. After a forced release, wait for a real swing before locking again. On release the lock weight decays with tau 95 ms, at most 0.085 per frame. [`npc_live_motion.rs:3759`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_live_motion.rs#L3759)

- Solves: Without hysteresis and the latch the lock flickers, or it drags a leg behind the body.
- Check: Log stance changes per step: there must be one. Turn on the spot and stop sharply: no leg may stretch.

### A snap in position or heading drags the planted foot across the body

If the character root moves over 0.30 m in a frame, or yaw changes over 0.35 rad, drop both foot locks at once (weight 0). Do not blend them. A second case: both feet planted while turning twists both shoes, so release the foot with the larger drift and let it step. [`npc_live_motion.rs:3753`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_live_motion.rs#L3753)

- Solves: Sim corrections, teleports and fast turns keep the old anchor valid in code but wrong on screen.
- Check: Teleport a walking character 1 m and turn it 90 degrees in one frame. No leg may reach back to the old spot.

### Split a speed mismatch between play rate and stride length

With ratio = wanted speed / clip speed, clamped 0.62 to 1.55: play rate = ratio^0.42 clamped 0.78 to 1.26. The rest, ratio / play rate, clamped 0.78 to 1.24, scales the fore-and-aft foot travel. [`hero_locomotion.rs:977`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/hero_locomotion.rs#L977)

- Solves: Rate alone looks like fast-forward. Stride alone over-reaches the legs.
- Check: For ratios 0.7 to 1.4, rate times stride factor must equal the ratio while neither is clamped, and the foot-slide gate passes.

### Retarget BVH by aligning each bone's bind direction first

For each joint take the from-to rotation between the target's bind bone direction and the source's bind bone direction. Apply it on top of the source rotation. Feet stay identity. Scale hip travel by the leg length ratio, clamped (0.55 to 1.35 here). Put the floor at the 5th percentile of the sole, not the minimum. [`npc_gait.rs:835`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_gait.rs#L835)

- Solves: An A-pose target on T-pose capture puts the arms about 45 degrees off.
- Check: Retarget the source bind pose: every target bone must point as the source bone does. Check arms at rest against the thighs.

### Close a captured gait cycle exactly by spreading the seam error

Take the difference between the first and last frame of the cut cycle. Add it to every frame with weight c(u) = 0.5 - u, u from 0 to 1. Positions get a weighted vector, rotations a fractional power of the error quaternion. Then resample so phase 0 and 0.5 are the two touchdowns. The jump in speed at the seam stays, so choose cycles whose ends move alike. [`npc_gait.rs:596`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_gait.rs#L596)

- Solves: Both ends meet without a cross-fade that softens the foot plant.
- Check: Frame at u=0 equals frame at u=1 to float precision. Phase 0.5 is the right touchdown in every clip.

### Score every candidate cycle in a mocap take and refuse bad ones

Find touchdowns, then score each cycle by cost: distance from the ideal speed (x5), outside the speed band (x28), speed variance (x3), left/right asymmetry (x45, refuse over 0.12), turning, and pose plus velocity seam error. Walks refuse a flight share over 0.08, which keeps jogging out of walk sets. Turn limit 26 degrees for walks, 42 for runs. [`npc_gait.rs:405`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/npc_gait.rs#L405)

- Solves: Picking cycles by eye from long takes is slow and lets turns, limps and jog steps into a walk loop.
- Check: Print the chosen cycle's terms. Plot speed and left/right phase for each archetype.

### Inertialization: keep the difference and let a critically damped spring kill it

On a clip switch do not cross-fade. Store per joint the offset and its velocity, parent-relative, and decay them with y = 4 ln2 / halflife (twice the usual critically damped rate, so half is gone in about 0.6 of the named time). Play only the new clip plus the offset. Halflife 68 ms for stops, pivots and starts, 115 ms in cruise, 145 ms to idle. Clamp offset velocity to 12 rad/s. [`hero_locomotion.rs:105`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/hero_locomotion.rs#L105)

- Solves: One clip is sampled, feet keep the new clip's contacts, and there is no half-blend pose.
- Check: Force a switch mid-stride and plot a joint angle: no jump and no overshoot; offset under 10 percent after about 3 halflives (computed for a zero start velocity).

### Soft knee: compress the reach near full extension

Before two-bone IK, pass the hip-to-ankle distance through a curve. Below 0.976 of leg length it is unchanged. Above, it approaches 0.994 along tanh and never reaches 1. Keep IK on both legs always and drive it by lock weight, so it never switches on or off. [`hero_locomotion.rs:210`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/hero_locomotion.rs#L210)

- Solves: Plain two-bone IK pops the knee straight at full reach.
- Check: Sweep the target past leg length and plot knee angle per frame: it must stay smooth and never reach 180.

### Stopping: finish the step, do not freeze mid-stride

When the wanted speed falls under 0.12 and shown speed under 0.65, keep advancing the phase to the next passing position (0.25 or 0.75) at 0.85 cycles/s or more, then go to idle. Ease shown speed with rise 0.11 s and fall 0.22 s. [`locomotion.rs:31`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/locomotion.rs#L31)

- Solves: A clip frozen at stop leaves a foot in the air or legs split.
- Check: Stop a walker at random phases: it must end with feet passing, never in a split.

### Turning in place needs steps driven by yaw

Under 0.28 m/s and above a yaw rate of 0.70 rad/s, drive the phase with a stand-in speed of yaw rate x 0.22 m per radian, capped at 0.55 m/s. The feet then step round instead of turning like a turntable. [`locomotion.rs:33`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/locomotion.rs#L33)

- Solves: Distance-driven gait gives no steps when the body only rotates.
- Check: Rotate an idle walker 180 degrees and watch the feet lift.

### Feeding the gait with real displacement needs a cap and a teleport rule

Advance the phase with the distance really moved, capped at (1.35 x speed + 0.25) x dt, and ignore moves of 3 m or more. Otherwise a correction or teleport spins the legs. [`locomotion.rs:205`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/locomotion.rs#L205)

- Solves: Network or physics corrections look like sprinting to a distance odometer.
- Check: Move a walker 2 m in one tick and check the phase changes by less than a step.

### Forecast the end of single support on turns

While turning (yaw rate 0.8 rad/s or more, speed 0.42 to 2.6 m/s; experimental sandbox code), predict up to 0.18 s ahead where the hip will be and find by bisection (7 steps) when the planted foot passes 0.46 of leg length. Start the next foot's descent early. The forecast is never used as an anchor. [`forecast.rs:89`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/sandbox/resident-life/source/native/eo-agents/src/npc_live_motion/forecast.rs#L89)

- Solves: Reactive release on reach happens too late and leaves a frame with no support.
- Check: Walk a tight arc and count frames with neither foot in contact.

### Motion matching database: bucket by regime, hysteresis on regimes, bias to stay

Features are trajectory points at +0.2, +0.4, +0.6 s and -0.2 s plus feet and hip terms, z-scored with a floor of 0.05 on the deviation, then weighted. Search only the current regime's bucket (walk to jog at 2.38 m/s, back at 2.05). Over 4000 frames search every second frame, then plus or minus 2. Switch only if the new cost is under 0.74 of staying, checked every 85 ms. [`hero_locomotion.rs:1736`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/hero_locomotion.rs#L1736)

- Solves: Buckets stop jog frames leaking into walks; the stay bias stops flicker.
- Check: Log switches per second in steady walking: it should be near zero.

### Smooth the root, keep the pelvis sway

From captured hips make a virtual root by Gaussian smoothing of the ground position (sigma 5.5 frames at 60 fps) and yaw (4.5). The difference between hips and root stays in the pose. [`cmu_retarget.rs:1008`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/cmu_retarget.rs#L1008)

- Solves: Using hips as root makes the character weave; a straight line removes the sway.
- Check: Plot root and hips for a straight walk: root nearly straight, hips oscillate once per cycle.

### Pass oncoming walkers by giving both a lateral target before they meet

For same direction, queue behind with a following gap. For opposite directions, give each a target lane round the midpoint, separated by body width + 0.10 m, side chosen by walking direction. When crowded, score 17 lateral slots: 2.2 x clear distance ahead, minus side and crossing penalties, plus 0.34 for keeping right, minus cost of moving. [`pedestrians.rs:988`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/pedestrians.rs#L988)

- Solves: Cheaper and steadier than general avoidance on a narrow pavement.
- Check: Spawn two opposing streams on a 2 m pavement: no overlaps and no side-to-side dancing.

### Narrow pavements deadlock without an escape ladder

Count blocked time while speed is under 0.2 of nominal. After 1.2 s let the walker shrink its width, up to 34 percent over 3 s. After 3.8 s let it creep, but never through the player. Groups drop to single file. [`pedestrians.rs:941`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/pedestrians.rs#L941)

- Solves: Two groups on a narrow pavement stand forever.
- Check: Run a long soak and log the longest blocked time per walker.

### Step far walkers every other tick and give them the time they missed

Walkers beyond 60 m from the nearest viewer step every Nth tick (every second here) with the skipped time added, and return to full rate inside 55 m. Spread them over ticks by index parity. [`pedestrians.rs:1143`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/pedestrians.rs#L1143)

- Solves: Halves far simulation cost with no speed change and no flapping at the edge.
- Check: Compare far walker positions after 60 s with LOD off and on.

### Character LOD by distance with a count cap per tier

On the GPU, histogram people by distance, then walk the bins near to far and move each tier's edge in where its cap fills. Four tiers: hero within 6 m, skinned, instanced, far, each with a cap. Shadow casters use a coarser floor per cascade (people: mid tier in cascade 0, far tier after). A distant body that no tier admits casts nothing. [`agents.rs:1883`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/agents.rs#L1883)

- Solves: Distance rings alone have no cost ceiling in a dense crowd.
- Check: Put 500 people in one square: triangles drawn must stop rising at the caps.

### Damp reaction copying so a crowd does not act as one

Each person picks a reaction by softmax over utilities with temperature 0.36 - 0.20 x stress, sampled from a keyed random. Each nearby person already doing that reaction lowers its utility by 0.46 (0.62 across the street), up to 4 people. [`behavior.rs:827`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/behavior.rs#L827)

- Solves: Without a penalty everyone films, stares or flees together.
- Check: Fire one event in front of 30 people and count each reaction: no single one should take most of them.

### Ambient activities must depend on the place in front of the walker

Give each walkway a role (platform, market counter, gallery and so on) with its own shares. Draw activities by hour. Allow window browsing only where a shop window really is. [`pedestrians.rs:638`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/pedestrians.rs#L638)

- Solves: Random idles make people stare at blank walls.
- Check: For every browsing walker, cast along its gaze and require a window hit.

### Test the whole swept step against walls, not just its end points

Grow each barrier polygon by the body radius and clip the whole movement segment against its half planes. For detours run a visibility graph over expanded corners within 6 m, with each corner offset by (radius + 0.08) / (1 + dot of the two normals). [`navigation.rs:76`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/navigation.rs#L76)

- Solves: Both feet can be clear while the step cuts through a corner.
- Check: Step diagonally across a box corner with both ends outside: it must report a hit.

### Spawn admission by visibility

Behind an occluder people may appear from 24 m, outside a 68 degree half-angle view cone from 36 m, inside it only from 115 m (132 m while still preferring hidden spots). Keep-radius removal skips walkers on a crossing. A focus jump larger than the radius clears and reseeds the crowd. The plainer path (rich life off) instead uses the bubble's own guard distances and a 60 degree half-angle, so say which path a number comes from. [`region.rs:871`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-sim/src/region.rs#L871)

- Solves: Confirms the kit's numbers, and adds the teleport and crossing rules.
- Check: Log every spawn with distance, angle and occlusion and assert the rule.

### Cadence and stride from speed and leg length

Steps per second = (1.02 + 0.62 x v) x (reference leg / leg), clamped 0.70 to 3.20. Stride per full cycle = 2v / cadence, at most 3 legs. Leg = 0.526 x height. At 1.4 m/s: 1.89 steps/s and 1.48 m. [`gait.rs:15`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/gait.rs#L15)

- Solves: A good default when no clip has been measured.
- Check: A unit test with those values.

### Slope pace

Walking speed multiplier: 1 / (1 + 1.80 x (grade - 0.04)) uphill over 4 percent, floor 0.55; 1 / (1 + 0.65 x (-grade - 0.06)) downhill, floor 0.78. Uphill and downhill walk styles from 8 percent. [`corridor_life.rs:91`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-agents/src/corridor_life.rs#L91)

- Solves: Flat speed on a steep street looks mechanical.
- Check: Sample grade 0.18: factor about 0.80.

## What nobody has read

- eo-sim world_mind*, network.rs, most of life/, social.rs beyond its header: language-model planning, roads and dialogue; budget
- eo-agents library.rs baking, hero/MetaHuman, morphs, face: asset cooking and Unreal-derived parts; out of packet
- most of sandbox/resident-life (chair exit, toe and start transfer): experimental variants
- vehicles and creatures: excluded by packet
