# Where to get game assets, and what you may do with them

Where to look first for each need, and the questions that decide before you download.

**How far to trust it.** Dates are 30 December 2026. Almost no site was opened. Only a
few licence texts and source files were opened, on GitHub. For the other sites we have search excerpts or second hand
notes. Such cells say `check`. This is not legal advice. Nothing was downloaded from a store or imported.

| Mark | Meaning |
|---|---|
| **Read** | we opened the file and saw it |
| **Reported** | a search excerpt, or a second hand source, says so. We did not open the page |
| **Idea** | our advice, not tried |

The [third-party-game-assets skill](../../.claude/skills/third-party-game-assets/SKILL.md) says what each Creative
Commons licence allows and how to store an asset. This page does not repeat it.

## Decide first

Answer these before you search. They remove sites faster than price does.

| Question | If yes | Why |
|---|---|---|
| Will it ship in a game? | No research-only data. No NC licence if the game makes money; if it is free, ask before you rely on NC | A free price is not a licence |
| Will the files be in a public repository? | CC0, or CC BY with a credits file | Store licences forbid sharing the files |
| Web build, where files can be taken out? | CC0 or CC BY first | A browser downloads every model and texture |
| Will it train a model? | CC0, or a written yes | Many sellers forbid it, and some say so per item |
| Will an AI tool see or edit it? | Read the AI clause for "input" | Training and input are two different rights |
| Does the licence name an engine? | Check your engine is on the list | Some WebGL or engine rights are limited |

"Unknown" means no.

## Where to look first

"First" is our advice (**idea**). Site contents are **reported**.

| Need | First | Then | Watch |
|---|---|---|---|
| Scanned materials | Poly Haven, ambientCG | cgbookcase, Megascans on Fab | Megascans files cannot go in a public repo |
| Plants, realistic | Poly Haven models | Megascans and Megaplants on Fab | Coverage is thin outside Fab; Megaplants target Unreal |
| Plants, stylised | Quaternius nature kits | Kenney | Read the licence of each kit |
| Models, low poly | Kenney, Quaternius | OpenGameArt | QAL kits are not CC0 |
| Models, realistic | Poly Haven, Megascans props | Sketchfab CC BY, then paid stores | Licence is per model |
| Motion | Mixamo, 100STYLE | CMU | Never AMASS, LAFAN1 or Bandai Namco in a game that makes money. A free game is not safe either: LAFAN1 forbids sharing changed versions, and AMASS allows only non-commercial research, education or art |
| Sky (HDRI) | Poly Haven | ambientCG | |
| Sound | Sonniss GDC bundle, Kenney | Freesound CC0, OpenGameArt | Freesound has non-commercial sounds |
| Surface imperfections | CC0 sites (check what they hold) | Megascans, Surface Imperfections (paid) | Paid maps: no public repo |
| Hero object, car, character | Make it, or ask to buy | CGTrader, TurboSquid, Superhive | Brands and editorial labels |

For a list of free BlendKit assets that an agent can query, see [asset-graph.md](../asset-graph.md). For models made by
AI generators, the generator's licence decides. It is a separate subject.

## The sites

Columns: **Ship** in a compiled game. **Repo**: files in a public repository. **Web**: build where files can be taken
out. **Train** a model. **Tool**: give it to an AI tool. **Eng**: does the licence name an engine?

`check: yes` or `check: no` is a lead, not an answer. `cond` means only with conditions. A bare `check` means no lead.

State: `opened` = we read the text. `others` = second hand only. `closed` = not opened and nothing read about it.

