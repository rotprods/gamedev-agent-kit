# Likeness and soft parts: a head that matches its photo and moves like flesh

For a head made from a picture, or one that must be wet, old, clothed or alive. Skin, eyes, lids, blink and speech are in
[a believable person](digital-people.md). Permission for a real face is in [game characters](game-characters.md), step 0.

**How far to trust it.** All of this was **read** in the source of two projects, not run by us:
[nobody](https://github.com/EddizEge/nobody) (one head, fitted largely to its own target pictures) and
[Photohuman](https://github.com/super3/photohuman) (a head and body from one photo). We read a small part of each. "Its author
reports" is their measurement. **Computed** is our arithmetic. **Idea** is untried. The numbers of steps 4 to 6 are tuned
to one head.

## Decide first

| Question | Then |
|---|---|
| Must it look like one person? | Build the score of step 1 before you tune anything |
| Is there only a front photo? | Depth is a guess: get a side photo |
| Water on the character? | Film and drops on the skin, a stain texture on cloth |

**Short of time:** steps 1 and 3, then the anti-puppet rules of step 6. Soft tissue and strands pay off only close up.

## 1. Does it look like the photo? Measure it

**Do not ask a face recognition network alone.** Its author reports faces 12 or 25 % wider, with a bigger nose, smaller eyes,
green or much lighter or darker skin, or strong blur, still at 99 to 100 % on three networks. They are built to ignore that.

Make a score with two fixed points. **0 %** = the average other person. **100 %** = for the face match, a second photo from the
same occasion; for the other parts, the best that careful measuring reached.
Set the weights before the first run and never move them.

| Part | Weight | At 0 % | At 100 % |
|---|---|---|---|
| Face match by three networks | 43 | this photo against other people, on average | SFace 0.75, AuraFace 0.72 (cosine), dlib 0.63 (1 - distance) |
| Shape, point distances (mm) | 11 | 2.57 | 0.6 |
| Eyes, brows, nose, mouth (mm) | 16 | 2.2 | 0.5 |
| Hair outline (mismatch) | 15 | 0.23 | 0.05 |
| Hair colour (Lab difference) | 7 | 40 | 4 |
| Lines of the face (match) | 8 | 0.29 | 0.9 |

```
part  = max((value - value_at_0) / (value_at_100 - value_at_0), -0.6)     our reading of the two ends
score = clamp(sum(weight × part), 0, 100)                                  weights add to 100
```

A part goes below 0 on purpose, down to -60 % in the source: what is plainly wrong must cost more than what is only not right. The lists of numbers that
face networks give are biometric data of a real person: ask before you make them, and do not publish them.

1. **Try wrong people.** Its author reports: a stranger 6 %, one with the right hair, beard and glasses 22 % (max 41), the
   right person 46 to 78 %. The right one must win every pair.
2. **Measure chance.** Run the same photo again as a smaller, cropped, re-saved JPEG. Its author reports moves of 3.1 points
   in the total, 6 in shape, 13 in hair outline.
3. **Compare two versions** with the same ruler, light and settings. One photo changed only if it moved more than twice the
   chance. An average changed only if the 95 % paired t interval excludes zero. With nine sub-scores, about one comparison
   in four shows some false change.
4. **Put a side view beside every score.** A head squeezed to half depth lost only about 7 points. Skin tone is not judged:
   one photo cannot separate skin from light.

Traps in the fit that the point error does not show:

- **Lens against depth.** Fit the focal length with a prior: 1.35 × the long side of the photo, sigma 0.25 in its logarithm,
  0.05 if the file records it. Fit the optical centre too (cropping).
- **Eyes too close.** 1° of outward gaze moves an iris 0.23 mm, so a free solver trades gaze for eye spacing. Hold the
  difference between the two eyes tightly (sigma 0.015 rad sideways). Check the pupil distance with eyes on the camera.
- **Angry rest face.** A squint or frown from the photo stays in. Close the lips, reopen narrowed lids, undo lowered brows,
  and view it without texture: no mood.

## 2. Skin colour from a photo

A photo holds skin times light. Blurring the light away keeps cast shadows or erases features. Fit the light instead.

1. Take about 40 directions over a hemisphere, each with the head's own shadow map (256 px), plus an even sky.
2. Solve non-negative least squares (no light can be negative). Try one sharp lamp among the 5 strongest directions; keep it
   only if the error drops by 0.008.
3. Down-weight outliers with `w = 1 / (1 + (e / 0.45)²)`, `e = ln(model / photo)`.
4. Divide the photo by the solved light.

- **Trap.** Dividing each pixel's error by the photo's own brightness lets beard, brows and eye sockets rule: the light
  shrinks to a quarter and skin turns to wax (its author: 7 of 13 photos). Weight by the average of expected and seen
  brightness squared, expected from the previous pass.
- **How light the skin is** stays open. Weigh weak clues: exposure habit of cameras, lip redness, shine, eye whites, teeth.
  Its author reports an error factor of 1.25 to 1.5, and brown skin in bright flat light up to a third too light.
- **Folds.** Shading that the smooth head cannot explain is relief: give it back as height, or old people look young.

Check: move the lamp. No shadow or blotch may move or stay behind.

## 3. Lights before materials

Materials tuned under guessed lights absorb the lighting error. Fit the lamps first: on points of target pictures, compute
what each of 400 directions gives (shadow and one bounce), then solve non-negative least squares for three lamps. Take the
main lamp's angle and width from the highlight in the eye. Its author reports the lightness error (RMS of L*) going from 8.1
to 6.3, and later from 5.7 to 4.7 with a second rim lamp.

## 4. Water and sweat on skin

Where sweat starts and how beads form: [a believable person](digital-people.md). This is the water after that.

**Wet skin is not flat and glossy.** A thin film follows the pores (relief 0.3 to 1.5 mm), so the highlight stays grainy. A
flat one looks like white jelly. The film bridges folds wider than 2 mm; about 0.2 mm lies flat in patches of 1 to 4 mm.
Face-on reflection of the film is 2 %. Keep most of the skin's own gloss. About 0.12 to 0.14 mm stays after water passes and
drains in seconds.

| Rule | Value |
|---|---|
| Film runs downhill | `u = g·h²·sin(a) / (3·nu)`: h thickness (m), g 9.81, nu 1e-6 m²/s, a slope from flat |
| Speed on a vertical | 33 mm/s at h = 0.1 mm, 130 at 0.2; times noise 0.35 to 1.65 |
| Water drop | cap with contact angle 65°, volume `1.136 × r³`; sweat beads are drawn flatter ([up close](people-up-close.md)) |
| Drop slides when | `weight × sin(a) > 0.072 × 2r × dcos` (N); wet tracks lower it, hair × `(1 + 1.6·hair)` |

`weight` is `1000 × 1.136 r³ × 9.81`, r in metres. `dcos` is the cosine of the receding contact angle minus that of the
advancing one; the source uses 0.25 times noise from 0.75 to 1.35, and less on wet tracks. With 0.25, a drop slides above
r = 1.8 mm on a vertical (computed).

- **Cheap running drops:** draw paths once in texture space. A drop stops every 8 to 23 mm for 0.18 to 0.93 s, grows while
  it waits, runs at 11 to 37 mm/s; at most 6 at once.
- **Visible sweat:** its author reports that 65,000 equal glands were invisible. Give a few glands 20 to 60 times the flow,
  spaced a few mm apart, so that over half the skin stays matt.
- Keep film in whole numbers. Check: film + drops + fallen + dried stays equal to what was poured.

**Wet cloth** (cotton jersey, water as a depth `s` in mm on a texture): it takes up 0.35, of which 0.28 never moves. Flow
rises as `(s - 0.28)^0.7`, a little more along the yarn than across. Excess drips. Dry at 4e-4 mm/s (about ten times real).
Collect drying until 0.002 mm, or a 16-bit texture rounds it away.

## 5. Soft tissue and cloth

**Tissue.** A tetrahedron (tet) mesh of 4 to 6 mm under the skin, solved on the GPU by moving one vertex at a time.

1. Build it from the surface: from each skin point drop a line inward to the depth of the tissue. Ear, lip, lid and nostril
   wing are tied to their own other side. Never link upper and lower lip, or the mouth sticks.
2. Make the skin springs stiffen: normal up to 15 % stretch, then `e^(14·(stretch - 1.15))`, at most `e^4`. Stiffness in
   N/m: forehead 110, chin 100, neck 80, cheek 60, lip 45, lid 26.
3. **Stop inversion.** `J` is tet volume over rest volume. A vertex step changes J linearly by `s`. If `s < 0`, `J > 0.1` and
   `J + s < 0.1`, take only the share `(0.1 - J) / s` of the step. A tet already below gets no limit, or it locks. Add
   stiffness under J = 0.4.
4. **Precompute expressions:** solve each muscle and jaw angle at load, add those fields by activation, and let the live
   solver (steps of 1/480 s) handle only the rest.
5. Reset runaway vertices, and test against a CPU copy. Check: push 30 mm into the cheek; all J stay above 0.

This mesh is too coarse to fold on a line. Add the fold beside the nose, crow's feet and under-eye rolls as height on the
drawn vertices, scaled by the muscle. Wrinkles come from the area ratio A (now / rest) of the skin:

```
detail = rest_detail × (1 + w × (7 × clamp(0.97 - A, 0, 0.3) - 1.6 × clamp(A - 1.03, 0, 0.35)))     w: 0 to 1
x_capped = L × (1 - e^(-x / L))        x: summed compression, L: limit per region, or black notches appear
```

**Cloth.** Drape once, offline, with gravity turned down, or it looks stretched. Add 5 % width and 2 % length so that folds
form, and use the draped shape as the rest shape. A shirt can collide with a map of the body's radius seen from the chest.
Check: 60 s without input, no vertex moves.

## 6. Age, and idle life that is not a puppet

**Age is shape and behaviour.** Keyed heads at 8, 24, 58 and 90; physics runs on one age, the drawn skin adds the rest.

| | 8 | 24 | 58 | 90 |
|---|---|---|---|---|
| Movement speed | 1.3 | 1.12 | 1 | 0.68 |
| Gaze dwell | 0.62 | 0.92 | 1 | 1.5 |
| Blink interval | 1 | 0.98 | 1 | 2.16 |
| Blink duration | 1 | 1 | 1 | 1.15 |

Teeth seen with relaxed lips (a 1978 dental study, as cited in the code): under 30, 3.4 mm of the upper and 0.5 mm of the
lower front teeth; at 50 to 59, 0.5 upper and 2.4 lower.

**Anti-puppet rules.** Run them as a last pass over every gesture.

- Each channel has a critically damped filter and a speed cap: muscles 32 rad/s and 6 units/s (about 60 ms lag), jaw 40
  rad/s and 260°/s, lids 60 rad/s. Vary each speed by 0.7 to 1.3. Step it as in
  [a believable person](digital-people.md), or it blows up at low frame rates.
- Changing expression, let go in order: eyes (0 s), brows (0.03), lips and cheeks (0.07), jaw (0.1), head last and slowest.
  A smile starts with the eyes and ends with them.
- **No part moves alone.** A moving mouth on a still head is a puppet. So is a lid lowered without the muscle round the eye.
- Cap what stacked idle actions take from the lid opening: 0.75 mm of about 9.6, blinks apart, or eyes slowly half shut.
- Close up, sway less: scale head drift by `0.35 + 0.65 × smoothstep(0.25, 1.0, distance in m)`.

## 7. Hair strands

For strands drawn by your own shader. For cards, see [game characters](game-characters.md).

- **Exact coverage of a thin line.** `d` = distance from pixel centre to the axis, `r` = half width, both in pixels,
  `(nx, ny)` = unit normal of the line. We checked this form against random sampling (computed).

```
c = max(|nx|, |ny|)     s = min(|nx|, |ny|)     q(u) = max(u, 0)²
F(x) = [q(x+(c+s)/2) - q(x+(c-s)/2) - q(x-(c-s)/2) + q(x-(c+s)/2)] / (2·c·s)
F(x) = clamp(x/c + 0.5, 0, 1)                       when s is almost 0
coverage = F(d + r) - F(d - r)
```

- **Thinning with distance.** Each strand has a rank from 0 to 1. With keep fraction f: full below f, gone above 1.6f,
  narrowing between. Widen the rest so that count × width stays the same; with a straight fade and f up to 0.625 the factor is
  `1 / (1.3·f)` (computed; the source fits a curve).
- Per pixel, keep the 3 nearest strands. Give the rest the **mean** brightness, not the third strand's, or hair looks beaded.
- Draw strands after temporal antialiasing and filter only what they added.
- Move a few hundred guides on springs, stiffer at the root. Check: turn the head at 30 and 144 fps; same end place.

[Sources, one by one](../sources/README.md)
