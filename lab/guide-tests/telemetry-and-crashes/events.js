// Size of telemetry events, and events lost when the process is killed. Node, no packages.
'use strict';
const fs = require('fs'), zlib = require('zlib'), path = require('path'), { spawnSync } = require('child_process');
const NAMES = ['session_start', 'level_start', 'level_end', 'death', 'item_pickup', 'checkpoint'];

function events(n) {
  let s = 12345; const r = m => { s = (Math.imul(s, 1103515245) + 12345) >>> 0; return (s >>> 8) % m; };
  const session = '3f2b9c1e-7a44-4d0e-9b1a-52c6e0d4a7f1'; let t = 1798700000000;
  return Array.from({ length: n }, (_, i) => ({
    event: NAMES[r(NAMES.length)], schema: 1, session_id: session, seq: i, ts: (t += 200 + r(3000)),
    build: '0.17.42+a1b2c3d', platform: 'linux', level: 1 + r(12), x: r(100000) / 100, y: r(100000) / 100, z: r(5000) / 100 }));
}
function varint(out, v) { while (v > 127) { out.push((v % 128) | 128); v = Math.floor(v / 128); } out.push(v); }
function compact(list) {          // header once, then per event: name id, time delta, level, x y z in cm
  const head = JSON.stringify({ schema: 1, session_id: list[0].session_id, build: list[0].build,
    platform: list[0].platform, t0: list[0].ts, names: NAMES });
  const out = []; let t = list[0].ts;
  for (const e of list) {
    out.push(NAMES.indexOf(e.event)); varint(out, e.ts - t); t = e.ts; out.push(e.level);
    for (const k of ['x', 'y', 'z']) varint(out, Math.round(e[k] * 100));
  }
  return Buffer.concat([Buffer.from(head + '\n'), Buffer.from(out)]);
}

if (process.argv[2] === 'child') {   // writes 1000 events with a policy, then kills itself after event number 997
  const [, , , policy, file] = process.argv;
  const fd = fs.openSync(file, 'w'); let buf = [], stream = policy === 'stream' ? fs.createWriteStream(file) : null;
  const flush = () => { if (buf.length) fs.writeSync(fd, buf.join('')); buf = []; };
  events(1000).forEach((e, i) => {
    const line = JSON.stringify(e) + '\n';
    if (policy === 'each') fs.writeSync(fd, line);
    else if (policy === 'each+fsync') { fs.writeSync(fd, line); fs.fsyncSync(fd); }
    else if (policy === 'stream') stream.write(line);
    else { buf.push(line); if (buf.length >= +policy.slice(5)) flush(); }
    if (i === 996) process.kill(process.pid, 'SIGKILL');
  });
} else {
  const dir = path.resolve(process.argv[2] || '.');
  console.log('node', process.version);
  console.log('\n## size of a batch (bytes per event)');
  for (const n of [1, 20, 100, 1000]) {
    const list = events(n), json = Buffer.from(list.map(e => JSON.stringify(e)).join('\n')), bin = compact(list);
    console.log(`n=${String(n).padStart(4)}  json=${(json.length / n).toFixed(1).padStart(6)}  json+gzip=${(zlib.gzipSync(json).length / n).toFixed(1).padStart(6)}` +
      `  compact=${(bin.length / n).toFixed(1).padStart(6)}  compact+gzip=${(zlib.gzipSync(bin).length / n).toFixed(1).padStart(6)}`);
  }
  console.log('\n## events on disk after SIGKILL right after event 997 of 997 written');
  for (const policy of ['each', 'each+fsync', 'batch10', 'batch100', 'batch500', 'stream']) {
    const file = path.join(dir, 'ev.jsonl'), t = process.hrtime.bigint();
    const p = spawnSync(process.execPath, [__filename, 'child', policy, file]);
    const ms = Number(process.hrtime.bigint() - t) / 1e6;
    const lines = fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).length;
    console.log(`${policy.padEnd(11)} signal=${p.signal}  kept=${String(lines).padStart(3)}  lost=${String(997 - lines).padStart(3)}  run=${ms.toFixed(0)} ms`);
    fs.unlinkSync(file);
  }
}
