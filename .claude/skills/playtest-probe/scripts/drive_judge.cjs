/* The part of drive_game.cjs that reads what was recorded: blank pictures, a standing state,
and the order of the printed lines. */
"use strict";

// Pictures of one colour, but for under 16 pixels.
async function blanks(browser, pictures) {
  const page = await browser.newPage();
  const found = new Set();
  for (const [hash, png] of pictures) {
    const flat = await page.evaluate(async (b64) => {
      const image = new Image();
      image.src = `data:image/png;base64,${b64}`;
      await image.decode();
      const canvas = new OffscreenCanvas(image.width, image.height);
      const g = canvas.getContext("2d");
      g.drawImage(image, 0, 0);
      const d = g.getImageData(0, 0, image.width, image.height).data;
      const count = new Map();
      for (let i = 0; i < d.length; i += 4) {
        const key = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
        count.set(key, (count.get(key) || 0) + 1);
      }
      const main = [...count].reduce((a, b) => (b[1] > a[1] ? b : a))[0];
      let other = 0;
      for (let i = 0; i < d.length; i += 4) {
        if ([16, 8, 0].some((s, c) => Math.abs(d[i + c] - ((main >> s) & 255)) > 8)) other++;
      }
      return other < 16;
    }, png.toString("base64"));
    if (flat) found.add(hash);
  }
  await page.close();
  return found;
}

function leaves(json) {
  const out = new Map();
  const walk = (v, at) => {
    if (v && typeof v === "object") for (const k of Object.keys(v)) walk(v[k], `${at}.${k}`);
    else out.set(at, v);
  };
  if (json !== undefined) walk(JSON.parse(json), "");
  return out;
}

function stuckState(full, idle) {
  if (full.samples[0].state === undefined) {
    return { note: "no state at the start: standing state not assessed" };
  }
  if (!leaves(full.samples[0].state).size) {
    return { note: "the state has no fields at the start: standing state not assessed" };
  }
  const first = leaves(idle.samples[0].state);
  const moving = new Set();
  for (const s of idle.samples) {
    for (const [k, v] of leaves(s.state)) if (first.get(k) !== v) moving.add(k);
  }
  const kept = (s) => JSON.stringify([...leaves(s.state)].filter(([k]) => !moving.has(k)));
  if (kept(full.samples[0]) === "[]") return { note: "state: every field moves with no input" };
  let before = kept(full.samples[0]), streak = 0, from = 0;
  for (const step of new Set(full.samples.map((s) => s.step).filter(Boolean))) {
    const mine = full.samples.filter((s) => s.step === step);
    const changed = mine.some((s) => kept(s) !== before);
    before = kept(mine.at(-1));
    if (changed) streak = 0;
    else if (mine[0].label !== "wait" && ++streak === 1) from = step;
    if (streak === 3) {
      return { fault: `the state did not change through 3 inputs (steps ${from} to ${step}): `
        + "something holds the controls (menu, pause, wall, dead player)" };
    }
  }
  return {};
}

// What did not load is printed first: it is the likely reason for the faults.
function printed({ faults, notes }) {
  const cause = (note) => note.startsWith("did not load");
  return [...notes.filter(cause).map((n) => `note ${n}`), ...faults.map((f) => `FAULT ${f}`),
    ...notes.filter((n) => !cause(n)).map((n) => `note ${n}`)];
}

module.exports = { blanks, leaves, stuckState, printed };
