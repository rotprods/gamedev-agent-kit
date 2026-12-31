#!/usr/bin/env node
/* Plays a browser game on an owned clock, with and without the inputs, and names what is broken.

  node drive_game.cjs game.html plan.json [-o drive-out] [--seed 7] [--state EXPR] [--timeout 20]

plan.json: {"seed": 1, "size": [640, 360], "every": 6, "steps": [{"wait": 60},
  {"key": "ArrowRight", "frames": 30}, {"key": ["ShiftLeft", "KeyW"], "frames": 30},
  {"click": [320, 180], "frames": 10}, {"move": [400, 100], "frames": 10}]}
A frame is 1/60 s; the picture is read after a press, a release and every "every" frames. The game
is a local .html file (served with its folder on 127.0.0.1) or a URL. State is window.__game, or
--state. Pictures and report.json go to the -o folder.
Faults: page error, blank or frozen picture, hung page, inputs that change nothing compared with
the run without them, two equal runs that differ, state that stands still through 3 inputs (fields
that also move with no input are left out), NaN in the state, sound asked for that never started.
It does NOT check: whether the game is fun or right, or that a key does the right thing; Web
Workers, MessageChannel, CSS animation timing, event.timeStamp, crypto randomness, page scroll,
pointer lock, gamepads, touch, <audio> elements, sound at the speakers, iframes. It waits for
fetch; pictures and other files that load during play come on the real clock, so two runs can
differ. A key that only saves a file is called dead: no picture answers it. An answer on
screen for fewer than "every" frames can be missed (use 1). A key with no use at that moment (jump
in a menu) is called dead: judge it. Text that echoes the keys counts as an answer.
Needs Playwright with Chromium, and drive_page.cjs, drive_plan.cjs, drive_judge.cjs beside it.
Exit code 0: no fault found. 1: faults. 2: wrong use or cannot run. */
"use strict";
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const own = require("./drive_page.cjs");
const { blanks, leaves, stuckState, printed } = require("./drive_judge.cjs");
const { Usage, readPlan, serve } = require("./drive_plan.cjs");

class Hung extends Error {}
const NAVIGATED = /context was destroyed|because of a navigation/, NAN = "__NaN__";
// A key that games do not use. It answers for "any key".
const NO_USE = "ScrollLock";

