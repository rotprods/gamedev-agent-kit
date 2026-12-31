// A utility agent with two needs and two places 8 or 30 s apart: does it arrive, how long does it stay?
import { rng } from './lib.mjs';
function run(rule, seed, walk = 8) {
  const R = rng(seed), dt = 0.1, hours = 1, need = [R() * 0.5, R() * 0.5];
  const rise = [0.008 + R() * 0.004, 0.008 + R() * 0.004];
  let goal = 0, pos = 0, since = 0, switches = 0, walking = 0, sum = 0, worst = 0, aborted = 0, there = 0, steps = hours * 36000;
  for (let k = 0; k < steps; k++) {
    for (let i = 0; i < 2; i++) need[i] = Math.min(1, need[i] + rise[i] * dt);
    since += dt;
    const other = 1 - goal;
    let change;
    switch (rule.kind) {
      case 'none': change = need[other] > need[goal]; break;
      case 'add': change = need[other] > need[goal] + rule.v; break;
      case 'mul': change = need[other] > need[goal] * rule.v; break;
      case 'stay': change = there >= rule.v && need[other] > need[goal]; break;
      case 'commit': change = since >= rule.v && need[other] > need[goal]; break;
      case 'latch': change = need[goal] <= 0.05 && need[other] > need[goal]; break;
    }
    if (change) { if (Math.abs(pos - goal * walk) > dt / 2 && k > 0) aborted++; goal = other; since = 0; there = 0; switches++; }
    const target = goal * walk; // position measured in seconds of walking
    if (Math.abs(pos - target) > dt / 2) { pos += Math.sign(target - pos) * dt; walking++; }
    else { need[goal] = Math.max(0, need[goal] - 0.1 * dt); there += dt; }
    sum += (need[0] + need[1]) / 2; worst = Math.max(worst, need[0], need[1]);
  }
  return [switches / hours, walking / steps, sum / steps, worst, switches ? aborted / switches : 0];
}
const rules = [{ kind: 'none' }, { kind: 'add', v: 0.02 }, { kind: 'add', v: 0.1 }, { kind: 'add', v: 0.3 },
  { kind: 'mul', v: 1.1 }, { kind: 'mul', v: 1.25 }, { kind: 'mul', v: 2 }, { kind: 'commit', v: 5 },
  { kind: 'commit', v: 10 }, { kind: 'commit', v: 30 }, { kind: 'latch' }, { kind: 'commit', v: 60 }, { kind: 'stay', v: 1 }, { kind: 'stay', v: 2 }, { kind: 'stay', v: 4 },
  { kind: 'stay', v: 8 }, { kind: 'stay', v: 16 }];
for (const walk of [8, 30]) {
  console.log(`\nplaces ${walk} s apart, mean of 50 agents over 1 simulated hour, step 0.1 s`);
  console.log('rule           changes/h   walking   mean need   worst need   turned back');
  for (const r of rules) {
    const t = [0, 0, 0, 0, 0];
    for (let s = 1; s <= 50; s++) run(r, s, walk).forEach((v, i) => t[i] += v / 50);
    console.log(`${(r.kind + ' ' + (r.v ?? '')).padEnd(14)}${t[0].toFixed(0).padStart(9)}${(t[1] * 100).toFixed(0).padStart(9)}%${t[2].toFixed(2).padStart(11)}${t[3].toFixed(2).padStart(12)}${(t[4]*100).toFixed(0).padStart(9)}%`);
  }
}
