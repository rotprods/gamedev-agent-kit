# Finish pass for an interior

`$SKILL` is the folder of `SKILL.md`.

For any interior that already exists. **It moves nothing.** Correct the function that makes boxes and the one that makes
materials: one change reaches every shop.

1. **Copy** the scene, and render a small picture of each view with saved cameras.
2. **Measure what gives it away:**

   ```bash
   python3 $SKILL/scripts/finish.py audit scene.blend
   ```

3. **Remove flat colour.** Fine grain, prints and rubs on paint, plastic and metal. In a scene made by code, do it in
   your material function. For a loose `.blend`:

   ```bash
   python3 $SKILL/scripts/finish.py textures textures
   python3 $SKILL/scripts/finish.py apply scene.blend finished.blend --tex textures --bevel 0.003
   ```

4. **Break the edges.** A chamfer of 16 % of the smallest side, from 1.2 to 12 mm, inside the function that makes boxes.
   Not as a modifier on thousands of objects.
5. **Contact dirt.** A strip with alpha, only on the 14 cm that touch the floor. Weak. Without it, walls and furniture
   float. A clean place needs no wear anywhere else.
6. **Coloured letters:** light strength 0.5 at most, and a painted edge. Above that, AgX turns them pastel.
7. **The main surface by hand,** one per view: ice with blade cuts, canvas with creases that start at the seam.
8. **Same camera before and after.** Match the camera to the photo **before** you call a judge: with different framing
   the judge scores the framing.

If a sign or a wall looks cloudy, the grain is too strong: lower the change in gloss before the colour.

The program is a start. It helps flat things. It gives no chamfer to an object with a different scale
on each axis: apply the scale first. It does not repair shape, light or layout. Look at every view.

**What it gave us:** a blind judge moved the pairs from 4.3 to 4.9 of 10 in the first round; in the second the new
version won all three views. You recognise the place. It does not pass for a photo.
