# Navigation experiments: what was run (2026-12-31)

Versions: Node v22.24.0, `recast-navigation` 0.44.0 (MIT; Recast/Detour compiled to WebAssembly), `@recast-navigation/generators`
and `core` of the same install. Linux cloud machine, no GPU. Timings are one run on a shared machine: compare rows, not machines.

Run in an empty folder: `npm i recast-navigation@0.44.0`, copy `lib.mjs`, `door.mjs`, `big.mjs` there, then `node door.mjs`
and `node big.mjs 200` (also 400, 800).

## door.mjs: does a 0.9 m door stay open? (about 8 s)

A 0.2 m wall, 1.5 m high, with one gap. `ch` 0.1, `maxSimplificationError` 1.3 (library default). "Open" = `computePath` ends
within 0.3 m of the far point. The door is moved through 20 positions inside one cell. Only one wall direction, square to the
grid, was tried. The 0.45 row is a character exactly as wide as the door (2r = 0.9 m), so it is expected to close. A separate
check found that no width above the "all" value closed again (widths up to 2.4 m).

```
Door 0.9 m: share of 20 sub-cell door positions that stay open (radius in cells = ceil(r/cs))
r\cs          0.05        0.1       0.15        0.2        0.3
0.2      1.00 (4c)  1.00 (2c)  1.00 (2c)  1.00 (1c)  0.00 (1c)
0.3      1.00 (6c)  1.00 (3c)  1.00 (2c)  0.00 (2c)  0.00 (1c)
0.35     1.00 (7c)  0.00 (4c)  0.00 (3c)  0.00 (2c)  0.00 (2c)
0.4      1.00 (8c)  0.00 (4c)  0.00 (3c)  0.00 (2c)  0.00 (2c)
0.45     0.00 (9c)  0.00 (5c)  0.00 (3c)  0.00 (3c)  0.00 (2c)

Smallest width (step 0.05 m) open at ALL 20 positions / at ANY position, vs 2*r
r=0.3 cs=0.05: any 0.70  all 0.70  2r=0.60  2*(ceil(r/cs)*cs)=0.60
r=0.3 cs=0.1: any 0.75  all 0.80  2r=0.60  2*(ceil(r/cs)*cs)=0.60
r=0.3 cs=0.15: any 0.80  all 0.90  2r=0.60  2*(ceil(r/cs)*cs)=0.60
r=0.3 cs=0.2: any 1.05  all 1.20  2r=0.60  2*(ceil(r/cs)*cs)=0.80
r=0.3 cs=0.3: any 0.95  all 1.20  2r=0.60  2*(ceil(r/cs)*cs)=0.60
r=0.4 cs=0.05: any 0.90  all 0.90  2r=0.80  2*(ceil(r/cs)*cs)=0.80
r=0.4 cs=0.1: any 0.95  all 1.00  2r=0.80  2*(ceil(r/cs)*cs)=0.80
r=0.4 cs=0.15: any 1.10  all 1.20  2r=0.80  2*(ceil(r/cs)*cs)=0.90
r=0.4 cs=0.2: any 1.05  all 1.20  2r=0.80  2*(ceil(r/cs)*cs)=0.80
r=0.4 cs=0.3: any 1.55  all 1.80  2r=0.80  2*(ceil(r/cs)*cs)=1.20
r=0.5 cs=0.05: any 1.10  all 1.10  2r=1.00  2*(ceil(r/cs)*cs)=1.00
r=0.5 cs=0.1: any 1.15  all 1.20  2r=1.00  2*(ceil(r/cs)*cs)=1.00
r=0.5 cs=0.15: any 1.40  all 1.50  2r=1.00  2*(ceil(r/cs)*cs)=1.20
r=0.5 cs=0.2: any 1.45  all 1.60  2r=1.00  2*(ceil(r/cs)*cs)=1.20
r=0.5 cs=0.3: any 1.55  all 1.80  2r=1.00  2*(ceil(r/cs)*cs)=1.20
```

## big.mjs: cell size, build time and long paths

4 input boxes per 400 m2, seeded, plus seven long walls with a gap at alternating ends. Query time is the mean of 20.
The full routes are about 1.4, 2.9 and 5.8 km. `endsShort` is the straight-line distance from the last point to the goal.
A second run gave the same flags, lengths and polygon counts; build times varied (up to about 40 %).

