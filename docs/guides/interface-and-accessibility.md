# Game interface and accessibility that a program can check

**Trust.** **Read** = from a source below, not run in a game. **Measured** = our scripts on generated pictures
([results](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/interface-and-accessibility/RESULTS.md)). **Idea** = never tried. Xbox and Game Accessibility Guidelines: not read (not found on GitHub);
[ship a game](ship-a-game.md) has Xbox sizes as quoted by a third party.

**Order:** devices and viewing distance, one shared theme, menus for a pad first, options before levels, checks on captured frames.

## 1. Screen edges
- Godot: `DisplayServer.get_display_safe_area()` and `get_display_cutouts()`, relative to the physical screen. Unity: `Screen.safeArea`, `cutouts`.
- A phone safe area says nothing about TV overscan: add a margin option (idea). Fault: a clipped score on a TV.
- **Check:** draw the safe rectangle over captures.

## 2. Sizes and contrast (WCAG 2.2, written for web; using it in games is our choice)
- Text 4.5:1; large text (18 pt, or 14 pt bold) 3:1. Icons, focus marks and needed graphics 3:1 against their neighbours.
- Text scales to 200 % with nothing lost (captions and images of text excepted). Layout survives line height 1.5, paragraph 2, letters 0.12, words 0.16 (x font size).
- Pointer targets at least 24 x 24 CSS px, or spaced as if they were.
- Contrast `(L1+0.05)/(L2+0.05)`, `L = 0.2126R + 0.7152G + 0.0722B`, linear `c <= 0.04045 ? c/12.92 : ((c+0.055)/1.055)^2.4`.

## 3. Text over a moving picture
**Measured:** white 24 px text on scrolling grey noise, 120 frames. Only glyph pixels that touch bare background count.

| Treatment | Solid pixels under 4.5:1 | With soft edge pixels |
|---|---|---|
| none | 53 % | 64 % |
| 1 px black outline | 0 % | 9 % |
| 2 px black outline | 0 % | 0 % |

- The first column is the colour pair. The second adds anti-aliasing (coverage of 50 % or more). Say which you report.
- An outline scores 0 by construction: the neighbour is the outline. At 3 px out, the 2 px outline failed 39 %.
- The share with no treatment follows the background (54 % of it was too light for white). It is not a constant.
- Sample many frames: one screenshot misses the worst.
- **Plate alpha depends on blend space.** White text, black plate, white scene: 4.5:1 needs alpha **0.535** if sRGB values are
  blended, **0.817** if linear light is (formula). On noise, solid pixels at 0.70: 0 % failed (sRGB), 10.6 % (linear).
  **Check:** draw a 50 % black quad on white and read the pixel: near 128 is sRGB, near 188 linear.

## 4. Pad focus
- Every screen needs one focused control when it opens. Godot: `grab_focus()`, deferred, or the pad does nothing.
- Godot guesses the next control when `focus_neighbor_*` is empty. Set them on any layout that is not one row or column.
- WinUI's XY focus has three strategies. `Projection` (default) takes what the focused edge sweeps over, so it can skip
  a near control that is off to one side. `NavigationDirectionDistance` favours the axis; `RectilinearDistance` the
  smallest sum of both distances. Set `XYFocusUp` and friends to override.
  `Projection` is what you get when every element is left on `Auto`.
- Sliders and the like: require A to enter and B to leave ("focus engagement"), so passing over them changes nothing.
- Keep the focused item visible (WCAG 2.4.11) and marked at 3:1. Colour change alone is too weak.
- **Check:** from the start control, press each direction from every control, breadth first. Fail a control never
  reached, a dead end with no way back, or a move that jumps across the screen (idea).

## 5. Remapping
- Bind actions, not buttons, in play and in on-screen prompts. Godot's `ui_*` actions drive focus: not for gameplay.
- Movement keys by position: Godot `physical_keycode` (place on a US board); label with `keyboard_get_label_from_physical()`.
- Godot: `action_erase_events`, `action_add_event`, save yourself. Unity: `PerformInteractiveRebinding()` sets `overridePath`;
  dispose it, and set a cancel control.
