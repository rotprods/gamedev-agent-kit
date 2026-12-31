# Scenes and levels

## A level that can be played comes first

1. Fix the numbers of the player: height, jump, reach, width of a door
   ([rooms and interface](rooms-and-interface.md) has the formulas).
2. Build the level in grey, on a common grid. Judge the way through it, the scale, the rhythm and what can
   be seen.
3. Play it. Do not work on the art of an area that nobody has played.
4. Never scale a modular part to fill a hole. Change the plan, or write down which part is missing.
5. For an interior, write the zones, the ways through and the distances before you place anything.

If the level comes from a real map, [measure the
curves](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/real-places/measure-the-curves-before-you-shrink-a-map.md)
before you choose the scale. A road with bends of 30 m had 7.6 m at 1:4.

## Build a scene in parts

- Fix one plan with coordinates in metres. After that, one file for each object or area.
- Put a rough version of each part in the scene soon, with the right position, size and colour. Improve it
  there.
- Split the code: textures, scene, render, final picture. A change of colour must not build the street again.
- Do not model what exists with a licence that you can use. See the skill `third-party-game-assets`.
- Repeated objects share one mesh. Fix the seed of every random number.
- Check each part in the real scene. [Some faults cannot be seen anywhere
  else](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/rest-objects-on-the-final-mesh.md).

## Render without losing a night

1. Try the movement in tiny frames, 384 px wide, and only 1 of every 6.
2. Save each frame in its own file, and skip those that exist. A stop then costs one frame.
3. Measure three frames before you start hundreds.
4. If only one object is wrong, render only its rectangle.
5. If memory is short, [render one view per
   process](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/performance/render-one-view-per-process-in-8-gb.md).

## From a video to a scene

1. Find the camera of one frame with clear edges, with objects whose size you know. In gary-hometown-3d, an
   error of 2 % of the width was accepted for near things and 3 % for far ones.
2. A video made by an AI moves doors and windows from one shot to the next. Agree on one plan that could
   exist.
3. Build it in grey and walk through it before any detail.
4. Export it, import it again and compare.

## From a scene to a game

A beautiful render is not a game that needs a conversion. A frame can take a minute offline. A game at 60
frames per second has 16.7 ms. Light, materials and geometry have to be made again for that time.
Collisions, controls, camera, rules, sound and menus are still missing.

Try the smallest thing first: one room, a character that walks, collisions, and the frame rate measured on
the target machine. Go on only if that works. A small example of the rules is in
[`lab/room-kit`](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/room-kit/README.md).
