# Textures, light rigs and 2D rigs that an agent can drive

Free tools for tiling materials, light and cut-out characters, used from a command line or through files.

**How far to trust it.** Material Maker, Gaffer and Rigby2D were **not run**. Their parts come from reading their code.
The texture check and the mask recipe were run. The light script was run in Blender 5.0.1 on a CPU, on a test scene.

| Mark | Meaning |
|---|---|
| **Measured** | we ran it and have a number or a result |
| **Read** | seen in the source at the commit listed at the end |
| **Reported** | an author or an issue says so |
| **Idea** | a starting point that we chose. Not tested |

## Decide first

| Need | Use | Why |
|---|---|---|
| Tiling rust, stone, wear from noise | Material Maker (MIT) | a graph in a JSON file, export by command line |
| Wear on the real edges of one mesh | bake in Blender | a tiling graph does not know the mesh, and the command line of Material Maker loads none |
| Lights and sky by script | plain Blender Python | no add-on, no hidden state |
| A person tunes many lights on screen | Gaffer (GPL-2.0-or-later) | one panel, solo button, HDRI browser |
| 2D character with bones, meshes, engine runtimes | Rigby2D (MIT or Apache-2.0) | command line and a text work file |

Installing them downloads software: ask first.

## Which map goes in which channel

| Target | Colour | Packed data | Normal, green | Basis |
|---|---|---|---|---|
| glTF 2.0 | sRGB | metallic-roughness: **G** roughness, **B** metal. Occlusion: **R** | up | read: spec. Green up is convention, not in the lines read |
| Godot 4 | sRGB | ORM: **R** occlusion, **G** roughness, **B** metal | up | read: docs |
| Unreal | sRGB | ORM: **R** occlusion, **G** roughness, **B** metal | **down** | read: what Material Maker writes. Epic pages not opened |
| Unity URP | sRGB | **R** metal, **A** smoothness. Occlusion is a separate map | up | read: shader code |
| Unity HDRP | sRGB | mask map: **R** metal, **G** occlusion, **B** detail mask, **A** smoothness | up | read: shader code and docs file |

- Smoothness is 1 minus roughness.
- All packed data and normal maps are **linear**: no sRGB (read: glTF spec, HDRP docs file).
- Unity green up is what Material Maker writes for it (read). No Unity page on it was opened.
- glTF allows one file for occlusion, roughness and metal (read). Occlusion without a map: fill with 1, and pass
  `--flat R` to the check (`--flat G` for a Unity mask).
- Godot: a DirectX normal map needs the import option `Normal Map Invert Y` (read).

## One mask moves colour, metal and roughness

Make **one** grey mask, `m`, and derive every map from it.

| Map | Clean paint over steel (m = 0) | Rust (m = 1) | Numbers |
|---|---|---|---|
| Colour (sRGB 0 to 255) | 40, 90, 110 | 110, 55, 25 | idea |
| Roughness | 0.35 | 0.85 | idea |
| Metal | 0.0 | 0.0 | idea |

Paint and rust are both not metal. Where bare steel shows, use a second mask that sets metal to 1. Without that mask the
blue channel is flat: pass `--flat B` to the check.

1. Noise at three scales, weights 0.6, 0.3 and 0.1. Make the noise repeat if the texture must tile (idea).
2. Cut it with a narrow smooth step, for example from 0.55 to 0.60. That is `m`.
3. Each map is `clean * (1 - m) + rust * m`.
4. Pack: ORM is occlusion, roughness, metal. Unity mask is metal, occlusion, detail, 1 minus roughness.

Run with numpy at 1024 px, all files passed the check below (measured). The look was not judged.

Material Maker's `rusted_metal` example does the same with one very hard cut (read). Soften it.

## Material Maker

### Command (not run)

```
material_maker --export-material --target "Godot/Godot 4 ORM" --size 2048 -o /abs/out --output-file "%f" /abs/wall.ptex
```

| Rule (read: `parse_args.gd`) | Detail |
|---|---|
| Put `--export-material` or `--export` first | parsing starts at the second argument |
| Use `--target`, not `-t` | Godot takes `-t` for itself (reported, issue 1506) |
| Defaults | 2048 px, `Godot/Godot 4 Standard`, current folder |
| A wrong target name | the most similar one is used. The log says `Using target` |
| Exit status | ends with a plain `quit()`. A file that does not load is skipped without a message |
| `website:<id>` input | downloads a community graph. Its licence is unknown: do not use |

A `.ptex` file is JSON: `nodes` with `name`, `type`, `parameters`, and `connections` with `from`, `from_port`, `to`,
`to_port` (read). Copy a close example from `material_maker/examples/`, change one group of values, export again.

### Targets and files (read: `material.mmg`)

