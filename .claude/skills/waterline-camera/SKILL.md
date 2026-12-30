---
name: waterline-camera
description: Use when a game camera crosses or floats at the water surface, when the whole screen turns blue at once, when a half-submerged view needs a waterline, or when water shows gaps at the horizon, a strip of sky inside it, or disappears from below.
---

# Camera at the waterline

One test of the camera height colours the whole screen at once. Decide for each pixel instead.

1. **One wave list, one clock.** The shader and the CPU read the same waves. If the waves also move sideways, search back
   for the point that moved over the camera. Four rounds gave an error of 5 mm at worst.
2. **Draw the opaque scene first**, to a half-float target with a depth texture. Daylight on it falls with depth.
   Loss per metre, red / green / blue, calculated: open ocean 0.29 / 0.07 / 0.03, clear coast
   0.32 / 0.10 / 0.11, turbid bay 0.45 / 0.26 / 0.44.
3. **Draw the water to its own target**, both sides visible. The mesh is centred on the camera, dense near it, and
   goes past the horizon.
   - From above: dim what is seen through the water, and add the light of the water, along the slanted path from the
     surface to the bottom. Do it here, because step 5 only treats wet pixels.
   - Behind a wave there may be sky, or land higher than the water. Treat that as deep water.
     Without this rule a strip of sky shows inside the sea.
   - From below: the world above fits in a circle about 97 degrees wide. Outside it, show the colour of the water.
4. **Last pass, full screen.** Take water or scene, whichever is nearer. Then decide wet or dry for each pixel: take the
   wave height and slope at the camera as a plane, and test each point of the near plane against it.
5. **Fog only on wet pixels**, before tone mapping. The image fades with a second, larger loss than the daylight.
   The guide linked below has values for both losses. Use the same formula for the light that the water adds above and below, or the two halves do not match.
6. **Dark thin line** where the test changes, about 0.0045 of the screen height.
7. **Near plane about 0.05 m.** Build its directions relative to the camera, not from world positions.
8. Run the wet test only when the camera is near the surface or below it.

**Steep, short waves:** the plane can leave the visible wave. Draw the moved mesh into a mask instead: front faces
are air, back faces are water. Where the surface does not appear, use the plane test of step 4 for that pixel. We have not tested this.

**Cost:** compute small ripples once per frame into a repeating slope map with mipmaps, not for each pixel. In our test
it cut the added cost at 200 m from 5.8 to 4.2 ms. Keep the squared slope in a channel. Its mipmap, minus the square of the
mipmap of the slope, is the variance to add to the roughness (to `alpha` squared).

**Three.js:** the `Water` addon is a flat plane and draws nothing when the camera is below it. Use it for water that the camera never touches.

## Check

- Rise 1 cm per frame through the surface, level and rolled 45 degrees. The wet part never shrinks as you go down, and
  never goes from nothing to all in one frame. With a near plane of 0.05 m and a vertical view of 50 degrees, about 21 % of the screen per centimetre is normal.
- Count the water pixels where the sky shows through, although there is sea bed or deep water below. There must be none.
  Do not count only the colour that clears the screen: this fault shows the real sky.
- No empty row at the horizon at 0, 2, 20 and 200 m.
- **Look at the captures too.** Our numeric checks passed while a strip of sky crossed the water.
- Measure GPU milliseconds with the water on and off, at each height.

The rest of the water, pass by pass: the guide
[Water that the camera can cross](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/water.md).

## Status

- **Tested:** built and measured once, in Three.js r188 on an Apple M1 at 1080p, with gentle waves: the largest has
  50 cm from crest to trough.
  Added cost: 1.8 ms at the line, 2.3 below, 3.4 to 4.2 from above. The test scene is not in this repository.
- **Not tested:** the mask, foam, caustics, transparent objects, other engines, phones and WebGPU.
- **Not compared:** nobody has done the same job with and without this skill, so we do not know if it helps an agent.
