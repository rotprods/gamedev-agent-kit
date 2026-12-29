# Assets: find first, make last

1. **The user's library** and earlier projects, all branches included.
2. **AssetGraph**, 114 free Blendkit assets with licence and size: `find_assets.py`, or
   <https://rotprods.github.io/gamedev-assetgraph/>. Most are models. It has few materials (9), so an
   empty answer is normal: go to the next step.
3. **CC0 sites:** Poly Haven (textures, skies, models), ambientCG (materials), Kenney (simple props).
   For sound, Freesound with the CC0 filter.
4. **Make it**, when nothing fits or when it is what people will remember of the place.

If a site is refused by the network or needs an account, say which one and go to step 4. A stone, plaster,
concrete or earth material made with nodes is enough for a first version: real joints in the geometry or
in a brick texture at the measured size, two noises of different size on the colour (metres and
centimetres), roughness that follows the same noise, a small bump, and dirt where water stops. Break the
repetition: no two blocks with the same tone.

## Before a download enters the scene

- Read the licence on the page of that asset, not on the front page of the site. No licence means no.
- Blendkit *Royalty Free* lets you use the asset in a render or a game, but not give the asset itself
  away. Do not put its files in a public repository. *CC0* has no such limit.
- *Non-commercial* and *editorial* assets are out unless the user accepts them.
- Real brands, plates and works of art: change them for invented ones.
- Add a row to `SOURCES.md` with the exact file name. `check_scene.py` looks for it.
- Check its real size in metres, its number of faces and its normals. Free models are often 100 times
  too big, or thousands of faces too heavy.

One asset that everybody knows spoils the place. Change its colour, wear or shape, and do not repeat it
where two copies fit in one view.

## A cheap helper

If you can start agents, send `asset-scout` in the background with a list: name, real size, where it is
seen from. It returns candidates with licence. It does not decide and does not touch the scene. Look at
its findings when you need them, not before.
