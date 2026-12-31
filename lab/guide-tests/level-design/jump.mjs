// Jump height: the formula v^2/(2g) against a controller run tick by tick.
// "variable" uses the constants of the published Celeste Player.cs: jump -105, gravity 900, hold 0.2 s,
// half gravity while |vy| < 40 and the button is held. Units: pixels and seconds, up is positive.
function jump({ v, g, hold = 0, varTime = 0, half = 0, hz, order = 'euler' }) {
  const dt = 1 / hz; let y = 0, vy = v, timer = varTime, top = 0, t = 0, apexT = 0;
  for (let k = 0; k < 10 * hz; k++) {
    const held = t < hold - 1e-9;
    if (k > 0) timer -= dt;
    const gk = g * (held && Math.abs(vy) < half ? 0.5 : 1);
    if (order === 'split') { vy -= gk * dt / 2; y += vy * dt; vy -= gk * dt / 2; }
    else { vy -= gk * dt; if (timer > 0) { if (held) vy = Math.max(vy, v); else timer = 0; } y += vy * dt; }
    t += dt; if (y > top) { top = y; apexT = t; }
    if (y < 0) break;
  }
  return [top, apexT, t];
}
const row = (n, r) => console.log(`${n.padEnd(34)} top ${r[0].toFixed(2).padStart(6)}   apex at ${r[1].toFixed(3)} s   airtime ${r[2].toFixed(3)} s`);
console.log(`formula v^2/(2g) with v=105, g=900: ${(105 * 105 / 1800).toFixed(2)} px`);
for (const hz of [30, 60, 120]) {
  row(`variable, button held, ${hz} Hz`, jump({ v: 105, g: 900, hold: 9, varTime: 0.2, half: 40, hz }));
  row(`variable, one-tick tap, ${hz} Hz`, jump({ v: 105, g: 900, hold: 1 / hz, varTime: 0.2, half: 40, hz }));
}
console.log('\nPlain jump, v=160, g=600 (HL2 constants of the Source SDK); formula: ' + (160 * 160 / 1200).toFixed(2));
for (const hz of [30, 66, 120]) {
  row(`all gravity then move, ${hz} Hz`, jump({ v: 160, g: 600, hz }));
  row(`half, move, half, ${hz} Hz`, jump({ v: 160, g: 600, hz, order: 'split' }));
}
