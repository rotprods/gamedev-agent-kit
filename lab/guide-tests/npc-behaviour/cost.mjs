// Cost of one decision for 1,000 agents, same four behaviours, four ways. Plus sight checks.
import { rng } from './lib.mjs';
const N = 1000, R = rng(3);
const agents = Array.from({ length: N }, () => ({ hp: R(), ammo: R(), seen: R() < 0.3, near: R() < 0.2,
  hunger: R(), state: 0, x: R() * 200, y: R() * 200, a: R() * 6.283 }));
let sink = 0;
function bench(name, fn, ticks = 300) {
  for (let i = 0; i < 100; i++) fn();
  const t = [];
  for (let i = 0; i < ticks; i++) { const a = performance.now(); fn(); t.push(performance.now() - a); }
  t.sort((a, b) => a - b);
  const ms = t[t.length >> 1];
  console.log(`${name.padEnd(44)} median ${ms.toFixed(3).padStart(8)} ms per 1,000   ${(ms * 1000 / N).toFixed(2).padStart(7)} us each`);
}
// 0 idle, 1 flee, 2 attack, 3 eat
const fsm = g => { switch (g.state) {
  case 0: return g.seen ? (g.hp < 0.3 ? 1 : 2) : g.hunger > 0.7 ? 3 : 0;
  case 1: return g.seen ? 1 : 0;
  case 2: return g.hp < 0.3 ? 1 : !g.seen || g.ammo <= 0 ? 0 : 2;
  default: return g.seen ? (g.hp < 0.3 ? 1 : 2) : g.hunger < 0.1 ? 0 : 3; } };
const cond = f => ({ tick: g => f(g) });
const act = n => ({ tick: g => { g.state = n; return true; } });
const seq = (...c) => ({ tick: g => { for (const k of c) if (!k.tick(g)) return false; return true; } });
const sel = (...c) => ({ tick: g => { for (const k of c) if (k.tick(g)) return true; return false; } });
const tree = sel(seq(cond(g => g.seen), cond(g => g.hp < 0.3), act(1)),
  seq(cond(g => g.seen), cond(g => g.ammo > 0), act(2)), seq(cond(g => g.hunger > 0.7), act(3)), act(0));
const logistic = (x, m) => 1 / (1 + Math.exp(-10 * (x - m)));
const options = [[() => 0.1], [g => +g.seen, g => 1 - logistic(g.hp, 0.35)],
  [g => +g.seen, g => g.ammo, g => logistic(g.hp, 0.35)], [g => logistic(g.hunger, 0.6), g => g.seen ? 0.2 : 1]];
const utility = g => { let best = 0, top = -1;
  for (let i = 0; i < options.length; i++) { let s = 1; for (const c of options[i]) s *= c(g);
    const n = options[i].length; s += (1 - s) * (1 - 1 / n) * s; if (s > top) { top = s; best = i; } }
  return best; };
// GOAP: world state as bits, forward A* (uniform cost) over actions
const ACTIONS = [ // [need, forbid, set, clear, cost]
  [0, 0, 1, 0, 2], [1, 0, 2, 0, 1], [0, 0, 4, 0, 2], [4, 0, 8, 0, 1], [2, 0, 16, 0, 1], [8 | 16, 0, 32, 0, 1],
  [0, 0, 64, 0, 3], [64, 0, 128, 0, 1], [0, 0, 256, 0, 2], [256, 0, 512, 0, 2], [0, 0, 1024, 0, 4], [1024, 0, 32, 0, 6]];
let expanded = 0;
function plan(start, goal) {
  const open = [[0, start, 0]], best = new Map([[start, 0]]);
  while (open.length) {
    let m = 0; for (let i = 1; i < open.length; i++) if (open[i][0] < open[m][0]) m = i;
    const [c, s, first] = open[m]; open[m] = open[open.length - 1]; open.pop(); expanded++;
    if ((s & goal) === goal) return first;
    for (let i = 0; i < ACTIONS.length; i++) { const [need, forbid, set, clear, cost] = ACTIONS[i];
      if ((s & need) !== need || (s & forbid)) continue;
      const n = (s | set) & ~clear, nc = c + cost;
      if (n !== s && !(best.get(n) <= nc)) { best.set(n, nc); open.push([nc, n, first || i + 1]); } } }
  return 0;
}
const start = g => (g.ammo > 0.5 ? 1 : 0) | (g.seen ? 4 : 0) | (g.hp > 0.5 ? 64 : 0);
console.log('node', process.version);
bench('state machine (switch)', () => { for (const g of agents) sink += fsm(g); });
bench('behaviour tree (13 nodes, from the root)', () => { for (const g of agents) { tree.tick(g); sink += g.state; } });
bench('utility (4 options, 1-3 curves)', () => { for (const g of agents) sink += utility(g); });
bench('GOAP, plan every tick (12 actions)', () => { for (const g of agents) sink += plan(start(g), 32); }, 30);
console.log(`  states expanded per plan: ${(() => { expanded = 0; for (const g of agents) plan(start(g), 32); return (expanded / N).toFixed(0); })()}`);
const cache = new Map();
bench('GOAP, cached by (world bits, goal)', () => { for (const g of agents) { const k = start(g);
  let v = cache.get(k); if (v === undefined) cache.set(k, v = plan(k, 32)); sink += v; } });
// sight: range 30 m, 120 degree cone, no occlusion
const see = (a, b) => { const dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy;
  return d2 < 900 && d2 > 0 && dx * Math.cos(a.a) + dy * Math.sin(a.a) > 0.5 * Math.sqrt(d2); };
let pairs = 0;
bench('sight, all pairs, range + cone', () => { let n = 0; for (const a of agents) for (const b of agents) n += see(a, b); pairs = n; }, 30);
bench('sight, 30 m grid, range + cone', () => { const grid = new Map(), key = (i, j) => i * 1000 + j;
  for (const a of agents) { const k = key(a.x / 30 | 0, a.y / 30 | 0); (grid.get(k) ?? grid.set(k, []).get(k)).push(a); }
  let n = 0; for (const a of agents) { const ci = a.x / 30 | 0, cj = a.y / 30 | 0;
    for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) for (const b of grid.get(key(i, j)) ?? []) n += see(a, b); }
  if (n !== pairs) throw new Error('grid differs'); }, 100);
console.log(`visible pairs: ${pairs} (each would still need an occlusion ray)`, sink > 0 ? '' : '!');
