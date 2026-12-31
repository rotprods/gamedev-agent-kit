---
name: game-asset-conventions
description: Use when naming, exporting, importing or committing game assets such as meshes, textures and materials, or when a repository with .glb, .fbx, .blend or .png files is growing too large.
---

# Asset names, scale and Git LFS

Names, before the first import. Renaming later breaks references in the engine.

| Asset | Pattern | Example |
|---|---|---|
| Static mesh | `SM_Name_NN` | `SM_Crate_01` |
| Skeletal mesh | `SK_Name` | `SK_Guard` |
| Material | `M_Name` | `M_Wood` |
| Material instance | `MI_Name_Variant` | `MI_Wood_Dark` |
| Base colour texture | `T_Name_BC` | `T_Wood_BC` |
| Normal map | `T_Name_N` | `T_Wood_N` |
| Packed occlusion, roughness, metal, in R, G and B | `T_Name_ORM` | `T_Wood_ORM` |

Use letters, numbers and underscores. A project that already has its own convention wins over this one.

## Units and axes

| Program | Unit | Up |
|---|---|---|
| Blender | metre | Z |
| Houdini, Unity, Godot, Three.js | metre | Y |
| Unreal | centimetre | Z |

Exporters convert this for you if transforms are applied. A `.fbx` from Blender can arrive in Unity with a
rotation of -90 on X in its root: that is the conversion, not a mistake. Check with a cube of 1 m before you
add a rotation or a scale by hand.

Normal maps: Unity, Godot and Blender use OpenGL (green up). Unreal uses DirectX (green down).

## Packed textures

The letters say the order of the channels. `ORM` is the order that glTF and Godot read: occlusion in red, roughness in green, metal
in blue. A project with `RMA` keeps it, but its material has to read the channels in that order. Unity is different: metal in red and
**smoothness** (1 minus roughness) in alpha. HDRP also reads occlusion in green, and URP keeps it in another file. Every map but colour is imported as data, not as sRGB.

An exporter can finish without an error and leave a blank, old or wrongly tagged file. Check it. It needs Python with numpy and
Pillow, and `$SKILL` is the folder of this file:

```bash
python3 $SKILL/scripts/check_texture.py T_Wood_ORM.png --kind orm --size 2048 --tile --from G=rough.png --from B=metal.png --flat B
python3 $SKILL/scripts/check_texture.py T_Wood_N.png --kind normal --height height.png --green up
```

It finds a wrong size, flat or swapped channels, a data map tagged as colour, a visible seam in any channel, normals that are not of
length 1, the green direction, and sprite cells that touch. `--flat B` (or `--flat RB` for two) says that a blue channel with one value is meant: wood has no metal.
With `--tile`, a strong line exactly on the border looks like a seam: it fails until you look and pass `--line-at-edge`. A seam
can still pass if more than one row or column in ten has a strong step, as with small bricks. Its self-test has 23 cases. It was not tried on the export of a real
project.

### Make tiling maps from a seed

Grey in, white is high. The same command gives the same file. It needs numpy and Pillow.

```bash
python3 $SKILL/scripts/make_texture.py noise h.png --size 1024 --cells 8 --octaves 5 --seed 1
python3 $SKILL/scripts/make_texture.py wear w.png --share 0.02 --edges h.png --seed 1
python3 $SKILL/scripts/make_texture.py normal h.png T_Rock_N.png --width-m 2 --depth-m 0.02 --green up
python3 $SKILL/scripts/make_texture.py ao h.png ao.png --width-m 2 --depth-m 0.02
python3 $SKILL/scripts/make_texture.py orm T_Rock_ORM.png --ao ao.png --rough h.png --metal 0
```

It also makes `cells`, `scratches` and `slopeblur`. Wear covers exactly the `--share` that you ask for. The occlusion is a guess from
the height, not from rays. Run `check_texture.py --tile` on the result, and look at it: a number cannot say that it looks right.

### Compare the grain with a real texture

A generated texture can pass `check_texture.py` and still be noise. `check_grain.py` measures the contrast at up to eight sizes, from
0.6 to 77 texels, and names the fault: flat, plain noise, clouds with salt, blobs or camouflage, soft (blurred or enlarged), rainbow noise.

```bash
python3 $SKILL/scripts/check_grain.py T_Rock_BC.png
python3 $SKILL/scripts/check_grain.py T_Rock_BC.png --rough T_Rock_ORM.png:G --normal T_Rock_N.png --reference scan.jpg
```

Give the reference about the same texels per metre. Roughness and normal fail only against `--reference-rough` and
`--reference-normal`. Do not pass a packed map or a mask as the picture. Tried on 15 scanned materials and 8 photographs that it had
not seen: no false alarm. Later we blurred or enlarged 15 scans and 12 pictures: it named 25 of 27 at 2 pixels of blur, 26 at 4,
26 when enlarged 4 times, 21 at 3 times and only 4 at twice. It passes camouflage that has grain on it, and it can fail a flat painted atlas. A pass does not say that the texture looks right. The method behind it:
[Textures that match a scan](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/textures-that-match-a-scan.md).

## The exported file

Check the `.glb` or `.gltf` itself before an engine opens it. It needs only Python:

```bash
python3 $SKILL/scripts/check_glb.py SM_Crate_01.glb --size 1,2,0.5 --origin base --max-tris 5000 --names
python3 $SKILL/scripts/check_glb.py SK_Guard.glb --skin --animation --textured --pot --max-texture 2048
```

`--size` is width, height, depth in metres with Y up, which is X, Z, Y in Blender. It finds a wrong unit or axis, an origin that moved,
missing UVs or pictures, faces against their normals, broken weights and an animation where nothing moves. On 82 published models it
refuses three, for bad triangles or UVs. Draco and meshopt cannot be read: export without them. It does not see holes, overlapping UVs or
a mesh turned inside out together with its normals.

For a texture that is painted or baked for one model, measure the map too (needs numpy):

```bash
python3 $SKILL/scripts/check_uv.py SM_Crate_01.glb        # --layer 1 for baked light
```

It fails if over 0.1 % of the map is used by two faces, and prints stretch, mirrored triangles and how even the pixel density is. Use
`--allow-overlap` when parts share a texture on purpose. On 41 published models of VR controllers it refused 12, with 0.2 to 100 % of the map
of a part used twice. Shared places are common on purpose, so look before you call it a fault. Of the 29 good ones, 27 have a mean stretch of
1.08 to 1.47.

## Git LFS

```bash
git lfs install
git lfs track "*.blend" "*.fbx" "*.glb" "*.psd" "*.exr" "*.wav" "*.mp4"
git add .gitattributes
git lfs ls-files
```

Do this before the first commit of a large file. LFS does not shrink files that are already in the
history. Taking them out needs a history rewrite, so ask the user first.

## Before a commit

- [ ] No `Cube`, `Material.001` or `Untitled` in the names
- [ ] Triangle count and size in metres written down
- [ ] Third-party files have a licence: see the skill `third-party-game-assets`
