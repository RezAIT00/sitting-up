// CHECK: is "reduced flashing" safe? Plays the night without a graphics card and counts how often the room he stands in flashes.
// Rule used by web and broadcast guidelines: not more than three flashes in any second (a flash = up and down again by a tenth of full brightness or more).
//   node tools/robot/flash.mjs            both settings, all legs, about a minute
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { fork } from 'node:child_process';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), yieldNow = () => new Promise((r) => setImmediate(r));
const WEIGHT = { lamps: 1, tv: .4, candle: .6, fridge: .3, arc: .45, dawn: 1, gold: .5, night: .06, furnace: .35, tube: 1, bulb: 1 };
async function leg({ from, until, end, calm, wall }) {
  const { boot } = await import(pathToFileURL(path.join(ROOT, 'game/src/game/boot.js')).href), { makeRobot } = await import('./player.js'), plan = JSON.parse(fs.readFileSync(path.join(ROOT, 'plan.json'), 'utf8')), base = pathToFileURL(path.join(ROOT, 'game/src/game/')).href;
  const ctx = await boot({ plan, flags: { sim: true, mute: true, seed: 1, auto: true }, load: (p) => import(new URL(p, base).href), skip: ['engine', 'audio', 'ui', 'cloth', 'hands'] }); ctx.settings.set('reducedFlashing', calm);
  ctx.handles.goto(from); const bot = makeRobot(ctx, { ending: end, seed: 1, careful: true }), R = bot.result, t0 = Date.now(); let scare = '', worst = [], dir = 0, ext = null, turns = [], room = '', kicks = 0; ctx.events.on('scare', (e) => { scare = e.id ?? e.name ?? scare; });
  const look = () => { const r = ctx.player.room; let v = 0; for (const [k, s] of Object.entries(ctx.lights.layers())) { const [a, l] = k.split('.'); if (a === r) v += (WEIGHT[l] ?? .2) * s; } v = Math.min(1, v); const now = ctx.time.now;
    if (r !== room) { room = r; ext = v; dir = 0; turns = []; return; }                                    // walking into another room is no flash
    if (dir > 0 && v > ext) ext = v; else if (dir < 0 && v < ext) ext = v;
    if (Math.abs(v - ext) >= .1) { dir = v > ext ? 1 : -1; ext = v; turns.push(now); }
    turns = turns.filter((t) => now - t <= 1); const n = turns.length / 2; if (n >= 1) { const w = worst.at(-1); if (w && now - w.t < 2) { if (n > w.n) { w.n = n; w.room = r; w.scare = scare; } w.t = now; } else worst.push({ t: now, n, room: r, scare, ch: ctx.story.state.chapter }); } };
  while (!R.ended && ctx.story.state.chapter < until && Date.now() - t0 < wall * 1000 && ctx.time.now < 4800) { for (let i = 0; i < 4; i++) { bot.tick(1 / 60); ctx.logic(1 / 60); look(); } await yieldNow(); }
  return { from, until, end, calm, minutes: +(ctx.time.now / 60).toFixed(1), reached: !!R.ended || ctx.story.state.chapter >= until, worst: worst.sort((a, b) => b.n - a.n).slice(0, 8).map((w) => ({ ...w, t: +w.t.toFixed(1) })) };
}
if (process.send) process.once('message', async (m) => { let r; try { r = await leg(m); } catch (e) { r = { ...m, crash: String(e?.stack ?? e).slice(0, 600) }; } process.send(r, () => process.exit(0)); });
else {
  const legs = [[0, 3, 'sit'], [3, 5, 'sit'], [5, 6, 'sit'], [6, 99, 'sit'], [6, 99, 'show']], jobs = [true, false].flatMap((calm) => legs.map(([from, until, end]) => ({ from, until, end, calm, wall: 45 }))); let i = 0, bad = 0;
  const one = (j) => new Promise((ok) => { const c = fork(fileURLToPath(import.meta.url), [], { stdio: ['ignore', 'ignore', 'pipe', 'ipc'], windowsHide: true }); let e = '', r = null; c.stderr.on('data', (d) => (e += d)); c.on('message', (m) => (r = m)); c.on('exit', () => ok(r ?? { ...j, crash: e.slice(-600) })); c.send(j); });
  await Promise.all([1, 2, 3, 4].map(async () => { while (i < jobs.length) { const r = await one(jobs[i++]); const max = r.worst?.[0]?.n ?? 0; if (r.crash || (r.calm && max > 3) || !r.reached) bad++; console.log(`${r.crash ? 'CRASH' : !r.reached ? 'NOT THROUGH' : r.calm && max > 3 ? 'BAD ' : 'ok  '} ${r.calm ? 'reduced' : 'as it is'} ch ${r.from}-${r.until} ${r.end}: ${r.crash ?? `${r.minutes} min, most flashes in one second ${max}`}${(r.worst ?? []).filter((w) => w.n >= 2).map((w) => `\n       ${w.n} at ${w.t} s, ${w.room}, chapter ${w.ch}, after ${w.scare || '-'}`).join('')}`); } }));
  console.log(bad ? bad + ' BAD' : 'ALL GOOD'); process.exit(bad ? 1 : 0);
}
