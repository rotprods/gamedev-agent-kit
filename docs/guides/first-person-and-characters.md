# Hands, first person and characters

For a third person camera indoors see [rooms and interface](rooms-and-interface.md).

## Hands on an object

1. Close each finger until it touches the part, and save that pose. Do not place fingers by eye.
2. Measure two things: the deepest point inside the part, and the share of vertices inside. 22 mm with 1 %
   of the vertices is one bad finger, not a bad hand (measured).
3. Grip and trigger compete. Try several heights of the hand and add up both costs. When we looked only at
   the grip, the index finger ended too low.
4. Turn the hand from the elbow. If you fix only the hand, the forearm twists.
5. Model the forearm until it is well outside the picture.
6. For acceptance numbers and a way to fit the grip, see [a person up close](people-up-close.md).

## First person animations

- Look at each one at the start, in the middle and at the end, from the camera of the player. Our forearms
  looked hollow only while reloading.
- Record the animation from the same logic that the game uses, so that times and sounds agree.
- Check the join of the clips that repeat.
- Do not ask an agent to invent an animation through an editor connector. Use it to set up rigs, sequences
  and animation Blueprints.

## A whole character

The order that artists use. Each step fixes the one after it, so going back is expensive:

1. Concept, with front and side views at the same scale.
2. Grey shapes.
3. Sculpture.
4. New topology, with loops of edges around shoulders, elbows, knees, mouth and eyes: the mesh will bend
   there.
5. UVs, with the seams where nobody looks and the same texture density everywhere.
6. Baking and textures.
7. Hair. Choose cards or strands at the start: their cost in the game is not alike.
8. Rig, and then the engine.

The last step looks like a formality, and it is where many serious faults appear.

[The video that we took this from](https://www.youtube.com/watch?v=sKaz2bQzMCQ) says that the main character of a large game takes several specialists from
3 to 6 months. It is a promotional video, and we have not checked the number. Without that team, start from
MetaHuman or from a base mesh with a licence that allows it. We have not made a full character with this
method.
