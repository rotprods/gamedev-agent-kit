# super3/photohuman

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

MIT, small dependency-free JS with measured numbers; adopt the evaluation and export methods, learn the rest.

| | |
|---|---|
| Repository | [super3/photohuman](https://github.com/super3/photohuman), commit `ad94dd9fba` |
| Licence | MIT (LICENSE); GNM and others Apache-2.0, see docs/CREDITS.md; licence notes must stay in exported files |
| Verdict | **adopt**: use it |
| Read | 4 %: 475 of 12121 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Face finder"]
  n1["729 point network"]
  n2["Camera and shape fit"]
  n3["Rest face"]
  n4["Segmenter"]
  n5["Skin bake"]
  n6["Skin tone"]
  n7["Folds"]
  n8["Look reader"]
  n9["Groom and sim"]
  n10["Acting"]
  n11["Voice and aligner"]
  n12["Lipsync"]
  n13["Face limits"]
  n14["Video capture"]
  n15["Material baker"]
  n16["Hair cards"]
  n17["GLB writer"]
  n18["Likeness score"]
  n19["Version compare"]
  n0 -->|feeds| n1
  n1 -->|feeds| n2
  n2 -->|feeds| n3
  n2 -->|feeds| n5
  n4 -->|feeds| n5
  n6 -->|configures| n5
  n5 -->|calls| n7
  n5 -->|feeds| n8
  n4 -->|feeds| n8
  n8 -->|configures| n9
  n11 -->|feeds| n12
  n12 -->|feeds| n10
  n14 -->|feeds| n10
  n10 -->|calls| n13
  n3 -->|feeds| n17
  n15 -->|feeds| n17
  n9 -->|feeds| n16
  n16 -->|feeds| n17
  n2 -->|feeds| n18
  n18 -->|feeds| n19
```

- **Face finder**: boxes and size order (`src/photo/detect.js`)
- **729 point network**: dense GNM points with sigma (`src/photo/glr.js`)
- **Camera and shape fit**: LM over identity, expression, pose, lens (`src/photo/fit.js`)
- **Rest face**: turns photo head into neutral person (`src/photo/fit.js`)
- **Segmenter**: hair, face, worn things masks (`src/photo/segment.js`)
- **Skin bake**: samples photo in UV, removes light (`src/photo/texture.js`)
- **Skin tone**: albedo level and lamp colour from clues (`src/photo/tone.js`)
- **Folds**: shape from shading (`src/photo/folds.js`)
- **Look reader**: hair style, colour, beard, glasses (`src/photo/look.js`)
- **Groom and sim**: strands and guides (`src/hair/groom.js`)
- **Acting**: layers of face and body motion (`src/acting/acting.js`)
- **Voice and aligner**: TTS and sound times (`src/acting/voice.core.js`)
- **Lipsync**: sounds to mouth channels (`src/acting/lipsync.js`)
- **Face limits**: lips and lids never cross (`src/acting/face.js`)
- **Video capture**: tracker shapes to rig (`src/acting/video.js`)
- **Material baker**: shaders to textures (`src/export/bake.js`)
- **Hair cards**: strands to strips and scalp paint (`src/export/cards.js`)
- **GLB writer**: rig, T-pose, morphs, file (`src/export/model.js`)
- **Likeness score**: photo against render (`src/photo/likeness.js`)
- **Version compare**: paired change against chance (`tools/evaluate/compare.mjs`)

## What we took from it

### A score scale with two fixed points and stranger controls

Score a made head against its photo on a scale: 100 % = a second photo from the same occasion, 0 % = the average other person. Weights: face match 43, shape 11 (0.6 mm to 2.57 mm), eyes/brows/nose/mouth 16 (0.5 to 2.2 mm), hair outline 15 (0.05 to 0.23), hair colour 7 (Lab 4 to 40), lines 8 (0.9 to 0.29). Test it with wrong people: a stranger got 6 %, a stranger with the right hair, beard and glasses 22 % (max 41), the right person 46 to 78 %. Fix weights before the first run and never move them. [`LIKENESS.md:102`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/docs/LIKENESS.md#L102)

- Solves: A raw similarity number says nothing without the floor and the ceiling.
- Check: Draw controls (other person, other person with the right hair, average head) and confirm the right one wins every pair.

### Face recognition networks cannot judge likeness of a model alone

Faces made 12 or 25 % wider, bigger nose, smaller eyes, green or much lighter or darker skin and strong blur still scored 99 to 100 % on three face networks. They are built to ignore such differences. Use three networks plus measured parts (point distances in mm, hair outline, colour, line position). [`LIKENESS.md:43`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/docs/LIKENESS.md#L43)

- Solves: An agent that tunes a head against a recogniser will accept a wrong shape.
- Check: Widen your render 12 % and confirm your score drops by about a third in the shape part.

### Compare two versions against measured chance

Re-run the same photo as a smaller, cut, re-saved JPEG copy: likeness moves by 3.1 points (shape 6, hair outline 13). One photo counts as changed only if the move is over twice that; an average counts only when the 95 % paired t interval excludes zero. Refuse to compare results made with another ruler, light or settings. With nine sub-lines about one comparison in four shows a false change. [`compare.mjs:10`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/tools/evaluate/compare.mjs#L10)

- Solves: Agents report noise as progress.
- Check: Run the same version twice on copied photos; the verdict must be 'no difference'.

### Fit the lighting, do not blur it away

To get skin colour from one photo, solve non-negative least squares for light from about 40 hemisphere directions (each with the head's own shadow map, 256 px) plus an even sky, then test one sharp lamp among the 5 strongest directions and refine it at 0.2 and 0.09 offsets; keep it only if error drops by 0.008. Down-weight outliers with 1/(1+(e/0.45)^2), later 0.28, on e = ln(model/photo). Divide the photo by the solved irradiance. [`texture.js:144`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/texture.js#L144)

- Solves: Blur-based delighting keeps cast shadows or erases features.
- Check: Render the result under a new lamp; no shadow from the photo remains. Compare both halves of the face.

### One front view cannot check depth; the score hides it

A head squeezed to half its depth lost only about 7 points of the 100-point score. Skin tone is also not judged, because skin and light cannot be told apart in one photo. Render the side view beside the score and look at it. [`LIKENESS.md:15`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/docs/LIKENESS.md#L15)

- Solves: A high number is taken as proof of a good head.
- Check: Scale depth to 50 % and compare the score.

### Weigh light-fit errors by expected brightness, not photo brightness

If each pixel's error is divided by the photo's own brightness, beards, brows and eye sockets (a few percent as bright as skin) dominate and the whole light shrinks to a quarter; skin then turns to wax. Seen on 7 of 13 photos. Weight by the average of expected and seen brightness squared, with expected taken from the previous pass. [`texture.js:147`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/texture.js#L147)

- Solves: Silent failure of inverse lighting on bearded faces.
- Check: Fit on a bearded portrait and check the solved light against a clean cheek.

### How light the skin is: weigh several weak clues

A photo gives only skin times light. Score 61 albedo levels (0.03 to 0.6) with independent clues: camera exposure habit (dark faces got more light), lip redness against skin (dark skin lips are no redder), shine strength, eye whites against the light just below each eye, teeth. Each uses a robust cost 1.5*ln(1+z^2/3). Mean error on known skin was a factor 1.25 to 1.5; brown skin in bright flat light still comes out up to a third too light. [`tone.js:77`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/tone.js#L77)

- Solves: Avoids the usual bias of making dark skin light without guessing origin.
- Check: Test on rendered faces of known albedo from 0.05 to 0.4 and on copies at half and 1.7 times exposure.

### Read folds from shading and give them back as shape

After the light is solved, brightness the smooth head cannot explain becomes height: solve z (steepness) with 8 conjugate gradient rounds, prior 0.05, valley term 0.5, over octave blur bands 0.8 to 51 texels. Broad forms move head vertices; the rest goes to the relief map. Keep a line only if it is dark along about 1 cm with brighter skin both sides (median of 7 samples), so moles do not count. [`folds.js:18`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/folds.js#L18)

- Solves: Removing all shading as light makes old people look young.
- Check: Render an old face under a side lamp; creases shade from the right side.

### Camera and shape fit: priors and robust weights

Levenberg-Marquardt over identity, expression, head and eye rotation, place, focal length and optical centre (photos are cropped), with 729 points. Focal starts at 1.35 x the long side with sigma 0.25 in ln (0.05 if EXIF gives it); centre sigma 0.2. Point sigma is multiplied by 2.4; jaw, cheek outline and irises count double, neck points up to 20 times less. Rigid pose only for 5 steps, 24 max, robust weight 1/(1+r^2/9). [`fit.js:41`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/fit.js#L41)

- Solves: Unconstrained fits trade lens for depth and take the average face.
- Check: Fit renders with known shape and report mm error.

### Tie the eyes' rotation or wide-set eyes come out too close

Eye spacing and gaze trade off: 1 degree of outward turn moves an iris 0.23 mm. A free solver put 2 degrees into gaze, and the eyes then stood 1 % too close once the person looked at the viewer. Add a tight prior (sigma 0.015 rad sideways) on how differently the eyes turn, centred on what a person looking near the camera does. [`PHOTO.md:67`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/docs/PHOTO.md#L67)

- Solves: Subtle identity error that no landmark residual shows.
- Check: Re-pose the fitted head to look at the camera and measure pupil distance.

### Make the rest face from the fit, not from identity alone

Do not export identity only or the photo's expression. Keep a mild closed-mouth expression (kept up to a solver size 0.8, half of the excess, cap 1.4), close lips along the seam, reopen lids narrowed by smile, sun or looking down, and undo lowered brows (factor 1.25 of the squint). Scale identity 1.06 to undo the pull towards the average face. [`fit.js:112`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/fit.js#L112)

- Solves: A neutral head that keeps sun squint or frown looks angry.
- Check: View the rest face without texture; it must show no mood.

### Hair cards from strands: budgets and placement

Head hair strips share 64,000 vertices, beard 18,000, hairline and parting single hairs 26,000, brows 6,400, lashes 3,600. Hair shorter than 3.5 cm stays single hairs (a short strip looks like a leaf). No strip starts in the outermost millimetres of the hair; strips there are narrowed up to 75 %, and strips that run unlike their neighbours up to 80 %. Width 1.6 to 11 mm from root spacing. Alpha mask cutoff 0.35, one 1024 sheet of 16 columns. [`cards.js:10`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/cards.js#L10)

- Solves: Gives working numbers for converting a groom to game cards.
- Check: Look at the forehead hairline and count triangles; no board-like strips stick out.

### Hair card normals and both faces

Give each strip normals that point away from the head centre, tilted against the strand direction (factor 0.8, 0.35 for short, 0.25 for curls) and 0.28 across the width. Build both triangle windings with the same normals, so no engine shades the back black and no double-sided flag is needed. [`cards.js:113`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/cards.js#L113)

- Solves: Flat card normals make hair look like paper.
- Check: Orbit under one lamp; no card goes black from behind.

### Paint every hair onto the scalp texture too

Draw each strand (up to 14 mm, or until 3 mm above the skin) as a line in the skin colour map and set roughness there high, including hairs dropped from the cards. Near UV seams draw the line twice, once across the cut. [`cards.js:37`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/cards.js#L37)

- Solves: Thinned card sets show bare shiny scalp.
- Check: Hide the hair mesh; the head still reads as covered.

### Export to T-pose by solving the inverse of skinning

When the body is modelled with arms down, move every vertex so that the new T-pose skeleton brings it back exactly to the modelled shape: invert the blended bone matrix per vertex. Under the arm use the direct transform instead (the exact inverse balloons the cloth), relax it 4 rounds, then fix normals and morph deltas with the same matrices. [`stance.js:49`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/stance.js#L49)

- Solves: Retargeting tools expect T-pose; repositioning naively breaks shoulders.
- Check: Lower the arms in the engine and compare with the original mesh.

### Lipsync by dominance blending, then force closures

Each sound pulls 10 mouth channels to its shape with a weight falling off as exp(-1.5*d^1.35) outside a plateau; lead 45 to 115 ms (pucker 115), lag 50 to 75 ms. Divide by total weight + 0.06 at 100 Hz. Afterwards force lip seal for p, b, m (60 ms attack) and the lip-on-teeth shape for f, v, then damp conflicting channels. Show the picture 35 ms ahead of the audio clock. [`lipsync.js:22`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/lipsync.js#L22)

- Solves: Plain viseme blending leaves lips open on p and b.
- Check: Say 'Bob puts five pens' and step frames: lips meet every time.

### A last pass that stops face shapes from breaking

After all layers are summed: soft-limit each weight above 0.95; a pucker reduces smile and stretch by up to 75 %; lip press is zero with an open jaw; cap widening plus jaw at 1.2; then solve the exact eye closing weight from the measured lid gap, and push lips_toward back where measured lip vertices overlap. Measure gaps on the real mesh per person, not from nominal values. [`face.js:69`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/face.js#L69)

- Solves: Layered blink, speech and emotion drive lids and lips through each other.
- Check: Force all layers to maximum and check lip and lid gaps never go negative.

### Test-time looks: average three landmark passes and use their disagreement

Run the landmark network on the settled crop, mirrored, and from 15 % further away. Average the points; add the spread between passes to each point's sigma, so unstable points weigh less in the solver. [`fit.js:153`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/fit.js#L153)

- Solves: Cuts detector noise without a better model.
- Check: Compare fit variance with one pass and with three.

### ARKit names: eyeLookIn and Out cross per side

eyeLookInLeft is the left eye looking to its right, eyeLookInRight is the right eye looking left; Out is the reverse. eyeLook shapes move only lids here, so face capture must also turn the eye joints (full at 25 up, 30 down, 34 degrees sideways). Store these notes and the parts of each merged shape in the GLB extras. [`rig.js:6`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/rig.js#L6)

- Solves: Mapped wrongly, the eyes' lids move cross-eyed.
- Check: Drive eyeLookInLeft alone and watch which lid moves.

### Sparse morph targets with a shared zero block

Store each blendshape as glTF sparse accessors with only vertices that move more than 2.5e-5 m (5e-4 for hair, 1e-4 without normals). Give all sparse accessors one real zero bufferView, because some readers cannot open a sparse accessor without base data. [`glb.js:19`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/glb.js#L19)

- Solves: 52 shapes on a full head make files huge; bare sparse breaks importers.
- Check: Open in Blender, Godot and three.js; compare file size with dense.

### Bake procedural materials by drawing them in UV space

Run the same surface shader flattened on its UVs under even white light (all SH in band 0) to get colour, tangent normal and occlusion-roughness. Then fill empty texels with a mip pyramid down and back up, so seams and mips pick up no background. Paint the mouth at jaw_drop 0.6 and smile 0.5, or other engines light it as if lips were not there. Look at eyes from the front, so the iris behind the cornea lands on the surface. [`model.js:60`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/model.js#L60)

- Solves: Custom shaders are lost in GLB.
- Check: Import into an empty project and compare under neutral light.

### Acting as ordered layers with fixed priorities

Order each frame: feeling (critically damped springs), laughter, speech, idle life, requested gestures, video capture (crossfade), direct muscle sliders, body joints, then eyes solved in the head frame, blink, and the clamp pass last. Speech reduces feeling shapes by a per-shape keep factor. Turn split: neck 0.42, head 0.58 of the nod. [`acting.js:127`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/acting.js#L127)

- Solves: Without an order, sources fight and eyes drift off the target.
- Check: Turn the body while talking; gaze stays on the camera.

### Face capture: learn each signal's resting level

MediaPipe blendshapes read above zero on many calm faces. Track a low level per shape (rise 9 s, fall 0.7 s, 0.15 s during the first 25 frames), subtract 50 to 90 % of it, apply gain and dead zone, then a one-euro filter (cut 2.2, beta 5). Freeze gaze during blinks, because the tracker reports looking down while lids close. [`video.js:12`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/video.js#L12)

- Solves: Raw capture makes neutral faces frown or smirk.
- Check: Feed a neutral video; weights stay near zero.

### Forced alignment for lips when TTS gives only word times

A small aligner: 13 cepstra plus deltas at 100 Hz, one diagonal Gaussian per third of a sound, Viterbi, each sound limited to its word's time widened by 240 ms before and 170 ms after. Fallback: no windows, then even spacing. [`voice.core.js:8`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/voice.core.js#L8)

- Solves: Lip closures need frame timing; TTS word starts are good to about 65 ms.
- Check: Compare closure times with the waveform bursts.

### Consent built into the tool and the file

Show 'Use a photo of yourself, or of an adult who said yes' by the button; never guess age, sex or origin (ask the user for the body type); photo people always keep a top and trousers; tattoos never on their face; saved pictures carry a 'render' note; the GLB carries a consent sentence in asset.extras; face network vectors stay in memory and are never written. [`model.js:145`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/model.js#L145)

- Solves: Turns a consent rule into checks a script can run.
- Check: Export a photo person and grep the GLB JSON for the consent field.

### Idle gaze and blink numbers, a second source

Blink: close 75 ms, hold 30 ms, open 235 ms (Gaussian ease); interval lognormal exp(1.2+0.5g) s clamped 1.3 to 9, 10 % doubles. Gaze on a viewer hops between their eyes and mouth; after 3.6 to 9.4 s it looks away 0.5 to 1.9 s by 7 to 21 degrees. Saccade 22 ms + 2.2 ms per degree, 45 ms reaction. [`idle.js:27`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/idle.js#L27)

- Solves: Differs from the kit's one source (7.4 s mean), so treat intervals as a range.
- Check: Log 100 blinks and glances.

### Hair guides on springs, sleeping when still

Simulate a few hundred guides, semi-implicit with stiffness falling from root (6.2 + 60 e^(-s/3.5cm) + 15 e^(-s/10cm)), gravity relative to the groom, length and head and shoulder distance fields, neighbour smoothing of 5 guides, substeps up to 9. Speed clamp 6 m/s. Stop stepping after 4 s with no motion. Points on shoulders follow the chest, not the head. [`sim.js:2`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/sim.js#L2)

- Solves: Cheap long hair that does not explode or swing through the face.
- Check: Turn head at 30 and 144 fps; hair ends in the same place.

## What nobody has read

- src/hair/groom.js, tied.js, hair.glsl.js, styles.js, hair.js, field.js: budget; strand growth and shading not studied
- src/photo/look.js, person.js, segment.js, detect.js, hairmatch.js, worn.js, src/readglasses.js, readearrings.js: budget; only their description in docs/PHOTO.md
- src/materials, src/core, src/cloth (except head of collider.js): budget; renderer and cloth not studied
- src/photo/texture.js lines 1-91 and 217-456; src/export/surface.js, hands.js, blender.js; src/acting/acting.js 1-89, body.js, motions.js, feelings.js, g2p.js: budget
- tools/evaluate/evaluate.mjs, capture.mjs, page.js, report.mjs; tools/people; tools/bake_*.py: budget; docs cover what they do
