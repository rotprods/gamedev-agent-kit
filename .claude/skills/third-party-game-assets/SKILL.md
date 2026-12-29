---
name: third-party-game-assets
description: Use when downloading or adding models, textures, sounds, fonts or plugins made by someone else (Poly Haven, Sketchfab, Kenney, Fab, the Unity Asset Store) to a game or repository.
---

# Third-party assets

Find the licence on the page of that asset before you download it. A free price is not a licence.

| Licence | In a game | In a public repository | Credit |
|---|---|---|---|
| CC0 (Poly Haven, Kenney) | yes | yes | not needed |
| CC BY | yes | yes | required |
| CC BY-SA | yes, changes to the asset stay under the same licence | yes | required |
| CC BY-ND | only unchanged | only unchanged | required |
| Any with NC | no, if the game makes money | yes, with the same limits | required |
| Unity Asset Store, Fab or Sketchfab standard licence | usually yes | no: the files must not be shared | read the terms |
| None stated | no | no | ask the author |

Sketchfab mixes several of these, so check each model. This is a first filter, not legal advice.

## Add one

1. Put it in its own folder: `ThirdParty/<Author or site>/<Asset>/`.
2. Add `LICENSE.txt` with the licence text, or its name and link.
3. Add `MANIFEST.json`:

```json
{
  "source_id": "polyhaven",
  "url": "https://polyhaven.com/a/wood_planks",
  "title": "Wood Planks",
  "author": "Poly Haven",
  "license": "CC0-1.0",
  "files": ["T_WoodPlanks_BC.png"]
}
```

4. If credit is required, add the title, author, link and licence to the credits of the game and to a notices
   file in the repository.
5. Check the folder:

```bash
python3 scripts/gates/gate_content_license.py --path ThirdParty/PolyHaven/WoodPlanks
```

That only checks that the files are there. It does not check that the licence is true.

Never run an installer that comes with an asset, and never pipe a download into a shell. A plugin runs
code in the editor: ask the user before you install one. Models made with an AI generator have their own
terms too.
