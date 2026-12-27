// CHECK: runs inside the game page (?bot=1). Lets the robot play and measures what the machine does meanwhile.
import { makeRobot } from './player.js';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), raf = () => new Promise((r) => requestAnimationFrame(r));
export async function run(o) {
  const G = window.__game, ctx = G.ctx, t0 = performance.now(), secs = () => (performance.now() - t0) / 1000; const out = { errors: [], frames: [], shots: [] };
  if (o.state) ctx.story.enter(o.state); else if (o.chapter != null) await Promise.race([G.goto(o.chapter, o.checkpoint), sleep(15000)]);
  const bot = makeRobot(ctx, o), R = bot.result, ft = [], perRoom = {}; let last = performance.now(), info = null, lastInfo = 0, startChapter = ctx.story.state.chapter;
  const stopAt = o.until ?? 99; const over = () => R.ended || ctx.story.state.chapter >= stopAt || secs() > o.budget;
  if (o.fast) G.freeze?.(true);
  while (!over()) {
    if (o.fast) { const a = performance.now(); while (performance.now() - a < 24 && !over()) { bot.tick(1 / 60); await G.step(1 / 60); await null; await null; await null; } await raf(); }
    else { bot.tick(1 / 60); await raf(); const n = performance.now(), d = n - last; last = n; if (secs() > 2) { ft.push(d); const r = (perRoom[ctx.player.room ?? '-'] ??= []); r.push(d); if (d > 80 && out.frames.length < 30) out.frames.push({ ms: Math.round(d), t: +ctx.time.now.toFixed(1), room: ctx.player.room, chapter: ctx.story.state.chapter }); } }
    if (performance.now() - lastInfo > 4000) { lastInfo = performance.now(); try { info = G.info(); } catch (e) { out.errors.push('info: ' + e); } }
  }
  const q = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return +s[Math.floor((s.length - 1) * p)].toFixed(1); };
  const S = JSON.parse(JSON.stringify(ctx.story.state)); bot.stop(); if (o.fast) G.freeze?.(false);
  return { ...out, robot: R, state: S, real: +secs().toFixed(1), from: startChapter, frameMs: { n: ft.length, median: q(ft, .5), p95: q(ft, .95), p99: q(ft, .99), worst: q(ft, 1) }, rooms: Object.fromEntries(Object.entries(perRoom).map(([k, v]) => [k, { n: v.length, median: q(v, .5), p95: q(v, .95) }])), info, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null };
}

// into every corner: random reachable points of every room, by foot, all doors open or shut as they are
export async function corners(o) {
  const G = window.__game, ctx = G.ctx, W = ctx.world, PL = ctx.player, t0 = performance.now(); await G.goto(o.chapter ?? 1, 0); for (const d of W.doors.all()) { if (d.b !== 'outside') { W.doors.lock(d.id, false); W.doors.set(d.id, true, { instant: true }); } }
  let s = o.seed ?? 3; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), bad = [], visited = {}; let n = 0; G.freeze?.(true); ctx.nana.setMode?.('off');
  for (const [id, r] of Object.entries(ctx.plan.rooms)) for (let k = 0; k < (o.per ?? 8) && performance.now() - t0 < o.budget * 1000; k++) {
    const x = r.rect[0] + .25 + rnd() * (r.rect[2] - r.rect[0] - .5), y = r.rect[1] + .25 + rnd() * (r.rect[3] - r.rect[1] - .5), to = ctx.P(x, y, r.z), path = W.path(PL.pos, to, { doors: true }); if (!path) continue; let i = 1, still = 0, tt = 0; const lp = PL.pos.clone(); n++;
    while (i < path.length && tt < 45) { const g = path[i], dx = g.x - PL.pos.x, dz = g.z - PL.pos.z, d = Math.hypot(dx, dz); if (d < .24) { i++; continue; } const want = Math.atan2(-dx, -dz), e = Math.atan2(Math.sin(want - PL.yaw), Math.cos(want - PL.yaw)); ctx.input.robot({ forward: Math.abs(e) < .6 ? 1 : 0, yaw: Math.max(-300, Math.min(300, e * 57.3 * 13)), run: true }); await G.step(1 / 60); tt += 1 / 60; const m = Math.hypot(PL.pos.x - lp.x, PL.pos.z - lp.z); lp.copy(PL.pos); still = Math.abs(e) < .6 && m < .003 ? still + 1 / 60 : 0; if (still > 1.5) { bad.push({ room: PL.room, at: ctx.toPlan(PL.pos).map((v) => +v.toFixed(2)), towards: ctx.toPlan(g).map((v) => +v.toFixed(2)), goal: id }); PL.place(g); still = 0; } if (PL.pos.y < -2.7 || PL.pos.y > 3.4) { bad.push({ fell: true, at: ctx.toPlan(PL.pos) }); break; } }
    visited[id] = (visited[id] ?? 0) + (i >= path.length ? 1 : 0); if (tt >= 45) bad.push({ slow: true, goal: id, at: ctx.toPlan(PL.pos).map((v) => +v.toFixed(2)) });
  }
  ctx.input.robot(null); G.freeze?.(false); return { walks: n, visited, bad };
}