```
map 200x200 m, 4062 input triangles, agent radius 0.4 m

solo cs=0.4: build 263 ms, 1 tiles, 1183 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=72 length=1224m endsShort=160.6m 0.59ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=72 length=1224m endsShort=160.6m 0.31ms
  nodes 65535, path 4096:                  flags=none success=true points=81 length=1402m endsShort=0.0m 0.26ms

solo cs=0.2: build 423 ms, 1 tiles, 1314 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=72 length=1214m endsShort=165.9m 0.23ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=72 length=1214m endsShort=165.9m 0.17ms
  nodes 65535, path 4096:                  flags=none success=true points=80 length=1396m endsShort=0.0m 0.16ms

solo cs=0.133: build 843 ms, 1 tiles, 1962 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=64 length=929m endsShort=92.2m 0.40ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=64 length=929m endsShort=92.2m 0.23ms
  nodes 65535, path 4096:                  flags=none success=true points=94 length=1395m endsShort=0.0m 0.28ms

solo cs=0.1: build 1626 ms, 1 tiles, 2065 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=65 length=968m endsShort=73.4m 0.44ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=65 length=968m endsShort=73.4m 0.26ms
  nodes 65535, path 4096:                  flags=none success=true points=97 length=1388m endsShort=0.0m 0.27ms

tiled cs=0.2 tile=64c (12.8m): build 370 ms, 256 tiles, 1936 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=65 length=1012m endsShort=47.6m 0.41ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=61 length=1028m endsShort=81.5m 0.37ms
  nodes 65535, path 4096:                  flags=none success=true points=80 length=1398m endsShort=0.0m 0.37ms

tiled cs=0.2 tile=128c (25.6m): build 317 ms, 64 tiles, 1554 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=70 length=1143m endsShort=152.0m 0.23ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=70 length=1143m endsShort=152.0m 0.22ms
  nodes 65535, path 4096:                  flags=none success=true points=87 length=1417m endsShort=0.0m 0.33ms

tiled cs=0.2 tile=256c (51.2m): build 314 ms, 16 tiles, 1360 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL success=true points=79 length=1113m endsShort=127.5m 0.22ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=79 length=1113m endsShort=127.5m 0.19ms
  nodes 65535, path 4096:                  flags=none success=true points=98 length=1404m endsShort=0.0m 0.18ms
map 400x400 m, 16022 input triangles, agent radius 0.4 m

solo cs=0.4: build 933 ms, 1 tiles, 4700 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL+OUT_OF_NODES+PARTIAL_RESULT success=true points=62 length=1245m endsShort=223.4m 0.61ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=62 length=1245m endsShort=223.4m 0.69ms
  nodes 65535, path 4096:                  flags=none success=true points=136 length=2871m endsShort=0.0m 0.78ms

solo cs=0.2: build 2034 ms, 1 tiles, 5162 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL+OUT_OF_NODES+PARTIAL_RESULT success=true points=63 length=1217m endsShort=247.2m 0.38ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=63 length=1217m endsShort=247.2m 0.74ms
  nodes 65535, path 4096:                  flags=none success=true points=140 length=2891m endsShort=0.0m 0.79ms

solo cs=0.133: build 5355 ms, 1 tiles, 7558 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=30 length=464m endsShort=297.9m 0.35ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=57 length=820m endsShort=487.2m 0.98ms
  nodes 65535, path 4096:                  flags=none success=true points=156 length=2877m endsShort=0.0m 1.07ms

solo cs=0.1: build 8429 ms, 1 tiles, 7821 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=28 length=462m endsShort=297.5m 0.32ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=60 length=851m endsShort=458.4m 1.07ms
  nodes 65535, path 4096:                  flags=none success=true points=163 length=2871m endsShort=0.0m 1.14ms

tiled cs=0.2 tile=64c (12.8m): build 1446 ms, 1024 tiles, 7651 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=28 length=456m endsShort=297.7m 0.38ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=53 length=1034m endsShort=302.1m 1.59ms
  nodes 65535, path 4096:                  flags=none success=true points=137 length=2861m endsShort=0.0m 1.60ms

tiled cs=0.2 tile=128c (25.6m): build 1280 ms, 256 tiles, 6116 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=70 length=1087m endsShort=284.8m 0.38ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=75 length=1102m endsShort=316.4m 0.98ms
  nodes 65535, path 4096:                  flags=none success=true points=172 length=2909m endsShort=0.0m 0.96ms

tiled cs=0.2 tile=256c (51.2m): build 1386 ms, 64 tiles, 5544 polys
  nodes 2048, path 256 (library defaults): flags=BUFFER_TOO_SMALL+OUT_OF_NODES+PARTIAL_RESULT success=true points=76 length=1146m endsShort=268.4m 0.38ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=76 length=1146m endsShort=268.4m 0.82ms
  nodes 65535, path 4096:                  flags=none success=true points=165 length=2918m endsShort=0.0m 0.86ms
map 800x800 m, 64042 input triangles, agent radius 0.4 m

solo cs=0.4: build 5944 ms, 1 tiles, 18807 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=47 length=793m endsShort=698.3m 0.67ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=68 length=1134m endsShort=664.4m 3.04ms
  nodes 65535, path 4096:                  flags=none success=true points=271 length=5812m endsShort=0.0m 3.47ms

solo cs=0.2: build 18262 ms, 1 tiles, 20752 polys
  nodes 2048, path 256 (library defaults): flags=OUT_OF_NODES+PARTIAL_RESULT success=true points=44 length=738m endsShort=703.1m 0.58ms
  nodes 65535, path 256:                   flags=BUFFER_TOO_SMALL success=true points=63 length=1128m endsShort=654.8m 4.67ms
  nodes 65535, path 4096:                  flags=none success=true points=276 length=5814m endsShort=0.0m 4.92ms
```

`big.mjs` skips builds with `cs` under 0.2 at 800 m. With that condition removed, `cs` 0.133 returned "Failed to create
Detour navmesh data" (the builder refuses 65535 vertices or more per tile; we did not print the count) and `cs` 0.1 failed in
rasterisation or compaction (the message differed between runs: "Could not rasterize triangles", "Failed to build compact
data"). In a first version of the script the tiled build at 800 m with 64-cell tiles (15625 tiles) ended in a WebAssembly
"memory access out of bounds" while cleaning up a failed build, so tiled builds are skipped above 400 m.
