# VR and AR: frame time, comfort, size and text

What changes when the screen is on a face. OpenXR for engines, WebXR for the browser.

**How far to trust it.** **Computed** and **measured** values come from our scripts ([results](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/vr-and-ar/RESULTS.md)):
geometry and a machine reader. **Nobody here wore a headset.** Comfort rules are **read**, and some are only rules of thumb.

## Order of work
1. Pick the lowest headset you support. Read its refresh rate and eye image size at run time.
2. Get tracking right: units in metres, floor origin, head moves the camera and nothing else does.
3. Hold the frame budget in an empty scene, then add content.
4. Add input, then movement with comfort options.
5. Size text and buttons in degrees. Test on the headset with a person.

## Frame time
| Refresh | One frame | Head at 200 deg/s moves | 1 m/s object at 2 m moves |
|---|---|---|---|
| 72 Hz | 13.89 ms | 2.78 deg | 0.40 deg |
| 90 Hz | 11.11 ms | 2.22 deg | 0.32 deg |
| 120 Hz | 8.33 ms | 1.67 deg | 0.24 deg |

- The last two columns are what one repeated frame has to hide (computed). 0.32 deg is about 6 pixels.
- Reprojection turns the old image to the new head pose. Rotation-only reprojection does not move near or moving objects right.
- In OpenXR, call `xrWaitFrame`, `xrBeginFrame`, `xrEndFrame` each frame. Use `predictedDisplayTime` for poses.
- When `shouldRender` is false, skip the drawing but keep the frame calls.
- The app never gets the whole period. One web renderer plans 0.87 of it (`technique:frame-budget-ladder`).
- Match the physics rate to the headset. Godot's default is 60 Hz, and objects then stutter.
- **Check:** log frame time and missed frames on the device. A desktop mirror window proves nothing.

## Space and scale
- OpenXR and WebXR axes: +Y up, +X right, -Z forward. Units are metres.
- `STAGE`: origin on the floor, centre of the play area. `LOCAL_FLOOR`: floor height, where the player is.
- `LOCAL`: origin near the head. `VIEW`: follows the head; use it only for things that must be head-locked.
- The user can recenter. Handle the reference space change event, or the world jumps.
- **Check:** put a 1 m cube on the floor. Compare it with a real tape measure.

## Movement comfort (a community guide, not a platform rule)
- Offer teleport and snap turn first. Make smooth movement an option.
- In smooth movement keep speed constant and darken the edges.
- Never shake, tilt or zoom the player's view. This includes cutscenes and hit effects.
- Unity XR Interaction Toolkit has providers for teleport, snap turn, continuous turn and continuous move.

## Hands and controllers
- In OpenXR, define actions and suggest bindings per interaction profile. Do not read raw buttons.
- Test with a controller you did not bind: the runtime may remap it.
- WebXR hand input gives joint poses and a radius per joint, not a hand mesh. A tracked joint can return `null`.
- Hands have no vibration. Give sound and a visible state change.

## Sharpness and foveation
- Pixels per degree at the centre are **lower** than width divided by field of view (computed):

| Eye image width, horizontal FOV | width / FOV | Centre |
|---|---|---|
| 1440 px, 90 deg | 16.0 | 12.6 |
| 2064 px, 90 deg | 22.9 | 18.0 |
| 2064 px, 110 deg | 18.8 | 12.6 |

- That is the flat image the app renders. The lens then changes it again.
- Foveation draws the edges at lower resolution. Fixed foveation does not follow the eyes.
- three.js `WebXRManager` sets foveation to **1.0, the maximum**, by default. Lower it with `setFoveation` if edges blur.

## Text and panels
| Letter angle | At 12.6 px/deg | At 18 px/deg | Size at 1 m |
|---|---|---|---|
| 0.35 deg | 4.4 px | 6.3 px | 6.1 mm |
| 0.6 deg | 7.5 px | 10.8 px | 10.5 mm |
| 1.0 deg | 12.6 px | 18.0 px | 17.5 mm |