// One play of the plan. Inputs whose label `skip` accepts are left out, the time still passes.
// With `instead`, a key that is left out becomes a key that games do not use.
async function play(browser, url, plan, opts, skip, saveAs, instead) {
  const [width, height] = plan.size;
  const view = { viewport: { width, height }, locale: "en-US", timezoneId: "UTC" };
  const context = await browser.newContext(view);
  const page = await context.newPage();
  const result = { samples: [], errors: [], missing: [], pictures: new Map(), audio: null };
  const limit = (promise) => {
    let timer;
    const late = new Promise((_, no) => { timer = setTimeout(() => no(new Hung()), opts.ms); });
    return Promise.race([promise, late]).finally(() => clearTimeout(timer));
  };
  page.on("pageerror", (e) => result.errors.push(String(e.message).slice(0, 200)));
  page.on("response", (r) => { if (r.status() >= 400) result.missing.push(r.url()); });
  page.on("requestfailed", (r) => { // no answer at all: a blocked or dead CDN
    if (r.failure()?.errorText !== "net::ERR_ABORTED") result.missing.push(r.url());
  });
  await context.addInitScript(own, plan.seed);
  try {
    await page.goto(url, { waitUntil: "load", timeout: opts.ms });
  } catch (e) {
    if (e.name === "TimeoutError") throw new Hung();
    throw new Usage(`the game does not load: ${e.message.split("\n")[0]}`);
  }
  await page.waitForLoadState("networkidle", { timeout: 3000 }).catch(() => {});
  let step = 0, label = "start";
  const sample = async () => {
    const png = await limit(page.screenshot({ animations: "disabled" }));
    const screen = crypto.createHash("sha256").update(png).digest("hex").slice(0, 16);
    const read = await limit(page.evaluate(([expr, NOT_A_NUMBER]) => {
      const audio = window.__drive.audio();
      try {
        const v = (0, eval)(expr);
        try {
          const plain = (k, x) => (x instanceof Set || x instanceof Map ? [...x]
            : Number.isNaN(x) ? NOT_A_NUMBER : x);
          return { audio, json: JSON.stringify(v, plain) };
        } catch (e) { return { audio, broken: e.message.split("\n")[0] }; }
      } catch { return { audio }; }
    }, [opts.state, NAN]));
    result.broken ||= read.broken;
    if (read.audio !== null) result.audio = Math.max(result.audio ?? 0, read.audio);
    const state = read.json;
    result.pictures.set(screen, png);
    result.samples.push({ step, label, screen, state });
    return png;
  };
  const arrive = async () => {
    for (;;) {
      await new Promise((done) => setTimeout(done, 50));
      try { if (await page.evaluate(() => window.__drive.ready())) return; } catch (e) {
        if (!NAVIGATED.test(e.message)) throw e;
      }
    }
  };
  const advance = async (n) => {
    let leaving = true;
    try { leaving = await limit(page.evaluate((c) => window.__drive.step(c), n)); } catch (e) {
      if (!NAVIGATED.test(e.message)) throw e;
    }
    if (leaving) await limit(arrive());
  };
  const run = async (frames) => {
    for (let left = frames; left > 0; left -= plan.every) {
      await advance(Math.min(left, plan.every));
      await sample();
    }
  };
  await run(2);
  for (const s of plan.steps) {
    step += 1;
    label = s.label || "wait";
    const other = instead && s.kind === "key" && skip(s.label);
    const on = s.label && (other || !skip(s.label));
    const keys = other ? [NO_USE] : s.keys;
    try {
      if (on && s.kind === "key") for (const k of keys) await limit(page.keyboard.down(k));
      if (on && s.kind === "move") await limit(page.mouse.move(...s.value));
      if (on && s.kind === "click") {
        await limit(page.mouse.move(...s.value));
        await limit(page.mouse.down());
      }
    } catch (e) {
      if (e instanceof Hung) throw e;
      throw new Usage(`step ${step}: ${e.message.split("\n")[0]}`);
    }
    await run(1); // a one-frame answer to the press must be seen
    if (s.frames > 1) await run(s.frames - 1);
    if (on && s.kind === "key") for (const k of keys) await limit(page.keyboard.up(k));
    if (on && s.kind === "click") await limit(page.mouse.up());
    await run(1);
    const name = `${saveAs}-${String(step).padStart(2, "0")}.png`;
    const last = result.pictures.get(result.samples.at(-1).screen);
    if (saveAs) fs.writeFileSync(path.join(opts.out, name), last);
  }
  await context.close();
  return result;
}

async function judge(browser, url, plan, opts) {
  const runIt = (skip, saveAs, instead) => play(browser, url, plan, opts, skip, saveAs, instead);
  const full = await runIt(() => false, "keys");
  const again = await runIt(() => false);
  const idle = await runIt(() => true, "nokeys");
  const faults = [], notes = [];
  if (full.broken) notes.push(`state cannot be read: ${full.broken}`);
  const stateless = full.samples.every((s) => s.state === undefined) && !full.broken;
  if (opts.asked && stateless) throw new Usage(`the state never had a value: ${opts.state}`);
  for (const e of new Set([...full.errors, ...again.errors, ...idle.errors])) {
    faults.push(`page error: ${e}`);
  }
  notes.push(...[...new Set(full.missing)].map((address) => `did not load: ${address}`));
  const blank = await blanks(browser, full.pictures);
  if (full.samples.every((s) => blank.has(s.screen))) faults.push("blank picture in the whole run");
  else if (blank.has(full.samples.at(-1).screen)) faults.push("the run ends on a blank picture");
  else if (full.samples.some((s) => blank.has(s.screen))) notes.push("some pictures are blank");
  const frozen = new Set([...full.samples, ...idle.samples].map((s) => s.screen)).size === 1;
  if (frozen) faults.push("frozen picture: it never changed, with or without the inputs");
  const differ = full.samples.findIndex((s, i) => s.screen !== again.samples[i].screen
    || s.state !== again.samples[i].state);
  if (differ >= 0) {
    const s = full.samples[differ], other = again.samples[differ];
    const what = s.screen !== other.screen ? "picture" : "state";
    faults.push(`not repeatable: two equal runs differ in the ${what} at step ${s.step}`);
    notes.push("dead controls and standing state are not assessed: the runs differ by themselves");
  } else {
    const effect = (other) => {
      if (full.samples.some((s, i) => s.screen !== other.samples[i].screen)) return null;
      const state = full.samples.some((s, i) => s.state !== other.samples[i].state);
      return state ? "the state but never the picture" : "nothing";
    };
    const report = (who, what) => faults.push(`dead controls: ${who} changes ${what}`
      + (what === "nothing" ? " compared with the run without it" : ""));
    const labels = [...new Set(plan.steps.map((s) => s.label).filter(Boolean))];
    if (effect(idle)) report("the whole input", effect(idle));
    else if (labels.length > 1) {
      for (const label of labels.slice(0, 12)) {
        const what = effect(await runIt((l) => l === label));
        if (what) report(label, what);
        // Without the first key the game may only start later, which hides that the key is dead.
        else if (label === labels[0] && label.startsWith("key ")
          && effect(await runIt((l) => l === label, undefined, true))) {
          faults.push(`dead controls: ${label} only does what any other key does, such as start`);
        }
      }
      if (labels.length > 12) notes.push("only the first 12 different inputs were tried alone");
    }
    if (stateless) notes.push("no state: set window.__game or give --state");
    else if (!full.broken) {
      const { fault, note } = stuckState(full, idle);
      faults.push(...[fault].filter(Boolean));
      notes.push(...[note].filter(Boolean));
    }
  }
  const nan = full.samples.some((s) => [...leaves(s.state).values()].includes(NAN));
  if (nan) faults.push("NaN in the state");
  if (full.audio === 1) faults.push("audio context never started, although inputs were sent");
  if (full.audio === 0) notes.push("an audio context was made, but no sound was asked for");
  if (full.audio === null) notes.push("no audio context was made");
  const steps = plan.steps.map((s, i) => {
    const last = full.samples.filter((x) => x.step === i + 1).at(-1);
    return { step: i + 1, input: s.label || "wait", screen: last.screen,
      state: last.state === undefined ? null : JSON.parse(last.state) };
  });
  return { seed: plan.seed, size: plan.size, faults, notes, steps };
}

