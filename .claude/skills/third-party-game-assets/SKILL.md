---
name: third-party-game-assets
description: Use when downloading or adding models, textures, sounds, fonts or plugins made by someone else (Poly Haven, Sketchfab, Kenney, Fab, the Unity Asset Store) to a game or repository.
---

# Third-party assets

Find the licence on the page of that asset before you download it. A free price is not a licence.

| Licence | In a compiled game | In a web game | In a public repository | To train an AI | Credit |
|---|---|---|---|---|---|
| CC0 (Poly Haven, Kenney) | yes | yes | yes | yes | not needed |
| CC BY | yes | yes | yes | not clear: ask | required |
| CC BY-SA | yes, changes to the asset stay under the same licence | the same | yes | not clear: ask | required |
| CC BY-ND | only unchanged | only unchanged | only unchanged | not clear: ask | required |
| Any with NC | no, if the game makes money | the same | yes, with the same limits | not clear: ask | required |
| Unity Asset Store, Fab or Sketchfab standard licence | usually yes | read the terms | no: the files must not be shared | only if the terms allow it | read the terms |
| None stated | no | no | no | no | ask the author |

A web game sends its textures and models to every visitor, who can save them. That is why a store licence can allow
a compiled game and not a web page.

`asset_sources.json`, beside this file, has 29 sites with what each one allows. Trust an answer only if its key is in
`verified_answers`. The others are leads: open the page of the asset. The guide is `docs/guides/where-to-get-assets.md`.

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
  "ai_training": "yes",
  "assets": [{"file": "T_WoodPlanks_BC.png", "sha256": "<sha256 of the file>"}]
}
```

`ai_training` is `yes`, `no` or `unknown`. Treat `unknown` as no.

4. If credit is required, add the title, author, link and licence to the credits of the game and to a notices
   file in the repository.
5. Check the folder:

```bash
python3 scripts/gates/gate_content_license.py --path ThirdParty/PolyHaven/WoodPlanks
```

That only checks that the files are there. It does not check that the licence is true.

## Poly Haven by script

`fetch_polyhaven.py` needs only Python. It checks every file against the hash that the site publishes, writes
`MANIFEST.json` and `LICENSE.txt`, and never replaces an asset without `--force`. It
refuses a folder whose licence or manifest is not from Poly Haven. `$SKILL` is the folder of this file.

```bash
python3 $SKILL/scripts/fetch_polyhaven.py list --type hdris --category night
python3 $SKILL/scripts/fetch_polyhaven.py fetch --type hdris --category night --res 2k --limit 3 --out ThirdParty/PolyHaven/night
python3 $SKILL/scripts/fetch_polyhaven.py verify --out ThirdParty/PolyHaven/night
```

Say how many files and megabytes you will download, and ask first. `verify` fails on a file that is missing, changed or not in
the list. The site sends no licence for each file: CC0 comes from <https://polyhaven.com/license>. Its
[API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md) ask for a visible credit if your own program shows
their content live. The tests use a false server. The last real download was in another project, before the last changes.

## Never

Never run an installer that comes with an asset, and never pipe a download into a shell. A plugin runs
code in the editor: ask the user before you install one. Models made with an AI generator have their own
terms too.