- Offer a toggle for hold and mash, as WCAG 2.5.7 asks an alternative to dragging (idea).
- **Check:** swap two bindings, restart, read the prompts.

## 6. Subtitles and captions
- Captions carry who speaks and the sounds that matter, not speech alone (WCAG 1.2.2).
- Offer on/off before the first line, size, plate, speaker name (idea). No reading-speed number: no first-hand source opened.
- **Check:** every voiced line has a text key; each important sound has a caption or a picture cue.

## 7. Flashing and motion
- Transition: relative luminance moves 0.1 or more between peak and valley, the darker below 0.80. Flash: two opposing ones.
- Fail: more than 3 flashes in any 1 s, unless the area is at most 25 % of any 10 degree field (web estimate: 341 x 256 px
  at 1024 x 768, so 21 824 px).
  That estimate assumes a desk monitor. Work out the 10 degrees again for a TV or a headset (idea).
- Red: transition to or from `R/(R+G+B) >= 0.8` with a chromaticity step over 0.2 (CIE 1976 UCS).

**Measured traps:**
- A frame-to-frame 0.1 test (ours) passed a 5 Hz triangle pulse at 60 and 240 fps: each step was under 0.1. Track the last peak and valley.
- A 30 Hz flicker drawn at 60 fps **passed** when captured at 30 or 15 fps. Capture every presented frame.
- A 160 px flashing square is 3.3 % of the screen and already over the area limit (140 px is under). Use a sliding window.

Let players turn off shake, head bob and sweeps. Godot's `DisplayServer.accessibility_should_reduce_animation()` reads the
system wish on Android, macOS and Windows (-1 unknown). Keep your own option too.

## 8. Colour and assist options
- Never colour alone: add shape, letter or pattern.
- **Measured**, smallest difference between any two of six team colours (CAM02-UCS units, Machado 2009, severity 100;
Okabe-Ito without black and reddish purple):

| Palette | Normal | Protan | Deutan | Tritan |
|---|---|---|---|---|
| plain red, green, blue, yellow, purple, orange | 23.4 | 7.9 | 6.0 | 10.0 |
| Okabe-Ito six | 20.8 | 20.0 | 15.2 | 11.7 |

- Do not trust one number: with CIE76 and Brettel 1997, Okabe-Ito's worst (11.3, tritan) fell below the plain set (13.7).
  Protan and deutan still favoured Okabe-Ito. Run two
  simulators and two metrics, and report the worst **pair**. Sweep severity too: 90 was slightly worse than 100 for the plain set.
- A full-screen colour filter is no substitute for a second cue (idea). Let players pick team colours.
- Assist options one by one, not one "easy" switch (idea): speed, damage, aim, auto-hold, skip timed inputs, pause anywhere.

## Engines and gaps
- Godot has AccessKit screen reader support. Web: screen readers do not see text drawn in a canvas
  (general knowledge, no source opened for it).
- Not read: Unreal, console platform rules. Not tested: any engine, screen reader, pad, TV or player; red flashes.

## Sources
Opened 2026-12-31. The `w3c/wcag` files are under the W3C document licence; the rest as marked.

- [w3c/wcag](https://github.com/w3c/wcag): contrast, non-text contrast, resize, spacing, target size, focus, dragging,
  flashes, luminance, captions.
- [Godot docs](https://github.com/godotengine/godot-docs) (CC BY 3.0): GUI navigation, DisplayServer, InputMap,
  InputEventKey, Control, screen reader page.
- [UnityCsReference](https://github.com/Unity-Technologies/UnityCsReference) (Unity Reference-Only): `Screen.safeArea`.
- [Unity InputSystem](https://github.com/Unity-Technologies/InputSystem) (Unity Companion): interactive rebinding.
- [windows-dev-docs](https://github.com/MicrosoftDocs/windows-dev-docs) (CC BY 4.0): focus navigation, programmatic
  focus, accessible text; and [windows-uwp](https://github.com/MicrosoftDocs/windows-uwp): gamepad.
- [colorspacious](https://github.com/njsmith/colorspacious) (MIT): Machado 2009, CAM02-UCS. Used as a library.
- [DaltonLens-Python](https://github.com/DaltonLens/DaltonLens-Python) (MIT): Brettel 1997. Used as a library.
