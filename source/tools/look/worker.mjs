// The one browser. Started by look.mjs inside a turn, serves every waiting request, quits.
//   node worker.mjs --budget <seconds>
import { chromium } from 'playwright-core';
import fs from 'node:fs'; import crypto from 'node:crypto';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { startServer, ROOT } from '../serve.mjs';
import { pngStats } from './png.mjs';

const HERE = path.join(ROOT, 'tools/look'), Q = path.join(HERE, 'queue'), DONE = path.join(HERE, 'done');
const BUDGET = +(process.argv[process.argv.indexOf('--budget') + 1] || 150) * 1000, LINGER = 1500, T0 = Date.now();
const left = () => BUDGET - (Date.now() - T0);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toTimeString().slice(0, 8), ...a);
const readJSON = (f, d = null) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return d; } };
// Windows refuses to rename onto a file somebody is reading at that moment: try again for half a second, then write into the file itself
const writeJSON = (f, v) => {
  fs.writeFileSync(f + '.tmp', JSON.stringify(v, null, 1));
  for (let i = 0; ; i++) try { return fs.renameSync(f + '.tmp', f); } catch (e) { if (!['EPERM', 'EACCES', 'EBUSY'].includes(e.code)) throw e; if (i >= 20) return fs.writeFileSync(f, JSON.stringify(v, null, 1)); Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 25); }
};
const within = (p, ms, what) => { let t; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(new Error(`${what} took longer than ${(ms / 1000).toFixed(0)} s`)), ms); })]).finally(() => clearTimeout(t)); };
const beat = (now) => { try { writeJSON(path.join(HERE, 'worker.json'), { pid: process.pid, started: new Date(T0).toISOString(), now, at: Date.now() }); } catch (e) { log('     sign of life not written:', e.code ?? e.message); } };

// a page that loses the graphics context while loading does so for everybody: its requests wait until a file changes, they don't burn the turn
const BROKEN = path.join(HERE, 'broken.json'), pageOf = (r) => r.page.split('?')[0], stampOf = (r) => Math.max(newest(path.join(ROOT, 'game')), r.page.startsWith('game/') ? 0 : newest(path.dirname(path.join(ROOT, pageOf(r)))));
const held = (r) => { const b = readJSON(BROKEN, {})[pageOf(r)]; return !!b && b.stamp === stampOf(r); };
const setBroken = (r, error) => { const b = readJSON(BROKEN, {}); if (error) b[pageOf(r)] = { stamp: stampOf(r), at: Date.now(), error }; else if (b[pageOf(r)]) delete b[pageOf(r)]; else return; writeJSON(BROKEN, b); };
const edge = (L) => { const i = L.findIndex(([, p]) => p.includes('walk3')); return i < 0 ? 4.5 : i - .5; }; let EDGE = 4.5;
// who goes first is not code: tools/look/first.json, [role, pattern on folder/file name] in order, read again before every picture (MANAGER decides the order)
const ranked = (r) => { const n = (r.out ?? '').split(/[\\/]/), f = n.at(-1); let L = []; try { L = JSON.parse(fs.readFileSync(path.join(HERE, 'first.json'), 'utf8')); } catch {} EDGE = edge(L); const i = L.findIndex(([w, p]) => { const x = new RegExp(p); return r.who === w && (x.test(f) || (!p.startsWith('^') && x.test(n.join('/')))); }); if (i >= 0) { r.first = true; r.rank = i; }
  // the lines above CHECK's rooms ("walk3") always go first, in order (MANAGER). Everybody else: after 15 minutes they stand right behind those, oldest first (long jobs have their own rule)
  if (Date.now() - r.created > 15 * 60000 && (r.rank ?? 40) > edge(L) && !((r.afterTimeout ?? 0) > 100)) { r.first = true; r.rank = edge(L); } return r; };
function waiting() {
  return fs.readdirSync(Q).filter((f) => f.endsWith('.json')).map((f) => readJSON(path.join(Q, f))).filter(Boolean).map(ranked).sort((a, b) => a.created - b.created);
}
// newest change under game/ (and the test page's folder), so a page is reused only while nothing changed
function newest(dir, depth = 0) {
  let m = 0; let list = []; try { list = fs.readdirSync(dir, { withFileTypes: true }); } catch { return 0; }
  for (const e of list) { if (e.name === 'node_modules' || e.name.startsWith('.')) continue; const p = path.join(dir, e.name); if (e.isDirectory()) { if (depth < 5) m = Math.max(m, newest(p, depth + 1)); } else try { m = Math.max(m, fs.statSync(p).mtimeMs); } catch {} }
  return m;
}
// the same page with only another chapter: goto resets the night, no need to load everything again
const baseKey = (r) => (r.play || r.js || r.layers || r.freeze || r.trigger || r.fresh ? null : JSON.stringify([r.page, r.keepSave ?? false, r.bot ?? false]));
// a request with its own script may follow on a loaded page, too: goto resets the night, then its script runs. Never on a page another role's script has touched; --fresh always loads.
const pageKey = (r) => JSON.stringify([r.page, r.keepSave ?? false, r.bot ?? false]);
const canChain = (r) => !!cur && !cur.noChain && !cur.dirty && !cur.crashed && cur.ready === 'ok' && r.chapter != null && !r.fresh && !r.freeze && !r.layers && !!(r.js || r.trigger) && cur.pkey === pageKey(r) && (!cur.soiledBy || cur.soiledBy === r.who);
const sums = new Map(); const lostN = {}; const broken = new Map(); // state -> {stamp, error}: a page that never got ready fails at once until a file changes
const stateKey = (r) => JSON.stringify([r.page, r.chapter ?? null, r.layers ?? null, r.js ?? null, r.freeze ?? null, r.trigger ?? null, r.checkpoint ?? null, r.keepSave ?? false, r.bot ?? false]);

