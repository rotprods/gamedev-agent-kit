// A generated side-view blockout: which platforms can still be reached when the real jump differs from the design?
import { rng } from './lib.mjs';
const RUN = 5, H = 1.2, TA = 0.35, G = 2 * H / TA ** 2, V = 2 * H / TA; // m/s, m, s
// flight arc of one tick-by-tick jump; envelope = farthest x at which the feet can still land at height dy
function arc(height, hz, split) {
  const dt = 1 / hz, v0 = V * Math.sqrt(height); let y = 0, v = v0, t = 0; const pts = [];
  while (y > -8) { if (split) { v -= G * dt / 2; y += v * dt; v -= G * dt / 2; } else { v -= G * dt; y += v * dt; }
    t += dt; pts.push([t * RUN, y, v]); }
  return pts;
}
function reach(a, gap, dy) { // can a body crossing `gap` metres land on a ledge dy above?
  // the landing is swept between ticks, as collision with a ledge is in an engine
  let px = 0, py = 0;
  for (const [x, y] of a) {
    if (y < py && py >= dy && y < dy) return px + (x - px) * (py - dy) / (py - y) >= gap;
    px = x; py = y;
  }
  return false;
}
// generator: a main chain and side ledges, every jump inside `fill` x the DESIGN envelope (formula values)
function level(seed, fill, n = 40) {
  const R = rng(seed), p = [{ x0: 0, x1: 3, y: 0 }], links = [];
  const add = from => { const a = p[from]; const dy = R() < 0.5 ? H * fill * (0.5 + 0.5 * R()) : -2 * R();
    const rise = Math.max(dy, 0); const tLand = TA + Math.sqrt(Math.max(0, 2 * (H - dy) / G));
    const gap = RUN * tLand * fill * (0.4 + 0.6 * R()) * (rise > H ? 0 : 1);
    const x0 = a.x1 + gap; p.push({ x0, x1: x0 + 1 + 2 * R(), y: a.y + dy }); links.push([from, p.length - 1]); return p.length - 1; };
  let tip = 0; const main = [0];
  while (p.length < n) { if (R() < 0.2 && main.length > 2) add(main[1 + Math.floor(R() * (main.length - 2))]); else main.push(tip = add(tip)); }
  return { p, links, goal: tip };
}
function lost(L, a) { // platforms not reachable from the start along the intended links
  const seen = new Set([0]);
  for (const [i, j] of L.links) if (seen.has(i) && reach(a, L.p[j].x0 - L.p[i].x1, L.p[j].y - L.p[i].y)) seen.add(j);
  return [L.p.length - seen.size, seen.has(L.goal)];
}
const SEEDS = 300;
console.log(`design: height ${H} m, apex ${TA} s, run ${RUN} m/s; 40 platforms, ${SEEDS} seeds. "fill" = share of the design jump used`);
console.log('fill  | real jump                  | levels that cannot be finished | platforms lost per level (mean)');
const cases = [['design height, 60 Hz exact', 1, 60, true], ['design height, 60 Hz euler', 1, 60, false], ['design height, 30 Hz euler', 1, 30, false],
  ['height -5 %', 0.95, 60, true], ['height -10 %', 0.9, 60, true], ['height -20 %', 0.8, 60, true]];
for (const fill of [1.0, 0.95, 0.9, 0.8]) for (const [name, h, hz, split] of cases) {
  const a = arc(h, hz, split); let dead = 0, sum = 0;
  for (let s = 1; s <= SEEDS; s++) { const [n, ok] = lost(level(s, fill), a); sum += n; dead += !ok; }
  console.log(`${fill.toFixed(2)}  | ${name.padEnd(26)} | ${(100 * dead / SEEDS).toFixed(0).padStart(28)}% | ${(sum / SEEDS).toFixed(1).padStart(8)}`);
}
