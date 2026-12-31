---
name: model-real-place
description: Use when modelling a real place, city, street, building or its interior in Blender at real size (1:1) from photos, satellite images, OpenStreetMap, LiDAR or official maps, or when someone pastes images and asks for a photorealistic replica. For a statue, castle, tower or ruin use model-monument; for a beach, cliff, cave or canyon, model-natural-place; for a large building with rooms, a shop or a shopping centre, model-real-building. Also in Spanish - modelar un lugar, ciudad o edificio real en Blender, por dentro y por fuera.
---

# Model a real place at 1:1

Build a real place in Blender from open data and photos, inside and out, at real size, with every
choice written down. Speak the user's language. `$SKILL` below is the folder of this file
(`${CLAUDE_SKILL_DIR}` in Claude Code).

Fixed rules, unless the user says otherwise:

- **Real size.** One Blender unit is one metre. The data gives the size, never the eye.
- **No people.** No NPCs, crowds or faces. Leave signs of life: a moved chair, a wet floor.
- **Three to six small easter eggs**, tied to the history of the place, out of the first view.
- **Say what is true.** Each part is *measured*, *seen in a photo*, *inferred* or *invented*.
- **Write down each choice** that the user did not make, with the options you left, *when you make it*. A
  list written at the end is made up.

If the superpowers skills are installed, use them to plan and to verify. This skill works without them.

## 1. Start

Ask only for what is missing: the place, the photos, and whether it is for images or for a game. Then
go on without waiting: data comes first, and photos can arrive later.

```bash
python3 "$SKILL/scripts/new_project.py" my-place --place "Temple of Debod, Madrid" --kinds building interior
```

Kinds: `building`, `interior`, `city`, `landscape`, `prop`. This makes `BRIEF.md`, `PROGRESS.md`,
`DECISIONS.md`, `SOURCES.md` and `TASTE.md`. If the user has a taste file or notes from earlier work,
read them now: they win over ours. After a break, read `PROGRESS.md` first.

The scripts for Blender run with `blender -b`, as below. With the Python package `bpy` and no Blender,
run them with `python3` and the same arguments without `--`: the first lines of each script show how.

## 2. Get the real measures

```bash
python3 "$SKILL/scripts/fetch_place.py" --lat 40.42404 --lon -3.71776 --radius 150 --out my-place/data
blender -b -P "$SKILL/scripts/base_scene.py" -- my-place/data my-place/scene/base.blend my-place/renders/base.png
```

Open `base.png`. The volumes must sit on the roofs of the aerial photo. Green heights are measured.
**Yellow ones are a guess from the number of levels, and red ones are not known**: find them (LiDAR,
plans, a published figure, a photo with something of known size) and write where they came from. What
the map does not have, such as pools, steps or trees, is read from the aerial photo. Other countries, LiDAR and photo measuring:
[references/data.md](references/data.md).

Check the ground too, before anything stands on it. Public grids keep some roofs as ground (needs numpy):

```bash
python3 "$SKILL/scripts/check_elevation.py" my-place/data/terrain.json my-place/data/place.json --fix my-place/data/terrain-fixed.json
```

It finds roofs kept as ground, pits, spikes, missing cells and a turned grid. Compare each one with the aerial photo: a real mound looks
like a roof, and in a steep old town one building in nine was reported. Name the right ones with `--keep`. To use the copy, keep the first
file as `terrain-raw.json`, rename the fixed one to `terrain.json` and run `base_scene.py` again.

With photos, solve where each one was taken from **before you model**. It gives the heights that the map does not have.
Then a pixel of the photo is a place in metres, and a camera of the scene shows the same view:

```bash
python3 "$SKILL/scripts/photo_camera.py" solve my-place/data/front.json my-place/data/cameras.json CAM_front
blender -b my-place/scene/place.blend -P "$SKILL/scripts/photo_camera.py" -- add my-place/data/cameras.json
```

How to choose the points and read the result: "The camera of a photo" in `data.md`.

Then make a table in `BRIEF.md`: each photo, what it proves, and which sides no photo shows. If there
are no photos, ask for them once and go on: the outside from above can be exact, and the facades and
the inside are *inferred* until a photo comes. Say so in the hand over.

