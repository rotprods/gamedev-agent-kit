# Real place modeler

A plugin for Claude Code that models a real place in Blender at real size: buildings inside and out, cities, natural places
and monuments. Say:

> Model the Temple of Debod in Madrid 1:1 in Blender, inside and outside.

and paste your photos and satellite images, or add them later.

![Four renders of a temple in Madrid](../../docs/images/real-place-draft.jpg)

The picture is a first draft by one agent, without photos. The footprints match the map within 0.5 m.
[More about it](../../docs/real-places.md).

## Install

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit --sparse .claude-plugin plugins
```

```bash
claude plugin install real-place-modeler@gamedev-agent-kit
```

[Superpowers](https://github.com/obra/superpowers), by Jesse Vincent, helps with planning and checking.
It is in the same catalogue as a link to its own repository. Skip this if you already have it:

```bash
claude plugin install superpowers@gamedev-agent-kit
```

You need Blender 5.0 or later and Python 3.11 or later. The scripts for rock and for monuments also need
`pip install numpy scipy scikit-image opencv-python-headless rasterio`. With other agents, copy the folder
`skills/model-real-place` to where they keep their skills: it does not need the rest of the plugin. The other two skills use
some of its scripts, so copy it with them.

## What is inside

| Part | What it does |
|---|---|
| [`SKILL.md`](skills/model-real-place/SKILL.md) | the master skill: six steps from the request to the hand over |
| [`model-natural-place`](skills/model-natural-place/SKILL.md) | a second skill, for land, water, plants and animals: recipes with numbers and a gate for each step |
| [`model-monument`](skills/model-monument/SKILL.md) | a third skill, for statues, castles, towers and ruins, with three scripts: camera from the hills, sculpture by code and haze |
| [`model-real-building`](skills/model-real-building/SKILL.md) | a fourth skill, for large buildings with rooms, shops and shopping centres, with a checker for the plan and `finish.py`, which finds flat colour and gives it grain |
| [`taste/`](skills/model-real-place/taste) | reusable taste: a core, and one file each for buildings, interiors, cities, land and props |
| [`templates/`](skills/model-real-place/templates) | brief, progress, decisions with their other options, sources |
| [`references/`](skills/model-real-place/references) | data, assets, natural rock, details that look false, and the improvement loop |
| [`scripts/`](skills/model-real-place/scripts) | get the data, find the camera of a photo, make the base scene or a rock from its outlines, search assets, measure the result |
| [`agents/`](agents) | builder, art director, judge and a cheap background helper that looks for assets |

Each project gets its own copy of the taste, because it changes with the place.

## What it cannot do

- Say that something is real when nobody measured it. Unknown heights are red in the base scene, and
  interiors without plans or photos are marked as inferred.
- Download LiDAR from the Spanish IGN by itself: the site asks for a person. You download the files and
  the script reads them.
- Give an aerial photo outside Spain: paste one.
- Judge beauty with a number. The check measures size, contact, people, files and licences.

## Checked

- The data scripts ran in Madrid and Paris in December 2026, and the Blender scripts with Blender 5.0.1.
- An agent with no other help used the whole skill on a small temple in Madrid, outside and inside, with
  no photos and two rounds of improvement. The mapped buildings ended within 0.5 m. Reliefs, capitals and
  trees were still generic: without photos the result is a draft.
- A known monument with photos, in three rounds: the heights kept from the builder came out within 1 %, and a blind judge
  still knew the render from the photo, by its trees. All the numbers are in the
  [example](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/real-place-example.md).
- LiDAR was tried with one real file, from Washington, D.C. Files of the Spanish IGN were not tried.
- `model-natural-place` and `model-monument` were compared with written plans only. The rock method was tried with invented
  shapes. Nobody has made a new real place with any of the three yet.
- `model-real-building` was compared with written plans. Its shop guide was tried by modelling one invented shop: the first
  version lost against the shop made without it, and the corrected one won by a little (9.5 to 8 of 12). One shop for each version.
- The loop with several agents at the same time was not measured against one agent alone.

The code and texts are MIT. Data and assets that you download keep their own licence.
