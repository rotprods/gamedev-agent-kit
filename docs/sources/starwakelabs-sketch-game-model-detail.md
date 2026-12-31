# starwakelabs-sketch/game-model-detail

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

14 Chinese detail prompts with real construction logic; no code, nothing tested.

| | |
|---|---|
| Repository | [starwakelabs-sketch/game-model-detail](https://github.com/starwakelabs-sketch/game-model-detail), commit `bb7b777a93` |
| Licence | no licence file: learn the idea only |
| Verdict | **learn**: take the ideas, not the code |
| Read | all of it: 17 of 17 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["router"]
  n1["building prompts"]
  n2["prop prompts"]
  n3["check prompts"]
  n4["source model"]
  n5["two cameras"]
  n6["grey model test"]
  n7["before and after"]
  n0 -->|calls| n1
  n0 -->|calls| n2
  n0 -->|calls| n3
  n0 -->|configures| n4
  n5 -->|feeds| n6
  n6 -->|checks| n7
```

- **router**: diagnose or edit (`skills/game-model-detail/SKILL.md`)
- **building prompts**: 01-05 (`skills/game-model-detail/references/streets.md`)
- **prop prompts**: 06-10 (`skills/game-model-detail/references/props.md`)
- **check prompts**: 11-14 (`skills/game-model-detail/references/review.md`)
- **source model**: edit at the generator, not the export (`skills/game-model-detail/SKILL.md`)
- **two cameras**: play view and side close-up (`skills/game-model-detail/SKILL.md`)
- **grey model test**: shape without texture (`skills/game-model-detail/references/review.md`)
- **before and after**: same camera and light (`skills/game-model-detail/references/review.md`)

## What we took from it

### Basket weave is a structure, not stacked tubes

Stand flat stakes around the rim (try 32 for a close-up, always an even number for plain over-under), run flat strips with width and thickness in front of one stake and behind the next, swap the order on the next row, check the loop closes, twist two strands for the rim and tie the handle to the frame. Step sideways along the rim: the overlaps must change. [`props.md:10`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/props.md#L10)

- Solves: Baskets look like rubber hoses.
- Check: Side step capture: which strip hides which changes.

### A cart is placed by its contact points, not by its origin

Sample the real ground under the lowest band of each wheel rim and under the feet; set height and tilt of the whole body from them; never stretch one wheel; spin wheels once around the axle to see wobble and clipping; then report gap or penetration with units. [`props.md:24`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/props.md#L24)

- Solves: Floating wheels on slopes.
- Check: View the tyre gap from road height.

### Test a window from a grazing side view

Render the nearest window from the front and along the wall: the near frame must hide part of the far glass. Build inner reveal, head, a sill that slopes out with a drip edge, frame set into the wall and glass behind a bead. If it is still flat from the side, check depth, normals and back-face culling before touching reflections. [`streets.md:22`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/streets.md#L22)

- Solves: Windows look like black paper.
- Check: The side view shows occlusion.

### Vary shops by use, not by random scale

Give three neighbour houses a use each (bakery flue and jettied floor on brackets, fish shop stone slab and drain, warehouse wide door and hoist beam over the upper door), differ bay width, eave height, ridge direction and setback, keep shared materials; with textures off they must still be told apart. [`streets.md:13`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/streets.md#L13)

- Solves: A street of copies.
- Check: Grey-material capture from both ends of the street.

### Wet ground is a mask with three states

Place wetness from hollows, ruts and drainage; dry stone keeps grain, damp stone is darker and smoother, puddles also flatten the micro normal with a soft edge; stone stays non-metal. View the mask first: road crown and raised stones should be drier. [`review.md:17`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/review.md#L17)

- Solves: After rain the street looks varnished.
- Check: Show the wetness mask, then walk with and against the sun.

### Find which layer pops before raising distances

On a fixed route, decide whether the whole building, the small geometry, texture sharpness or shadow vanishes. Whole building: check level loading, instance bounds, cull distance, proxy cover. Detail: compare projected ridge, window holes and base between LODs for pivot, scale and outline offsets. Run twice at play speed and turn fast; record first load and cached separately with peak frame time and VRAM. [`review.md:29`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/references/review.md#L29)

- Solves: Raising every draw distance costs performance and may not fix it.
- Check: The same route shows no pop.

### Geometry only where the outline, occlusion or contact changes

Make geometry for what changes silhouette, occlusion or contact; texture what is only fine grain at play distance; edit the generator or source model, not an export that the next build overwrites. [`SKILL.md:22`](https://github.com/starwakelabs-sketch/game-model-detail/blob/bb7b777a93132b1c386cbc18ee8e62c457323e15/skills/game-model-detail/SKILL.md#L22)

- Solves: Polygon budget spent where nothing shows, and lost edits.
- Check: Grey view at play camera before and after.

## What nobody has read

Nothing is left.