## 3. Look before you make

For each material, plant or prop, in this order: the user's own library, the free catalogue, CC0
sites, and only then make it. Rules and sites: [references/assets.md](references/assets.md).

```bash
python3 "$SKILL/scripts/find_assets.py" bench --type model --max-faces 50000
```

## 4. Build in stages

Write the scene with Python files that rebuild it from zero, so any step can be repeated. Finish one
stage, render it, open the picture, name its worst defect, fix it, and go to the next.

Start each build from `base.blend`. It has the collection `REF_place`, hidden from renders, to measure
against, and an empty collection `MODEL` for your work. Change its light and sky for yours, and add
cameras at eye level (about 1.6 m) with a name for each view. Then render the same views each time:

```bash
blender -b my-place/scene/place.blend -P "$SKILL/scripts/views.py" -- my-place/renders round-01 --sun 2026-06-21T19:30+02:00
```

1. **Grey model.** Outside, then floor plans, then inside. One grey material.
2. **Depth and joints.** Openings, thickness, edges, what holds what.
3. **Materials.**
4. **Light.** The sun of that latitude, date and hour: `--sun` puts it there.
5. **Detail, wear and surroundings.** Then the easter eggs.

With a solved camera, compare the grey model with outlines drawn on the photo. It takes seconds and no render:

```bash
blender -b my-place/scene/place.blend -P "$SKILL/scripts/judge_outline.py" -- outlines.json
```

For natural rock (a cave, an arch, a pillar, a cliff) read [references/rock.md](references/rock.md) before the grey model: it
has a technique for each mass and `rock_from_photos.py`, which builds the shape from the outlines.

If something moves, the end must meet the start:

```bash
blender -b my-place/scene/place.blend -P "$SKILL/scripts/check_loop.py" -- --cameras CAM_photo1
```

Each script explains its files at the top. What makes each part look real or false: [references/detail.md](references/detail.md). Mark the
objects so that they can be measured: `osm_id` on the walls of a building, `on` with the name of the
object that holds it, `source` on what others made.

## 5. Improve in a loop

After each stage, and again on the whole: check, criticise, fix the worst thing. Roles, limits and
when to stop: [references/loop.md](references/loop.md).

```bash
blender -b my-place/scene/place.blend -P "$SKILL/scripts/check_scene.py" -- my-place
```

It fails on wrong units, a footprint more than 0.5 m off, things that float, people, missing textures
and assets without a licence. It does not know if the scene looks good: for that, open the renders.

Streets have their own check. Name the ground, the roads, the walks and the buildings, as objects or collections. Leave out bridges,
tunnels and stairs:

```bash
blender -b --factory-startup --python-exit-code 2 -P "$SKILL/scripts/check_streets.py" -- my-place/scene/place.blend \
  --ground REF_terrain --roads ROADS --walks WALKS --buildings HOUSES
```

It gives the coordinates of road over or under the ground, cracks, steps, doubled surfaces, steep walks, and buildings that float or are
buried. It does not see gaps over 5 cm. Plain strips along the lines of the map always fail it, because they lie on each other at each
junction: join them first. On a real steep town, strips with a point every 8 m were under the ground in 4612 places, and with one every
metre and five across in 1838.

**After an export, compare every copy**, above all plants and stones placed by nodes. Counting them is not enough:

```bash
python3 "$SKILL/scripts/check_copies.py" my-place/scene/place.blend my-place/export/place.glb
```

It reports copies that are missing, extra, turned, resized or of another kind. For an exporter of your own, `--write copies.json` gives
the list that Blender really draws. It compares names of meshes, so keep them in the export.

## 6. Hand over

The final message has, in this order:

1. The scene, the renders and how to rebuild it.
2. Real size: the lines of `check_scene.py`, and what was *not* measured.
3. What is inferred or invented, above all the interiors.
4. **Decisions that were not in the request**: all of `DECISIONS.md`, with the other options.
5. Where the easter eggs are.
6. Credits from `SOURCES.md`, and what each licence does not allow.
7. The worst defect that is left.