// through a doorway in 3 cm steps with the picture frozen: a jump in brightness from one step to the next is a blink
export async function doorways(o) {
  const G = window.__game, ctx = G.ctx, W = ctx.world, c = document.createElement('canvas'), w = (c.width = 48), h = (c.height = 27), g = c.getContext('2d', { willReadFrequently: true }), src = ctx.engine.renderer.domElement, res = []; if (o.chapter != null) await G.goto(o.chapter);
  for (const d of W.doors.all()) if (d.b !== 'outside') { W.doors.lock(d.id, false); W.doors.set(d.id, true, { instant: true }); } await sleep(300); G.freeze?.(true);
  const grab = () => { ctx.engine.render(0); g.drawImage(src, 0, 0, w, h); return g.getImageData(0, 0, w, h).data; };
  const list = [...ctx.plan.doors.filter((d) => d.b !== 'outside' && d.id !== 'basement')];
  for (const d of list) { const r = ctx.plan.rooms[d.a], s = (d.span[0] + d.span[1]) / 2, m = (d.at[0] + d.at[1]) / 2, row = []; let prev = null;
    for (let k = -14; k <= 14; k++) { const q = m + k * .03, pos = d.axis === 'x' ? [q, s, r.z + 1.62] : [s, q, r.z + 1.62]; G.teleport({ pos, yaw: d.axis === 'x' ? 180 : 90, pitch: -4, fov: 70 }); if (!prev) await G.settle?.(); await raf(); const a = grab(); if (prev) { let df = 0, l = 0; for (let i = 0; i < a.length; i += 4) { df += Math.abs(a[i + 1] - prev[i + 1]); l += a[i + 1]; } row.push({ k, d: df / (w * h), l: l / (w * h) }); } prev = a.slice(); }
    const ds = row.map((x) => x.d).sort((a, b) => a - b), med = ds[ds.length >> 1], worst = row.reduce((a, b) => (b.d > a.d ? b : a)); res.push({ door: d.id, usual: +med.toFixed(2), worst: +worst.d.toFixed(2), atCm: worst.k * 3, blink: worst.d > Math.max(3, med * 4) }); }
  G.freeze?.(false); G.release?.(); return res;
}

// the 20-second key in the real game, with the real sound: plays o.budget seconds, then keeps the clip and opens it again as a player would
export async function clipkey(o) {
  const G = window.__game, ctx = G.ctx, t0 = performance.now(); await Promise.race([G.goto(o.chapter ?? 1, 0), sleep(12000)]); try { await ctx.audio.unlock?.(); } catch {} const bot = makeRobot(ctx, { seed: 1 });
  while (performance.now() - t0 < o.budget * 1000) { bot.tick(1 / 60); await raf(); } const C = ctx.ui.clip, state = C.state, seconds = +C.seconds.toFixed(1), mb = +(C.bytes / 1e6).toFixed(1); const a = performance.now(), b = await C.blob(), saveMs = Math.round(performance.now() - a); bot.stop();
  if (!b) return { state, seconds, mb, failed: 'no blob' }; const v = document.createElement('video'); v.muted = true; v.src = URL.createObjectURL(b); const ok = await new Promise((r) => { v.onloadeddata = () => r(true); v.onerror = () => r(v.error?.message ?? 'error'); setTimeout(() => r('late'), 5000); });
  const b64 = await new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result.slice(f.result.indexOf('base64,') + 7)); f.readAsDataURL(b); }); return { state, seconds, mb, saveMs, opens: ok, size: [v.videoWidth, v.videoHeight], length: +v.duration.toFixed(2), b64 };
}

