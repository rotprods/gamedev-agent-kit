# Free assets as a graph

[gamedev-assetgraph](https://github.com/rotprods/gamedev-assetgraph) is another repository of ours. It
answers one question: *which free asset fits this scene, and how may I use it?*

[Open the graph in your browser](https://rotprods.github.io/gamedev-assetgraph/). You do not have to install
anything.

## What it has, and what it does not

114 assets that were free on BlendKit (formerly BlenderKit) on 2026-12-28:

| Type | How many |
|---|---|
| Models | 89 |
| Scenes | 9 |
| Materials | 9 |
| HDR skies | 6 |
| Node groups | 1 |

- It has **data and links, not the files**. You download each asset from its own page, with your own account
  if it asks for one.
- It is strong in vehicles and weapons, and weak in nature: only four assets are plants, and a search for
  "tree" finds nothing.
- For materials, look first at [Poly Haven](https://polyhaven.com) and other CC0 sites.
- 25 of the 114 have no triangle count that can be used. The graph answers "unmeasured", not "it fits".

## Licences

| Licence | How many | In a game | Files in a public repository |
|---|---|---|---|
| BlendKit Royalty Free | 108 | yes, if players cannot take the files out easily | no |
| CC0 | 6 | yes | yes |

BlendKit explains it in its [licences](https://www.blendkit.com/docs/licenses/) and
[questions](https://www.blendkit.com/docs/licenses/licensing-faq/). A licence of the model gives no right to
the brand: several of the vehicles copy real cars. This is a first filter, not legal advice.

## Ask it from your agent

It needs Python 3.9 or later, and nothing else.

```bash
git clone https://github.com/rotprods/gamedev-assetgraph.git
cd gamedev-assetgraph/assetgraph
python3 tools/build_catalog.py
python3 -m assetgraph --selftest
```

Then add it to Claude Code, from that same folder:

```bash
claude mcp add assetgraph -e PYTHONPATH="$PWD" -- python3 -m assetgraph --catalog "$PWD/data/catalog.sqlite"
```

It has six tools, and all of them only read. Ask with one word, such as "car", and then ask for the check of
the asset that you choose: engine, triangles and licence.

We ran the first block, and the server with real questions, on macOS on 2026-12-30. The tools for Unity that
are in that repository have not been compiled.

## Do not refresh the list by yourself

The repository has a script that reads the BlendKit API again. The
[robots.txt](https://www.blendkit.com/robots.txt) of the site asks automatic programs to stay out of
`/api/`. Until BlendKit says that it is all right, use the list as it is, and open the page of each asset to
see if it has changed.