async function main(argv) {
  const opts = { out: "drive-out", state: "window.__game", ms: 20000, asked: false };
  const rest = [];
  let seed = null;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!["-o", "--seed", "--state", "--timeout"].includes(a)) { rest.push(a); continue; }
    const v = argv[++i];
    if (v === undefined) throw new Usage(`${a} needs a value`);
    if (a === "-o") opts.out = v;
    else if (a === "--state") Object.assign(opts, { state: v, asked: true });
    else if (!/^\d+$/.test(v)) throw new Usage(`${a} needs a whole number`);
    else if (a === "--seed") seed = Number(v);
    else if (Number(v) === 0) throw new Usage("--timeout is 1 second or more");
    else opts.ms = Number(v) * 1000;
  }
  if (rest.length !== 2) throw new Usage("use: drive_game.cjs GAME PLAN [-o DIR]");
  const [game, planFile] = rest;
  const plan = readPlan(planFile);
  plan.seed = seed ?? plan.seed;
  const remote = /^https?:\/\//.test(game);
  if (!remote && !(fs.existsSync(game) && fs.statSync(game).isFile())) {
    throw new Usage(`no such game file: ${game}`);
  }
  let browser, server;
  try {
    const args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"];
    browser = await require("playwright").chromium.launch({ args });
  } catch (e) {
    throw new Usage(`Playwright or its Chromium cannot start: ${e.message.split("\n")[0]}`);
  }
  try {
    fs.mkdirSync(opts.out, { recursive: true });
    // Old evidence must not pass for this run's.
    for (const old of fs.readdirSync(opts.out)) {
      if (/^((no)?keys-\d+\.png|report\.json)$/.test(old)) fs.rmSync(path.join(opts.out, old));
    }
    let url = game;
    if (!remote) {
      server = await serve(path.dirname(path.resolve(game)));
      url = `http://127.0.0.1:${server.address().port}/${encodeURIComponent(path.basename(game))}`;
    }
    let report;
    try { report = await judge(browser, url, plan, opts); } catch (e) {
      if (!(e instanceof Hung)) throw e;
      report = { faults: [`hung: the page did not answer in ${opts.ms / 1000} s`], notes: [] };
    }
    fs.writeFileSync(path.join(opts.out, "report.json"), JSON.stringify(report, null, 1) + "\n");
    for (const line of printed(report)) console.log(line);
    if (!report.faults.length) console.log(`no fault found. Look at the pictures in ${opts.out}`);
    return report.faults.length ? 1 : 0;
  } finally {
    if (server) server.close();
    await browser.close().catch(() => {});
  }
}

main(process.argv.slice(2)).then((code) => process.exit(code), (e) => {
  console.error(e instanceof Usage ? e.message : `cannot run: ${e.message}`);
  process.exit(2);
});
