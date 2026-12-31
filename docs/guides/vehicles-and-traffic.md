# Cars that drive, crash and fill a street

**How far to trust it.** We built and ran none of this. Almost everything is **read** in the code and documents of one game,
[Earth Online](https://github.com/duolahypercho/earthonline) (Rust, with the Rapier physics library). Its numbers are its choices,
not laws. Take the ideas and write your own code.

| Mark | Meaning |
|---|---|
| **Read** | seen in the source. Not tried. A line with no mark is read |
| **Reported** | its author says it measured it |
| **Computed** | our own arithmetic on the formulas. It checks the maths, not a car |
| **Idea** | ours, not tried |

Paint is in [car paint](car-paint-and-sun-shadows.md).

## Decide first

- Do cars only bump, take dents, or is the crash the game? That fixes the damage method ([table](ground-and-wear.md)).
- Is there a real car to match? Without one, tuning by feel drifts.
- Replays or online play? Design determinism in from the start (step 5).
- How many cars move, and how many are heard? Simple rules for traffic, a voice cap for sound.

**When time is short:** tyres, steering limit, kerb fix, camera follow. Then traffic as boxes. Dents and synthesis last.

## Order of work

### 1. Car data and targets

- Store each parameter with unit, bounds and source, or the word `estimate`.
- Make the loader fail on a parameter that nothing reads.
- Write down the road test targets now (step 10). Keys and pad need the steering limit (step 3).

### 2. Tyres

One slip state per wheel. Enough for stable handling without a full tyre curve fit:

```
grip_factor = clamp(1 - s * (load / rest_load - 1), 0.5, 1.2)     # s: load sensitivity, your choice
F_side      = grip_y * tanh(C * |slip_angle| / mu)                # sign against the slip
scale       = max(hypot(Fx / gx, Fy / gy), 1);  Fx, Fy = Fx / scale, Fy / scale
```

| Symbol | Meaning |
|---|---|
| `load`, `rest_load` | weight on the wheel now and at rest, N |
| `grip_y`; `gx`, `gy` | largest side force, N; largest force along and across the wheel, N |
| `C` | 14.5 front, 16.5 rear. The stiffer rear keeps the car stable |
| `slip_angle`, `mu` | radians (our reading); friction coefficient |

- Past 9 to 30 degrees of slip, side grip fades with `smoothstep` to 0.8.
- A brake may stop a wheel but never reverse it.

### 3. Steering

Limit the wheel angle by side acceleration, not by a hand drawn speed curve:

```
max_angle = atan(a_lat * wheelbase / v^2)     # radians; v in m/s; a_lat 7 m/s2, rising to 8 with speed
```

- Clamp it to the mechanical lock: at low speed the formula goes towards 90 degrees (ours).
- **Computed**, wheelbase 2.7 m: 15 degrees at 30 km/h, 1.6 degrees at 100 km/h.
- Keys ramp up in 0.1 s, release in 0.09 s, cross sides in 0.035 s.
- **Check:** full lock at 30 and 100 km/h gives about 0.7 to 0.8 g and no spin.

### 4. Suspension at kerbs

**Fails:** the car launches off kerbs and ramp edges. A wheel ray that hits a near vertical face gets a large kick. Rapier
multiplies the spring force by `1 / max(cos_tilt, 0.1)`, up to 10 times, and sets damper speed to zero below 0.1.

- Below `cos_tilt` 0.60, make the factor `cos_tilt / 0.6^2`. It meets `1 / cos_tilt` at 0.6 (computed).
- Add a bump stop from 0.65 of travel: spring times 1.8, damping 4.0, force capped at 2.5 times the largest suspension force.
- **Check:** take a 15 cm kerb at 30 km/h at a shallow angle. Vertical speed stays small.

### 5. Replays and online play

Never let a car body sleep (a sleep timer cannot be restored from a snapshot). Run tyre trigonometry in 64 bit, because
platform `atan2f` and `tanhf` can differ by a bit. Recompute mass properties right after inserting a body, or the wheel solve
divides by zero. Sum water drag over all wheels before applying it. **Check:** compare rounded body state at every fixed step.

### 6. Crashes

**One number for everything.** After each physics step, read the normal impulse of each contact pair and use the state before
the step:

```
E = P * u - k * P^2 / 2      # J lost. P: impulse, N s.  u: closing speed, m/s.  k: inverse effective mass, 1/kg
```

For one clean hit this is `(1 - e^2) * u^2 / (2 * k)`, `e` the bounce (computed). The author reports 0.92 to 0.99 of that at 4
to 50 km/h. Damage, sound and shake read this number, and driving does not change. Join the contacts of
one pair within 1 s, merge hits closer than 0.3 m weighted by energy, and cap the hits per car.

**Fails: leaning adds up to a crash.** A car pressed on a wall gives a little energy every step.

- Ignore steps that close slower than `2 * g * dt` (0.33 m/s at 60 Hz, computed).
- As bumper standards do, make a 2.5 mph (1.12 m/s) face hit and a 1.5 mph corner hit free.
- **Check:** hold the throttle against a wall for 30 s. The damage record stays empty.

**A crush zone for a rigid car.** Without one, a 40 km/h crash ends in one 60 Hz step, about 68 g (computed).

- In the hook where the solver lets you change contacts, let the two chassis overlap by a crush distance that grows with force.
- First a short elastic spring, then a straight line `F = A + B * x` fitted to crash tests, two cars in series. A 40 step
  bisection finds the crush of this step, so the energy taken matches the energy left. Collision shapes keep their form.
- Push at bumper height, 0.41 to 0.51 m.
- **Fails:** a square hit on a flat wall turns the car, because the solver keeps up to three corners and a centre point, and one
  side gets twice the force. Push only at the two ends of the contact strip. Turn solver warm start off while a crash runs.
- **Check:** physics crush near 0.27, 0.37 and 0.47 m at 40, 48 and 56 km/h; yaw rate near zero on a square hit at 50 km/h.

**The drawn dent** is apart from the physics. The cage recipe is in [wear and dents](ground-and-wear.md). Depth from energy,
with `A` (N/m) and `B` (N/m2) per metre of hit width `w`, scaled by the car's mass:

```
E_free = w * A^2 / (2 * B)                  # no lasting dent below this
e      = max(E_car - E_free, 0) / w         # J per metre
x      = 2 * e / (A + sqrt(A^2 + 2 * B * e))        # depth, m
fall   = (1 - (r / R)^2)^2                  # r: distance from the hit, R: radius of the dent
```

Two bodies share the energy in proportion to `1 / (w * B)`. The narrowest hit is 0.254 m, a pole.

**Fails: inner parts poke through the dent.** A triangle bends only at its corners.

- Split the triangles of caged bodies to 0.30 m or less.
- Move parts that lie 8 to 90 mm under the paint 1.25 times as far as the paint.
- Keep the 4 strongest of 8 cage weights, and push cage offsets clear of the wheels.
- **Check:** dent front, corner and side at 50 km/h and look for bumper beam, lamp housings or floor.

### 7. Skid marks and smoke

One threshold in watts per wheel, not a rule per event:

```
power = F * hypot(slip_speed_along, v * sin(slip_angle))     # F: friction force (load * friction), N; speeds in m/s
```

Marks fade in from 6 to 30 kW; smoke starts above 18 kW. Rings of 2,048 mark pieces and 256 puffs. A 0.6 g corner at 2 degrees
of slip stays under 3 kW. **Check:** an ordinary bend leaves nothing; a locked wheel leaves marks and smoke.

### 8. Glass

Some bodies model a pane as two faces. Then light passes twice and the cabin looks too dark: treat the face towards the eye as
the first surface and the other as the second.

Transmittance of a pane with angle:

```
F0    = ((n - 1) / (n + 1))^2
Ti    = min(T0 / (1 - F0)^2, 1)               # T0: transmittance head on, n: index, about 1.5
cos_t = sqrt(1 - (1 - nv^2) / n^2)            # nv: cosine of the view angle
F     = F0 + (1 - F0) * (1 - nv)^5
T     = (1 - F)^2 * Ti^(1 / cos_t)
```

For reflection use the exact Fresnel formula for both polarisations: at 60 degrees this short one is about a fifth low
(computed, n 1.5). **Check:** plot `T` against angle.

A feature that is off can still cost: reported, unused car shader arrays took about 10 ms per frame.

### 9. Traffic

Speeds, gaps, signals and spawning: [cities and streets](cities-and-streets.md). The control rule:

```
cap    = sqrt(2 * decel * distance)           # one for each reason to stop
target = min(wanted speed, all caps)          # then change speed by at most accel or decel times dt
```

The source's `decel`: 4.2 m/s2 behind a car (plus 0.4 m/s of creep) and for a crossing conflict; 5.2 for a box to keep
clear; 3.0 for people, stopping 1.6 m short. It uses full ABS, 9.0, only if a person is already inside the normal braking distance.

**Audit without graphics.** Run the real step at 60 Hz, save a top view replay of every 12th step, and flag any car that jumps
more than 1 m in a step. List roads with no lanes, one direction only, traffic against the one way tag, unreachable or dead end
lanes. **Check:** every map tile with a fixed seed; the list must not grow.

### 10. Road test

Automate 0 to 60 mph, 70 to 0 mph and a skid circle on flat ground, with the driver's mass. Compare with a published
test of the same model after each change, and fail outside 10 %.

## Camera behind the car

**Follow.** Solve a critically damped spring exactly, so frame rate cannot change it (standard solution):

```
k = exp(-omega * dt)                c = dx + omega * x        # x: offset from the goal, dx: its speed
x_new  = (x + c * dt) * k           dx_new = (dx - omega * c * dt) * k
```

When the goal moves, choose one of these before each step. They do not mix:

| You change | Goal at steady speed or turn rate `r` | Goal that accelerates at `a` |
|---|---|---|
| `x`, by minus what the goal moved | trails by `2 * r / omega` | trails more and more |
| `dx`, by minus the change of the goal's speed | no lag | trails by `a / omega^2` |

Both were computed at 30 and 144 fps. Pick `omega` from the lag you accept.
With `omega` 6 a step settles to 2 % in 0.97 s (computed). **Check:** one long step and many short ones give the same result.

**Boom.** Probe with 5 rays offset by the camera radius and one sphere sweep. Leaves and people shorten it less than walls. If
it gets too short, raise the angle in steps, then swing sideways, with a cost per radian and a preference for the last side. Do
not raise or swing when the player looks up and only the ground is hit. **Check:** a wall and a narrow alley; no flicker.

**Shake.** Keep `trauma` from 0 to 1, falling by 1.25 per second, and use `shake = trauma^2`. Largest yaw and pitch 2.5 degrees,
roll 3.5, noise at 14 Hz sampled from the clock. Crash trauma comes from speed change above `2 * g * dt` and is full at
40 km/h; for a passenger, a quarter. **Check:** the same trace at 30 and 144 fps; no offset after 0.8 s.
Take the offset off after drawing, before controls or ray casts read the camera ([game cameras](game-cameras.md)).

## Engine, road and crash sound

```
firing_hz = rpm / 60 * cylinders / 2          # four stroke engine
```

| Layer | Rule (`v` in m/s) |
|---|---|
| Engine | half orders with fixed hashed weights; jitter per firing of 1 ± (0.2 - 0.12 * load) |
| Limiter; turbo | chop at 14 Hz; whine at 1500 + 4300 * spool Hz |
| Wind; road | level 0.55 * (v/40)^2.2; level (v/30)^1.2 |
| Squeal | near 1130 Hz, attack 20 ms, release 90 ms |
| Traffic tyres | noise grows as (v/15)^1.6, above the engine on fast roads; wet roads open its low pass |

- **Voices:** only the nearest 14 cars. A new one must be within 110 m, an old one stays until 130 m. Fade in 0.4 s, out 0.5 s.
- One engine loop on two cars sounds hollow. Offset each loop by car and vary pitch by ±8 % (see [game audio](game-audio.md)).
- **Crash:** energy `J * v / 2` (impulse times closing speed); loudness `(E / E_full)^0.3`, gated by a smooth step of closing
  speed from 0.1 to 0.8 m/s; brightness edge `1200 + 4800 * (v / 14)^1.3` Hz. Layers: a 7 ms knock; 4 shell, 12 panel and
  6 glass resonances, each ±8 %; crunch noise with rare cracks five times as strong while the metal folds; glass 12 ms later,
  about 150 taps per second. Delay by distance / 343 s. At most 16 voices, 8 blows, 4 new per frame.
- **Check:** render a sweep and look for the peak at `firing_hz`. Render crashes at 5, 20 and 50 km/h: loudness and spectral
  centre must rise.

## Not done

No Unreal, Unity or Godot vehicle system was read: check what yours gives. Gears, parking and junction rules were not read.

[Sources, one by one](../sources/README.md)