// pause, every setting changed while the night runs, back to the menu, continue, all through the real interface with real key presses. About 12 s.
export async function session(o) {
  const G = window.__game, ctx = G.ctx, S = ctx.settings, t0 = performance.now(), log = [], bad = [], was = JSON.parse(JSON.stringify(S.all())); const key = (code) => { for (const type of ['keydown', 'keyup']) window.dispatchEvent(new KeyboardEvent(type, { code, key: code, bubbles: true })); };
  const secs = () => +((performance.now() - t0) / 1000).toFixed(1), ok = (name, v, more = '') => { log.push(`${v ? 'ok  ' : 'BAD '} ${name} ${more}`); if (!v) bad.push(name + ' ' + more); }, errs = () => ctx.errors.length, frames = async (n) => { const a = []; let l = performance.now(); for (let i = 0; i < n; i++) { await raf(); const m = performance.now(); a.push(m - l); l = m; } a.sort((x, y) => x - y); return { median: +a[a.length >> 1].toFixed(1), worst: Math.round(a.at(-1)) }; };
  await Promise.race([G.goto(o.chapter ?? 2, 1), sleep(12000)]); await sleep(400); const e0 = errs(), bot = makeRobot(ctx, { seed: 1 }); for (let i = 0; i < 90; i++) { bot.tick(1 / 60); await raf(); } bot.stop(); ctx.input.robot(null);
  const before = ctx.time.now, pos = ctx.player.pos.clone(); ctx.game.pause(true); await sleep(500); const held = ctx.time.now; await sleep(400); ok('time stands still in the pause', Math.abs(ctx.time.now - held) < .02, `${(ctx.time.now - held).toFixed(3)} s`); ok('the pause menu is open', !!ctx.ui.open); const m = await frames(10); log.push('     pictures in the pause ' + JSON.stringify(m));
  for (const [k, vs] of [['quality', ['low', 'medium', 'ultra', 'high']], ['resolution', [.5, 1]], ['fov', [50, 75, 58]], ['headSway', [0, 1]], ['reducedFlashing', [true, false]], ['reducedLoudness', [true, false]], ['volume', [0, .8]], ['subtitles', [false, true]], ['invertY', [true, false]]]) for (const v of vs) { const n = errs(); S.set(k, v); const f = await frames(k === 'quality' || k === 'resolution' ? 8 : 3); if (k === 'quality') log.push(`     ${k} ${v}: ${JSON.stringify(f)} canvas ${ctx.engine.renderer.domElement.width}x${ctx.engine.renderer.domElement.height}`); ok(`${k} ${v}`, errs() === n && S.get(k) === v, errs() === n ? '' : ctx.errors.at(-1)); }
  key('Escape'); await sleep(400); if (ctx.game.paused) { log.push('     Escape did not close the pause, closing by hand'); bad.push('Escape does not close the pause menu'); ctx.game.pause(false); await sleep(200); } const t1 = ctx.time.now; await sleep(400); ok('time runs again', ctx.time.now > t1 + .1); ok('he stands where he stood', ctx.player.pos.distanceTo(pos) < .3, ctx.player.pos.distanceTo(pos).toFixed(2) + ' m');
  const ch = ctx.story.state.chapter, sheets = !!ctx.story.state.sheets; ctx.story.save(); const sv = ctx.game.saves(); ok('the night is saved', sv?.chapter === ch, JSON.stringify(sv)?.slice(0, 60)); ctx.game.toMenu(); await sleep(900); ok('main menu', !!ctx.ui.open && !ctx.game.running); ctx.game.resume(); await sleep(900); ok('continue brings the same night back', ctx.story.state.chapter === ch && !!ctx.story.state.sheets === sheets && ctx.game.running && !ctx.ui.open, 'chapter ' + ctx.story.state.chapter);
  const f = await frames(30); log.push('     after continuing ' + JSON.stringify(f)); for (const [k, v] of Object.entries(was)) S.set(k, v); ok('no errors', errs() === e0, ctx.errors.slice(e0, e0 + 4).join(' | ').slice(0, 600)); return { log, bad, seconds: secs(), before };
}

