/* The part of drive_game.cjs that runs in the page: it owns the clock, the random numbers,
the timers and animation frames, and notes whether audio was ever started. */
"use strict";

// Runs in the page before the game's first script.
function own(seed) {
  let now = 0, id = 0, a = seed >>> 0, gesture = false, frames = [];
  const timers = new Map();
  Math.random = () => { // mulberry32
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const EPOCH = 1700000000000, Real = Date;
  Real.now = () => EPOCH + now;
  window.Date = new Proxy(Real, {
    construct: (t, args, nt) => Reflect.construct(t, args.length ? args : [EPOCH + now], nt),
    apply: () => new Real(EPOCH + now).toString() });
  performance.now = () => now;
  // The answer to a fetch comes on the real clock: the owned clock stands still until it is here,
  // for 2 s at most. The game reads it before the wait below looks again.
  const real = window.setTimeout.bind(window);
  let pending = 0;
  const track = (answer) => {
    let open = 1;
    const done = () => { pending -= open; open = 0; };
    pending += 1;
    answer.then(done, done);
    real(done, 2000);
    return answer;
  };
  const { fetch } = window;
  window.fetch = (...args) => track(fetch.apply(window, args));
  for (const k of ["json", "text", "arrayBuffer", "blob"]) {
    const read = Response.prototype[k];
    Response.prototype[k] = function () { return track(read.call(this)); };
  }
  const answers = async () => { while (pending) await new Promise((done) => real(done, 1)); };
  const add = (f, ms, args, again) => {
    const gap = Math.max(4, Number(ms) || 0);
    timers.set(++id, { f, args, at: now + gap, gap: again ? gap : 0 });
    return id;
  };
  window.setTimeout = (f, ms, ...args) => add(f, ms, args, false);
  window.setInterval = (f, ms, ...args) => add(f, ms, args, true);
  window.clearTimeout = window.clearInterval = (n) => { timers.delete(n); };
  window.requestAnimationFrame = (f) => { frames.push([++id, f]); return id; };
  window.cancelAnimationFrame = (n) => { frames = frames.filter((x) => x[0] !== n); };
  const run = (f, args) => {
    try { typeof f === "function" ? f(...args) : (0, eval)(f); } catch (e) { reportError(e); }
  };
  const audio = [];
  for (const k of ["keydown", "mousedown", "pointerdown"]) {
    addEventListener(k, (e) => { gesture ||= e.isTrusted; }, true);
  }
  // Counted here, not by the browser's autoplay rule: the driver's own calls pass that rule.
  const wake = (ctx) => {
    for (const s of audio) if (s.ctx === ctx) { s.asked = true; s.on ||= gesture; }
  };
  if (window.AudioContext) {
    window.AudioContext = class extends window.AudioContext {
      constructor(...args) { super(...args); audio.push({ ctx: this, on: gesture }); }
      resume() { wake(this); return super.resume(); }
    };
    window.webkitAudioContext = window.AudioContext;
    // Buffer sources override start(), so each class is wrapped with its own original.
    for (const C of [AudioScheduledSourceNode, AudioBufferSourceNode]) {
      const start = C.prototype.start;
      C.prototype.start = function (...args) {
        wake(this.context);
        return start.apply(this, args);
      };
    }
  }
  // Keys would scroll a tall page, smoothly and on the real clock: not the game's answer.
  addEventListener("DOMContentLoaded", () => {
    document.documentElement.style.overflow = "hidden";
  });
  // A screenshot taken while the page leaves (a restart key) never returns: the driver waits.
  let leaving = false;
  window.navigation?.addEventListener("navigate", (e) => {
    leaving ||= !e.destination.sameDocument && e.downloadRequest === null; // a download stays
  });
  window.__drive = {
    ready: () => !leaving && document.readyState === "complete",
    async step(count) {
      for (let i = 0; i < count && !leaving; i++) {
        await answers();
        const end = now + 1000 / 60;
        for (;;) {
          let next = null;
          for (const [n, t] of timers) {
            if (t.at <= end && (!next || t.at < next[1].at)) next = [n, t];
          }
          if (!next) break;
          const [n, t] = next;
          now = Math.max(now, t.at);
          if (t.gap) t.at += t.gap; else timers.delete(n);
          run(t.f, t.args);
          await null;
        }
        now = end;
        const due = frames;
        frames = [];
        for (const [, f] of due) { run(f, [now]); await null; }
      }
      await answers();
      return leaving;
    },
    // null: no context. 0: made, but no sound was asked for. 1: asked for, and silent. 2: on.
    audio: () => (audio.length
      ? Math.max(...audio.map((s) => (s.on ? 2 : Number(Boolean(s.asked))))) : null),
  };
}

module.exports = own;