// ---- runs in every page before its own code: ready flags, sound tap, clip recorder
function inPage(keepSave) {
  if (!keepSave) { try { localStorage.clear(); sessionStorage.clear(); } catch {} }
  const L = (window.__look = { frames: 0, taps: [], gpuErrors: [] });
  const raf = () => { L.frames++; requestAnimationFrame(raf); }; requestAnimationFrame(raf);
  const oc = AudioNode.prototype.connect;
  const tap = (ctx) => { let t = L.taps.find((t) => t.ctx === ctx); if (!t) { t = { ctx, out: ctx.createMediaStreamDestination() }; L.taps.push(t); } return t.out; };
  AudioNode.prototype.connect = function (d, ...a) { const r = oc.call(this, d, ...a); try { if (d instanceof AudioDestinationNode && d.context instanceof AudioContext) oc.call(this, tap(d.context), ...a.slice(0, 1)); } catch {} return r; };
  if (window.GPUAdapter) {
    const rd = GPUAdapter.prototype.requestDevice;
    GPUAdapter.prototype.requestDevice = async function (...a) { const dev = await rd.apply(this, a); L.gpu = { vendor: this.info?.vendor, architecture: this.info?.architecture, fallback: !!this.info?.isFallbackAdapter }; dev.lost.then((i) => { if (i.reason !== 'destroyed') console.error('[look] GRAPHICS DEVICE LOST: ' + i.message); }); return dev; };
  }
  const gc = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t, ...a) { const c = gc.call(this, t, ...a); if (c && /^webgl/.test(t) && !this.__look) { this.__look = true; if (!L.gl) { const e = c.getExtension('WEBGL_debug_renderer_info'); L.gl = c.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : c.RENDERER); } this.addEventListener('webglcontextlost', () => { if (this.isConnected) console.error('[look] GRAPHICS CONTEXT LOST'); }); } return c; }; // every canvas that is in the page; one that only asks what the card can do may throw its context away
  L.run = (s) => { let f; try { f = (0, eval)(`(async()=>(${s}\n))`); } catch { f = (0, eval)(`(async()=>{${s}\n})`); } return f(); };
  L.canvas = () => [...document.querySelectorAll('canvas')].sort((a, b) => b.width * b.height - a.width * a.height)[0];
  L.camera = (c) => { const g = window.__game; if (g?.teleport) return g.teleport(c); if (window.__camera) return window.__camera(c); return 'none'; };
  L.record = async (o) => {
    const cv = L.canvas(); if (!cv) throw new Error('there is no canvas in the page to record');
    const st = cv.captureStream(o.fps); let mix = null, actx = L.taps.filter((t) => t.ctx.state !== 'closed').sort((a, b) => (b.ctx.state === 'running') - (a.ctx.state === 'running'))[0];
    if (actx) { mix = actx.out; st.addTrack(mix.stream.getAudioTracks()[0]); }
    const mime = ['video/mp4;codecs=avc1.640033,mp4a.40.2', 'video/mp4;codecs=avc1.640033,opus', 'video/webm;codecs=vp9,opus'].find((m) => MediaRecorder.isTypeSupported(m));
    const mr = new MediaRecorder(st, { mimeType: mime, videoBitsPerSecond: o.mbps * 1e6, audioBitsPerSecond: 192000 }), parts = [];
    mr.ondataavailable = (e) => e.data.size && parts.push(e.data);
    const times = []; let t0 = performance.now(), last = t0, on = true;
    const K = o.move; const step = (now) => { if (!on) return; times.push(now - last); last = now; if (K) { const t = (now - t0) / 1000; let i = 0; while (i < K.length - 2 && t > K[i + 1].t) i++; const a = K[i], b = K[i + 1] ?? a, u0 = b.t > a.t ? Math.min(1, Math.max(0, (t - a.t) / (b.t - a.t))) : 1, u = u0 * u0 * (3 - 2 * u0), m = (p, q) => p + (q - p) * u; let dy = b.yaw - a.yaw; dy -= 360 * Math.round(dy / 360); L.camera({ pos: a.pos.map((p, j) => m(p, b.pos[j])), yaw: a.yaw + dy * u, pitch: m(a.pitch, b.pitch), fov: m(a.fov, b.fov) }); } requestAnimationFrame(step); };
    mr.start(500); t0 = last = performance.now(); requestAnimationFrame(step);
    if (o.trigger) { await new Promise((r) => setTimeout(r, o.lead * 1000)); const g = window.__game; if (!g?.trigger) throw new Error('__game.trigger is missing'); const r = await Promise.race([g.trigger(o.trigger), new Promise((r) => setTimeout(r, 200))]); if (r === false) console.error(`[look] __game.trigger("${o.trigger}") returned false`); }
    if (o.act) (0, eval)(o.act);
    await new Promise((r) => setTimeout(r, Math.max(100, o.seconds * 1000 - (performance.now() - t0)))); on = false;
    const stop = new Promise((r) => (mr.onstop = r)); mr.stop(); await stop; st.getVideoTracks().forEach((t) => t.stop());
    const blob = new Blob(parts, { type: mime }); times.shift(); times.sort((a, b) => a - b);
    const b64 = await new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result.slice(f.result.indexOf('base64,') + 7)); f.readAsDataURL(blob); });
    return { b64, ext: mime.includes('mp4') ? 'mp4' : 'webm', sound: !!mix, frames: times.length, medianMs: +times[times.length >> 1]?.toFixed(2), p95Ms: +times[Math.floor(times.length * .95)]?.toFixed(2), worstMs: +times.at(-1)?.toFixed(1) };
  };
}

