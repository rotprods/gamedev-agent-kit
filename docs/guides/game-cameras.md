# Game and cutscene cameras that an agent can test with numbers

Follow cameras, framing, cutscene routes and shake, with tests that need no eyes.

**How far to trust it.** Rules and numbers are **read** from source code, not run by us in a game. Those with no other source
named come from [ChiR24/Unreal_mcp](https://github.com/ChiR24/Unreal_mcp): its author's choices, written for Unreal.
**Computed** is our own calculation on made-up data, **idea** was never tried. Plant each fault and see it found.

## Decide first

| Question | Why |
|---|---|
| Gameplay or cutscene? | Gameplay needs a probe that plays. A cutscene can be planned whole |
| What must stay in view, and how large? | You score changes against it. The tuner asks for a player 0.3 of the frame high |
| Which geometry has no collision but is drawn? | A collision sweep passes straight through it |
| Held by a hand? | Only then add noise |

**When time is short:** do steps 1, 3 and 4.

## 1. Build the follow camera

Use what the kit has:

| Need | Where |
|---|---|
| Frame-rate independent follow, boom against walls | [vehicles: camera behind the car](vehicles-and-traffic.md) |
| Second mode for rooms | [rooms and interface](rooms-and-interface.md) |

- **Walls that are not there for physics.** Also measure the distance to the drawn meshes. Count "inside" only where the
  winding number (how far a mesh wraps a point, 0 outside, 1 inside) is above 0.75: beside a flat sheet it reads up to 0.5.
  Report unmeasured meshes. **Check:** put a wall with collision off on the path.
- **Flicker that is not the camera path.** With temporal anti-aliasing, depth, normals and stencil are drawn jittered. An
  Unreal post effect that reads them after the smoothing flickers at every edge: move it before (its input is then linear
  light). **Check:** hold the camera still and compare frames.
- **Keyed rotation.** `q` and `-q` are the same rotation. Before you key a quaternion, negate it if its dot product with the
  previous one is below 0, or the camera spins the long way between two frames
  ([blender-cinematic-loops](https://github.com/amirmushichge/blender-cinematic-loops), idea only: it states no licence).

## 2. Find the bad corners before anyone plays

Replay the boom with no game running:

1. Take reachable standing points (up to 400). At each, for every pitch and many yaws, sweep a sphere along the boom.
2. Count four faults: boom crushed below your minimum share of its length; head (0.8 of half height above the centre) hidden;
   camera sphere (radius half the near clip distance) inside geometry; boom length jumping more than your limit between
   neighbouring yaws.
3. **Check:** a start in a narrow alcove is reported with "crush" and "jump".

## 3. Drive it with a fixed script

Let the game settle for 1 s at 60 Hz, play these moves and record each step the camera that really draws:

| Move | Seconds |
|---|---|
| stand | 0.5 |
| forward | 1.5 |
| walk while turning at 180 deg/s | 1.0 |
| strafe, then back | 1 + 1 |
| pitch +60 deg/s, then -120, then +60 | 0.5 each |
| stand | 0.5 |

| Flag | When |
|---|---|
| Lost player | outside the middle 0.9 of the frame |
| Position pop | camera's move minus character's move (as vectors) is over 30 cm in one step |
| Turn pop | camera turns faster than 720 deg/s |
| Zoom pop | field of view changes over 2 deg in one step |
| Hidden | sight lines to centre and ±0.8 of half height all blocked for 0.2 s or more |
| Clipping | a sphere around the near clip plane overlaps what blocks the camera |

**Check:** two runs match. A pillar behind the start gives "hidden".

## 4. Measure jitter and pops

**Jitter in the path.** Take the third difference of the position, and of the angles (unwrap them first, so 359 to 0 is one
degree: idea):

```
d = p3 - 3*p2 + 3*p1 - p0        # p0..p3: four samples one step apart (cm, or degrees)
size = |d| / 8                   # the amplitude, if the path zig-zags every step
jitter: size > 0.5 cm (or 0.25 deg) three times in a row, each d pointing against the one before (dot product < 0)
```

For smooth motion `d` is near 0. One hard start or stop gives only two such values, so it is not flagged (computed: yes).
It sees only a zig-zag: a 1 cm wobble with a period of 4 steps gives size 0.25 and no alternation (computed).
**Check:** ±1 cm alternating noise is flagged.

**Pops in the picture.** [nanolize](https://github.com/NVlabs/nanolize) splits rendered frames into tiles and
compares each change with the tile's own spread over the shot (`z`, a standard score) and with the local running median of
changes. A level is one 8-bit step.

| Kind | Fires when |
|---|---|
| Pop, out and back in 1 or 2 frames | z ≥ 8, 4 times local, 2 levels, at least half comes back, 3 touching tiles |
| Step that stays | z ≥ 10, 6 times local, 4 levels |

It is motion, not a pop, if the pattern changes by more than half the level change, or the same change appears next door a
frame apart. The picture is cut into 48 tiles across (measured at 1920 px wide at most).

**Common causes of a pop when the camera turns or moves:**

- An Unreal GPU particle system keeps a fixed cull box of 2 m by default. The whole effect vanishes when that box leaves
  the view. Set the real bounds.
- Detail levels swap. In a cutscene, give each object one level for the whole take, chosen from the camera path
  (nanolize). **Check:** first, middle and last frame match a render without culling.

## 5. Tune by script

With step 3 as the test, tune the boom. Lower is better:

```
score = problems                          # count of faults; clipping, pop and lost player count 3 times
      + 0.25 * hidden_samples
      + 10 * sum over targets (1 - share of samples in which it is seen)
      + 20 * |ln(h / 0.3)|                # h: player height as a share of frame height

fitted arm = clamp(L + D * (h/0.3 - 1), 50, 3000)    # L: arm length, D: camera to player, both in cm
```

Each round try: collision on; the fitted arm; arm x1.25 and x0.8; pivot 40 cm higher; position lag on, off, twice as
fast; rotation lag on, off. Keep the best one only if the score drops. Three rounds. **Check:** from a 1500 cm arm with no
collision, the score falls and both faults go.

In Unreal, values set on the running arm vanish with Play. Write them to the Blueprint's component template (inherited arm:
an override in the child). Do not compile during Play. An arm made in C++ has no template. **Check:** restart and read it.

## 6. Frame two subjects

To keep A and B on two chosen screen points, compute the camera position. Nothing is smoothed.

```
ra = normalize(xa*tan(hfov/2), ya*tan(hfov/2)/aspect, -1)   # ray to A's screen point: right, up, back
rb = the same for B                                         # x, y run from -1 to 1; aspect = width/height
alpha = acos(ra · rb)             # radians
u = normalize(B - A)              D = |B - A|
side = normalize(u × world_up)    up = side × u            # for A left of B on screen
beta = s * (pi - alpha)           # s from 0.12 to 0.88: angle at A between the line AB and the camera
T = cos(beta)*u + sin(beta)*(cos(phi)*side + sin(phi)*up)   # phi from -25 to 80 degrees: how high
camera = A + T * D * sin(alpha + beta) / sin(alpha)
rotation = the one that turns ra, rb into the world directions to A and to B
```

Computed: both subjects land exactly on their points. Only one side of line AB gives an upright camera: flip `side` if A is
right of B. The rotation can still roll: with both points at one height, we got 0 degrees mid-range and
63 near one end. Reject roll above 5 degrees. `u` straight up or down breaks `side`.
**Check:** project A and B every frame.

## 7. A calm route for one long shot

Plan the whole shot as a shortest path through time (dynamic programming).

1. Every 0.25 s make a grid of the framing above: 13 values of `s` by 15 of `phi`.
2. A cell is out if it clips, leaves the frame, is too hidden or rolls over 5 degrees.
3. Cell cost and step cost:

```
cell = 4 * (distance from s = 0.5, phi = 12 deg)^2 + 6 * hidden_share + 0.5 * (1 - clearance_cm / 1000)
step = beta_rate^2 + phi_rate^2   # in rad/s, summed over both angles; each angle at most 30 deg/s (0.524 rad/s)
```

4. If a time layer has no usable cell, report that time. Never cut through a wall.

In "distance", `s` is taken as it is (a share) and `phi` is in radians. The source clamps clearance to 0 to 1000 cm. Computed:
one `phi` cell is 7.5 degrees, the most allowed in 0.25 s. A step of `s` moves `beta` further when `alpha` is under about 62
degrees, so a limit on `beta` in degrees would freeze `s`: use a finer grid. **Check:** a wall across the line gives an error
that names the time.

## 8. Lint the cuts

| Check | Rule |
|---|---|
| Jump cut (two cameras on one subject) | view angle changes under 30 degrees and shot size stays within 25 % |
| Shot size | `1 / (distance * tan(fov/2))` |
| Line of action crossed | the sign of the `z` of `cross(line, camera)` flips across the cut (`z` up) |
| Screen direction | subject velocity · camera right, judged only above 10 cm/s |

- A Sequencer playback range excludes its end. Read "the last frame" one display frame before the upper bound.
- Focus distance is depth along the view axis, `dot(point - eye, forward)`, not the straight distance. The second focuses
  behind an off-centre subject (blender-cinematic-loops).
- A looping shot: compare the change from last to first frame with the 5 changes on each side. Flag if it is over twice
  their largest (and over 1 grey level on a 96x96 copy). A change of 0 means a doubled frame (same source).
- Before building, render the shot list as named boxes and let someone new to the brief retell the film (nanolize).

## 9. Shake with limits

For hits and landings, use the trauma recipe in [vehicles](vehicles-and-traffic.md): it has a ceiling and dies out. Test any
shake with no game running: step it for 3 s on a zeroed view with a fixed seed.

| Must hold | Limit |
|---|---|
| It does something | moves over 0.05 degrees |
| It ends | finishes, and the last 0.1 s is at most half the peak |
| Strength setting works | at scale 0.25 the peak is 0.25 of full, within 2 % |

Remove the shake after drawing, before controls or ray casts read the camera, or orbit controls take over the shaken pose
and drift ([img2threejs](https://github.com/img2threejs/img2threejs)). Let "reduced motion" turn rotation and zoom
off. **Check:** after many hits, the camera matrix is unchanged.

## 10. A free or handheld camera that looks human

Keep the authored path and add noise: [camera shake that reads as a hand](walking-and-crowds.md) has the recipe and a test.
The kit also has `check_motion.py`,
[the script](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/make-a-game-person/scripts/check_motion.py):

```bash
python3 check_motion.py camera handheld.json   # {"fps": 30, "rotation": [[rx, ry, rz], ...]} and/or "position"
```

It needs NumPy, at least 10 fps and 5 s. Exit 0: nothing found, 1: fault, 2: cannot judge. Computed: a 3 Hz
sine and new random numbers each frame fail, four seeds of filtered noise pass. A straight move fails too ("does not
shake"), so do not run it on a follow camera. A pass does not make a shake good.

## Test without looking

| Question | Test |
|---|---|
| Does a shot see its subject? Is a picture difference real? | [prove that visual work is done](prove-visual-work.md) |
| Did my test input move the view? | [play a game with an agent](play-a-game-with-an-agent.md) |

**A three.js game you cannot change**: wrap `getUniformLocation`, remember the locations asked for as `viewMatrix`, and copy
what `uniformMatrix4fv` sends there ([Genex](https://github.com/genex-games/genex-desktop)). With `R` the upper 3x3 and `t`
the translation: position is `-transpose(R) * t`, forward is minus the third row of `R` (computed: both hold). Its authors
report that "take the most uploaded matrix" failed.

[Sources, one by one](../sources/README.md)
