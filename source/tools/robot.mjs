#!/usr/bin/env node
// CHECK: the player robot. Plays the game through look.mjs (one browser, right graphics card) and writes a report.
//   node tools/robot.mjs                         the night in node (both endings, corners), then doorways, frame times, 20-second key in the browser
//   node tools/robot.mjs --only story|doorways|frames|clipkey
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { ROOT } from './serve.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
if (process.argv.includes('--help') || process.argv.includes('-h')) { console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').filter((l) => l.startsWith('//')).join('\n')); process.exit(0); }
const only = arg('only'), stamp = new Date().toTimeString().slice(0, 5).replace(':', ''), dir = path.join(ROOT, 'review/CHECK/robot'); fs.mkdirSync(dir, { recursive: true });
const J = (o) => JSON.stringify(o);
function look(list) { // several page runs in one turn
  const f = path.join(ROOT, 'tmp/check', `robot-${process.pid}-${Math.random().toString(36).slice(2, 7)}.json`); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, J(list));
  // a long line only means waiting: go on with the same request until it is answered, 45 minutes at the most
  const call = (args) => new Promise((ok) => { const p = spawn(process.execPath, [path.join(ROOT, 'tools/look.mjs'), ...args], { cwd: ROOT, windowsHide: true }); let s = ''; p.stdout.on('data', (d) => (s += d)); p.stderr.on('data', (d) => process.stderr.write(d)); p.on('close', () => ok(s)); });
  const got = [], take = (s) => { const m = /^\[\s*$/m.exec(s); if (m) try { got.push(...JSON.parse(s.slice(m.index))); } catch { /* cut off */ } };
  return (async () => { let s = await call(['--as', 'CHECK', '--bot', '--json', '--batch', f]); take(s); for (let n = 0; n < 5; n++) { const id = /--resume ([\w,-]+)/.exec(s)?.[1]; if (!id) break; s = await call(['--json', '--resume', id]); take(s); } fs.rmSync(f, { force: true }); return got.length ? list.map((_, i) => got[i] ?? { ok: false, error: 'no answer: ' + s.slice(0, 400) }) : list.map(() => ({ ok: false, error: 'look.mjs answered: ' + s.slice(0, 800) })); })();
}
const job = (fn, o, name) => ({ after: `return (await import('/tools/robot/page.js')).${fn}(${J(o)})`, out: path.join(dir, `${stamp}_${name}.png`), size: arg('size', '1280x720'), afterTimeout: (o.budget ?? 60) + 40 });
const lines = [], say = (s) => { lines.push(s); console.log(s); }; let bad = 0;
const showLook = (a) => { for (const m of a.missing ?? []) { say(`  MISSING ${m}`); bad++; } for (const m of (a.console ?? []).slice(0, 15)) { say(`  console ${m}`); if (/EXCEPTION|^error/.test(m)) bad++; } if (a.error) { say(`  ERROR ${a.error}`); bad++; } };

// the story, both endings, and every corner: in plain node, no graphics card, about a minute
function story() {
  const runs = [['--from', '0', '--end', 'sit', '--seeds', '1'], ['--from', '0', '--end', 'show', '--seeds', '1'], ['--from', '0', '--end', 'show', '--seeds', '1', '--mode', 'lightsout'], ['--corners', '--seeds', '1']];
  return Promise.all(runs.map((a) => new Promise((ok) => { const p = spawn(process.execPath, [path.join(ROOT, 'tools/robot/sim.mjs'), ...a, '--wall', '50'], { cwd: ROOT, windowsHide: true }); let s = ''; p.stdout.on('data', (d) => (s += d)); p.on('close', () => ok(s)); }))).then((o) => { say('\n## The whole night in node (real rooms as boxes)'); for (const l of o.join('').split('\n')) if (/^(OK|FAIL|CORNERS|\s+(STUCK|ERROR|PROBLEM|LATE))/.test(l) && !/localstorage/.test(l)) { say('  ' + l.slice(0, 260)); if (/FAIL|STUCK|ERROR|PROBLEM/.test(l)) bad++; } });
}
// in the browser only what needs the graphics card, 10 to 15 s each, so nobody waits for us
async function browser() {
  const want = (n) => !only || only === n, L = [], j = (n, fn, o, size) => { if (want(n.split(' ')[0])) L.push([n, { ...job(fn, o, n.replace(/ /g, '_')), size, afterTimeout: 35 }]); };
  j('doorways', 'doorways', { chapter: 1 }, '1280x720'); j('frames house', 'run', { chapter: 1, budget: 12, until: 3 }, '2560x1440'); j('frames hunt', 'run', { chapter: 5, budget: 14, until: 6 }, '1920x1080'); j('clipkey', 'clipkey', { chapter: 1, budget: 12 }, '1920x1080'); j('session', 'session', { chapter: 2 }, '1920x1080'); if (!L.length) return;
  const A = await look(L.map((x) => x[1])); L.forEach(([n], i) => { const a = A[i], r = a?.after; say(`\n## ${n}`); showLook(a ?? {}); if (!r) return;
    if (n === 'doorways') for (const d of r) { say(`  ${d.blink ? 'BLINK' : 'ok   '} ${d.door}: usual change ${d.usual}, largest ${d.worst} at ${d.atCm} cm`); if (d.blink) bad++; }
    if (n.startsWith('frames')) { say(`  ${J(r.frameMs)}  memory ${r.heapMB} MB  card ${a.gpu}`); say(`  rooms ${J(r.rooms)}`); say(`  info ${J({ ...r.info, layers: undefined, rooms: undefined })}`); for (const f of r.frames) { say(`  HITCH ${J(f)}`); bad++; } for (const e of r.robot.problems) say(`  PROBLEM ${J(e)}`); }
    if (n === 'session') { for (const l of r.log) say('  ' + l); bad += r.bad.length; }
    if (n === 'clipkey') { const { b64, ...k } = r; if (b64) { const f = path.join(dir, `${stamp}_clipkey.mp4`); fs.writeFileSync(f, Buffer.from(b64, 'base64')); k.file = f; } say(`  ${J(k)}`); if (k.opens !== true) bad++; } });
}
console.log(`robot ${stamp}`); await Promise.all([!only || only === 'story' ? story() : null, browser()]);
const f = path.join(dir, `${stamp}_report.md`); fs.writeFileSync(f, `# Robot ${new Date().toISOString().slice(0, 10)} ${stamp}: ${bad ? bad + ' things to look at' : 'clean'}\n${lines.join('\n')}\n`); console.log(`\nreport: ${f.replaceAll('\\', '/')}`); process.exit(bad ? 1 : 0);