| Site | Price | Licence | Ship | Repo | Web | Train | Tool | Eng | State |
|---|---|---|---|---|---|---|---|---|---|
| Poly Haven | free | CC0 | yes | yes | yes | yes | yes | no | opened |
| ambientCG | free | CC0 | check: yes | check: yes | check: yes | check: yes | check: yes | check: no | others |
| cgbookcase | free | CC0 | check: yes | check: yes | check: yes | check: yes | check: yes | check: no | others |
| Kenney | free | CC0 | check: yes | check: yes | check: yes | check: yes | check: yes | check: no | others |
| Quaternius, CC0 kits | free | CC0 | check: yes | check: yes | check: yes | check: yes | check: yes | check: no | others |
| Quaternius, QAL kits | free | QAL | check: yes | check: no | check: cond | check | check | check | others |
| Megascans, Megaplants (Fab) | free | Fab Standard | check: yes | check: no | check: cond | check: yes | check | check: no | others |
| Fab, other sellers | mixed | Standard or CC BY | check: yes | check: cond | check: cond | check: cond | check: cond | check | others |
| Sketchfab, CC BY | free | CC BY | check: yes | check: yes | check: yes | check | check | check: no | others |
| Sketchfab, Standard | mixed | own | check: yes | check: no | check: cond | check: cond | check: cond | check | others |
| BlendKit Royalty Free | mixed | own | check: cond | check: no | check: no | check | check | check | others |
| Superhive | paid | own, per product | check: yes | check: no | check | check: cond | check | check | others |
| CGTrader | mixed | own, two AI variants | check: cond | check: no | check: cond | check: no | check: cond | check | others |
| TurboSquid | mostly paid | own | check: cond | check: no | check: cond | check: no | check | check: yes | others |
| Unity Asset Store | mixed | Asset Store EULA | check: cond | check: no | check: cond | no | no | check | opened |
| Poliigon | mixed | own | check: yes | check: no | check: cond | check: no | check: yes | check: no | others |
| Textures.com | credits | own | check: yes | check: no | check | check: no | check: cond | check | others |
| Surface Imperfections | paid | own | check: yes | check: no | check: cond | check | check | check: no | others |
| Mixamo | free | Adobe terms | check: yes | check: no | check | check: no | check | check: no | others |
| 100STYLE | free | CC BY 4.0 | check: yes | check: yes | check: yes | check | check | check: no | others |
| CMU mocap | free | own | check: yes | check | check | check | check | check | others |
| AMASS | free | research only | check: no | check: no | check: no | check: no | check | check | others |
| LAFAN1 | free | CC BY-NC-ND 4.0 | no | check: cond | check: no | check | check | no | opened |
| Bandai Namco motion | free | CC BY-NC 4.0 | no | check: cond | check: no | check | check | check: no | opened |
| Sonniss GDC bundle | free | own | check: yes | check: no | check | check: no | check | check | others |
| Freesound | free | CC0, BY or BY-NC per sound | check: cond | check: cond | check: cond | check: cond | check | check: no | others |
| OpenGameArt | free | per file | check: cond | check: cond | check: cond | check | check | check: no | others |
| Godot Asset Store | mixed | per asset | check: cond | check: cond | check: cond | check | check | check | others |
| ArtStation, ShaderToy | mixed | not read | check | check | check | check | check | check | closed |

The machine-readable copy of this table is
[asset_sources.json](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/third-party-game-assets/asset_sources.json).

### What sits behind the cells

- **Poly Haven (read).** The licence page text says the assets are CC0: any purpose, no credit, redistribution allowed.
  The API has its own terms: a unique `Referer` or user agent, and a visible credit if your product shows content
  through the live API. Downloaded files need no credit.
- **Megascans (reported).** Free on Fab since 5 November 2026, with AI training now allowed. Fab forbids sharing content
  on its own, except with project collaborators, also through a private repository. A `NoAI` tag forbids
  generative AI use of that item. Read the licence panel of each listing.
- **Mixamo (reported).** Royalty free in games. No sharing of the raw files as the product. The FAQ is reported to
  exclude machine learning training.
- **Sketchfab (reported).** `NoAI` items must not enter datasets, development or inputs of generative AI.
- **BlendKit (reported).** Its user terms are reported to forbid embedding open-format models in software.
- **TurboSquid (reported).** Browser games only with Unity, Unreal or Lumberyard WebGL exports, unless approved.
- **CGTrader (reported).** Games must take reasonable steps against extraction. Its help centre is reported
  to say that since 15 May 2026 standard listings are not eligible for AI training. Training needs an agreement through CGTrader.