- Rule of thumb from [xr-ux-design-guide](https://github.com/chhavi-gg/xr-ux-design-guide): 1 deg to read, never under 0.6 deg.
- Its reading distance: start at 1 to 2 m.
- A program telling look-alike letters apart got 99 % from 7 px with 1 sample per pixel, 5 px with 16 (measured).
- With a second resampling, as a compositor does, it got 99 % from 6 px.
- It knew the exact rendering and had no lens or noise. This is **not** a readable size for people. Use the angle.
- Use a composition layer (quad or cylinder) for text. It skips the eye image. Not every runtime has it.
- **Check:** screenshot the eye image and count letter height in pixels.

## Depth and impostors (computed, 2064 px, 90 deg, eyes 63 mm apart)
| Depth of the real object | Flat is under 1 px between eyes, from | With the head moving 30 cm, from |
|---|---|---|
| 0.1 m | 2.5 m | 5.5 m |
| 0.5 m | 5.5 m | 12.2 m |
| 2 m | 10.4 m | 23.9 m |
| 5 m | 15.7 m | 36.9 m |

- Head movement is the harder test, not stereo. Set impostor distance by how far the player can lean.
- One pixel is not the limit of the eye. Sharper headsets push these distances out.

## Engines
- **Godot:** set `use_xr`, turn V-Sync off, pick a reference space, ask for the refresh rate. Docs advise the Mobile renderer for desktop VR.
- **Unity:** OpenXR plug-in plus XR Interaction Toolkit. Foveation has two APIs; check which your pipeline supports.
- **Unreal:** not read here.
- **Web:** `requestSession` needs a user action. Ask for `local-floor`. Draw inside the session's `requestAnimationFrame`.
  `updateTargetFrameRate` accepts only a value from `supportedFrameRates`.
- Meta's WebXR emulator lists 72, 80, 90 and 120 Hz for Quest 3. It is an emulator profile; read the real list at run time.

## Not run by anyone here
No headset, engine or browser session. No reprojection. Sickness, legibility by people, and AR passthrough were not tested.

## Sources
Opened 2026-12-31.
- OpenXR spec sources (CC BY 4.0): [rendering](https://github.com/KhronosGroup/OpenXR-Docs/blob/main/specification/sources/chapters/rendering.adoc), [spaces](https://github.com/KhronosGroup/OpenXR-Docs/blob/main/specification/sources/chapters/spaces.adoc), [input](https://github.com/KhronosGroup/OpenXR-Docs/blob/main/specification/sources/chapters/input.adoc)
- [WebXR explainer and spec](https://github.com/immersive-web/webxr); [hand input](https://github.com/immersive-web/webxr-hand-input) (W3C licence)
- godot-docs (CC BY 3.0): [start script](https://github.com/godotengine/godot-docs/blob/stable/tutorials/xr/a_better_xr_start_script.rst), [settings](https://github.com/godotengine/godot-docs/blob/stable/tutorials/xr/openxr_settings.rst), [renderers](https://github.com/godotengine/godot-docs/blob/stable/tutorials/xr/setting_up_xr.rst), [composition layers](https://github.com/godotengine/godot-docs/blob/stable/tutorials/xr/openxr_composition_layers.rst)
- Unity mirrors (Unity licence; read only): [locomotion](https://github.com/needle-mirror/com.unity.xr.interaction.toolkit/blob/master/Documentation~/locomotion.md), [foveation](https://github.com/needle-mirror/com.unity.xr.openxr/blob/master/Documentation~/features/foveatedrendering.md)
- [three.js WebXRManager](https://github.com/mrdoob/three.js/blob/dev/src/renderers/webxr/WebXRManager.js) (MIT)
- [Meta immersive-web-emulation-runtime](https://github.com/meta-quest/immersive-web-emulation-runtime) (MIT)
- [xr-ux-design-guide](https://github.com/chhavi-gg/xr-ux-design-guide) (MIT; a community summary, not a platform source)

Not read: Meta and Android design pages.
