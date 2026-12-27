#!/usr/bin/env node
// Pictures of the game for everybody. One browser takes all waiting requests in one turn on the graphics card.
// How-to: tools/README.md   Quick:  node tools/look.mjs --as DOWN --room kitchen --from door
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { ROOT } from './serve.mjs'; import { cardStatus } from './look/shared.mjs';
import { resolveCamera } from './look/views.mjs';

const HERE = path.join(ROOT, 'tools/look'), Q = path.join(HERE, 'queue'), DONE = path.join(HERE, 'done'), KEPT = path.join(HERE, 'kept');
for (const d of [Q, DONE, KEPT]) fs.mkdirSync(d, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const readJSON = (f, d = null) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return d; } };
const alive = (pid) => { if (!pid) return false; try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };
const FLAGS = new Set(['ui', 'freeze', 'fresh', 'keepSave', 'json', 'nowait', 'gl', 'help', 'bot']);
const KNOWN = new Set([...FLAGS, 'as', 'room', 'from', 'to', 'near', 'dist', 'at', 'yaw', 'pitch', 'fov', 'chapter', 'layers', 'trigger', 'lead', 'wait', 'size', 'out', 'clip', 'move', 'mbps', 'page', 'query', 'js', 'after', 'act', 'loadTimeout', 'batch', 'resume', 'name', 'strip', 'spot', 'checkpoint', 'afterTimeout', 'play', 'first']);

function parse(argv) { const o = {}; for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (!a.startsWith('--')) throw new Error(`I don't understand "${a}"`); let [k, v] = a.slice(2).split(/=(.*)/s); k = k.replace(/-(\w)/g, (_, c) => c.toUpperCase()); if (!KNOWN.has(k)) throw new Error(`unknown option --${k}. See tools/README.md`); o[k] = v ?? (FLAGS.has(k) ? true : argv[++i]); if (o[k] === undefined) throw new Error(`--${k} needs a value`); } return o; }

function request(o, i) {
  const who = (o.as ?? process.env.ROLE ?? 'someone').toUpperCase(), kind = o.clip ? 'clip' : 'still';
  let page = (o.page ?? 'game/index.html').replaceAll('\\', '/').replace(/^\/+/, ''); if (o.gl) o.query = [o.query, 'gl=1'].filter(Boolean).join('&'); if (o.query) page += (page.includes('?') ? '&' : '?') + o.query;
  const cam = resolveCamera(o); let move = null;
  if (o.move) { // "x,y,z,yaw,pitch; ..."  even times, or "t:x,y,z,yaw,pitch"
    const k = o.move.split(';').map((s) => s.trim()).filter(Boolean).map((s) => { const m = /^([\d.]+):(.*)$/.exec(s), a = (m ? m[2] : s).split(',').map(Number); if (a.length < 4 || a.some((v) => !Number.isFinite(v))) throw new Error(`--move point "${s}" must be x,y,z,yaw[,pitch[,fov]]`); return { t: m ? +m[1] : null, pos: a.slice(0, 3), yaw: a[3], pitch: a[4] ?? 0, fov: a[5] ?? +(o.fov ?? 58) }; });
    k.forEach((p, j) => (p.t ??= (j / Math.max(1, k.length - 1)) * +o.clip)); move = k;
  }
  const size = o.size ? (String(o.size).match(/\d+/g) ?? []).map(Number) : kind === 'clip' ? [1280, 720] : [1920, 1080]; if (size.length !== 2) throw new Error('--size wants 1920x1080');
  let layers = null; if (o.layers) { layers = typeof o.layers === 'object' ? o.layers : Object.fromEntries(o.layers.split(',').map((s) => { const [k, v] = s.split('='); return [k.trim(), v == null ? 1 : +v]; })); }
  const label = o.name ?? [cam?.room ?? path.basename(page).replace(/\W+/g, '-'), o.from && String(o.from).replace(/\W+/g, '-'), o.near && 'near-' + String(o.near).replace(/\W+/g, '-'), o.to && 'to-' + String(o.to).replace(/\W+/g, '-'), o.spot, o.chapter != null && 'ch' + o.chapter, o.trigger].filter(Boolean).join('_');
  const stamp = new Date().toTimeString().slice(0, 8).replaceAll(':', ''); const out = path.resolve(ROOT, o.out ?? `review/${who}/${stamp}${i ? '-' + i : ''}_${label}.${kind === 'clip' ? 'mp4' : 'png'}`);
  if (!out.toLowerCase().startsWith(ROOT.toLowerCase() + path.sep)) throw new Error('--out must stay inside the project folder');
  return { id: `${Date.now()}-${process.pid}-${i}`, who, created: Date.now(), kind, page, size, cam, move, chapter: o.chapter ?? null, checkpoint: o.checkpoint ?? null, spot: o.spot ?? null, layers, trigger: o.trigger ?? null, lead: +(o.lead ?? (kind === 'clip' ? 1 : 0)), wait: +(o.wait ?? 0), freeze: !!o.freeze, fresh: !!o.fresh, keepSave: !!o.keepSave, ui: !!o.ui, bot: !!o.bot, afterTimeout: o.afterTimeout ? +o.afterTimeout : null, js: o.js ?? null, after: o.after ?? null, first: who === 'CHECK' && !!o.first, play: o.play ?? null, act: o.act ?? null, seconds: kind === 'clip' ? Math.min(60, +o.clip) : 0, mbps: +(o.mbps ?? 14), loadTimeout: +(o.loadTimeout ?? 45), strip: +(o.strip ?? 12), out };
}