| Target | Files besides albedo, normal, emission |
|---|---|
| `Blender` | separate roughness, metal, occlusion and displacement in **EXR** |
| `GLTF/Plane` | `_orm.png` and a `.gltf` |
| `Godot/Godot 4 Standard`, `Godot/Godot 4 ORM`, `Godot/Godot 3 Spatial` | `_orm.png` and a `.tres` |
| `Unity/3D`, `Unity/URP` | `_metal_smoothness.png`, `_occlusion.png`, `_height.png`, `.meta`, `.mat` |
| `Unity/HDRP` | `_maskmap.png`, `_height.png`, `.meta`, `.mat` |
| `Unreal/Unreal Engine 4`, `Unreal/Unreal Engine 5` | `_orm.png`, `_height.png`, an `.mm2ue` or a `.py` |

A map is written only if its input is connected.

### Three traps after export (read)

| Trap | What to do |
|---|---|
| The Unity `.meta` files mark mask, metal, occlusion and height as `sRGBTexture: 1` | set it to 0 before import. Unity's own docs file says to turn sRGB off for the mask map |
| From the command line, an existing `.tres`, `.mat`, `.gltf` or `.meta` of most targets is **kept**, not replaced | export into an empty folder |
| The Unreal script imports textures and sets no sRGB or compression option | open the ORM and normal textures and check them |

## Lights as code

A script runs without a window and repeats exactly. Gaffer's operators depend on add-on state.

1. Set `view_settings.exposure` to 0 before you tune anything.
2. Sky first: Environment Texture through a Mapping node, turn Z in steps of 45 degrees (idea).
3. Key light, then fill and rim only if a solo render shows a need. Aim each one:
   `obj.rotation_euler = (target - obj.location).to_track_quat('-Z', 'Y').to_euler()` (measured: runs).
4. Properties in 5.0.1 (measured): `energy`, `color`, `use_temperature` (off by default), `temperature`
   (800 to 20000 K, default 6500), `exposure` (stops). Older versions lack some: test with `hasattr`.
5. **Solo renders:** for each lamp set `hide_render` on all others and the world strength to 0, render small, restore.
   A nearly black pass is a useless lamp. Two equal strong shadows are two keys.
6. To move view exposure into the lights, multiply every lamp `energy`, emission strength **and world strength** by
   `2 ** exposure`, then set exposure to 0. Count shared lamp data once.

| Step 6, test scene, 96 px, 16 samples (measured) | Mean difference (of 255) | Largest |
|---|---|---|
| Lamps and world scaled | 0.07 | 3 |
| World forgotten | 15.6 | 39 |

Colour temperatures that Gaffer offers, in kelvin (read): flame 1700, tungsten 3200, daylight 5500, overcast 6500,
shade 8000, LCD screen 10500, sky 12000.

In Cycles, `world.cycles_visibility` has `camera`, `diffuse`, `glossy`, `transmission` and `scatter`. Leave only
`glossy` on to keep a sky for reflections alone (measured: the properties exist; the picture was not checked).

**If Gaffer is installed.** It states Blender 3.4 or later, version 3.2.10 (read). Its updater checks GitHub when
its Lights panel is drawn, with "Auto-check" on by default. It asks before it installs, but it downloads with
certificate checks **off** (read). Turn auto-check off. Do not accept its update popup on a network you do not trust.

## 2D rigs with Rigby2D (not run)

Art needs one layer for each body part, with overlap at the joints.

```
rigby autorig hero.psd --dry-run                         # which part is each layer taken for?
rigby autorig hero.psd --out hero.rigby --facing right   # --facing for a side view
rigby validate hero.rigby                                # exit 1 on errors
rigby export hero.rigby --out build/hero.json --padding 2 --max-width 2048
rigby export hero.rigby --format spritesheet --sheet json --out sheets --animation walk --fps 24
rigby render hero.rigby --animation walk --out renders/ --format png
```

It needs Node 20 or later. Every command takes `--json` and keeps existing files without `--force` (read).

**The work file** `.rigby` is a ZIP with `project.json` and `images/*.png`. Units are artwork pixels, Y up, degrees
counterclockwise, seconds (read). `skills/rigby2d/scripts/rigby_file.py` packs, unpacks and checks it with the Python
standard library only. Read it before you run it. Bones point to their parent by index, so add at the end.

**Output.** Skeleton `.json` or `.skel` with an atlas, a Defold model, sprite sheets or video. Own runtimes for
Godot, Unity, Defold, Phaser, PixiJS and others (reported). Unreal: use sheets. Another vendor's runtime brings
that vendor's licence.

**Without it.** Godot: `Polygon2D` with `Skeleton2D` and `Bone2D` (read: docs). Blender: textured planes on an
armature (idea). Spine is a paid product; its terms were not opened.

