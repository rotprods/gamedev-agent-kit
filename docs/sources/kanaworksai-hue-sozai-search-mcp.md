# kanaworksai-hue/sozai-search-mcp

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small standard-library fetcher and measurer with real safety checks and size handling.

| | |
|---|---|
| Repository | [kanaworksai-hue/sozai-search-mcp](https://github.com/kanaworksai-hue/sozai-search-mcp), commit `222162f73d` |
| Licence | MIT (README; licence file not seen in the map) |
| Verdict | **adopt**: use it |
| Read | 27 %: 101 of 379 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["MCP server"]
  n1["Search"]
  n2["Poly Haven source"]
  n3["ambientCG source"]
  n4["Fetcher"]
  n5["HTTP client"]
  n6["Kit scale"]
  n7["Measure"]
  n8["glTF pack"]
  n0 -->|calls| n1
  n0 -->|calls| n4
  n2 -->|feeds| n1
  n3 -->|feeds| n1
  n7 -->|feeds| n6
  n6 -->|feeds| n1
  n4 -->|calls| n5
  n4 -->|calls| n8
  n8 -->|calls| n7
```

- **MCP server**: stdio tools and agent instructions (`src/sozai/server.py`)
- **Search**: filters, BM25, rank fusion (`src/sozai/search.py`)
- **Poly Haven source**: index entries, units and axes (`src/sozai/sources/polyhaven.py`)
- **ambientCG source**: index entries from v3 API (`src/sozai/sources/ambientcg.py`)
- **Fetcher**: staged, checked downloads and material.json (`src/sozai/fetch.py`)
- **HTTP client**: host list, redirect check, retries (`src/sozai/http.py`)
- **Kit scale**: calibrates units from reference objects (`src/sozai/scale.py`)
- **Measure**: size and triangles from glTF JSON (`src/sozai/measure.py`)
- **glTF pack**: packs and rescales glb (`src/sozai/gltf_pack.py`)

## What we took from it

### A dropped download reads as a clean end of file

Symptom: a cut texture or zip is cached and later fails to open. Cause: response.read(n) returns empty bytes when the connection drops, with no error. Fix: compare the byte count with Content-Length (unless Content-Encoding is set), check md5 where the API gives it, write to a .part file and rename only after both pass. [`fetch.py:117`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/fetch.py#L117)

- Solves: Agents download many files unattended and trust the file that exists.
- Check: Serve a response shorter than its Content-Length in a test; nothing must reach the cache.

### Poly Haven dimensions are millimetres in Blender axis order

The API gives dimensions as [x, y, z] in millimetres with z up. Divide by 1000 and swap to [width, height, depth] for y-up engines. Reading them as metres or as y-up gives a wrong size or a lying-down box. [`polyhaven.py:33`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/sources/polyhaven.py#L33)

- Solves: Lets an agent check the imported model's size against the library's own number.
- Check: Import one tall asset; its up extent must equal dimensions[2]/1000.

### Calibrate a low-poly kit from one known object

Pick a reference per kit (door 2.1 m, person 1.75 m, barrel 0.9 m), set factor = real / median of its measured size, scale the whole kit. Check a second object; if two disagree, leave the kit uncalibrated and empty its size fields. KayKit came to about 0.75 m per unit; some Quaternius packs are 4.8 units per person. [`scale.py:48`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/scale.py#L48)

- Solves: Mixed kits otherwise arrive at wildly different sizes.
- Check: After scaling, a door is 2.0-2.2 m and a character 1.6-1.9 m.

### Scale a glTF by adding one root node

To resize a rigged model, add a node with the scale factor and make the old scene roots its children. Only the JSON changes; meshes, skins and clips keep working because the scale sits above every joint. [`gltf_pack.py:118`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/gltf_pack.py#L118)

- Solves: Rewriting vertices breaks bind matrices and animation translations.
- Check: Re-measure the bounding box and play one clip.

### Measure a glTF without a 3D library

The glTF spec requires min and max on every POSITION accessor. Move each mesh box's 8 corners through the node's world matrix and you have size, triangle count, rig and clip list from the JSON alone. [`measure.py:3`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/measure.py#L3)

- Solves: An agent can check size and budget before opening any engine.
- Check: Compare with the size Blender reports on the same file.

### Guard the fetcher: host list, redirects, zip limits

Allow only listed hosts and their subdomains, over https, and check every redirect the same way. Cap one download at 8 GiB, a zip at 16 GiB unpacked and 20000 members, and resolve each path inside the target folder. Unpack in a staging folder and publish at the end. [`http.py:46`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/http.py#L46)

- Solves: URLs come from third-party JSON, so they are untrusted input.
- Check: Test a zip with ../ in a name and a redirect to an unlisted host; both must be refused.

### Say how many assets a size filter hid

When a size filter is set, count word matches dropped only because their size is unknown and return that number. Keep unknown middle axes as null so a height is never read as a width. [`search.py:201`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/search.py#L201)

- Solves: Otherwise the agent believes there is no such asset.
- Check: Search with a size filter for an item with unknown size; the count must appear.

### Ask for nor_gl and record the tile size

The fetcher takes only the OpenGL normal from Poly Haven and writes a material.json with the map names, the normal convention and the tile size in metres. [`fetch.py:38`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/fetch.py#L38)

- Solves: The engine side then sets UV scale and normal direction without guessing.
- Check: Check material.json exists and tile_size_m is above 0.

### Fuse keyword, text and image search by rank

Each ranking adds weight/(60+rank); weights are keyword 1, text 1, image 0.7; the sum is scaled so first in every list scores 1. Hard filters are applied to each list before fusing. [`search.py:157`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/search.py#L157)

- Solves: Scores from different methods cannot be added directly; ranks can.
- Check: An item first in all lists must score 1.0.

### Tell the agent to translate and to send synonyms apart

The tool wants 1-4 English nouns in query and other wordings in alternatives, each searched alone with a 0.97 penalty. A query with no English words returns a note asking to translate. [`search.py:168`](https://github.com/kanaworksai-hue/sozai-search-mcp/blob/222162f73d72e5a977fd2e971c15804a9cc8f698/src/sozai/search.py#L168)

- Solves: Piling synonyms into one query lowers the match share of every asset.
- Check: Search in Spanish with no semantic index; the note must appear.

## What nobody has read

- index, build, bundle, semantic, thumbs, view, protocol, megascans, mint, repos, rest of ambientcg and server, eval, tests: search plumbing outside the texture topic
