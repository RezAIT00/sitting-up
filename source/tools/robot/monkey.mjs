// CHECK: a player who doesn't do as he is told. The robot plays the night, but every 10 to 35 s something else takes the controls for a while:
// runs off into another room, spins, stands still, presses everything, shuts every door, pauses, goes to the menu and continues. The night must still reach its ending.
//   node tools/robot/monkey.mjs [--seeds 1,2,3,4,5,6] [--end both|sit|show]      plain node, no card, about 40 s
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { fork } from 'node:child_process';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), A = process.argv, arg = (k, d) => (A.includes('--' + k) ? A[A.indexOf('--' + k) + 1] : d), url = (p) => pathToFileURL(path.join(ROOT, p));
async function night({ seed, end }) {
  const mem = new Map(); Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) } });
  const warn = []; console.error = (...a) => warn.push(a.map((x) => x?.stack?.split('\n').slice(0, 3).join(' < ') ?? String(x)).join(' ').slice(0, 400)); console.warn = console.info = () => {};
  const { boot } = await import(url('game/src/game/boot.js').href), { makeRobot } = await import('./player.js'), base = url('game/src/game/boot.js');
  const ctx = await boot({ plan: JSON.parse(fs.readFileSync(path.join(ROOT, 'plan.json'), 'utf8')), flags: { sim: true, saves: true, mute: true, seed, auto: true }, load: (p) => import(new URL(p, base).href), skip: ['engine', 'audio', 'ui', 'cloth', 'hands'] });
  (await import(url('game/src/game/sim/rooms.mjs').href)).addRooms(ctx, ROOT); const W = ctx.world, PL = ctx.player, O = ctx.objects, t0 = Date.now();
  let s = seed * 48271 + 11; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), pick = (l) => l[(rnd() * l.length) | 0], did = [], rooms = Object.keys(ctx.plan.rooms).filter((r) => r !== 'outside');
  const breathe = () => new Promise((r) => setImmediate(r)); let n = 0; const step = async () => { ctx.logic(1 / 60); if (++n % 4 === 0) await breathe(); };
  ctx.game.start(0); let mk = () => makeRobot(ctx, { ending: end, seed, careful: true, message: true }), bot = mk(); const counts = {}, problems = []; let deaths = 0; const keep = () => { problems.push(...bot.result.problems.map((p) => `ch${p.chapter} ${p.kind}: ${p.what} (${p.room} ${p.pos})`)); };
  const acts = {
    async run(t) { let y = 0; while (t > 0) { if (rnd() < .03) y = (rnd() - .5) * 400; ctx.input.robot({ forward: 1, run: true, yaw: y, right: rnd() < .1 ? 1 : 0 }); await step(); t -= 1 / 60; } },
    async away(t) { const id = pick(rooms), r = ctx.plan.rooms[id].rect, goal = ctx.P((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, ctx.plan.rooms[id].z ?? ctx.plan.rooms[id].floor ?? 0), m = {}; did.at(-1).what += ' ' + id; while (t > 0) { ctx.input.robot(ctx.steer(goal, m, { run: true })); await step(); t -= 1 / 60; } },
    async still(t) { while (t > 0) { ctx.input.robot({}); await step(); t -= 1 / 60; } },
    async press(t) { while (t > 0) { const id = O.near, k = Math.floor(t * 6); ctx.input.robot({ use: k % 2 === 0 || (id && t % 3 > 1), light: rnd() < .02, card: rnd() < .02, phone: rnd() < .02, yaw: Math.sin(t * 1.3) * 160, pitch: Math.sin(t * 2.1) * 60, forward: .4 }); await step(); t -= 1 / 60; } },
    async doors() { for (const d of W.doors.all()) if (!d.locked) try { d.goal > .5 ? O.useDoor(d) : 0; } catch (e) { problems.push('closing ' + d.id + ': ' + e.message); } await acts.still(2); },
    async pause() { ctx.game.pause(true); await acts.still(1); ctx.game.pause(false); await acts.still(.3); },
    async menu() { const was = ctx.story.state.chapter; ctx.input.robot({}); ctx.game.toMenu(); await acts.still(1.5); ctx.game.resume(); await acts.still(.5); const now = ctx.story.state.chapter; if (now !== was) problems.push(`menu and continue: chapter ${was} became ${now}`); keep(); bot = mk(); },
  };
  let next = 8 + rnd() * 20, last = '', prog = 0, stop = null; const names = ['run', 'away', 'away', 'still', 'press', 'press', 'doors', 'pause', 'menu'];
  while (!bot.result.ended && !stop) {
    if (ctx.time.now > next && !ctx.story.state.ending) { const what = pick(names); did.push({ t: Math.round(ctx.time.now), ch: ctx.story.state.chapter, task: ctx.story.objective?.id, what }); counts[what] = (counts[what] ?? 0) + 1; await acts[what](4 + rnd() * 10); next = ctx.time.now + 10 + rnd() * 25; }
    bot.tick(1 / 60); await step(); const k = JSON.stringify({ ...ctx.story.state, seconds: 0 }) + ctx.story.objective?.id; if (k !== last) { last = k; prog = ctx.time.now; }
    if (ctx.time.now - prog > 320) stop = `no progress for 320 s: ${ctx.story.objective?.id} ${JSON.stringify(ctx.story.objective?.targets?.map((x) => x.id))}, he is at ${ctx.toPlan(PL.pos).map((v) => v.toFixed(2))} in ${PL.room}, dot on ${O.near}, controlled ${PL.controlled}, nana ${ctx.nana.mode}`; if (Date.now() - t0 > 50000) stop = 'out of real time';
  }
  keep(); return { seed, end, ended: bot.result.ended ?? null, stop, minutes: +(ctx.time.now / 60).toFixed(1), real: Math.round((Date.now() - t0) / 1000), deaths: ctx.story.state.deaths ?? 0, counts, problems: [...new Set(problems)].slice(0, 6), errors: [...new Set([...ctx.errors, ...warn])].filter((e) => !/localstorage-file/.test(e)).slice(0, 5), lastDid: did.slice(-4) };
}
if (process.send) process.once('message', async (m) => { let r; try { r = await night(m); } catch (e) { r = { ...m, crash: e?.stack?.slice(0, 700) ?? String(e) }; } process.send(r, () => process.exit(0)); });
else {
  const seeds = arg('seeds', '1,2,3,4,5,6').split(',').map(Number), ends = arg('end', 'both') === 'both' ? null : arg('end'), jobs = seeds.map((seed) => ({ seed, end: ends ?? (seed % 2 ? 'sit' : 'show') })), res = []; let i = 0, bad = 0;
  const one = (job) => new Promise((ok) => { const c = fork(fileURLToPath(import.meta.url), [], { stdio: ['ignore', 'ignore', 'ignore', 'ipc'], windowsHide: true }); c.once('message', ok); c.on('exit', (code) => ok({ ...job, crash: 'left with code ' + code })); c.send(job); });
  await Promise.all([1, 2, 3].map(async () => { while (i < jobs.length) res.push(await one(jobs[i++])); }));
  for (const r of res.sort((a, b) => a.seed - b.seed)) { const no = !r.ended || r.crash || r.errors?.length; if (no) bad++; console.log(`${no ? 'BAD ' : 'ok  '} seed ${r.seed} ${r.end}: ${r.crash ? 'CRASH ' + r.crash : r.ended ? `ending ${r.ended} after ${r.minutes} min (${r.real} s), died ${r.deaths}x` : r.stop}  ${JSON.stringify(r.counts ?? {})}`); for (const p of r.problems ?? []) console.log('       problem ' + p.slice(0, 260)); for (const e of r.errors ?? []) console.log('       ERROR ' + e.slice(0, 400)); if (no) console.log('       before that: ' + JSON.stringify(r.lastDid)); }
  console.log(bad ? bad + ' nights are BAD' : 'every night reached its ending'); process.exit(bad ? 1 : 0);
}