**Safety.** Treat a `.py` script from elsewhere as any program. The command-line script runner loads Python inside
Node without limiting what it can reach in JavaScript (read; not tried). `rigby call` is not limited to a folder.

## Sizes and margins of a sheet

| Item | Value | Basis |
|---|---|---|
| Atlas page, Rigby2D | up to 8192 by default, power of two | read |
| Atlas padding | 2 px (0 to 32); bleed and duplicate padding off | read |
| Sprite sheet | 30 fps, padding 2, width up to 4096, trim on | read: `spritesheet.js` |
| Safe size for phones | 2048 | reported by Rigby2D docs |
| Blender bake margin | 16 px by default | measured in 5.0.1 |
| Margin when mipmaps are used | 4 px keeps two mip levels apart, 8 px three, 16 px four | idea: arithmetic |

Dark or foreign fringes: turn on duplicate padding or bleed (idea).

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Export prints `Exporting...` and writes nothing, or crashes | it starts before the GPU device exists (reported: issues 1506, 1675) | retry, or export from the window |
| Some maps are blank, run says done | same race in source builds (reported) | check every file; a source fix is to wait for `mm_renderer.rendering_device` |
| `--headless` does not help | no rendering device (reported) | run in a normal display session |
| Wrong set of files | `-t`, or a mistyped target | `--target`; search the log for `Using target` |
| Metal and roughness look off in Unity | data imported as sRGB | turn sRGB off |
| Bumps look like dents | green direction | flip green; check with a height map |
| Bone turns almost a full circle | keys 170 and -170 (read) | write 190 |
| Knee bends backwards | wrong facing | `--facing`, or flip the IK bend |

## How to check an exported texture

`check_texture.py` is in the folder `scripts` of the skill `game-asset-conventions`. Run the commands below from that folder, with
full paths to your files. It needs numpy and Pillow. It reads PNG, TGA and JPG, **not EXR**.

```
python3 check_texture.py T_Wall_ORM.png --kind orm --size 2048 --pot --tile --from G=rough.png --from B=metal.png
python3 check_texture.py T_Wall_N.png --kind normal --height height.png --green up
python3 check_texture.py T_Wall_Mask.png --kind unity-mask --flat BG --from R=metal.png --from A=1-rough.png
python3 check_texture.py hero_sheet.png --cells 8x4 --margin 2
python3 check_texture.py --self-test
```

| Check | It fails when |
|---|---|
| Size, channels, power of two | they differ from what you asked |
| Colour space | a data map is tagged sRGB or ICC, or its Unity `.meta` says so |
| Flat | the picture, or a data channel, has one value (`--flat R` allows it) |
| Seam | the step across the border is larger than any step inside |
| Normal | vectors are not unit length, or point into the surface |
| Green direction | it does not match the height map (white is high) |
| Packing | a channel differs from the grey file you name |
| Sheet margin | a cell of a grid sheet has pixels in its margin |

The self-test ran 18 of 18 cases as expected (measured). Limits: a file with no tag says
nothing about colour space. A seam weaker than the strongest edge inside passes. It does not judge the look.

Then look at it in the engine, tiled 3 by 3, under two lights.

## Licences

| Tool | Tool licence (opened 2026-12-30) | What you make |
|---|---|---|
| Material Maker | MIT, `LICENSE.md` | your graphs are yours to judge; community graphs and bundled parts were not checked |
| Gaffer | GPL-2.0-or-later, file headers; no licence file | the GPL covers the add-on code; do not copy it into a permissive project |
| Rigby2D | MIT or Apache-2.0, `LICENSE-MIT`, `LICENSE-APACHE` | the demo characters may not be used in products or training (`branding/DEMO-LICENSE.md`) |

No clause on output was found, except for demo content. Not legal advice.

## Not done

- Material Maker, Gaffer and Rigby2D were not run, on macOS or elsewhere. Unity and Epic pages were not opened.
- No texture was imported into an engine or a glTF viewer.

## Sources

| Source | Commit | Licence |
|---|---|---|
| [Material Maker](https://github.com/RodZill4/material-maker) | `bc8ed14` | MIT |
| [Gaffer](https://github.com/gregzaal/Gaffer) | `f6633b8` | GPL-2.0-or-later |
| [Rigby2D](https://github.com/jaisurya-dev-art/rigby2d) | `60bbd6a` | MIT or Apache-2.0 |
| [glTF 2.0 specification](https://github.com/KhronosGroup/glTF/tree/main/specification/2.0) | `748284c` | licence file not opened |
| [Godot documentation](https://github.com/godotengine/godot-docs) | `c8f2332` | licence file not opened |
| [Unity Graphics](https://github.com/Unity-Technologies/Graphics) | `09e812d` | licence file not opened |

Issues 1506 and 1675 of Material Maker: reported, read 2026-12-30.
