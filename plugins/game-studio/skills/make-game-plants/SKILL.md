---
name: make-game-plants
description: Use when a game or 3D scene needs trees, bushes, grass, a lawn, a park or a forest, when plants look like flat cards, clones or plastic, when far trees go thin or pop, when wind looks wrong, or when vegetation is slow.
---

# Make game plants

## 1. Decide

Species and season, the nearest and furthest camera, wind, if the sun moves, and milliseconds for plants. Leaves need real meshes only
within about 20 m. Scanned plants are often the quickest: [where to get them](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/where-to-get-assets.md).

## 2. Find the fault before the colour

| You see | Cause | Do |
|---|---|---|
| Trees glow on bright ground | No shade under the crown | Darken sky light under crowns, for ground, walls and people |
| All trees are one | Too little variety | Vary height, spread, lean and pruning first |
| Flat cards | Leaves lie on a shell | Leaves on twigs; turn each before baking a card |
| Lawn like paint | One green, wide blades | Straw, clumps, and soil that shows |
| Thin far trees | Coverage lost in small mipmaps | Scale alpha until coverage matches level 0, for each view |
| Black crowns | No light through leaves | Sky light and transmission, not brighter leaves |
| A flash at the switch | Two leaf shaders, or colour that differs | One leaf material at all distances |

Path trace the same tree with the same light. If it looks real there, repair the shading. If not, repair the model.

## 3. Order

1. Fixed cameras and frame time.
2. Light and shade under the crowns.
3. **One** good near tree: trunk that swells at the foot, forks, gaps, no leaf without a twig.
4. Far levels made from that tree: near, cards, impostor.
5. Several variants (start with three: idea), with sizes from a survey or a photo.
6. Grass: fixed rank for each blade, so the same ones leave first; fade into ground of the same colour.
7. Wind: one field for everything, with gusts that cross. The root stays still, shadows move too, and bounds include the largest movement.
8. Cost along a whole row, then in cells by species.

## 4. Accept it

- [ ] From eight directions, near and far have the same outline, and their area and lightness agree
- [ ] When fewer leaves stay, each grows by 1 / √(share that stays), and by no more than 1.41 times
- [ ] Walk away slowly: no pop, no shimmer, and the lawn keeps its mean colour at 3, 8, 14 and 25 m
- [ ] No two neighbours are equal
- [ ] Time with plants on and off fits the budget

If step 2 changes nothing on screen, find out why before you model more.

Leaf values, impostor formulas, grass and wind: [foliage](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/foliage.md). Cost:
[performance](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/performance.md).

## Status

Read in the code of Earth Online, two impostor libraries and the Godot documentation. We have not built a plant with this skill.
