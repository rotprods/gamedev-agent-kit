// Does a door of width W stay open in a Recast navmesh? Sweep cell size, radius and grid offset.
import { init, NavMeshQuery } from 'recast-navigation';
import { generateSoloNavMesh } from '@recast-navigation/generators';
import { mesh, floor, box } from './lib.mjs';
await init();
function open(W, r, cs, shift) {
  const m = mesh(); floor(m, 0, 0, 10, 6);
  const a = 3 + shift - W / 2, b = 3 + shift + W / 2;   // door spans z in [a,b]
  box(m, 4.9, 0, 5.1, a, 1.5); box(m, 4.9, b, 5.1, 6, 1.5);
  const ch = 0.1;
  const res = generateSoloNavMesh(m.p, m.i, { cs, ch, walkableRadius: Math.ceil(r / cs - 1e-6),
    walkableHeight: Math.ceil(1.8 / ch), walkableClimb: 3, walkableSlopeAngle: 45,
    minRegionArea: 0, mergeRegionArea: 20, bounds: [[0, -0.5, 0], [10, 3, 6]] });
  if (!res.success) throw new Error(res.error);
  const q = new NavMeshQuery(res.navMesh);
  const path = q.computePath({ x: 2, y: 0, z: 3 }, { x: 8, y: 0, z: 3 }).path;
  const ok = path.length > 0 && Math.abs(path.at(-1).x - 8) < 0.3;
  q.destroy(); res.navMesh.destroy(); return ok;
}
const radii = [0.2, 0.3, 0.35, 0.4, 0.45], cells = [0.05, 0.1, 0.15, 0.2, 0.3], N = 20;
const share = (W, r, cs) => { let n = 0; for (let k = 0; k < N; k++) n += open(W, r, cs, cs * (k + 0.5) / N); return n / N; };
console.log('Door 0.9 m: share of 20 sub-cell door positions that stay open (radius in cells = ceil(r/cs))');
console.log('r\\cs   ' + cells.map(c => String(c).padStart(11)).join(''));
for (const r of radii) console.log(String(r).padEnd(7) + cells.map(cs =>
  `${share(0.9, r, cs).toFixed(2)} (${Math.ceil(r / cs - 1e-6)}c)`.padStart(11)).join(''));
console.log('\nSmallest width (step 0.05 m) open at ALL 20 positions / at ANY position, vs 2*r');
for (const r of [0.3, 0.4, 0.5]) for (const cs of cells) {
  let any = null, all = null;
  for (let w = 0.4; w <= 2.4001; w += 0.05) { const s = share(w, r, cs);
    if (s > 0 && any === null) any = w; if (s === 1) { all = w; break; } }
  console.log(`r=${r} cs=${cs}: any ${any?.toFixed(2)}  all ${all?.toFixed(2)}  2r=${(2 * r).toFixed(2)}  2*(ceil(r/cs)*cs)=${(2 * Math.ceil(r / cs - 1e-6) * cs).toFixed(2)}`);
}