// a whole stretch of the night at real speed. Every picture that took longer than o.over ms (25), with the time, the room, what the machine did in it and what had just happened in the story.
//   work = ms of our own script in that frame. work small and ms large: the graphics card (or another program on it) was late, not the game.
export async function night(o) {
  const G = window.__game, ctx = G.ctx, E = ctx.engine, info = E.renderer?.info, over = o.over ?? 25, ev = [], slow = [], perRoom = {}, ft = [], heap = [], offs = []; let busy = 0, parts = {}, long = [];
  const raf0 = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (f) => raf0((t) => { const a = performance.now(); try { f(t); } finally { busy += performance.now() - a; } });
  const timed = (ob, k, name) => { const f = ob?.[k]; if (typeof f !== 'function') return; try { ob[k] = function (...a) { const t = performance.now(); try { return f.apply(this, a); } finally { parts[name] = (parts[name] ?? 0) + performance.now() - t; } }; if (ob[k] !== f) offs.push(() => { ob[k] = f; }); } catch {} };
  timed(E, 'render', 'render'); for (const n of ['nana', 'scares', 'body', 'cloth', 'hands', 'audio', 'ui', 'world', 'player', 'objects', 'story', 'lights']) timed(ctx[n], 'update', n);
  const emit = ctx.events.emit; ctx.events.emit = function (n, d) { if (n !== 'step' && n !== 'breath') { ev.push({ at: performance.now(), n: [n, d?.id ?? d?.room ?? d?.to ?? '', d?.phase ?? (d?.on != null ? (d.on ? 'on' : 'off') : '')].filter((x) => x !== '').join(' ') }); if (ev.length > 400) ev.splice(0, 200); } return emit.apply(this, arguments); }; offs.push(() => { ctx.events.emit = emit; });
  let po = null; try { po = new PerformanceObserver((l) => { for (const e of l.getEntries()) long.push([e.startTime, e.duration]); }); po.observe({ entryTypes: ['longtask'] }); } catch {}
  await Promise.race([G.goto(o.chapter ?? 0, o.checkpoint ?? 0), new Promise((r) => setTimeout(r, 15000))]); await G.settle?.(); try { await ctx.audio.unlock?.(); } catch {}
  const bot = makeRobot(ctx, { seed: 1, ...o }), R = bot.result, t0 = performance.now(), snap = () => ({ prog: info?.programs?.length ?? 0, tex: info?.memory?.textures ?? 0, geo: info?.memory?.geometries ?? 0, heap: performance.memory?.usedJSHeapSize ?? 0 });
  let last = t0, was = snap(), room = ctx.player.room, stop = null, k = JSON.stringify(ctx.story.state.chapter), minute = 0; busy = 0; parts = {};
  while (!stop) {
    bot.tick(1 / 60); await new Promise((r) => raf0(r)); const n = performance.now(), ms = n - last; last = n; const S = ctx.story.state, sec = (n - t0) / 1000, now = snap(), rm = ctx.player.room ?? '-';
    if (rm !== room) { ev.push({ at: n, n: 'into ' + rm }); room = rm; } ft.push(ms); (perRoom[rm] ??= []).push(ms);
    if (ms > over && slow.length < 600) { const p = Object.entries(parts).filter((x) => x[1] > 3).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([a, b]) => `${a} ${b.toFixed(0)}`).join(', '); slow.push({ s: +sec.toFixed(2), ms: +ms.toFixed(1), work: +busy.toFixed(1), parts: p, ch: S.chapter, room: rm, shaders: now.prog - was.prog, textures: now.tex - was.tex, meshes: now.geo - was.geo, memory: Math.round((now.heap - was.heap) / 1e6), task: Math.round(long.filter((l) => l[0] + l[1] > n - ms - 5).reduce((a, l) => a + l[1], 0)), after: ev.filter((e) => n - e.at < 700).map((e) => `${e.n} (-${((n - e.at) / 1000).toFixed(2)})`).slice(-4).join(', ') }); }
    if (sec > minute * 30) { minute++; heap.push([Math.round(sec), Math.round(now.heap / 1e6), now.tex, now.prog, rm]); } if (long.length > 200) long.splice(0, 150);
    busy = 0; parts = {}; was = now; if (R.ended) stop = 'ending ' + R.ended; else if (S.chapter >= (o.until ?? 99)) stop = 'chapter ' + S.chapter; else if (sec > o.budget) stop = `out of time (objective ${ctx.story.objective?.id}, ${rm})`;
  }
  void k; bot.stop(); po?.disconnect(); offs.forEach((f) => f()); window.requestAnimationFrame = raf0; const q = (a, p) => { if (!a.length) return null; const z = [...a].sort((x, y) => x - y); return +z[Math.floor((z.length - 1) * p)].toFixed(1); };
  return { stop, seconds: Math.round((performance.now() - t0) / 1000), frames: { n: ft.length, median: q(ft, .5), p95: q(ft, .95), p99: q(ft, .99), worst: q(ft, 1), over: ft.filter((x) => x > over).length }, rooms: Object.fromEntries(Object.entries(perRoom).map(([a, v]) => [a, { n: v.length, median: q(v, .5), p99: q(v, .99), over: v.filter((x) => x > over).length }])), slow, heap, chapters: R.chapters, scares: R.scares.filter((x) => x.phase !== 'end').map((x) => `${x.t}:${x.id}`), problems: R.problems, caught: R.caught, walked: Math.round(R.walked), errors: [...new Set(ctx.errors)].slice(0, 20), late: ctx.late, size: [E.renderer?.domElement?.width, E.renderer?.domElement?.height] };
}
