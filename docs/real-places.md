# Model a real place

The plugin **real-place-modeler** turns a request such as this one into a Blender scene at real size:

> Model the Temple of Debod in Madrid 1:1 in Blender, inside and outside. No people, few easter eggs.

It has three skills. This page is about the first one:

- [model-real-place](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-real-place/SKILL.md): buildings, interiors and cities. Also
  [natural rock](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-real-place/references/rock.md)
  from the outlines of its photos.
- [model-natural-place](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-natural-place/SKILL.md): beaches, wetlands, hills and
  canyons, with their plants and animals.
- [model-monument](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-monument/SKILL.md): statues, castles, towers and ruins, with their
  surroundings.
- [model-real-building](https://github.com/rotprods/gamedev-agent-kit/blob/main/plugins/real-place-modeler/skills/model-real-building/SKILL.md): large buildings that you walk into, shops and
  shopping centres, and the finish pass of an interior.

See [a monument from start to end](guides/real-place-example.md), with its measures and what failed.

## Install it

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit --sparse .claude-plugin plugins
```

```bash
claude plugin install real-place-modeler@gamedev-agent-kit
```

You need Blender 5.0 or later. For rock and monuments, also
`pip install numpy scipy scikit-image opencv-python-headless rasterio`. The network must reach OpenStreetMap and, in Spain, `servicios.idee.es` and
`www.ign.es`.

## What happens

**1. It gets the real measures.** Ground, buildings, roads, water and walls come from open data. Green
volumes have a measured height, yellow ones are a guess from the number of floors, and red ones are not
known.

![Base scene of a park in Madrid with coloured volumes on an aerial photo](images/real-place-data.jpg)

**2. It looks before it makes.** First your own library, then a catalogue of free assets, then CC0 sites.
It makes only what is missing.

**3. It builds in stages.** Grey model, depth, materials, light, details. After each stage it renders the
same views, looks at them and fixes the worst thing.

**4. It checks.** A script measures the footprint and the height of each building against the data, and looks
for things that float, people, missing files and assets without a licence.

**5. It tells you what it decided.** You get the list of choices that were not in your request, with the
options it left, and what is measured, seen in a photo, inferred or invented.

![Four renders of the temple: pool, aerial view, shrine and vestibule](images/real-place-draft.jpg)

*This is a draft by one agent, without any photo and with two rounds of improvement. The footprints are
within 0.5 m of the map. The columns, the trees and the stone are generic, because nobody gave it photos.*

## How to get a better result

- **Paste photos.** They decide more than anything else. One of each side, one of each room, and one with a
  thing of known size, such as a door.
- **Give a taste file** if you have one from earlier work. It wins over the one of the plugin.
- **In Spain, download the LiDAR files** when it asks you. They give the real height of roofs.
- **Say what it is for.** Still images and a game need different scenes.
- Ask for **several agents** if you want a separate art director and judge. It costs more.

## Credits of the pictures

Aerial photo and terrain: © Instituto Geográfico Nacional de España, CC BY 4.0. Buildings, roads and water:
© OpenStreetMap contributors, ODbL.
