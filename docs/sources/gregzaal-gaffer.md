# gregzaal/Gaffer

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Well-worn HDRI node chain and light tools worth knowing as recipes; UI add-on, GPL, not for scripted rigs.

| | |
|---|---|
| Repository | [gregzaal/Gaffer](https://github.com/gregzaal/Gaffer), commit `f6633b80e9` |
| Licence | GPL-2.0-or-later (file headers, no licence file): link, do not reuse code |
| Verdict | **link**: good to know that it exists |
| Read | 42 %: 164 of 395 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["settings"]
  n1["light list"]
  n2["HDRI index"]
  n3["world node chain"]
  n4["background branch"]
  n5["sun clamp"]
  n6["solo and hide"]
  n7["apply exposure"]
  n8["aim tools"]
  n9["sky to sun link"]
  n10["JPG and thumbnails"]
  n11["resize script"]
  n12["radius overlay"]
  n0 -->|configures| n3
  n2 -->|feeds| n3
  n3 -->|feeds| n4
  n3 -->|feeds| n5
  n1 -->|feeds| n6
  n1 -->|feeds| n7
  n10 -->|calls| n11
  n10 -->|feeds| n4
  n1 -->|draws| n12
```

- **settings**: light and HDRI properties (`__init__.py`)
- **light list**: finds lamps and emissive meshes (`functions.py`)
- **HDRI index**: groups variations, search, tags (`functions.py`)
- **world node chain**: mapping, warmth, gamma, HSV, mix (`functions.py`)
- **background branch**: camera-ray split (`functions.py`)
- **sun clamp**: limits HSV value (`functions.py`)
- **solo and hide**: records and restores visibility (`operators.py`)
- **apply exposure**: bakes view exposure into lights (`operators.py`)
- **aim tools**: track quat or fly the light (`operators.py`)
- **sky to sun link**: drivers on sun_direction (`operators.py`)
- **JPG and thumbnails**: background images (`operators.py`)
- **resize script**: headless compositor downscale (`resize.py`)
- **radius overlay**: draws lamp size circles (`operators.py`)

## What we took from it

### Sun clamp inside the world shader

Convert the graded HDRI colour to HSV; if V is above the clamp value, replace V with the clamp value, keep H and S, and recombine. Only the lighting branch is clamped, so a separate camera background keeps the bright sun. 0 means off. [`functions.py:1397`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1397)

- Solves: An HDRI sun that is far brighter than the rest gives fireflies or fights a sun lamp; this limits it without editing the file.
- Check: Clamp to a low value and render a chrome ball: the sun highlight dims, hue stays.

### Camera background graded apart from lighting, with reflections chosen by ray type

Build two Background shaders and mix them by Light Path Is Camera Ray. To make reflections follow the backdrop too, use Math GREATER_THAN on Camera Ray and Glossy Ray (threshold 0.5) as the mix factor. Rotation, brightness, contrast, saturation, warmth and colour can each differ. [`functions.py:1390`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1390)

- Solves: Art direction often needs a darker or turned backdrop without changing the light on the model.
- Check: Set the background brightness to -10: the sky goes black, the object stays lit.

### Apply Exposure over-scales shared light data

The operator multiplies light.data.energy by 2**exposure for each light object, and remembers objects, not data blocks. The light list holds every object, so N lamps sharing one data block would be scaled by 2**(N x exposure). Read in code, not run. [`operators.py:548`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/operators.py#L548)

- Solves: Linked duplicates (Alt+D) are common; the scene gets far brighter or darker than before.
- Check: Two linked lamps, view exposure 1, apply: energy should double once. Script your own loop over unique data blocks.

### Blender 5.0 changed the compositor API

In 5.0 the compositor tree is scene.compositing_node_group and may need creating as a CompositorNodeTree group; it starts empty, so add a NodeGroupOutput and a colour output socket; Scale node options became inputs named Type and Frame Type. Before 5.0 use scene.node_tree and the Composite node. [`resize.py:46`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/resize.py#L46)

- Solves: Headless image scripts written for 4.x fail on 5.0.
- Check: Run a resize script on 4.5 and 5.0.

### Warmth and tint as two divisions, with numbers

Warmth node: red is multiplied by (1 + Temp/150), blue divided by the same, green multiplied by (1 + Tint/150). Temp and Tint are (slider - 1) x 100, so -100 to 100: at full warmth red is x1.667 and blue x0.6. [`functions.py:1088`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1088)

- Solves: A scripted world can colour-grade an HDRI with four math nodes and a repeatable number.
- Check: Render a grey card before and after and read the pixel ratios.

### HDRI brightness in stops; the darkened JPG is not an exact 4 EV

Background strength is 2**brightness, so the slider is in EV. A JPG backdrop saved at exposure -4 is multiplied by 20 to restore it, although 2**4 is 16: the restored backdrop is about 0.32 EV brighter than the source (computed). [`functions.py:1564`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1564)

- Solves: Copying the 20 gives a backdrop that does not match the HDRI lighting.
- Check: Compare mid grey of the HDR and of the darkened JPG backdrop.

### save_render bakes the view transform; reset it first

To write an image from an HDR the add-on saves the view settings, sets gamma 1, look None, curves off and a neutral view transform, calls save_render, then restores. It tries the names Default and sRGB EOTF, never Standard, so on current Blender the transform may stay as the scene had it (not run). [`functions.py:1860`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1860)

- Solves: Converted textures and backdrops come out tone-mapped twice.
- Check: Save a mid-grey image with AgX active and read the pixel; set view_transform to Standard explicitly.

### Sky texture that follows a sun lamp

Drive the three components of the Sky Texture sun_direction with the lamp matrix_world[2][0], [2][1] and [2][2] (its local +Z, which points from the lamp away from its light). Refuse if the socket is already animated or driven. [`operators.py:695`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/operators.py#L695)

- Solves: Moving one lamp keeps sky colour and shadows agreeing.
- Check: Rotate the lamp: the sky disc and shadow direction move together.

### Finding the strength of a node lamp

From the linked Emission node, walk input sockets of type VALUE: the first unlinked one is the strength; if linked, follow the link upstream, with a 1000 step stop. Mesh lights use only the first emissive material and only in Cycles. [`functions.py:190`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L190)

- Solves: A script that edits emission.inputs[1] misses lamps driven by a falloff or group.
- Check: Lamp with a Light Falloff node: the falloff Strength must be what changes.

### Mute adjustment nodes at their neutral values

Each gamma, hue-saturation, mapping, warmth and mix node is muted when its settings are at default, and the whole chain is prebuilt. [`functions.py:1637`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1637)

- Solves: Keeps one stable node tree while costing nothing in render when unused.
- Check: Check node.mute after reset.

### Horizon shift on an HDRI through the mapping node

To lower the horizon: Mapping location Z = shift^2 x 2 and scale Z = (1 - (2*warp - 1) x shift^2)^2, applied to the texture coordinates; shift 0 to 1. [`functions.py:1744`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1744)

- Solves: Lets an agent put a building-free horizon behind a model without editing the panorama.
- Check: Render the world only at shift 0, 0.3, 0.6.

### Kelvin to RGB without Blender

For overlay colours it uses the Tanner Helland fit: temperature/100 as t; red is 255 up to t=66 else 329.7*(t-60)^-0.133; green 99.47*ln(t)-161.12 below, 288.12*(t-60)^-0.0755 above; blue 0 under t=19, 138.52*ln(t-10)-305.04, 255 from 66. Clamp 0 to 255. [`functions.py:446`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L446)

- Solves: Same lamp colour in an engine or web viewer.
- Check: Compare with Blender Blackbody at 3200 and 6500 K.

### Default to the 1k HDRI for working

When an HDRI is chosen the add-on picks the smallest file, but a file with 1k in its name wins; larger sizes are a deliberate later switch. [`functions.py:1273`](https://github.com/gregzaal/Gaffer/blob/f6633b80e9263607c358a11ae0531c02cc073c6f/functions.py#L1273)

- Solves: Large HDRIs slow every preview and add little to lighting.
- Check: Compare a 1k and 4k lit render.

## What nobody has read

- ui.py, addon_updater*.py, most of operators.py (search, tags, download and debug-upload operators), constants wavelength table: panel layout and file handling; the updater is already covered in the kit