async function go(page, r) { await within(page.evaluate(([n, k]) => { if (!window.__game?.goto) throw new Error('__game.goto is missing'); return Promise.resolve(window.__game.goto(n, k)).then(() => 0); }, [/^\d+$/.test(r.chapter) ? +r.chapter : r.chapter, r.checkpoint == null ? undefined : +r.checkpoint]), 30000, `goto(${r.chapter})`); }
let ctx, srv, last = null, cur = null; // cur = {page,key,stamp,log,missing,loadMs}
async function openPage(r) {
  const stamp = Math.max(newest(path.join(ROOT, 'game')), r.page.startsWith('game/') ? 0 : newest(path.dirname(path.join(ROOT, r.page.split('?')[0]))));
  const key = stateKey(r);
  // a page loaded after the request was made is new enough for it, whatever others have saved since
  const current = cur && (cur.stamp === stamp || cur.loadedAt > r.created), fresh = current && !cur.dirty && !cur.crashed && !cur.spent && !r.trigger && !r.fresh;
  if (fresh && cur.key === key) return { ...cur, reused: true };
  if (fresh && !cur.soiledBy && r.chapter != null && baseKey(r) && cur.base === baseKey(r) && cur.ready === 'ok') { await go(cur.page, r); cur.key = key; return { ...cur, reused: true }; }
  if (current && canChain(r)) try {
    await cur.page.evaluate(CLEAN); await go(cur.page, r); cur.key = key; cur.spent = false; cur.soiledBy = r.who; cur.jsResult = undefined; cur.log.length = cur.missing.length = 0; if (r.js) cur.jsResult = await runJs(cur.page, r.js); return { ...cur, reused: true };
  } catch (e) { log('     could not go on with the open page, loading it new:', String(e?.message ?? e).split('\n')[0].slice(0, 160)); }
  const bad = broken.get(key); if (bad && bad.stamp === stamp) throw new Error(`${bad.error} (same page, no file changed since, so I did not wait again)`);
  if (cur) await cur.page.close().catch(() => {});
  cur = null;
  const page = await ctx.newPage(), c = { page, key, stamp, base: baseKey(r), pkey: pageKey(r), soiledBy: r.js || r.trigger || r.freeze || r.layers ? r.who : null, spent: false, loadedAt: Date.now(), log: [], missing: [], loadMs: 0 }; last = c;
  page.on('console', (m) => { const t = m.type(); if (t === 'error' || t === 'warning') { const s = m.text(); if (!/^Failed to load resource/.test(s)) { const u = m.location()?.url; c.log.push(`${t}: ${s.slice(0, 600)}${u && !s.includes('http') ? `  (${u.replace(srv.url, '')}:${(m.location().lineNumber ?? 0) + 1})` : ''}`); } } else if (/^\[?look\b/i.test(m.text())) c.log.push(`note: ${m.text().slice(0, 400)}`); });
  page.on('pageerror', (e) => c.log.push(`EXCEPTION: ${(e.stack || String(e)).replaceAll(srv.url, '').slice(0, 900)}`));
  page.on('requestfailed', (q) => { const w = q.failure()?.errorText; if (!/ERR_ABORTED/.test(w)) c.missing.push(`${q.url().replace(srv.url, '')} (${w})`); });
  page.on('response', (s) => { if (s.status() >= 400) c.missing.push(`${s.url().replace(srv.url, '')} (${s.status()})`); });
  page.on('crash', () => { c.crashed = true; c.log.push('EXCEPTION: the page crashed'); });
  await page.addInitScript(inPage, !!r.keepSave);
  await page.setViewportSize({ width: r.size[0], height: r.size[1] });
  const t = Date.now(); c.openedAt = t; const u = r.page + (r.page.startsWith('game/index.html') ? (r.page.includes('?') ? '&' : '?') + (r.bot ? 'bot=1' : 'look=1') : '');
  const res = await page.goto(`${srv.url}/${u}`, { waitUntil: 'load', timeout: Math.min(45000, Math.max(5000, left())) });
  if (res && res.status() >= 400) throw new Error(`there is no page /${r.page} (${res.status()})`);
  const crowd = waiting().some((q) => q.who !== r.who), patience = crowd ? Math.max(60, r.loadTimeout) : r.loadTimeout; let dead = false;
  const wait = within(page.evaluate(async (max) => {
    const t0 = performance.now(), sec = () => (performance.now() - t0) / 1000;
    for (;;) {
      const g = window.__game, w = window.__ready;
      const p = g?.ready ?? w;
      if (p !== undefined) { if (p && typeof p.then === 'function') { const v = await Promise.race([p.then(() => 'ok', (e) => 'failed: ' + (e?.message ?? e)), new Promise((r) => setTimeout(() => r('late'), max - sec() * 1000))]); return v; } if (p === true) return 'ok'; }
      else if (sec() > (g ? 6 : 3)) return 'no flag';
      if (sec() * 1000 > max) return 'late'; await new Promise((r) => setTimeout(r, 40));
    }
  }, patience * 1000), patience * 1000 + 4000, 'waiting for the page to be ready'); wait.catch(() => {});
  // an exception or a missing module and still not ready 6 s later: it will never be
  const doomed = (async () => { let since = 0; while (!dead) { await sleep(200); if (!since && (c.crashed || c.log.some((l) => l.startsWith('EXCEPTION')) || c.missing.some((m) => /\.m?js\b/.test(m)))) since = Date.now(); if (since && Date.now() - since > 6000) return 'late'; } })();
  try { c.ready = await Promise.race([wait, doomed]); } finally { dead = true; }
  if (c.ready === 'late' && !(await page.evaluate(() => !!window.__game?.goto || !!window.__camera).catch(() => false))) { const error = `the page never got ready (${c.log.find((l) => l.startsWith('EXCEPTION'))?.slice(0, 200) ?? c.missing[0] ?? 'no error in the console'})`; broken.set(key, { stamp, error }); cur = c; throw new Error(error); }
  c.loadMs = Date.now() - t; c.readyAt = Date.now(); cur = c;
  await page.evaluate(() => { window.__look.kids = new Set(document.body.children); });
  if (r.chapter != null) await go(page, r);
  if (r.layers) await page.evaluate((l) => { if (!window.__game?.setLayer) throw new Error('__game.setLayer is missing'); for (const [k, v] of Object.entries(l)) window.__game.setLayer(k, v); }, r.layers);
  if (r.freeze) await page.evaluate(() => window.__game?.freeze?.(true));
  if (r.freeze || r.layers) c.noChain = true;
  if (r.js) c.jsResult = await runJs(page, r.js);
  return c;
}
// everything the last script laid over the page (a strip is a box above the game), and the driver's robot
const CLEAN = () => { const k = window.__look.kids; if (!k) throw new Error('nothing known about this page'); for (const e of [...document.body.children]) if (!k.has(e) && !/^(SCRIPT|STYLE|LINK)$/.test(e.tagName)) e.remove(); const g = window.__game?.ctx; try { g?.input?.robot?.(null); if (g?.player) { g.player.cameraFree = false; g.player.fovLocked = false; } } catch {} };
const runJs = (page, js) => within(page.evaluate(async (s) => { const v = await window.__look.run(s); try { return JSON.parse(JSON.stringify(v ?? null)); } catch { return String(v); } }, js), 60000, '--js');

// real keys and a real mouse, like a player's: r.play = [{press:'Escape'},{hold:'KeyW',s:2},{turn:[30,-5],s:1},{click:[.5,.5]},{text:'Settings'},{wait:1},{until:'js',max:20},{js:'...'},{shot:'review/CHECK/x.png'}]
async function play(page, steps, res = []) {
  const v = page.viewportSize(); let mx = v.width / 2, my = v.height / 2; const t0 = Date.now();
  for (const k of steps) { const at = +((Date.now() - t0) / 1000).toFixed(1);
    if (k.press) { const dl = k.download ? page.waitForEvent('download', { timeout: 25000 }).catch((e) => ({ fail: String(e).slice(0, 200) })) : null; await page.keyboard.press(k.press, { delay: 70 }); if (dl) { const d = await dl; if (d.fail) res.push({ at, download: false, why: d.fail }); else { const f = path.resolve(ROOT, k.download, d.suggestedFilename()); fs.mkdirSync(path.dirname(f), { recursive: true }); await d.saveAs(f); res.push({ at, download: f, bytes: fs.statSync(f).size }); } } } else if (k.hold) { await page.keyboard.down(k.hold); await sleep((k.s ?? 1) * 1000); await page.keyboard.up(k.hold); }
    else if (k.down) await page.keyboard.down(k.down); else if (k.up) await page.keyboard.up(k.up);
    // the game ignores jumps over 500 px, so the pointer can go back to the left in one jump without turning the head
    else if (k.turn) { const n = Math.max(2, Math.round((k.s ?? .6) * 60)), px = k.turn[0] / 57.3 / .0021 / n, py = -k.turn[1] / 57.3 / .0021 / n; for (let i = 0; i < n; i++) { if (mx + px > v.width - 5 || mx + px < 5) { mx = px > 0 ? 5 : v.width - 5; await page.mouse.move(mx, my); } if (my + py > v.height - 5 || my + py < 5) { my = py > 0 ? 5 : v.height - 5; await page.mouse.move(mx, my); } mx += px; my += py; await page.mouse.move(mx, my); await sleep(14); } }
    else if (k.click) { mx = k.click[0] * v.width; my = k.click[1] * v.height; await page.mouse.move(mx, my); await page.mouse.down(); await sleep(60); await page.mouse.up(); } else if (k.mouse) { mx = k.mouse[0] * v.width; my = k.mouse[1] * v.height; await page.mouse.move(mx, my); }
    else if (k.text) { const e = page.locator('#ui').getByText(k.text, { exact: !k.part }).locator('visible=true').first(); const b = await e.boundingBox({ timeout: 4000 }).catch(() => null); if (b) { mx = b.x + Math.min(b.width / 2, 40); my = b.y + b.height / 2; await page.mouse.move(mx, my); await sleep(120); await page.mouse.down(); await sleep(50); await page.mouse.up(); } res.push({ at, text: k.text, found: !!b }); }
    if (k.wait) await sleep(k.wait * 1000);
    if (k.until) { const end = Date.now() + (k.max ?? 20) * 1000; let ok = false; while (!ok && Date.now() < end) { ok = await page.evaluate((s) => { try { return !!(0, eval)(s); } catch { return false; } }, k.until); if (!ok) await sleep(100); } res.push({ at, until: k.until.slice(0, 60), ok, took: +((Date.now() - t0) / 1000 - at).toFixed(1) }); }
    if (k.js) res.push({ at, js: await runJs(page, k.js).catch((e) => String(e).slice(0, 300)) });
    if (k.shot) { const f = path.resolve(ROOT, k.shot); if (!f.toLowerCase().startsWith(ROOT.toLowerCase() + path.sep)) throw new Error('shot must stay inside the project'); fs.mkdirSync(path.dirname(f), { recursive: true }); const a = Date.now(); const bad = await page.screenshot({ type: 'png', path: f, timeout: 12000 }).then(() => null, (e) => String(e.message ?? e).split('\n')[0]); res.push({ at, shot: k.shot, ms: Date.now() - a, ...(bad ? { failed: bad } : {}) }); if (bad) log('play: no picture', k.shot, bad); }
  }
  return res;
}

async function serve(r) {
  const out = r.out, t = Date.now(), ans = { id: r.id, ok: false, out, warnings: [] };
  fs.mkdirSync(path.dirname(out), { recursive: true }); try { fs.rmSync(out, { force: true }); } catch {}
  let c = null; last = null;
  try {
    // a test room that is already live (its zt_ files are gone) needs no page to say so
    if (r.js?.includes('zt_')) { const l = /of\s*(\[[^\]]*\])/.exec(r.js)?.[1]; let rooms = []; try { rooms = JSON.parse(l); } catch {} const gone = rooms.filter((x) => !fs.existsSync(path.join(ROOT, 'game/assets/rooms', `zt_${x}.json`))); if (gone.length) throw new Error(`the test files of ${gone.join(', ')} are gone, that room is live already: ask again without them`); }
    c = await openPage(r); const { page } = c;
    if (r.size) await page.setViewportSize({ width: r.size[0], height: r.size[1] });
    if (c.ready === 'no flag') ans.warnings.push('the page sets neither __game.ready nor window.__ready; I waited 3 s and took what was there');
    // late at the start does not mean late for ever: look again before every picture (a busy machine needs longer)
    if (c.ready === 'late') c.ready = await within(page.evaluate(async (ms) => { const p = window.__game?.ready ?? window.__ready; if (p === true) return 'ok'; if (!p || typeof p.then !== 'function') return 'late'; return Promise.race([p.then(() => 'ok', (e) => 'failed: ' + (e?.message ?? e)), new Promise((r) => setTimeout(() => r('late'), ms))]); }, Math.min(15000, Math.max(1000, left() - 20000))), 20000, 'ready').catch(() => 'late');
    if (c.ready !== 'ok' && c.ready !== 'no flag') ans.warnings.push(c.ready === 'late' ? `the page was NOT READY ${Math.round((Date.now() - c.openedAt) / 1000)} s after opening; the picture shows whatever was there` : `the page's ready promise ${c.ready}`);
    await page.evaluate((h) => { let s = document.getElementById('__lookcss'); if (!s) { s = document.createElement('style'); s.id = '__lookcss'; document.head.append(s); } s.textContent = h ? '' : '#ui,[data-ui]{visibility:hidden!important}'; }, !!r.ui);
    if (r.cam) { const v = await within(page.evaluate(async (k) => { const v = await window.__look.camera(k); return v === 'none' ? 'none' : v === false ? 'refused' : 'ok'; }, r.cam), 15000, 'teleport'); if (v !== 'ok') ans.warnings.push(v === 'none' ? 'THE CAMERA WAS NOT SET: the page has neither __game.teleport nor window.__camera' : 'THE CAMERA WAS NOT SET: teleport returned false'); }
    if (r.spot) await within(page.evaluate((s) => window.__game.teleport(s), r.spot), 15000, 'teleport to the spot');
    const settle = await within(page.evaluate(async (w) => { const f0 = window.__look.frames; let s = 'none'; if (window.__game?.settle) s = await Promise.race([Promise.resolve(window.__game.settle()).then(() => 'ok'), new Promise((r) => setTimeout(() => r('late'), 25000))]); const t0 = performance.now(); while (window.__look.frames - f0 < 4 && performance.now() - t0 < 4000) await new Promise((r) => setTimeout(r, 8)); if (w) await new Promise((r) => setTimeout(r, w * 1000)); return { s, frames: window.__look.frames - f0 }; }, r.wait), 32000 + r.wait * 1000, 'settling');
    if (settle.s === 'late') ans.warnings.push('__game.settle() did not come back within 25 s; loading may be unfinished'); if (!settle.frames) ans.warnings.push('the page draws NO frames (its loop stands still)');
    if (r.kind === 'clip') {
      const o = await within(page.evaluate((o) => window.__look.record(o), { seconds: r.seconds, fps: 60, mbps: r.mbps, move: r.move, trigger: r.trigger, lead: r.lead, act: r.act }), r.seconds * 1000 + 25000, 'recording');
      if (cur) { cur.spent = true; cur.soiledBy = r.who; }
      const raw = out.replace(/\.\w+$/, '') + '.raw.' + o.ext; fs.writeFileSync(raw, Buffer.from(o.b64, 'base64')); delete o.b64;
      const ff = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', raw, '-c', 'copy', '-movflags', '+faststart', out], { encoding: 'utf8', windowsHide: true });
      if (ff.status) throw new Error('ffmpeg could not write the clip: ' + ff.stderr.slice(0, 300)); fs.rmSync(raw, { force: true });
      ans.clip = o; if (!o.sound) ans.warnings.push('the clip has NO SOUND: the page has no AudioContext connected to its destination yet'); if (o.medianMs > 20) ans.warnings.push(`slow: median frame ${o.medianMs} ms`);
    } else if (r.kind === 'still') {
      if (r.trigger) { await page.evaluate((t) => { if (!window.__game?.trigger) throw new Error('__game.trigger is missing'); window.__game.trigger(t); }, r.trigger); if (r.lead) await sleep(r.lead * 1000); cur.spent = true; cur.soiledBy = r.who; }
      const png = await within(page.screenshot({ type: 'png' }), 30000, 'the screenshot'), sum = crypto.createHash('md5').update(png).digest('hex'), twin = sums.get(sum);
      if (twin && twin.key !== stateKey(r) + JSON.stringify([r.cam, r.spot])) { if (c.reused && !r.fresh) { log('     the same picture as', path.basename(twin.out), 'on a shared page, taking it again on a new one:', path.basename(out)); writeJSON(path.join(Q, r.id + '.json'), { ...r, fresh: true }); if (cur) cur.dirty = true; return; } ans.warnings.push(`EXACTLY the same picture as ${path.basename(twin.out)}: something may be wrong`); }
      sums.set(sum, { key: stateKey(r) + JSON.stringify([r.cam, r.spot]), out }); fs.writeFileSync(out, png); ans.image = pngStats(png);
      if (ans.image.std < 1.2) { ans.blank = true; throw new Error(`the picture is BLANK (one flat colour, brightness ${ans.image.mean} of 255). It was written anyway`); }
      if (ans.image.p95 < 12) ans.warnings.push(`the picture is almost black (95% of it is darker than ${ans.image.p95} of 255)`);
    }
    if (r.play) { if (cur) { cur.dirty = true; } ans.play = []; await within(play(page, r.play, ans.play), (r.afterTimeout ?? 60) * 1000, 'play'); if (r.kind === 'still') fs.writeFileSync(out, await page.screenshot({ type: 'png' })); }
    // a script after the picture that loads code or switches things leaves its traces (torch, quality): the next one gets a new page
    if (r.after && cur && /import\(|torch|trigger|quality|\.set\w*\(|goto/i.test(r.after)) { cur.spent = true; cur.soiledBy = r.who; }
    if (r.after) ans.after = await within(page.evaluate(async (s) => { const v = await window.__look.run(s); try { return JSON.parse(JSON.stringify(v ?? null)); } catch { return String(v); } }, r.after), (r.afterTimeout ?? 60) * 1000, '--after');
    ans.info = await page.evaluate(() => { try { const i = window.__game?.info?.() ?? window.__info?.(); return i ? JSON.parse(JSON.stringify(i)) : null; } catch (e) { return { error: String(e) }; } });
    const { g, gl } = await page.evaluate(() => ({ g: window.__look.gpu ?? null, gl: window.__look.gl ?? null }));
    ans.gpu = [g && `${g.vendor} ${g.architecture}${g.fallback ? ' SOFTWARE' : ''}, WebGPU`, gl && `${/(RTX \d+|Radeon[^,(]*|SwiftShader|Basic Render)/.exec(gl)?.[0] ?? gl}, WebGL2`].filter(Boolean).join(' + ') || 'the page opened neither WebGPU nor WebGL';
    if ((g && (g.fallback || g.vendor !== 'nvidia')) || (gl && !/NVIDIA/i.test(gl))) ans.warnings.push(`WRONG GRAPHICS CARD: ${ans.gpu}`);
    if (c.log.some((l) => l.includes('CONTEXT LOST'))) { broken.set(stateKey(r), { stamp: c.stamp, error: 'THE PAGE LOST THE GRAPHICS CONTEXT (often a shader that does not compile, see console)' }); throw new Error('THE PAGE LOST THE GRAPHICS CONTEXT (often a shader that does not compile, see console)'); }
    ans.ok = true;
  } catch (e) {
    ans.error = String(e?.message ?? e).split('\n').slice(0, 6).join('\n'); if (!ans.blank) try { fs.rmSync(out, { force: true }); } catch {}
    if (cur) cur.dirty = true; else if (c) await c.page.close().catch(() => {});
  }
  const src = c ?? last ?? cur; if (src) { ans.reused = !!src.reused; ans.loadMs = src.loadMs; ans.js = src.jsResult; ans.console = [...new Set(src.log)]; ans.missing = [...new Set(src.missing)]; }
  const lost = src?.log.some((l) => l.includes('CONTEXT LOST')) || /context was destroyed/.test(ans.error ?? '');
  if (lost && !ans.ok) { const why = [...src?.log ?? []].filter((l) => !/CONTEXT LOST/.test(l)).slice(0, 2).join(' ').slice(0, 400); ans.error = `THE PAGE LOST THE GRAPHICS CONTEXT while loading. ${why || ans.error}`; lostN[pageOf(r)] = (lostN[pageOf(r)] ?? 0) + 1; if (lostN[pageOf(r)] >= 2) { setBroken(r, ans.error); log('HOLDING all requests for', pageOf(r)); } } else if (ans.ok) { lostN[pageOf(r)] = 0; setBroken(r, null); }
  ans.ms = Date.now() - t; ans.waitedMs = t - r.created; writeJSON(path.join(DONE, r.id + '.json'), ans); try { fs.rmSync(path.join(Q, r.id + '.json')); } catch {}
  log(ans.ok ? 'ok  ' : 'FAIL', r.who, r.kind, path.relative(ROOT, out), ans.ms + 'ms', ans.error ?? '');
}

async function main() {
  if (!waiting().some((r) => !held(r))) { log(waiting().length ? 'every waiting request is for a page that is broken; nothing changed since' : 'nothing to do'); await sleep(1000); return; }
  beat('starting the browser');
  srv = await startServer({ port: 8190 }).catch(() => startServer({ port: 0 }));
  ctx = await chromium.launchPersistentContext(path.join(ROOT, 'tmp/look-profile'), { channel: 'msedge', headless: true, viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, args: ['--force_high_performance_gpu', '--ignore-gpu-blocklist', '--disable-domain-blocking-for-3d-apis', '--disable-gpu-process-crash-limit', '--autoplay-policy=no-user-gesture-required', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--hide-scrollbars', '--mute-audio', '--no-first-run'] });
  log(`browser up after ${Date.now() - T0} ms, budget ${BUDGET / 1000} s`);
  const need = (r) => (r.kind === 'clip' ? r.seconds * 1000 + 12000 : 8000) + (r.wait ?? 0) * 1000 + (r.afterTimeout ? (r.afterTimeout - 35) * 1000 : 0) + (r.js ? Math.min(50, +(/"?max"?\s*:\s*(\d+)/.exec(r.js)?.[1] ?? 0)) * 1000 : 0) + ((r.tries ?? 0) ? 20000 : 0); // a strip may play as long as its max says; what was cut off once gets more room
  let idle = Date.now(), n = 0, longs = 0; const served = {};
  while (left() > 5000) {
    const w = waiting().filter((r) => !held(r));
    if (!w.length) { if (Date.now() - idle > LINGER) break; await sleep(120); continue; }
    // stay on the open page while requests for it wait, otherwise the oldest first; what no longer fits stays for the next turn
    const fits = w.filter((r) => need(r) < left() || (!n && need(r) < BUDGET + 20000)); if (!fits.length) break;
    // short requests go first. While others wait, one long job (robot, long clip) a turn, at the end of it, once it has waited 5 minutes. GAME's proof counts as short.
    const long = (r) => need(r) > 24000 && r.who !== 'GAME' && !r.first, quick = fits.filter((r) => !long(r)), old5 = longs < 1 && fits.find((r) => long(r) && Date.now() - r.created > 300000), late = old5 && !quick.some((r) => r.first && (r.rank ?? 40) < EDGE) && (left() - need(old5) < 25000 || Date.now() - old5.created > 900000) ? old5 : null;   // after 15 minutes as soon as it fits: the 25 s window at the end was jumped over by slow pictures
    const pool = late ? [late] : quick.length ? quick : fits;
    // everybody gets a turn: each picture somebody already got counts as 5 s of age. Then the whole group for the open page.
    // MANAGER 22:13: first GAME's proof of the real start and story, then the scare clips, then everybody else
    // while the finals are baked: LIGHT's looks right after that, a final room waits for them before it goes live
    const boost = (r) => (r.first ? 1e9 * (50 - (r.rank ?? 40)) : r.who === 'GAME' ? 900000 : r.who === 'LIGHT' ? 800000 : r.who === 'SCARES' && r.kind === 'clip' ? 400000 : 0), age = (r) => r.created - boost(r) + 5000 * (served[r.who] ?? 0), old = [...pool].sort((a, b) => age(a) - age(b))[0], can = (r) => (!r.trigger && !cur.spent && stateKey(r) === cur.key) || (!r.trigger && (r.chapter != null && baseKey(r) && baseKey(r) === cur.base && !cur.soiledBy) || canChain(r));
    // requests marked first break into every chain; a chain of one role ends after 40 s while somebody else waits
    const chainOver = !!cur?.soiledBy && !old.first && Date.now() - (cur.readyAt ?? cur.loadedAt) > 40000 && pool.some((r) => r.who !== cur.soiledBy);
    const pick = old.first ? pool.filter((r) => r.first && (r.rank ?? 40) === (old.rank ?? 40)) : pool;
    const same = cur && !cur.dirty && !chainOver && Date.now() - (cur.readyAt ?? cur.loadedAt) < 70000 ? (cur.spent ? null : pick.find((r) => !r.trigger && stateKey(r) === cur.key)) ?? pick.find(can) : null, r = same ?? old;
    r.tries = (r.tries ?? 0) + 1; if (r.tries > 3) { writeJSON(path.join(DONE, r.id + '.json'), { id: r.id, ok: false, out: r.out, warnings: [], error: 'the browser died three times on this request' }); fs.rmSync(path.join(Q, r.id + '.json'), { force: true }); continue; }
    writeJSON(path.join(Q, r.id + '.json'), r); beat(`${r.who}: ${path.basename(r.out)}`);
    if (long(r)) longs++; await serve(r); n++; served[r.who] = (served[r.who] ?? 0) + 1; idle = Date.now();
  }
  log(`served ${n} in ${((Date.now() - T0) / 1000).toFixed(1)} s, ${waiting().length} left for the next turn`);
}
const hard = setTimeout(() => { log('hard stop: over budget'); process.exit(1); }, BUDGET + 22000); hard.unref();
try { await main(); } catch (e) { log('WORKER FAILED', e?.stack ?? e); writeJSON(path.join(HERE, 'worker-error.json'), { at: Date.now(), error: String(e?.message ?? e).slice(0, 600) }); process.exitCode = 1; }
await Promise.race([ctx?.close().catch(() => {}), sleep(5000)]); srv?.server.close(); try { fs.rmSync(path.join(HERE, 'worker.json')); } catch {}
process.exit();
