# super3/photohuman

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

MIT, small dependency-free JS with measured numbers; adopt the evaluation and export methods, learn the rest.

| | |
|---|---|
| Repository | [super3/photohuman](https://github.com/super3/photohuman), commit `ad94dd9fba` |
| Licence | MIT (LICENSE); GNM and others Apache-2.0, see docs/CREDITS.md; licence notes must stay in exported files |
| Verdict | **adopt**: use it |
| Read | 8 %: 936 of 12121 KB of text, on 2026-12-31 |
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
  n20["Style search"]
  n21["Groomer"]
  n22["Strand pass"]
  n23["Ribbon draw"]
  n24["Cloth control"]
  n25["NeDO solver"]
  n26["Contact planes"]
  n27["Sim sheet"]
  n28["Surface reader"]
  n29["Blender extras"]
  n30["Hand finishing"]
  n31["Tied hair"]
  n32["Skin material"]
  n33["Capture"]
  n34["Evaluation run"]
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
  n8 -->|feeds| n20
  n20 -->|calls| n21
  n21 -->|feeds| n22
  n22 -->|feeds| n23
  n27 -->|configures| n25
  n24 -->|calls| n25
  n26 -->|feeds| n25
  n28 -->|feeds| n29
  n28 -->|feeds| n30
  n21 -->|calls| n31
  n21 -->|feeds| n32
  n33 -->|feeds| n34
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
- **Style search**: grows candidate styles and compares outlines (`src/photo/hairmatch.js`)
- **Groomer**: grows every strand and the under-hair map (`src/hair/groom.js`)
- **Strand pass**: places and lights each point into textures (`src/hair/hair.glsl.js`)
- **Ribbon draw**: camera-facing strands (`src/hair/hair.glsl.js`)
- **Cloth control**: wake, sleep, substeps, offsets (`src/cloth/cloth.js`)
- **NeDO solver**: network-guided energy minimiser (`src/cloth/nedo.js`)
- **Contact planes**: two body contacts per cloth vertex (`src/cloth/collider.js`)
- **Sim sheet**: coarse sheet and carry weights (`src/cloth/sheet.js`)
- **Surface reader**: reads drawn geometry back, unwraps (`src/export/surface.js`)
- **Blender extras**: strands, lights, camera in the GLB (`src/export/blender.js`)
- **Hand finishing**: subdivides and reweights hands (`src/export/hands.js`)
- **Tied hair**: rope-settled ponytail, bun and braids (`src/hair/tied.js`)
- **Skin material**: tone, relief and lighting (`src/materials/skin.js`)
- **Capture**: pictures each person as in the photo (`tools/evaluate/capture.mjs`)
- **Evaluation run**: scores, controls, report (`tools/evaluate/evaluate.mjs`)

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

### Match the hair style by growing it and comparing outlines

Grow a thin version of each candidate style on the person's head (5 to 16 % of the density, width scaled up), splat its length x width into a 3 mm grid seen from the photo camera, turn it into coverage 1-exp(-D) and blur. Score = sum w|D-T| / sum w max(D,T) against the photo's hair mask; weights 1.5 over the face, .35 to .55 below the chin, .15 on clipped sides. Add small penalties for implausible styles, then tune the best 3 by one slider at a time and keep a step only if it gains .001. [`hairmatch.js:34`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/hairmatch.js#L34)

- Solves: A classifier cannot name your own style list; rendering and comparing can.
- Check: Plant a known style and settings, render it, run the search and see it come back.

### Keep only the cloth's offset from the skinned pose

Simulate a coarse sheet, store per vertex its offset from where the skeleton puts it, turned back into rest space, and add it to the skinned render mesh. With no motion the picture is exactly the resting drape, so the sim can sleep (body below .015 m/s for 1.9 s) and wake above .025 m/s, and fade out in .25 s. [`cloth.js:28`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/cloth.js#L28)

- Solves: Sim cost is zero at rest and LOD or failure falls back cleanly to skinning.
- Check: Freeze the body: the image must equal the unsimulated one.

### Turn photo colours into sliders through your own renderer

Search melanin (step .03) and redness (.1) and grey share with the same colour formula the hair shader uses, with a soft prior, under several light levels. Then correct the renderer's bias with small tables measured on renders of known values: melanin .68 read means .74, .80 means .94; separate tables map brightness to white-hair share for loose, tied and beard hair. Colour is taken from pixels between the 42nd and 86th brightness percentile of clean hair. [`look.js:158`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/look.js#L158)

- Solves: Shine and shade make a direct colour pick too light or too dark.
- Check: Render known settings, run the reader on the renders, and check it returns them.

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

### Beard density from the photo by inverting coverage

The photo gives, per place, the share c of skin that hair hides. Hairs per cm2 = -ln(1 - .97 c^1.25) x .59 / (hair width x 1.35 x visible hair length), length at least 3 mm; extra hairs in the first row under the upper edge (up to x4) because hairs lie downward. [`groom.js:316`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/groom.js#L316)

- Solves: Turns a mask into a root count that looks as dark as the photo, for any hair length.
- Check: Render the grown beard from the photo camera and compare its mean darkness with the photo per zone.

### Store strands in the frame of their skin triangle; lashes on the eyeball

Each point is kept as offsets along triangle edge, bitangent and normal of the root triangle, so hair follows any face morph or pose. Lashes use the head frame and rotate with the root's travel over the eyeball, 1.0 to 1.5 times the angle on the way down, because the small lid triangles tip over when the lid moves. [`hair.glsl.js:41`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.glsl.js#L41)

- Solves: Lashes rooted in triangle frames point wrong on blink.
- Check: Close the eyes fully: lashes should point at the cheek, not into the eye.

### Lash roots on exact lid lines, in clumps that share a tip

Walk the mesh outward from the eye opening to give every vertex a ring number; iso-lines of that number are smooth curves along the lid. Upper lid: 270 lashes x density, on rings 1.85 and 2.3; lower: 90 on 1.6 and 2.1; none near the tear duct. Lengths 5.0 to 8.2 mm upper, 2.4 to 4.0 mm lower, 35 % of hairs much shorter; width 88 and 52 micrometres. Neighbours in cells of 1/15 (upper) or 1/11 of the lid aim at one tip. [`groom.js:395`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/groom.js#L395)

- Solves: Gives lashes real structure instead of an even comb.
- Check: Close-up side by side with a photo: uneven lengths, small triangles, gap near the nose.

### Occlusion per hair point from how much hair lies outside it

Splat all strand area into a grid (cell at least 2.2 mm). For each point sample 4 times along its outward direction at 2.6, 5.2, 9 and 14.5 mm, weight by the step, divide by the groom's mean, and use exp(-t x k) x exp(.75 strength), capped at 1.7. Store it in the fourth channel of the point and multiply the final colour by it. [`groom.js:132`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/groom.js#L132)

- Solves: Gives dark gaps between locks and bright crests, which a coarse density volume misses; normalising keeps mean brightness.
- Check: Toggle it: average luminance stays about equal, lock structure appears.

### Mix what you see, not the pigment, for white hairs

A strand that stands for several grey and dark hairs must be blended in visible colour exp(-sqrt(sigma) x 5.89), then converted back to absorption. Thinning the pigment instead turns the hair ginger. Use a separate transmission blend, or a dark strand with 10 % white lets light through like glass. [`hair.glsl.js:68`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.glsl.js#L68)

- Solves: LOD and greying both merge hairs.
- Check: Set 30 % grey on black hair: no orange cast, no glow from behind.

### Hair pigment sliders to absorption

Eumelanin = 5.2 x m^3.3 (m: 0 platinum, .35 blond, .6 brown, .8 dark brown, 1 black). Pheomelanin = .9 x redness^2 x (1.2 - .5m). Absorption = eu x (.419,.697,1.37) x variation + ph x (.187,.4,1.05) x (1 + variation)/2 + clear (.0108,.0114,.0132). Dye colour c becomes absorption (ln c / 5.89)^2. Per strand variation exp((r - .5) x vary x 2.6), vary = 0.8 x a 0-1 slider, and tips of long hair are 0.55 log units lighter. [`hair.js:37`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.js#L37)

- Solves: Physical hair colour that artists can set with two sliders.
- Check: Render swatches at m = .35, .6, .8, 1 under a neutral light.

### Cheap hair multiple scattering from a density volume

Optical depth tau to each light: 6 steps through the 3D density, each r1 = 1.75 r0 + .0012 m from 1.4 mm. Direct term times exp(-tau); add .3 x (exp(-tau(1-af)) - exp(-tau)) with af = mix(.30,.93, C^.32), where C is the hair colour. Diffuse-like term C x wrap/PI times exp(-tau(1-af)). Multiply tau by a noise of .35 to 1.65 so light finds gaps between tufts. [`hair.glsl.js:36`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.glsl.js#L36)

- Solves: Light hair glows and dark hair stays deep without path tracing.
- Check: Backlight blond and black hair with the same settings.

### Guard the cloth against jumps and tunnelling

Add substeps while a limb moves more than 3.5 cm per step (up to 10), about half an arm thickness, or the sleeve ends on the other side. Body moved over max(4 cm, 5 m/s x dt) in a frame: reset to the drape. Frame over .15 s: fade out. Shape or fabric change: fade out, rebuild when quiet. Halve effort on slow machines and retry after 240 s, doubling up to 1 hour. [`cloth.js:31`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/cloth.js#L31)

- Solves: Teleports, tab switches and sliders are what break game cloth.
- Check: Teleport the character, pause the tab, drag a body slider.

### Game-cloth values that hold

Springs to the skeleton: 26 1/s2 where free up to 40000 at collar, interpolated geometrically; half-held vertices return at 20 rad/s; drag 2.2 1/s; contact thickness 2 mm; friction .6 (down to .12 as it settles). Fabrics as kg/m2 and fold stiffness N: jersey .17/.0012, wool .3/.0018, poplin .13/.0018, twill .24/.0035, denim .36/.005; seams and hems double mass. Acceleration capped at 150 m/s2. [`cloth.js:34`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/cloth.js#L34)

- Solves: A tested starting table for tops.
- Check: Drape each fabric on the same body and compare fold size.

### Arm against trunk: give each cloth vertex two contact planes

Each sheet vertex tracks the nearest body vertex of its own part and of the other part (two hops along the mesh per step, no search). The plane blends neighbours. The other part may push only 4 mm per step and never straight against the first, and a vertex deep behind the skin keeps its old contact, or the search walks round to the far side of the arm. [`collider.js:23`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/collider.js#L23)

- Solves: Armpit cloth otherwise jitters or ends inside the arm and keeps the solver from resting.
- Check: Raise and lower both arms repeatedly and look for stuck sleeves.

### Tell beard from shadow by fine streaks and both cheeks

Shade under nose, lip and chin is dark but smooth; hair is dark and full of fine streaks. Count darkness against a fitted skin-light model only where fine contrast is .07 to .16 or the pixel is very dark, read both sides, let a side under 45 % of the other borrow its reference, and cap what only one side shows. [`look.js:103`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/look.js#L103)

- Solves: Hard side light paints beards that are not there.
- Check: Test clean-shaven faces lit from one side.

### Freeze the ruler and refuse a moving codebase

The likeness run uses one fixed copy for face finding and segmentation when comparing two versions, keys every cached person by photo, code, data and settings, aborts if a measured copy changed during the run, gives no number for a failed photo and also reports the average with failures as 0. [`capture.mjs:13`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/tools/evaluate/capture.mjs#L13)

- Solves: Otherwise a code change moves the ruler, or two versions are mixed in one report.
- Check: Edit a source file during a run: it must exit with an error.

### Change skin tone in absorbance, not by multiplying colour

x = -ln(albedo). Darkening adds t x (.95,1.38,1.85), easing toward (1.02,1.12,1.05) on already dark skin; lightening lowers x but not below a pale floor (.08,.15,.20). Blood is albedo x exp(-t x (.06,.62,.50)). Palms and soles get t = -1.35 x darkness, creases less. [`skin.js:74`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/materials/skin.js#L74)

- Solves: Tints look natural from very pale to very dark skin.
- Check: Sweep the tone slider on a pale and a dark face.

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

### Count tries, not seconds, in a fitting search

The style search stops after a fixed order of tries; the time limit is only a safety net. A time budget gives a different result on a slower machine from the same photo. [`hairmatch.js:38`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/hairmatch.js#L38)

- Solves: Non-reproducible fits cannot be tested.
- Check: Run the fit on a fast and a throttled machine and compare the settings.

### Paint under-hair colour from the strands themselves

For every strand segment add area = width x segment x exp(-height/depth) x texels per m2 into head UV (depth 4 to 4.5 mm, ends half weight), blur by about 1.1 to 1.3 mm, then alpha = 1-exp(-gain x M). Where the UV island is cut, divide by the blurred island mask (floor .4) or a pale line runs down the back of a cropped head. [`groom.js:164`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/groom.js#L164)

- Solves: Short hair, brows and stubble read as dense without more strands.
- Check: Look at the back seam of a buzz cut.

### Light strand points once into a texture, then draw ribbons

One full-screen pass places, skins, simulates and lights each strand point into a texel; the ribbon vertex shader only reads it, with Catmull-Rom between points and a floor of .26 px half width (.13 for stills) and alpha = true width / drawn width, resolved by per-pixel stochastic discard. [`hair.glsl.js:2`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.glsl.js#L2)

- Solves: A hair is thinner than a pixel, so per-pixel lighting is waste.
- Check: Compare frame time with fragment lighting at the same strand count.

### Black rings and backdrop dots at hair edges

A sub-pixel ribbon is often sampled beside its own edge, so interpolated colour runs below zero and leaves black rings: clamp it in the fragment shader. With MSAA, samples at the face outline keep the backdrop and show a dotted bright line: draw a far-plane pass with reversed depth test that fills them from neighbour skin pixels. [`hair.glsl.js:112`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.glsl.js#L112)

- Solves: Both look like shading bugs.
- Check: Zoom on hairline against a bright backdrop.

### Strand LOD that does not pop

Pick the drawn fraction f = strand width in pixels / target (.5 px straight, .48 curly, .42 beard), with a floor per kind (.22 to .75); widen the rest by 1/f; ease f by 1-exp(-7 dt); fade the strands above .86 f. Strands are stored in random order so any prefix covers the whole head. [`hair.js:142`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/hair.js#L142)

- Solves: Constant coverage at any distance with no popping.
- Check: Dolly from close to far and watch density and sparkle.

### Network-guided cloth solver runs in fragment shaders

NeDO port: per substep, compute the energy gradient per vertex (inertia, stretch, bend, contact), let a small network choose the step from it, its neighbour mean, the last gradient and last move, 4 to 5 rounds. Runs on WebGL2 with float textures, a coarse sheet of about 3000 vertices. [`nedo.js:2`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/nedo.js#L2)

- Solves: Stable cloth at 90 to 170 Hz substeps without compute shaders or a linear solver.
- Check: Drop test and fast arm raise; watch for explosions and rest jitter.

### Smooth skin weights along the garment before simulating

In a creased armpit copied weights alternate between trunk and arm vertex by vertex and show as jagged edges once the arm is up. Run 8 rounds of neighbour averaging (factor .6, only on free vertices, not near the collar) on sheet weights, then blend the result into the garment weights. [`sheet.js:56`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/sheet.js#L56)

- Solves: Transferred weights look fine in rest pose and break when posed.
- Check: Pose arms up and inspect the armpit edge.

### Bind a render mesh to a coarse sim sheet with Loop weights

Plain barycentric binding shows the coarse triangles under side light. Use the weights of the Loop-subdivided sheet (2 rounds, then linear), keeping the 12 largest sheet vertices per render vertex, packed as 12-bit index and 20-bit weight. [`sheet.js:17`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/cloth/sheet.js#L17)

- Solves: Smooth deformation from a 3000 vertex sim.
- Check: Light from the side and look for faceting during motion.

### Encode hair curves as second differences for small files

Strand points quantised to .05 mm are stored as the change of the change from point to point, width and colour as deltas, low and high bytes and each channel in separate blocks, then deflated. The file is about one fifth. [`blender.js:23`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/blender.js#L23)

- Solves: Full-strand grooms fit inside a GLB extras block beside the card model.
- Check: Round-trip a groom and compare positions within .025 mm.

### Export what is drawn by reading it back from the GPU

Intercept draw calls of each material, then run its own vertex shader with transform feedback to get positions, normals and UVs exactly as shown. New clothes or meshes need no exporter code. Vertex shaders with view tricks (teeth pulled behind lips) must be switched off while reading. [`surface.js:1`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/surface.js#L1)

- Solves: The CPU mesh differs from the shader-deformed one.
- Check: Diff a render of the exported file against the app render.

### Hands for export: fuller, subdivided, smoothed weights, 16 bit

Before export split hand edges once (surface bulged .75 along normals), run 6 rounds of weight averaging, then re-sharpen each finger so one bone hands to the next within about 1 cm (smoothstep .1 to .9), and write weights as 16 bit. 8-bit weights alone leave dents in a bent hand. [`hands.js:21`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/export/hands.js#L21)

- Solves: Hands that look fine hanging break when posed by animations.
- Check: Make a fist in Blender after import.

### Sharpen segmenter masks with a colour guided filter

Run a 256 px person segmenter twice (wide crop and close crop blended over 10 % at the border), then a colour guided filter at max 384 px on square-rooted colour, radius 3, eps .0006, apply its linear model at full resolution, remap (z-.06)/.88 and renormalise classes. Keep only the region connected to this face so a neighbour's hair is not counted. [`segment.js:43`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/photo/segment.js#L43)

- Solves: Coarse 256 px masks cannot drive hair matching.
- Check: Overlay the hair mask edge on the photo at 200 %.

### Settle a ponytail as a rope before growing strands

A 36-point centre line starts along a path from the tie over neck and shoulder and relaxes for 420 rounds: smoothing .10 + .3 exp(-s/.03), a fall of 1.1 mm per round, 5 length passes, push out of the body distance field. Strands are then placed around it by their position in the cut, in 30 locks, with twist and wave. [`tied.js:22`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/tied.js#L22)

- Solves: A tail that rests on clothes without a physics engine at build time.
- Check: Turn the body or add a hood: the tail should lie over it, not through it.

### Lift pore relief by pixel footprint, not in exported files

A pixel wider than a pore loses most relief through mipmaps and temporal smoothing. The shader scales fine slope from 1 to 2.8 as a pixel grows from .12 to .34 mm of skin, fades tiles out from .9 to 1.5 mm, and keeps 1 (true depth, coarse furrows at .42) when baking maps for a file. [`skin.js:139`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/materials/skin.js#L139)

- Solves: Skin looks waxy at portrait distance; baked maps with the lift look like leather.
- Check: Compare portrait-distance renders with and without; inspect the baked normal map.

### Idle gaze and blink numbers, a second source

Blink: close 75 ms, hold 30 ms, open 235 ms (Gaussian ease); interval lognormal exp(1.2+0.5g) s clamped 1.3 to 9, 10 % doubles. Gaze on a viewer hops between their eyes and mouth; after 3.6 to 9.4 s it looks away 0.5 to 1.9 s by 7 to 21 degrees. Saccade 22 ms + 2.2 ms per degree, 45 ms reaction. [`idle.js:27`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/acting/idle.js#L27)

- Solves: Differs from the kit's one source (7.4 s mean), so treat intervals as a range.
- Check: Log 100 blinks and glances.

### Hair guides on springs, sleeping when still

Simulate a few hundred guides, semi-implicit with stiffness falling from root (6.2 + 60 e^(-s/3.5cm) + 15 e^(-s/10cm)), gravity relative to the groom, length and head and shoulder distance fields, neighbour smoothing of 5 guides, substeps up to 9. Speed clamp 6 m/s. Stop stepping after 4 s with no motion. Points on shoulders follow the chest, not the head. [`sim.js:2`](https://github.com/super3/photohuman/blob/ad94dd9fba9c344b8b0df7b1be42ddc963a459fc/src/hair/sim.js#L2)

- Solves: Cheap long hair that does not explode or swing through the face.
- Check: Turn head at 30 and 144 fps; hair ends in the same place.

## What nobody has read

- tools/bake_garments.py, clothes.js, bake_*.py, bake_rooms.py: outside the packet, budget
- src/materials/eyes.js, mouth.js, cloth.js, glass.js, jewel.js; src/clothes.js: budget
- src/hair/tied.js:81-157, styles.js, hair.js:174-180: mostly braid shapes, style numbers and UI
- src/photo/worn.js, person.js, stand.js, texture.js (rest), detect.js, glr.js: not in packet or budget
- tools/evaluate/compare.mjs (rest), page.js, models.mjs, serve.mjs, app.mjs, report.mjs rest of UI; tools/test_cloth.py: budget; scoring core was read by the first reader
