# achimala/dream-loop

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Target-image loop with a judge rubric and a safe paid-job helper; the rest is prose.

| | |
|---|---|
| Repository | [achimala/dream-loop](https://github.com/achimala/dream-loop), commit `9bddb901f7` |
| Licence | MIT |
| Verdict | **learn**: take the ideas, not the code |
| Read | all of it: 47 of 46 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["entry"]
  n1["low-tier loop"]
  n2["judge loop"]
  n3["asset ladder"]
  n4["fal recipes"]
  n5["batch helper"]
  n6["capture server"]
  n7["helper tests"]
  n0 -->|configures| n2
  n0 -->|configures| n1
  n2 -->|calls| n3
  n3 -->|configures| n4
  n4 -->|calls| n5
  n6 -->|feeds| n2
  n7 -->|checks| n5
```

- **entry**: target image and time budget (`SKILL.md`)
- **low-tier loop**: orchestrate 3 builder passes (`references/plus-mode/workflow.md`)
- **judge loop**: build, shot, judge, repeat (`references/pro-mode/workflow.md`)
- **asset ladder**: download, image-to-3D, Blender, code (`references/pro-mode/assets-3d.md`)
- **fal recipes**: two endpoints and states (`references/fal.md`)
- **batch helper**: submit and collect GLBs (`scripts/fal-batch.mjs`)
- **capture server**: saves PNG posted by the page (`scripts/preview-server.py`)
- **helper tests**: mocked queue (`scripts/fal-batch.test.mjs`)

## What we took from it

### Paid job states that prevent double spending

Save state submitting before the POST. Never resubmit a job that has a request id or is submitting or uncertain. On error: not-submitted only if the connection never happened (ENOTFOUND, ECONNREFUSED, connect timeout...), rejected for HTTP 400, 401, 403, 404, 405, 422, otherwise submission-uncertain. Result and download failures retry the same URLs. [`fal-batch.mjs:142`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/scripts/fal-batch.mjs#L142)

- Solves: An agent that retries a timeout buys the same model twice.
- Check: Mock a network timeout and run submit twice: one call.

### Check a downloaded GLB is complete

Require length >= 20, magic glTF, version 2 and the header length equal to the byte count; write to .part and rename. [`fal-batch.mjs:133`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/scripts/fal-batch.mjs#L133)

- Solves: A truncated file or an error page saved as .glb.
- Check: Truncate a GLB by one byte: the check fails.

### Judge rubric with stall rules

A fresh judge gets screenshot, target, previous screenshot and verdict, and scores composition 0-3, lighting 0-3, materials 0-3, details 0-1. Stop at 8 or more with acceptable FPS. If the best score has not risen 1 point in 2 rounds, or the same gap is named twice, change the whole approach; if that fails, ask the user. Note the previous verdict can anchor the judge. [`workflow.md:45`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/references/pro-mode/workflow.md#L45)

- Solves: Stops endless small tweaks.
- Check: Log scores per round and apply the two rules by script.

### Ask for a screenshot, not concept art

The target image prompt must ask for a real in-engine screenshot and avoid words like concept art, cinematic shot or painting. For an existing game, edit its current screenshot so the target keeps the layout. [`SKILL.md:38`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/SKILL.md#L38)

- Solves: A target no real-time renderer can reach, or a different game.
- Check: Check the target keeps the camera and the HUD area of the current build.

### Cut each asset out of the target image before image-to-3D

Pass the whole target to the image model and ask for a clean image of one asset on a plain or transparent background; use that as the image-to-3D input. Then check scale and orientation of the GLB in the scene. Suggested budgets: face_limit 200000 and about 0.30 USD for hero assets, about 0.02 USD with texture 1024 for props (author figures). [`assets-3d.md:25`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/references/pro-mode/assets-3d.md#L25)

- Solves: Assets generated from text do not match the target.
- Check: Place the asset and compare the same crop.

### Let the orchestrator fix bugs only, not looks

Builders get a fresh context, the latest screenshot and the target and implement without testing; the orchestrator runs the product, fixes loading and orientation errors only, screenshots, and repeats 3 times before asking the user. [`workflow.md:23`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/references/plus-mode/workflow.md#L23)

- Solves: Keeps the expensive context small and roles clear.
- Check: Count the rounds; diff of orchestrator touches only bug fixes.

### Page posts its own canvas to a local capture endpoint

A small server serves the project and accepts POST /__capture with a PNG (8 bytes to 20 MB, signature checked), saving a timestamped file and latest.png, bound to 127.0.0.1. [`preview-server.py:13`](https://github.com/achimala/dream-loop/blob/9bddb901f7d071cfefdd21e264267c757177a9df/scripts/preview-server.py#L13)

- Solves: Screenshots of a WebGL app without a browser tool.
- Check: POST canvas.toBlob output and open latest.png.

## What nobody has read

Nothing is left.
