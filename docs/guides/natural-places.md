# A real natural place: rock, water, plants and life

For a canyon, a river, a cave or a coast that exists. It comes from one pool in a canyon, modelled at real size with
code in Blender 5.3, on a laptop with 8 GB of memory. It took about four hours of work, without the video. For
buildings and streets see [Scenes and levels](scenes-and-levels.md).

The plugin [real-place-modeler](https://github.com/rotprods/gamedev-agent-kit/tree/main/plugins/real-place-modeler)
has the scripts named here. Its skill
[model-natural-place](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-natural-place/SKILL.md)
adds shores, still water, ground, scrub, animals and reduced maps, from three more places.

## The order

Do not go on until the test of each step passes.

| Step | What you make | Test |
|---|---|---|
| 1. Data | Map, aerial photo, height of the ground, all the photos | A table: what each photo proves |
| 2. Cameras | One camera for each photo | Points that you know fall on their pixel: `photo_camera.py` |
| 3. Shape | Rock, bed of the river, cave | The outline of the sky and of the water: `judge_outline.py` |
| 4. Sun | Direction of the light of each photo | Lit and shaded areas, all at once |
| 5. Water | Depth, colour, waves, waterfall | The colour comes from the depth |
| 6. Plants | Species, each one where the photo has it | Nothing hides the main thing |
| 7. Life | Fish, birds, insects | Alignment and speed in m/s |
| 8. Time | Everything repeats | `check_loop.py` |
| 9. Walk | Cameras where there is no photo | No empty background, nothing floats |

Show a picture after step 3, in plain grey. It is the cheapest moment to hear "that is not the place".

## Cameras first

A photo with its camera solved is a tool to measure. Each pixel is a line, and the line meets the model at a place
in metres. We used it to place the plants, the stones, the edge of the shore and the animals.

[Solve all the cameras at the start](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/real-places/solve-the-camera-of-every-photo.md).
If there is a 360 photo, you can also
[get a plan from it](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/real-places/get-a-plan-from-a-360-photo.md).

## Rock

**Use a volume, not a height map.** A height map has one height for each place, so it cannot have a cave, a crack or an
overhang. Write a function that says how far a point is from being air. Join simple shapes with a soft minimum and
maximum: the walls, the cave as ellipsoids, the crack as a slab, the boulders.

**Judge the function, not the mesh.** Rays against the function take seconds and a mesh takes minutes.
[How to do it](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/judge-the-shape-before-you-mesh.md).

**If one outline does not fit, take the pieces away one at a time.** Eight stones took 70 seconds, and one of them was
the problem. It ended up 43 % smaller.

**Detail, from big to small:** blocks of three sizes with their own angle, a few long ledges at unequal distances, small
chips, and the relief of a scanned rock. [Noise goes last](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/rock-needs-steps-and-blocks.md).

**Make the mesh in blocks.** Ours had 26,220 blocks, and only 6,500 had surface. A coarse pass finds them. Six processes
made about 5 million triangles, with voxels of 7.5 cm, in 2 to 5 minutes. Then delete the loose pieces.

**Save why each place looks as it does.** Next to each vertex we stored how wet it is, how closed, and how much moss and
lichen it can have. The material reads those numbers, so dirt always has a cause.

## Water

- Multiply what is seen below by `exp(-k * depth)`, with one `k` for each colour. Red goes first. Ours were 1.25 for
  red, 0.34 for green and 0.46 for blue. They were fitted to one place by eye and are not physics.
- Add a veil of the colour of the water that grows with the depth.
- We chose this in place of a real volume to save noise and time. We did not try the volume.
- Rivers over a whole map: [rivers, roads and boats](rivers-roads-and-boats.md).
- For a beach with breaking waves see [surf and shore](surf-and-shore.md). Waves are smaller in the shallows. The light patterns on the bed are there only.
- If the colour is wrong, [measure the depth first](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/light-and-materials/check-the-shape-when-the-colour-is-wrong.md).
- A river needs a bed below its surface all the way. Ours had rock up to 1.5 m above the water, and it looked dry from
  above.
- [Falling water speeds up](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/animation/let-falling-water-speed-up.md).

## Plants

- Mark each plant on the photo and send a ray. Where no photo looks, use the green of the aerial photo.
- Hanging plants are a mass against the wall, with roots of unequal thickness. Equal threads look like a curtain.
- Remove those that cross the line between the main camera and the main thing.
- Moss is geometry, not green paint.
- One gust crosses the whole place and moves leaves and water together. If each plant has its own shake, it looks
  like electricity.

## Life

Simulate once, save the positions, and play them. Then the scene opens without add-ons.

- [Measure how aligned a group is](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/animation/measure-how-aligned-a-group-is.md).
- Several sizes, a lighter belly, and nobody poses for the camera.
- Give each insect its own start. Our 30 water striders jumped at the same moment.
- [Rest each thing on the final mesh](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/rest-objects-on-the-final-mesh.md),
  and not on the function. The difference was 3 to 6 cm.
- At night, other animals. Ours kept the birds of the day.

## Light like a phone photo

A phone shows a dark cave and a bright sky at the same time, because it exposes each area. A render with one exposure
does not. Save the render with its full range (EXR). Take the brightness, blur it with a filter that keeps the edges, and
reduce the contrast of that blurred part only. The small detail stays. Use one strength for each kind of light.

[Find the sun with several conditions at once](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/light-and-materials/find-the-sun-with-several-conditions.md),
and again when the shape changes. Two photos of the same place are two days: keep the sun, the haze and the waves of each
one.

## Sound

- Put each source in its place, and mix for each camera: distance, which ear is nearer, and the echo of the walls.
- The main thing must be the loudest. Our waterfall was at -26 dB and the wind at -28.
- Bubbles made with code need the right decay. Ours was 8 per second at 1 kHz and it should be 87, so they lasted ten
  times too long. A formula that works out in dB is `0.043 f + 0.0014 f^1.5`.
- The sound must repeat with the picture, or be a whole number of times longer.

## A small computer

- [One view for each process](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/performance/render-one-view-per-process-in-8-gb.md).
- Delete from a copy the rock that the camera never sees. Ours went from 5.1 to 2.7 million triangles.
- Render a video in groups of 20 frames that can continue after a stop.
- Look in the folder after the first frame. We made some frames in a folder with a wrong name.

## What gives it away

Look for these first.

| You see | Do this |
|---|---|
| A waterfall with the same width all the way | several sheets, drops, foam |
| Fish that are black and equal | lighter, several sizes, spread out |
| Water of one colour | real depth and reflections |
| Plants in parallel lines | groups against the wall |
| Moss like paint | geometry |
| Rock like a cauliflower | blocks, joints, lichen |
| Light inside the cave | close the back and the roof |
| Bare hills behind | trees where the aerial photo has them |
| A shore like a drawn line | stones, shallows and mud, by depth |

## What we do not know

- The colour did not pass our own test: a mean difference of 16.6 (CIELAB), and 12 of 29 areas over the limit of 18.
- Nobody measured the depth of the real pool. Ours comes from its colour.
- There was no LiDAR. With it, step 3 should be shorter.
- It is one place. The numbers are an example and not a rule.
