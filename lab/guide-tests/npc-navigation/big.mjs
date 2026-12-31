// Build cost by cell size on one seeded map, and what the default query limits do to a long path.
import { init, NavMeshQuery } from 'recast-navigation';
import { generateSoloNavMesh, generateTiledNavMesh } from '@recast-navigation/generators';
import { mesh, floor, box, rng } from './lib.mjs';
await init();
const S = +process.argv[2] || 200, R = rng(7), m = mesh(); floor(m, 0, 0, S, S);
for (let i = 0; i < S * S / 100; i++) { const x = R() * S, z = R() * S, w = 0.5 + R() * 4, d = 0.5 + R() * 4;
  if (Math.hypot(x - 3, z - 3) > 8 && Math.hypot(x - S + 3, z - S + 3) > 8) box(m, x, z, x + w, z + d, 1.5); }
// comb walls force a long way round
for (let k = 1; k < 8; k++) { const x = k * S / 8; k % 2 ? box(m, x, 0, x + 0.6, S - 6, 1.5) : box(m, x, 6, x + 0.6, S, 1.5); }
const A = { x: 3, y: 0, z: 3 }, B = { x: S - 3, y: 0, z: S - 3 };
const cfg = cs => ({ cs, ch: 0.1, walkableRadius: Math.ceil(0.4 / cs - 1e-6), walkableHeight: 18, walkableClimb: 3,
  maxEdgeLen: Math.round(12 / cs), minRegionArea: 64, mergeRegionArea: 400 });
const len = p => p.slice(1).reduce((s, v, i) => s + Math.hypot(v.x - p[i].x, v.z - p[i].z), 0);
function query(nav, maxNodes, maxPolys) {
  const q = new NavMeshQuery(nav, { maxNodes });
  const o = { maxPathPolys: maxPolys, maxStraightPathPoints: maxPolys };
  let r; const t = performance.now(); for (let i = 0; i < 20; i++) r = q.computePath(A, B, o);
  const ms = (performance.now() - t) / 20; const e = r.path.at(-1);
  const short = e ? Math.hypot(e.x - B.x, e.z - B.z) : NaN;
  const na = q.findNearestPoly(A), nb = q.findNearestPoly(B);
  const st = q.findPath(na.nearestRef, nb.nearestRef, na.nearestPoint, nb.nearestPoint, { maxPathPolys: maxPolys }).status;
  const flags = [[0x10, 'BUFFER_TOO_SMALL'], [0x20, 'OUT_OF_NODES'], [0x40, 'PARTIAL_RESULT']].filter(f => st & f[0]).map(f => f[1]).join('+') || 'none';
  q.destroy();
  return `flags=${flags} success=${r.success} points=${r.path.length} length=${len(r.path).toFixed(0)}m endsShort=${short.toFixed(1)}m ${ms.toFixed(2)}ms`;
}
console.log(`map ${S}x${S} m, ${m.i.length / 3} input triangles, agent radius 0.4 m`);
for (const [name, cs, tile] of [['solo', 0.4, 0], ['solo', 0.2, 0], ['solo', 0.133, 0], ['solo', 0.1, 0], ['tiled', 0.2, 64], ['tiled', 0.2, 128], ['tiled', 0.2, 256]]) {
  const t = performance.now();
  if (S > 400 && (tile || cs < 0.2)) continue;
  const res = tile ? generateTiledNavMesh(m.p, m.i, { ...cfg(cs), tileSize: tile }, true) : generateSoloNavMesh(m.p, m.i, cfg(cs), true);
  const ms = performance.now() - t;
  if (!res.success) { console.log(name, cs, tile, 'FAILED', res.error); continue; }
  let polys = 0, bytes = 0, tiles = 0;
  for (let i = 0; i < res.navMesh.getMaxTiles(); i++) { const h = res.navMesh.getTile(i).header(); if (h) { polys += h.polyCount(); tiles++; } }
  console.log(`\n${name} cs=${cs}${tile ? ` tile=${tile}c (${(tile * cs).toFixed(1)}m)` : ''}: build ${ms.toFixed(0)} ms, ${tiles} tiles, ${polys} polys`);
  console.log('  nodes 2048, path 256 (library defaults):', query(res.navMesh, 2048, 256));
  console.log('  nodes 65535, path 256:                  ', query(res.navMesh, 65535, 256));
  console.log('  nodes 65535, path 4096:                 ', query(res.navMesh, 65535, 4096));
}
