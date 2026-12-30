# What makes it look real, and what gives it away

Look at the scene as a visitor: at eye height (1.6 m), walking, and from the side. Take the worst thing
in the main view and fix that one. For each problem: how to see it, and what to do.

## Buildings

**All the houses look the same.** Paint everything grey: can you still tell them apart? The difference
is in use and age. A bakery needs a flue, a store a wide door and a beam to lift goods. Change bay
widths, eaves and roof lines for a reason. Do not stretch copies at random.

**Windows look printed.** Look along the wall. You must see the side of the hole, 15 to 40 cm deep in an
old wall. Then the frame, set back, the glass behind its bead, and a sill that leans out with a drip.
Behind the glass there is a room, a curtain or a blind, never black.

**Paper roofs.** From the street you see the edge of the roof. It needs rafters or a cornice, the
thickness of the tiles, a gutter with its pipe, and a proper end at the ridge and at the chimney. Real
tiles near the camera, a normal map far away.

**Arches and gates.** Wedge-shaped stones that rest on the sides, and a real tunnel with its ceiling.
Walk through both ways: no gaps of light, no missing back.

**Knife edges.** Nothing real has a perfect edge. Bevel in relation to size and material: some
millimetres on metal and planed wood, one or two centimetres on worn stone. If a flat face looks
swollen, fix the normals before you add more bevel.

**Joints of cut stone.** Count the rows of stones in a photo, and draw the joints in the material with a UV map in
metres. A joint of 7 mm cut in the mesh costs millions of faces and shows the same from 20 m. Cut only the steps and the
edges that make a shadow.

**Marble with even dirt.** Compare the sides: the one that gets the sun is often white, and the one in the shade grey.
Dark crust goes on the ledges that take the rain, and stops below them. If no source gives the cause, write that it is
your reading.

**Classical orders.** Measure four heights in a solved photo: floor, top of the capital, cornice and ridge. Columns get
thinner towards the top. The volutes of an Ionic capital look to the front, and turn at the corner.

## Ground

**Flat paving.** Near the camera, separate stones with height, joints you can look into, and a base
below. Wheel tracks run on, the middle of the street is higher and the water goes to the sides. Collision
stays smooth.

**Things that float.** Each object names what holds it (`on`), and the check measures the gap. Sample the
ground under every leg and wheel, not only under the centre.

**Wet ground like varnish.** Three states: dry, damp and thin water. Damp is darker and smoother. Water
lies only in the low places, and hides the grain below it.

## Things near the camera

**Woven baskets, ropes, nets.** The strands must pass over and under for real: move the camera half a
step and the gaps change. Rope is several strands turned together, and its ends go somewhere.

**Barrels, carts, furniture.** Build it as a carpenter would: staves and hoops, hub and spokes, a frame
and then boards. The grain follows the length of each piece. Metal has thickness and rivets.

**Cloth and awnings.** Fix the points that hold it, then let it hang between them. Folds start at those
points and follow the pull. Give it a hem.

**Heaps of fruit, stones, books.** Small to big differences, put in with physics or by hand from the
bottom up. Ask of the top one: which ones hold it?

## Plants

They need real species of that place, with leaves as geometry near the camera. Groups and gaps, never
equal distances. Old and young, some dry. Trunks go into the ground with roots or a rise of earth.

**Trees give the scene away.** In our test with a monument, a judge knew the render by its pines in the three views,
before the stone. Flat pads of leaves on bare branches look made by a rule. Use a scanned or a good library tree near the
camera, or compare its outline with the photo as you do with a wall.

**Where a tree stands.** The map often has none. Take the foot of the trunk with `photo_camera.py pixel` in two photos.
With one photo only, the distance can be wrong by metres: write it.

## Rock and water

**Rock like dough or cauliflower.** Rock breaks in blocks. Make flat faces, joints and ledges at unequal
distances, and leave the noise for the end.

**Water of one colour.** Its colour comes from the depth. If it is wrong, measure the bed before you touch
the material. A river must have its bed below the water all the way.

**A waterfall like a ribbon.** Falling water speeds up and opens. Lay the texture in seconds since the edge
and not in metres, and use several sheets, drops and foam.

## Things that move

One gust moves leaves and water together. A group of animals in perfect order looks like an army. Check
speeds in m/s against the real animal, and the join of the loop with `check_loop.py`.

## Light and colour

- Get the light right before you touch the materials. It changes the picture most.
- Sunny shadows are soft at the far end, a little blue, and not black.
- Base colours are never pure black or pure white. Old white paint is about 0.6 to 0.7.
- Dirt has a cause: streaks under sills, damp from the ground up, polish where hands and feet go.
- Big dark stains look like a mistake. Keep wear small, on edges and where things rub.
- Distance takes contrast away. Add a little haze outside.
- Grain, glow and vignette go in at the end, in a separate step, and are hard to notice.

## Interiors

- You can walk it: doors of 0.8 m or more, stairs with real steps, 2.4 m or more of height.
- Light comes from the windows and the lamps that you can see. If you add a hidden one, write it down.
- Sockets, skirting boards, handles, switches, cables. Without them it is a stage set.
- Rooms in use: chairs a few degrees off, books of different heights, one door half open.

## From far to near

Far away keep the outline and the big colours. At middle distance, the depth of the openings. Near, the
tiles, rivets and weave. Do not spend triangles on what no camera sees. If it goes to a game, walk the
route twice and look for things that jump in.

## Prove that a change helped

Same camera, same light, same size of picture, before and after. Change one thing at a time. If two
things changed, say so.

---

Another good collection of prompts on this subject, in Chinese, is
[game-model-detail](https://github.com/starwakelabs-sketch/game-model-detail) by Starwake Labs. It has
no licence, so nothing of it is copied here. To use it, clone it outside your project and read it.