// ---- keep one browser turn alive while requests wait
function ensureServer() {
  const S = path.join(HERE, 'server.json'), L = path.join(HERE, 'server.lock'); if (alive(readJSON(S)?.pid)) return;
  try { fs.mkdirSync(L); } catch { try { if (Date.now() - fs.statSync(L).mtimeMs > 8000) fs.rmdirSync(L); } catch {} return; }
  try {
    if (alive(readJSON(S)?.pid)) return;
    const lanes = readJSON(path.join(ROOT, 'tools/lanes.json')); if (!lanes?.look) throw new Error('tools/lanes.json has no "look" lane'); const max = Math.min(+lanes.maxTurnMinutes || 3, 10);
    const lg = path.join(HERE, 'server.log'); try { if (fs.statSync(lg).size > 2e6) fs.rmSync(lg); } catch {} const fd = fs.openSync(lg, 'a');
    const p = spawn(process.execPath, [path.join(ROOT, 'tools/card.mjs'), '--name', lanes.look, '--max-minutes', String(max), '--', 'node', path.join(HERE, 'worker.mjs').replaceAll('\\', '/'), '--budget', String(Math.round(max * 60 - 30))], { cwd: ROOT, detached: true, stdio: ['ignore', fd, fd], windowsHide: true });
    p.unref(); fs.closeSync(fd); fs.writeFileSync(S, JSON.stringify({ pid: p.pid, lane: lanes.look, started: Date.now() }));
  } finally { try { fs.rmdirSync(L); } catch {} }
}
function queueLine(ids) {
  const mine = Math.min(...ids.map((i) => +i.split('-')[0])), before = fs.readdirSync(Q).filter((f) => f.endsWith('.json') && +f.split('-')[0] < mine).length, w = readJSON(path.join(HERE, 'worker.json'));
  if (w && alive(w.pid)) return `browser is working (${w.now}), ${before} request(s) before yours`;
  const bk = Object.entries(readJSON(path.join(HERE, 'broken.json'), {}) ?? {}).find(([p]) => ids.some((i) => readJSON(path.join(Q, i + '.json'))?.page?.split('?')[0] === p)); if (bk) return `${bk[0]} CAN'T BE DRAWN since ${new Date(bk[1].at).toTimeString().slice(0, 5)} (${bk[1].error.slice(0, 260)}). Your request waits and runs as soon as a file under game/ changes`;
  const st = cardStatus(); const run = st.split('\n').filter((l) => /RUN/.test(l)).map((l) => l.replace(/\s+/g, ' ').trim().slice(0, 70)).join(' | '), paused = /PAUSED.*/.exec(st)?.[0]; return `waiting for our turn on the graphics card${paused ? ' (' + paused + ')' : ''}; running now: ${run || 'nothing'}; ${before} request(s) before yours`;
}

