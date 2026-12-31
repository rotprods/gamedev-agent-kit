# jaisurya-dev-art/rigby2d

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Text work file with rules, checker, headless autorig and lint: an agent can drive it.

| | |
|---|---|
| Repository | [jaisurya-dev-art/rigby2d](https://github.com/jaisurya-dev-art/rigby2d), commit `60bbd6a070` |
| Licence | MIT OR Apache-2.0; demo art restricted |
| Verdict | **adopt**: use it |
| Read | 2 %: 175 of 7998 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Layered art"]
  n1["Name classifier"]
  n2["AutoRig"]
  n3["Mesh geometry"]
  n4["Mesh from alpha"]
  n5["Document model"]
  n6["Pose runtime"]
  n7["CLI"]
  n8["MCP server"]
  n9["Python scripting"]
  n10["Motion lint"]
  n11["Stdlib checker"]
  n12["Export"]
  n0 -->|feeds| n2
  n1 -->|configures| n2
  n2 -->|calls| n3
  n2 -->|feeds| n5
  n4 -->|feeds| n5
  n7 -->|calls| n8
  n8 -->|feeds| n5
  n9 -->|feeds| n5
  n6 -->|feeds| n10
  n10 -->|checks| n5
  n11 -->|checks| n5
  n5 -->|feeds| n12
```

- **Layered art**: PSD or PNG layers (`skills/rigby2d/references/artwork.md`)
- **Name classifier**: role and side from a name (`src/core/bodyparts.js`)
- **AutoRig**: measures parts, builds bones and IK (`src/core/autorig.js`)
- **Mesh geometry**: triangles and weights (`src/core/meshgeom.js`)
- **Mesh from alpha**: outline meshes (`src/core/meshgen.js`)
- **Document model**: skeleton data (`src/core/model.js`)
- **Pose runtime**: evaluates a time (`src/core/pose.js`)
- **CLI**: commands (`src/cli/main.js`)
- **MCP server**: tools inside workspace folders (`src/mcp/server.js`)
- **Python scripting**: Pyodide in Node (`src/mcp/scripting.js`)
- **Motion lint**: jumps, seams, missing (`src/mcp/authoring.js`)
- **Stdlib checker**: pack and check without Node (`skills/rigby2d/scripts/rigby_file.py`)
- **Export**: skeleton, atlas, sheets (`docs/export.md`)

## What we took from it

### Nine rules to hand-write a .rigby file

ZIP with project.json and images/&lt;name>.png. References are array indexes; parents come before children; bone 0 is root; slot order is draw order; Y up, degrees, seconds, artwork pixels. A slot draws only its named attachment. Keys are changes from setup (rotate and translate add, scale multiplies), in time order (not sorted on load), with one at time 0. Unknown keys are dropped on save. Run scripts/rigby_file.py pack/check. [`SKILL.md:39`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/skills/rigby2d/SKILL.md#L39)

- Solves: These are the mistakes that make a file that loads wrong or not at all.
- Check: python rigby_file.py check hero.rigby exits 1 on errors.

### Video render needs a GPU path; sheets do not

'rigby render' draws with the desktop app (0.6+) or Playwright Chromium, and stops if it would draw on the CPU unless --allow-software is given. MP4 wants ffmpeg with NVENC. Sprite sheet export has a built-in CPU renderer. So on a headless server make sheets (or add --allow-software) to look at a pose. [`cli.md:180`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/docs/cli.md#L180)

- Solves: The kit lists render as a plain step; it can fail on a machine with no GPU.
- Check: Run render on a headless box and read the message.

### Name layers so AutoRig reads them

Role words (head, neck, torso, pelvis, upperarm, forearm, hand or arm, thigh, shin, foot or leg, eye, brow, mouth, tail, wing) with l or r for the character's own side: facing the viewer, its left is on the right of the picture. One part per layer, same canvas, overlap at joints. It needs a project with only the root bone; two legs in one layer move as one. [`artwork.md:28`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/skills/rigby2d/references/artwork.md#L28)

- Solves: Good names replace all manual joint work.
- Check: rigby autorig hero.psd --dry-run shows role and side per layer.

### Layer position formula for flat PNG layers

World origin is the bottom centre of the canvas. For visible box left, top, right, bottom on a W x H canvas: x = (left+right)/2 - W/2, y = H - (top+bottom)/2, size = right-left by bottom-top; crop the PNG to the box. On a rotated bone, move x,y into bone space and set rotation to minus the bone's world rotation. [`artwork.md:43`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/skills/rigby2d/references/artwork.md#L43)

- Solves: An agent can place parts from image files with no editor.
- Check: Render the unrigged project; it must equal the flattened art.

### Joint placement from alpha alone

Per part: keep pixels with alpha >= 64 (lower for faint layers), about 6000 samples, then the principal axis theta = atan2(2xy, xx-yy)/2. Joints sit inset from each end by min(half thickness, a quarter of length). Between two limb parts the joint is midway between the first's far end and the next's near end. A single layer for a whole limb is split in half into two bones. [`autorig.js:142`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/src/core/autorig.js#L142)

- Solves: A usable auto-rigger for cut-out art in about a page of code, no model.
- Check: Rig a figure and rotate each elbow and knee 90 degrees; no gap.

### Automatic weights: inverse distance to the power 4

Weight = 1 / (distance to bone segment in pixels + 1)^4, normalise, keep the 4 largest above 0.001, normalise again. It normalises before pruning so a vertex far from all bones still goes to the nearest. It knows nothing about the shape, so a bone close across a gap pulls too. [`meshgeom.js:468`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/src/core/meshgeom.js#L468)

- Solves: Simple rule to copy; also says where weights will bleed.
- Check: Bend one bone and look for movement in parts across a gap; bind only the bones of that part.

### Bending strip mesh along a part

Slices across the main axis: n = clamp(round(2 x length/thickness) + 2, 6 if it spans two bones else 4, 12). Each slice takes the extents of the opaque pixels plus a pad of 4% of thickness (at least 1 px); inner points sit mid-slice. Vertices are clamped to the image so UVs stay exact. [`autorig.js:573`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/src/core/autorig.js#L573)

- Solves: Enough rows at a joint to bend without a crease, with few vertices.
- Check: Bend to 90 degrees; no folded triangles, no clipped art.

### Mesh from an alpha channel

Defaults: alpha threshold 32, grow 2 px, one smoothing pass on a 1 px resampled outline, 24 outline points by Visvalingam-Whyatt, about 8 interior points on a staggered grid (20 medium, 45 high). After simplifying, each edge is pushed out past the pixels it skipped, so the art is never cut. Specks under 0.2% of the biggest shape are dropped. [`meshgen.js:404`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/src/core/meshgen.js#L404)

- Solves: The push-out step is what most home-made outline meshers miss.
- Check: Share of solid pixels inside the hull must be 1.0.

### Motion checks a script can run

Sample at 30 fps. Warn when a bone origin moves more than 80 units or turns more than 45 degrees in one frame; for loops (idle, walk, run, breath) when first and last pose differ by more than 0.5 unit or degree or an attachment differs; when a key names a missing attachment; when rotate keys sit on an IK chain. Scale the 80 to the art size. [`authoring.js:428`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/src/mcp/authoring.js#L428)

- Solves: A valid file can still move badly.
- Check: rigby call lint_animations --path hero.rigby

### Motion numbers for 2D characters

2 to 6 degrees reads as breathing, 10 to 20 as a gesture, 30 or more as an action. Delay chest, head, arms and hair 0.05 to 0.15 s after each other. Idle 2 to 3 s with feet still. Walk about 1 s, mirrored at half; the planted foot moves back at even speed (linear keys). Author's guidance, not measured. [`animation.md:81`](https://github.com/jaisurya-dev-art/rigby2d/blob/60bbd6a070858fc81e3883ea8d541e40a32a5591/skills/rigby2d/references/animation.md#L81)

- Solves: Concrete start values for keyframes written as text.
- Check: Render frames at first, middle and last key.

## What nobody has read

- runtimes/, editor UI, constraints, state machines, film, binary format: not needed to author a rig
- most of src/mcp tools and src/cli source: docs cover the commands
