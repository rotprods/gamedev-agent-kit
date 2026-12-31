---
name: make-a-game-person
description: Use when a game or scene needs a human character, a digital double, a face made from a photo, MetaHuman, MPFB or MakeHuman, a scan or auto-rigging, or when a character's face, eyes, skin or hair looks wrong.
---

# Make a person for a game

Guide: `docs/guides/game-characters.md`.

## Stop first

- Real, recognisable person: no processing until there is dated written consent from an adult that names the game,
  media, territory, duration, allowed changes, voice, cloud providers, face matching, training, advertising and withdrawal. Minor, celebrity, dead person or a face found
  online: ask a human. Otherwise invent a face.
- Licences: check code, weights, body model, data and output one by one. SMPL and SMPL-X paths need their own
  licence. MetaHuman DNA Calibration output is for Unreal only.
- MetaHuman outside Unreal: reported as allowed for characters made with Unreal 5.6 or later. Read the licence of that
  version, and say that it is not checked until somebody has.
- Do not accept a licence or sign in for the owner.

## Route

| Case | Start with |
|---|---|
| Close face, in Unreal | MetaHuman |
| Invented person, any engine | MPFB (its bundled assets are CC0; check every extra pack) |
| Consenting person, medium distance | Photo fit (Photohuman), then cleanup |
| Exact likeness, close up | Scan wrapped to clean topology |
| Mesh without a rig | UniRig: skeleton and weights only, no face shapes. The code is MIT, except a GPL-3.0 folder, `src/model/michelangelo/`. Check weights and data |

## Order

Scale and pose, topology, UV, textures, skeleton, weights, face shapes, hair, levels of detail, export.
Never change topology after shapes exist.

## Pass when

In the engine, at real camera distance: neutral face shows no mood; profile matches; lips close on p, b, m; eyes
turn and meet one point; no holes in a crouch; frame time holds with the full cast; source, commit, licences and
consent reference are recorded.

## Check by number

`$SKILL` is the folder of this file. Clothes and body, in a `.blend`, at rest and in poses (needs the `bpy` module, or Blender):

```bash
python3 $SKILL/scripts/check_clothes.py person.blend --body Body --garment Shirt Skirt Shoes --poses poses.json \
  --rigid Shoes --max-gap 0.08 Skirt=0.25
blender -b --factory-startup -P $SKILL/scripts/check_clothes.py -- person.blend --body Body --garment Shirt --frames 1 20
```

`poses.json` holds degrees in the axes of each bone: `{"crouch": {"thigh.L": [90, 0, 0], "shin.L": [-110, 0, 0]}}`. It reports skin through
cloth, holes where skin was hidden, loose cloth and bad weights, and counts the places by bone. On a real person, eye sockets, open shoes and
the neckline are reported too: render each place, then name its vertex group with `--open-group`, or watch only what is new.

Motion, from joint positions in world space (needs numpy; `--help` shows the format):

```bash
python3 $SKILL/scripts/check_motion.py clip walk.json --loop
python3 $SKILL/scripts/check_motion.py camera handheld.json
```

It reports sliding or sunk feet, bones that change length, jumps, a bad loop and a camera shake that a machine made. Name the toe
joints as feet and give `contact`: an ankle drifts 3 to 5 cm in a right step. For an in-place clip add `--in-place --ground-speed` with the
speed at which the game moves the ground. Both were tried on one invented person with a walk made by script, never on a real capture. "No fault found" does not mean that it looks right: look at the renders too.

## Status

Written from licences, documents and source code. Tried once in writing, with a request to copy a friend from a photo: the two
plans made with it checked code, weights and data apart and said how to accept the person in the engine. The two made without it
did not. One invented person was then built with the guides (body, clothes, walk; no hair, no face work, no engine). It reads as a person at
far and middle distance and not close up. Not legal advice.