function strip(r, a) { // clips: a sheet of frames and the loudness over time, so that you can judge without playing it
  const base = r.out.replace(/\.\w+$/, ''), n = Math.max(2, r.strip), sheet = base + '.frames.png', cols = Math.min(4, n); let s = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', r.out, '-vf', `fps=${n}/${r.seconds},scale=640:-2,tile=${cols}x${Math.ceil(n / cols)}:padding=4`, '-frames:v', '1', sheet], { encoding: 'utf8', windowsHide: true }); if (!s.status) a.sheet = sheet;
  if (a.clip?.sound) { s = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', r.out, '-vn', '-af', 'aresample=48000,asetnsamples=n=24000,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-', '-f', 'null', '-'], { encoding: 'utf8', windowsHide: true }); const v = [...(s.stdout ?? '').matchAll(/RMS_level=(\S+)/g)].map((m) => (m[1] === '-inf' ? -99 : Math.round(+m[1]))); a.loudness = v; }
}
function report(r, a) {
  const p = (s) => s.replaceAll('\\', '/'); const lines = [];
  lines.push(`${a.ok ? 'OK    ' : 'FAILED'} ${p(a.out)}${!a.ok && !a.blank ? '   (no picture was written)' : ''}`); if (a.error) lines.push(`  ERROR   ${a.error}`);
  if (r.cam) lines.push(`  camera  ${r.cam.room ?? ''} [${r.cam.pos}] yaw ${r.cam.yaw} pitch ${r.cam.pitch} fov ${r.cam.fov}   ${r.size.join('x')}`);
  if (a.gpu) lines.push(`  card    ${a.gpu}`); if (a.image) lines.push(`  light   mean ${a.image.mean}/255, dark 5% ${a.image.p5}, middle ${a.image.p50}, bright 5% ${a.image.p95}, pure black ${a.image.black}%, burnt out ${a.image.white}%`);
  if (a.clip) lines.push(`  clip    ${r.seconds} s, ${a.clip.frames} frames, median ${a.clip.medianMs} ms, 95% ${a.clip.p95Ms} ms, worst ${a.clip.worstMs} ms, sound: ${a.clip.sound ? 'yes' : 'NO'}`); if (a.sheet) lines.push(`  frames  ${p(a.sheet)}`); if (a.loudness) lines.push(`  loudness every 0.5 s (dB RMS): ${a.loudness.join(' ')}`);
  if (a.info) { const i = { ...a.info }; delete i.layers; lines.push(`  info    ${JSON.stringify(i).slice(0, 700)}`); } if (a.js !== undefined && a.js !== null) lines.push(`  js      ${JSON.stringify(a.js).slice(0, 4000)}`); if (a.after !== undefined && a.after !== null) lines.push(`  after   ${JSON.stringify(a.after).slice(0, 4000)}`);
  for (const w of a.warnings ?? []) lines.push(`  WARNING ${w}`); for (const m of (a.missing ?? []).slice(0, 15)) lines.push(`  MISSING ${m}`); if (a.missing?.length > 15) lines.push(`  MISSING … and ${a.missing.length - 15} more`);
  const c = a.console ?? []; for (const m of c.slice(0, 12)) lines.push(`  console ${m}`); if (c.length > 12) lines.push(`  console … and ${c.length - 12} more`); if (!c.length && !(a.missing ?? []).length) lines.push('  console clean');
  if (a.ms) lines.push(`  time    waited ${(a.waitedMs / 1000).toFixed(1)} s, ${a.reused ? 'page was open' : a.loadMs ? `page loaded in ${(a.loadMs / 1000).toFixed(1)} s` : 'page did not load'}, picture ${(a.ms / 1000).toFixed(1)} s`); console.log(lines.join('\n'));
}

// a collected answer stays for three hours, so it can be fetched a second time with --resume
function keep(id, r, a) { try { fs.writeFileSync(path.join(KEPT, id + '.json'), JSON.stringify({ r, a })); for (const n of fs.readdirSync(KEPT)) { const g = path.join(KEPT, n); if (Date.now() - fs.statSync(g).mtimeMs > 3 * 3600e3) fs.rmSync(g, { force: true }); } } catch {} }

async function main() {
  const o = parse(process.argv.slice(2)); if (o.help || process.argv.length < 3) { console.log(fs.readFileSync(path.join(ROOT, 'tools/README.md'), 'utf8')); return 0; }
  let reqs;
  if (o.resume) { reqs = String(o.resume).split(',').map((id) => readJSON(path.join(HERE, 'asked', id + '.json')) ?? readJSON(path.join(KEPT, id + '.json'))?.r ?? (() => { throw new Error(`no request ${id}`); })()); }
  else {
    const list = o.batch ? readJSON(path.resolve(o.batch)) ?? (() => { throw new Error(`cannot read the batch file ${o.batch}`); })() : [{}]; const base = { ...o }; delete base.batch; reqs = list.map((b, i) => { for (const k of Object.keys(b)) if (!KNOWN.has(k)) throw new Error(`unknown key "${k}" in batch entry ${i}`); return request({ ...base, ...b }, i); });
    fs.mkdirSync(path.join(HERE, 'asked'), { recursive: true }); for (const r of reqs) { fs.writeFileSync(path.join(HERE, 'asked', r.id + '.json'), JSON.stringify(r)); fs.writeFileSync(path.join(Q, r.id + '.tmp'), JSON.stringify(r)); fs.renameSync(path.join(Q, r.id + '.tmp'), path.join(Q, r.id + '.json')); }
  }
  const ids = reqs.map((r) => r.id); if (o.nowait) { ensureServer(); console.log('asked. Fetch with: node tools/look.mjs --resume ' + ids.join(',')); return 0; }
  const open = new Map(reqs.map((r) => [r.id, r])); let said = Date.now() - 8000, bad = 0; const t0 = Date.now(), all = [];
  while (open.size) {
    for (const [id, r] of open) { const f = path.join(DONE, id + '.json'), a = readJSON(f) ?? (o.resume ? readJSON(path.join(KEPT, id + '.json'))?.a : null); if (!a) continue; if (a.ok && r.kind === 'clip') strip(r, a); open.delete(id); if (!a.ok) bad++; if (o.json) all.push(a); else report(r, a); keep(id, r, a); for (const g of [f, path.join(HERE, 'asked', id + '.json')]) fs.rmSync(g, { force: true }); }
    if (!open.size) break; ensureServer();
    const we = readJSON(path.join(HERE, 'worker-error.json')); if (we && we.at > t0) { console.log(`[look] the browser could not start: ${we.error}. Trying again.`); fs.rmSync(path.join(HERE, 'worker-error.json'), { force: true }); await sleep(3000); }
    if (Date.now() - said > 20000) { said = Date.now(); console.error(`[look] ${Math.round((Date.now() - t0) / 1000)} s: ${queueLine([...open.keys()])}`); }
    if (Date.now() - t0 > 9.4 * 60000) { console.log(`[look] NOT DONE YET after 9 minutes. The request stays in the queue. Go on waiting with:  node tools/look.mjs --resume ${[...open.keys()].join(',')}`); if (o.json && all.length) console.log(JSON.stringify(all, null, 1)); return 4; }
    await sleep(250);
  }
  if (o.json) console.log(JSON.stringify(all, null, 1)); return bad ? 1 : 0;
}
main().then((c) => process.exit(c), (e) => { console.error('[look] ' + (e?.message ?? e)); process.exit(2); });