- **Unity Asset Store (read, that clause only).** Training, and use as input to an AI program, both need express consent:
  [EULA](https://unity.com/legal/as-terms) 2.2.1.1(g), opened 2026-12-31. A reply on the forum does not change that.
- **Sonniss (reported).** The bundle licence forbids AI training.
- **Freesound (read, code).** An uploader can add a generative AI preference, down to "No generative AI". It is stated as
  a preference on top of the licence. The default adds nothing. Check it on each sound.
- **CMU (reported).** A public conversion on GitHub quotes CMU: free for research and commercial projects. Other copies
  say research only. Open the CMU page before you ship.
- **100STYLE (reported).** Credit the author.

## Order of work

1. Write the destinations of the project: game, web build, public repository, training, AI tools, engine.
2. Cross out the sites that fail a destination.
3. Search CC0 first, then CC BY, then free store items, then paid. Ask before any purchase.
4. Open the page of **the item**. Read its licence and AI flag. A site label does not cover every item.
5. A person accepts terms, makes accounts and pays. An agent does not.
6. Download by the official route. A robots rule or a "no scraping" clause is a stop.
7. Write the record of provenance before you import.
8. Check scale, triangles, normal green direction and colour space after import.

## Record of provenance

Keep it beside the asset, in the folder layout of the skill. These fields extend its `MANIFEST.json`. The kit gate
`scripts/gates/gate_content_license.py` still passes it, because it looks for `license` and a licence file (**read**).

```json
{
  "source_id": "polyhaven",
  "url": "https://polyhaven.com/a/<asset>",
  "title": "", "author": "",
  "license": "CC0-1.0",
  "license_url": "https://polyhaven.com/license",
  "license_read_on": "2026-12-30",
  "obtained_on": "2026-12-30",
  "cost": "0",
  "ship_ok": "yes", "public_repo_ok": "yes", "web_ok": "yes",
  "ai_training": "yes", "ai_input": "yes",
  "engine_limit": "none",
  "credit_text": "",
  "changes": "",
  "proof": "LICENSE.txt",
  "assets": [{"file": "", "sha256": ""}]
}
```

Keep a saved copy of the licence page as `proof`. The page can change later.

## Numbers to start with

| What | Value | Mark and source |
|---|---|---|
| Fab agent API limits, from a second hand note | search 500/hour anonymous, details 60/min, download 30/min | reported, `fab.com/llms.txt` |
| Fab price tiers | Personal and Professional split at 100,000 USD of revenue | reported, Epic docs |
| Megascans texture size | 2K for props seen from more than 2 m, 4K for hero and ground | idea |
| Sketchfab, Freesound, OpenGameArt | one licence check per item | idea |

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| A store model downloads from your web game | plain glTF in the build | use CC0 or CC BY, or meet the packing clause |
| "Free on Fab" file in a public repository | free is not redistributable | remove it, also from history; keep the listing link |
| CC BY work with no names | credit lost at export | generate the credits file from the records |
| NC sound or clip in a sold game | licence read for the site, not the item | replace it |
| Bumps look like dents | DirectX normal map in an OpenGL engine | flip green, or take `nor_gl` |
| A licence cannot be read | site closed to the agent | ask a person to open it; do not use a mirror as proof |

## How to check

- List third-party files with `git ls-files`. Each must match a record with `public_repo_ok: "yes"`.
- Search the built folder too. For a web build, open the network tab on your own deployment and look for asset files.
- For a dataset, keep only records with `ai_training: "yes"`.
- Run the content gate on each folder. It checks that the files exist, not that the licence is true.

## Not done

- Only the licences of Poly Haven, LAFAN1 and Bandai Namco were opened, and one clause of the Unity EULA. A later review looked at
  some others through a tool that summarises.
- The full Fab EULA, Mixamo terms and Unity EULA were not read.
- No price was checked. No asset was downloaded, imported or measured.
- Fonts, plugins and shader sites are not covered.

## Sources

Opened on 30 December 2026:

- [polyhaven.com site source](https://github.com/Poly-Haven/polyhaven.com), commit `0d6a4c7`, `public/locales/en/license.json`
- [Poly Haven API terms](https://github.com/Poly-Haven/Public-API/blob/master/ToS.md), commit `ff96508`
- [Freesound source](https://github.com/MTG/freesound), commit `bf6809c`, `accounts/models.py` (code is AGPL)
- [LAFAN1 licence](https://github.com/ubisoft/ubisoft-laforge-animation-dataset), commit `9408460`, `license.txt`
- [Bandai Namco motion README](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset), commit `74ead3b`
- [CMU BVH conversion](https://github.com/meshula/cmu-mocap), commit `09a07f5`, `READMEFIRST.txt` (a third party quoting CMU)

Not opened; search excerpts or second hand notes:

- [Fab EULA](https://www.fab.com/eula), [Fab licences](https://dev.epicgames.com/documentation/fab/licenses-and-pricing-in-fab)
- [Megascans free again](https://cgchannel.com/2026/11/epic-has-made-megascans-free-again-for-good-this-time),
  [Quixel post](https://quixel.com/news/update-megascans-are-going-free-again)
- [ambientCG](https://docs.ambientcg.com/license/), [cgbookcase](https://www.cgbookcase.com/textures),
  [Kenney](https://kenney.nl/support), [Quaternius](https://quaternius.com/faq.html)
- [Sketchfab licences](https://sketchfab.com/licenses), [terms](https://sketchfab.com/terms),
  [BlendKit](https://www.blendkit.com/docs/licenses/), [Superhive](https://superhivemarket.com/page/royalty-free-license)
- [CGTrader](https://www.cgtrader.com/pages/terms-and-conditions), [TurboSquid](https://blog.turbosquid.com/turbosquid-3d-model-license/),
  [Unity](https://unity.com/legal/as-terms), [Poliigon](https://www.poliigon.com/terms),
  [Textures.com](https://www.textures.com/about/terms-of-use),
  [Surface Imperfections](https://www.surfaceimperfections.com/license/)
- [Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html), [100STYLE](https://ianxmason.github.io/100style),
  [AMASS](https://amass.is.tue.mpg.de/license.html)
- [Sonniss](https://sonniss.com/gdc-bundle-license/), [Freesound FAQ](https://freesound.org/help/faq/),
  [OpenGameArt FAQ](https://opengameart.org/content/faq), [Godot store](https://store.godotengine.org/terms/)
