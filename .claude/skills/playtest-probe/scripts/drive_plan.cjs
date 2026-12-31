/* The part of drive_game.cjs that reads the plan and serves the game's folder. */
"use strict";
const fs = require("fs");
const path = require("path");
const http = require("http");

const MIME = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript",
  ".css": "text/css", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg",
  ".svg": "image/svg+xml", ".wasm": "application/wasm", ".mp3": "audio/mpeg" };

class Usage extends Error {}

function readPlan(file) {
  let plan;
  try { plan = JSON.parse(fs.readFileSync(file, "utf8")); } catch (e) {
    throw new Usage(`the plan cannot be read: ${e.message}`);
  }
  const fail = (why) => { throw new Usage(`the plan is wrong: ${why}`); };
  const whole = (v, low, high) => Number.isInteger(v) && v >= low && v <= high;
  if (!plan || !Array.isArray(plan.steps) || !plan.steps.length) fail('it needs "steps"');
  const { seed = 1, size = [640, 360], every = 6, steps, ...rest } = plan;
  if (Object.keys(rest).length) fail(`unknown field ${Object.keys(rest)}`);
  if (!whole(seed, 0, 2 ** 32)) fail("seed is a whole number");
  if (!Array.isArray(size) || size.length !== 2 || !size.every((v) => whole(v, 16, 4096))) {
    fail("size is [width, height], 16 to 4096");
  }
  if (!whole(every, 1, 600)) fail("every is 1 to 600 frames");
  let total = 0;
  const list = steps.map((s, i) => {
    const kinds = ["wait", "key", "click", "move"].filter((k) => s && s[k] !== undefined);
    const extra = Object.keys(s || {}).filter((k) => k !== "frames" && !kinds.includes(k));
    if (s?.wait !== undefined && s.frames !== undefined) fail(`step ${i + 1}: wait has no frames`);
    if (kinds.length !== 1 || extra.length) fail(`step ${i + 1} is one of wait, key, click, move`);
    const kind = kinds[0];
    const value = s[kind];
    const frames = kind === "wait" ? value : s.frames ?? 6;
    if (!whole(frames, 1, 36000)) fail(`step ${i + 1}: frames is a whole number, 1 to 36000`);
    total += frames;
    const keys = kind === "key" ? [value].flat() : [];
    if (kind === "key" && !(keys.length && keys.every((k) => typeof k === "string" && k))) {
      fail(`step ${i + 1}: key is a name or a list of names`);
    }
    if ((kind === "click" || kind === "move") && !(Array.isArray(value) && value.length === 2
      && value.every((v, n) => whole(v, 0, size[n] - 1)))) {
      fail(`step ${i + 1}: ${kind} is [x, y] inside the size`);
    }
    const label = kind === "wait" ? null : `${kind} ${kind === "key" ? keys.join("+") : value}`;
    return { kind, value, keys, frames, label };
  });
  if (total > 36000) fail("more than 36000 frames (10 minutes)");
  if (!list.some((s) => s.label)) fail("there is no input, so nothing can be compared");
  return { seed, size, every, steps: list };
}

function serve(root) {
  const server = http.createServer((req, res) => {
    let file;
    try { file = path.join(root, decodeURIComponent(req.url.split("?")[0])); } catch { file = ""; }
    if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
      res.writeHead(req.url === "/favicon.ico" ? 204 : 404).end();
      return;
    }
    res.writeHead(200, { "content-type": MIME[path.extname(file)] || "application/octet-stream" });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise((done) => server.listen(0, "127.0.0.1", () => done(server)));
}

module.exports = { Usage, readPlan, serve };
