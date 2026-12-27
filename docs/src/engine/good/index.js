// ENGINE. Becomes ctx.engine (CONTRACT section 4). three 0.188, WebGL2, own shaders.
// One frame: torch shadow -> light field (probes + bounce) -> reflections -> mirrors -> picture -> camera (exposure, glare, tone curve).
import * as THREE from 'three';
import { makeRooms, standInLight, nearestRoom, roomDistance, MAXL } from './house.js';
import { LightField } from './field.js';
import { Materials } from './material.js';
import { Torch } from './torch.js';
import { Mirrors } from './mirrors.js';
import { Reflections } from './reflect.js';
import { Post } from './post.js';
import { RoomLoader } from './rooms.js';
import { Seen } from './seen.js';
import { Portals } from './portals.js';
import { Proxies } from './proxies.js';
import { Batches, objTable, ranged } from './batch.js';
import { Air } from './air.js';
import { Under } from './under.js';
import { Sky } from './sky.js';
import { blockOf } from './glsl.js';
import { Warm, bytesOf } from './warm.js';
import { move, counted } from './move.js';

const NOCC = 12;                              // spheres that shade the ground under moving figures
// height: never more picture lines than that. taps: soft edge of the torch's shadow. mirror: sharpness of the glasses, far: metres up to which they are live.
// light: largest light map in rooms close by and further away. pictures: largest surface picture. ms: time one picture may take. lite: simpler reflections
export const QUALITY = {
  low: { samples: 2, height: 900, taps: 8, mirror: 0.5, far: 4.5, floor: false, air: 0, light: [2048, 1024], pictures: 1024, ms: 30, lite: 1, vram: 1500 },
  medium: { samples: 4, height: 1200, taps: 12, mirror: 0.8, far: 99, floor: true, air: 1, light: [4096, 2048], pictures: 2048, ms: 14.5, lite: 0, vram: 3000 },
  high: { samples: 4, height: 2160, taps: 20, mirror: 1, far: 99, floor: true, air: 1, light: [4096, 4096], pictures: 4096, ms: 14.5, lite: 0, vram: 4600 },
  ultra: { samples: 8, height: 4320, taps: 32, mirror: 1, far: 99, floor: true, air: 1, light: [4096, 4096], pictures: 4096, ms: 14.5, lite: 0, vram: 8000 },
};
const LEVELS = ['low', 'medium', 'high'];
// a first guess from the name of the card, the first seconds of play correct it
// small: no graphics card of its own (laptop chip, phone, drawn by the processor). Those start on low, and the menu may say so: engine.small
export const small = (n) => /swiftshader|llvmpipe|softpipe|basic render|adreno|mali|powervr|videocore/i.test(n) || (/intel|iris|uhd graphics/i.test(n) && !/arc(\(tm\))?\s+(pro\s+)?[ab]\d{2,3}\b/i.test(n)) || /radeon(\(tm\))?\s+(graphics|vega \d+|r[2-9] graphics|\d{3}m\b)|vega \d+ graphics/i.test(n);
export const guess = (n) => (small(n) || /apple (gpu|m\d+\b(?! (pro|max|ultra)))/i.test(n) ? 'low' : /rtx (a[456]000|[2345]0[789]0)|rx (6[89]|7[89]|90)\d\d|apple m\d+ (max|ultra)|titan/i.test(n) ? 'high' : 'medium');

const outsideBox = (r, b) => { r.min.set(b[0][0], b[0][2], -b[1][1]); r.max.set(b[1][0], b[1][2], -b[0][1]); };
let wax = null; const waxGlow = () => { if (wax) return wax; const d = new Uint8Array(32 * 4); for (let i = 0; i < 32; i++) d.fill(Math.round(255 * (1 - (i + 0.5) / 32) ** 3.75), i * 4, i * 4 + 4); wax = new THREE.DataTexture(d, 1, 32); wax.minFilter = wax.magFilter = THREE.LinearFilter; wax.needsUpdate = true; return wax; };
export async function init(ctx) {
  if (ctx.flags?.sim || typeof document === 'undefined') return null;
  const plan = ctx.plan, canvas = ctx.canvas ?? document.querySelector('canvas') ?? document.body.appendChild(document.createElement('canvas')), look = !!ctx.flags?.look;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: look });
  renderer.setPixelRatio(1); renderer.info.autoReset = false; renderer.toneMapping = THREE.NoToneMapping; renderer.setClearColor(0x000000, 1); renderer.debug.checkShaderErrors = true;
  const gl = renderer.getContext(); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear'); gl.getExtension('EXT_color_buffer_half_float');
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(70, 16 / 9, 0.03, 120); camera.layers.enable(1); scene.add(camera); scene.matrixAutoUpdate = false; scene.matrixWorldAutoUpdate = false;      // a scene that updates itself makes three work out every place in the house anew in every frame
                 // once per frame here, not once per pass
  const rooms = makeRooms(plan), NR = rooms.length, shared = { tObj: { value: objTable() }, uExposure: { value: 1 }, uEnc: { value: 1 }, tPlanar: { value: null }, uPlane: { value: new THREE.Vector4() }, uPlM: { value: new THREE.Matrix4() }, uOcc: { value: Array.from({ length: NOCC }, () => new THREE.Vector4()) }, uOccN: { value: 0 }, uLP: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, uLC: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, uSky: { value: new THREE.Vector3() }, uQ: { value: new THREE.Vector4(16, 1, 0, 0) } };
  const dbg = gl.getExtension('WEBGL_debug_renderer_info'), gpuName = gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER), asked0 = ctx.settings?.get?.('quality');
  let auto = !look && !QUALITY[asked0], level = QUALITY[asked0] ? asked0 : look ? 'high' : QUALITY[ctx.settings?.get?.('qualityFound')] ? ctx.settings.get('qualityFound') : guess(gpuName), q = QUALITY[level]; const NIN = rooms.filter((r) => !r.outside).length, defs = { NR, NIN, NOCC, MAXL, SHADOW_TAPS: 32 };
  // the probe grids of all rooms are known from the start: the layout of the light atlas then never changes while somebody plays
  try { const j = await (await fetch(new URL(`../../../assets/rooms/${ctx.flags?.fresh ? 'index_new' : 'index'}.json`, import.meta.url), { cache: 'no-cache' })).json(), all = j.rooms ?? j; if (!ctx.flags?.grey) for (const r of rooms) { const p = all[r.id]?.probes; if (p?.file) { const [a, b, c] = p.n ?? p.dims; r.n = [a, c, b]; r.gmin.set(p.min[0], p.min[2], -p.max[1]); r.gmax.set(p.max[0], p.max[2], -p.min[1]); if (r.outside && all[r.id].box) outsideBox(r, all[r.id].box); } } } catch { /* no rooms yet */ }
  standInLight(rooms, plan);
  const torch = new Torch(renderer, shared), field = new LightField(renderer, rooms, shared), under = new Under(renderer, rooms, shared, null); Object.defineProperty(shared, 'block', { value: blockOf(shared, THREE.UniformsGroup), enumerable: false });
  const reflections = new Reflections(renderer, rooms, shared), mirrors = new Mirrors(renderer, plan, shared, `${NR}\n#define NIN ${NIN}\n#define NOCC ${NOCC}`), post = new Post(renderer, shared), mats = new Materials(shared, defs), loader = new RoomLoader(renderer), proxies = new Proxies(renderer, shared, NR, NIN, NOCC), air = NIN < NR && new URLSearchParams(globalThis.location?.search ?? '').get('air') !== '0' ? new Air(scene, shared, defs, plan, torch) : null;   // ?air=0 switches dust and snow off
  if (!ctx.flags?.noMirrors) scene.add(mirrors.group);
  const sky = NIN < NR ? new Sky(shared, defs) : null; if (sky) scene.add(sky.mesh);
  const E = { pre: true, look, playing: () => !look && !!ctx.story?.playing && !ctx.ui?.open, proxies, ctx, renderer, scene, camera, rooms, shared, torch: null, mirrors, field, reflections, post, mats, loader, hitches: [], notes: [] }; E.torch = torch; const warm = E.warm = new Warm(E), eye = new THREE.Vector3(); reflections.parts = () => (E.playing() ? 4 : 1); reflections.near = (r) => roomDistance(r, eye) + (r.outside ? 3 : 0);
  if (sky && !ctx.flags?.grey) sky.load(new URL('../../../assets/env/', import.meta.url), (t) => warm.pictures([t]), Math.max(2048, q.pictures * 2)).catch((e) => console.warn('[engine] far wall:', e.message));
  const note = (what, t0) => { const ms = performance.now() - t0; if (ms > 3) E.notes.push(`${what} ${ms.toFixed(0)} ms`); };

  // ---- strengths of the light layers ----
  const want = new Map(rooms.map((r) => [r.id, new Map()])), lampMats = [];
  for (const r of rooms) { want.get(r.id).set('night', 1); want.get(r.id).set('lamps', 1); }
  const lmWeights = (r) => { if (r.lm) for (let i = 0; i < r.lm.count; i++) r.lm.uLw.value[i] = r.lm.late?.has(i) ? 0 : r.weights[i] * (r.lm.scale?.[i] ?? 1); };
  const apply = (r) => { const w = want.get(r.id); r.layers.forEach((l, i) => { r.weights[i] = w.get(l) ?? 0; }); r.weights.fill(0, r.layers.length); lmWeights(r); if (r.index === 0) { const n = w.get('night') ?? 1, d = w.get('dawn') ?? 0, a = w.get('arc') ?? 0; shared.uSky.value.set(0.0022 * n + 0.75 * d + 0.4 * a, 0.0030 * n + 0.62 * d + 0.55 * a, 0.0050 * n + 0.52 * d + 0.7 * a); } if (r.outside) sky?.set(w.get('night') ?? 1, w.get('dawn') ?? 0, w.get('arc') ?? 0, w.get('gold') ?? 0); for (const m of lampMats) if (m.room === r) m.e.own.uEmW.value = m.layer === 'glow' ? 1 : w.get(m.layer) ?? 0; };
  const setLayer = (room, layer, v) => { for (const r of room === '*' || room === 'all' ? rooms : [rooms.byId[room]]) { if (!r) continue; want.get(r.id).set(layer, Math.max(0, +v || 0)); apply(r); } lampStrength(); };
  rooms.forEach(apply);
  // lamps as light sources: place, size and strength from LIGHT's list; the strength follows the layer
  let lampList = [];
  function lampTable() { lampList = []; for (const r of rooms) { const l = (r.lights ?? []).slice(0, 4), s = lampList.length; if (s + l.length > 24) break; lampList.push(...l.map((x) => ({ ...x, r }))); r.lampRef = s * 8 + l.length; shared.uRc.value[r.index].w = r.lampRef; }
    lampList.forEach((x, i) => shared.uLP.value[i].set(x.pos[0], x.pos[2], -x.pos[1], x.rad)); lampStrength(); }
  function lampStrength() { lampList.forEach((x, i) => { const w = want.get(x.r.id).get(x.layer) ?? 0; shared.uLC.value[i].set(x.I * x.color[0] * w, x.I * x.color[1] * w, x.I * x.color[2] * w, 0); }); }

  // ---- every mesh in the scene gets our material, whoever put it there ----
  const recs = new Map(), dynamic = new Set(), batches = new Batches(scene, shared.tObj.value, proxies, recs, plan.doors); { const h = rooms.byId?.hall ?? rooms.find((r) => r.id === 'hall'), l = rooms.find((r) => r.id === 'landing'); if (h && l) batches.over.set('hall', { id: 'landing', box: { min: l.min, max: l.max } }); } batches.E = E; E.batches = under.batches = batches; E.under = under; post.torch = torch; post.eye = camera; let lastNew = 0, frame = 0, firstVis = true;
  function register(mesh, into = fresh) {
    const g = mesh.geometry; if (!g?.attributes?.position) return; if (!g.attributes.normal) g.computeVertexNormals(); if (/^mi_/.test(mesh.name)) { mirrors.adopt(mesh); return; }
    let room = null, isLamp = mesh.userData.glow ?? null, solid = false, inMap = null; for (let o = mesh; o; o = o.parent) { if (inMap === null && o.userData.lm !== undefined) inMap = !!o.userData.lm; if (/^st_/.test(o.name)) solid = true; if (o.userData.room) room = typeof o.userData.room === 'string' ? rooms.byId[o.userData.room] : o.userData.room; if (!isLamp && /^la_/.test(o.name)) isLamp = /^la_([a-z]+)/.exec(o.name)?.[1]; if (o.userData.fresh) mesh.userData.fresh = true; }
    const baked = room?.lm && g.attributes.uv1 && inMap !== false ? room : null, own = isLamp ? `${room?.id}:${isLamp}` : room?.loaded ? 'dead' : '';   // in a room file only la_ parts glow
    const list = [].concat(mesh.material).map((m) => { if (!m || m.userData?.sit) return m?.userData?.sit ?? null; if (m.isShaderMaterial || m.isRawShaderMaterial || m.isNodeMaterial) return null; const e = mats.get(m, { mesh, lm: baked, own, solid: solid && !!room?.loaded }); if (own === 'dead') e.own.uEmW.value = 0; if (isLamp && !lampMats.some((x) => x.e === e)) { lampMats.push({ e, room: room ?? rooms[0], layer: isLamp }); if (room) apply(room); } return e; });
    if (list.some((e) => !e)) { recs.set(mesh, { skip: true, mesh, main: mesh.material }); return; }
    const pick = (k) => Array.isArray(mesh.material) ? list.map((e) => e[k]) : list[0][k], rec = { mesh, main: pick('main'), depth: mesh.userData.noShadow ? list.map((e) => e.depth && none)[0] : pick('depth'), rsm: pick('rsm'), es: list }; if (room?.outside && list[0].soft) mesh.renderOrder = -1; into.push(mesh); if (!g.boundingSphere) g.computeBoundingSphere(); rec.size = g.boundingSphere.radius * mesh.matrixWorld.getMaxScaleOnAxis(); recs.set(mesh, rec); mesh.material = rec.main; lastNew = frame;
  }
  // new things: shaders are built in the background, then everything is drawn once unseen (warm.js)
  const fresh = [], none = Object.assign(new THREE.MeshBasicMaterial(), { visible: false });
  async function build(list) {
    const items = [], add = (mesh, material, target, maps) => { if (material && material !== none && material.visible !== false) items.push({ mesh: warm.stand(mesh, material), target, maps }); };
    if (!E.phoneGlass) { const m = E.phoneGlass = mirrors.phone(); add(new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.15), m), m, 'main'); }
    for (const set of batches.sets.values()) { if (set.warm) continue; set.warm = true; const put = (x, m, target, maps) => items.push({ mesh: warm.whole(x, m), target, maps }); for (const k of set.meshes) { put(k.x, k.b.main, 'main', [k.list[0].e]); if (k.b.depth) { put(k.x, k.b.depth, 'shadow'); put(k.x, k.b.rsm, 'rsm'); } } if (set.proxy) for (const [m, t] of [['depth', 'shadow'], ['pre', 'main'], ['rsm', 'rsm']]) put(set.proxy.x, proxies[m], t); }
    for (const mesh of list) { let r = recs.get(mesh); r = r?.held ?? r; if (!r || r.skip || r.batched) continue; add(mesh, r.main, 'main', [...r.es]); if (!Array.isArray(r.depth) && !r.es[0].soft) { add(mesh, r.depth, 'shadow'); add(mesh, r.rsm, 'rsm'); } }
    await warm.run(items);
  }
  // something new that appears while somebody plays waits unseen until its shaders are ready, a few frames. Better than the whole picture standing still
  function newcomers() {
    const list = fresh.splice(0), held = E.playing() ? list.map((mesh) => { const r = recs.get(mesh); if (!r || r.skip || r.batched) return null; const h = { skip: true, mesh, main: none, held: r }; recs.set(mesh, h); mesh.material = none; return h; }).filter(Boolean) : []; if (held.length) E.notes.push(`new: ${held.slice(0, 4).map((h) => h.mesh.name || h.mesh.parent?.name).join(' ')}${held.length > 4 ? ` +${held.length - 4}` : ''}`);
    build(list).catch((e) => console.warn('[engine] build:', e.message)).finally(() => { for (const h of held) if (recs.get(h.mesh) === h) { recs.set(h.mesh, h.held); if (h.mesh.material === none) h.mesh.material = h.held.main; } });
  }
  const walk = (o) => { if (o.userData.engine || o.userData.batches || (o.still !== undefined && o.children.length === o.still)) return; if (o.isMesh) { const r = recs.get(o); if (!r || o.material !== r.main) register(o); } const c = o.children; for (let i = 0; i < c.length; i++) walk(c[i]); }, scan = () => { walk(scene); if (fresh.length) newcomers(); };
  let current = 'main'; const swap = (k) => { if (k === current) return; current = k; batches.use(k); for (const r of recs.values()) if (!r.skip && !r.batched) r.mesh.material = r[k]; };

  // lightning, dawn and gold: fetched when somebody needs them, else quietly once all rooms stand
  let quiet = 0; const needed = () => rooms.some((r) => r.lm?.late && [...r.lm.late].some((i) => r.weights[i] > 0));
  function lateLayers(dt) {
    if (E.fetching) return; quiet = loader.pending || firstVis ? 0 : quiet + dt; let pick = null; for (const r of rooms) { const L = r.lm?.late; if (L?.size) for (const i of L) if (r.weights[i] > 0) { pick = [r, i]; break; } } if (!pick && quiet > 3 && !look && !waiters.length) for (const r of rooms) if (r.lm?.late?.size) { pick = [r, [...r.lm.late][0]]; break; }
    if (!pick) return; const [r, i] = pick, lm = r.lm; E.fetching = true; lm.fetch(i).then(() => { if (r.lm === lm) { lmWeights(r); reflections.queue.push({ r, l: r.layers[i], i }); } }, (e) => { console.warn(`light layer ${r.id}.${r.layers[i]}: ${e.message}`); lm.late.delete(i); }).finally(() => { E.fetching = false; }); }
  // light maps at full size only where the player can be soon: doors between here and there decide
  let lightT = 0, over = false; const steps = (from) => { const d = new Map([[from, 0]]), line = [from]; while (line.length) { const a = line.shift(); for (const l of portals.links.get(a) ?? []) if (!d.has(l.to) && l.to !== 'outside' && a !== 'outside') { d.set(l.to, d.get(a) + 1); line.push(l.to); } } if (!d.has('outside')) d.set('outside', 2); return d; };
  const limit = (d) => (d <= 1 ? q.light[0] : over ? q.light[1] / 2 : q.light[1]); loader.maxLight = (r) => limit(steps(nearestRoom(rooms, eye).id).get(r.id) ?? 2); loader.maxPicture = q.pictures;
  function lightSizes(dt) {
    lightT += dt; if (lightT < 1 || loader.pending || E.resizing) return; lightT = 0; over = memory().total > q.vram; const D = steps(nearestRoom(rooms, eye).id);
    for (const r of [...rooms].sort((a, b) => (D.get(a.id) ?? 9) - (D.get(b.id) ?? 9))) { if (!r.lm?.resize) continue; const d = D.get(r.id) ?? 9, want = limit(d); if (r.lm.right(want) || (want < r.lm.size && d === 2 && !over && r.lm.d === loader.directions)) continue; E.resizing = true; const lm = r.lm; lm.resize(want).then(() => lmWeights(r), (e) => { console.warn(`light ${r.id}: ${e.message}`); lm.right = () => true; }).finally(() => { E.resizing = false; }); return; } }

  // ---- size ----
  let gpuMs = 0;
  let W = 1, H = 1, RW = 1, RH = 1, cssW = 0, cssH = 0, step = 0, paceT = 0;                 // W H: the canvas, always full size. RW RH: what is really drawn
  const STEPS = [1, 0.9, 0.81, 0.73, 0.66, 0.59];
  function resize(w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight) {
    cssW = w; cssH = h; const s = look ? 1 : Math.min(devicePixelRatio || 1, 2); W = Math.max(16, Math.round(w * s)); H = Math.max(16, Math.round(h * s));
    renderer.setSize(W, H, false); inner(); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  function inner() { const k = Math.min(1, q.height / H) * (ctx.settings?.get?.('resolution') ?? 1) * STEPS[step], a = Math.max(16, Math.round(W * k)), b = Math.max(16, Math.round(H * k)); if (a === RW && b === RH && E.samples === q.samples && E.mk === q.mirror) return; RW = a; RH = b; E.samples = q.samples; E.mk = q.mirror; post.size(RW, RH, q.samples, W, H); mirrors.size(Math.round(RW * q.mirror), Math.round(RH * q.mirror), q.samples); }
  // keeps the pace on weaker cards: too slow for a while = a tenth fewer pixels, lots of room for a while = back up. Never in still pictures
  function pace(dt) {
    if (look || E.noPace || !(dt > 0)) return; paceT += dt; E.dt = (E.dt ?? dt) * 0.95 + dt * 0.05; const ms = tq ? gpuMs : E.dt * 1000 > q.ms * 1.3 ? q.ms * 1.1 : q.ms * 0.7; if (loader.pending || warm.busy || reflections.busy) { paceT = Math.min(paceT, 1); return; }      // work behind the scenes says nothing about the card
    if (paceT < 2 || !ms) return; if (auto && judge(ms)) return;
    if (ms > q.ms && step < STEPS.length - 1) step++; else if (ms < q.ms * 0.6 && step > 0 && paceT > 10 && tq) step--; else return; paceT = 0; gpuMs = 0; inner(); }
  // automatic choice: in the first ten seconds of quiet pictures the card shows which level it can hold
  let judged = 0; function judge(ms) { const i = LEVELS.indexOf(level); judged++; if (judged > 4) { auto = false; return false; } const to = ms > q.ms * 1.1 && i > 0 ? i - 1 : ms < q.ms * 0.38 && i < 2 && !E.fell ? i + 1 : i; if (to === i) { if (judged > 3) { auto = false; ctx.settings?.set?.('qualityFound', level); } paceT = 0; return false; } if (to < i) E.fell = true; choose(LEVELS[to]); ctx.settings?.set?.('qualityFound', level); return true; }
  function choose(name) { if (!QUALITY[name]) return; level = name; q = QUALITY[name]; step = 0; paceT = 0; gpuMs = 0; shared.uQ.value.set(q.taps, q.air, q.lite, 0); loader.maxPicture = q.pictures; loader.directions = !q.lite; lightT = 0; mirrors.far = q.far; if (cssW) resize(cssW, cssH); }
  resize(); choose(level);

  // ---- one picture of the scene without the mirrors' live glass and without moving things (for reflections) ----
  const saveW = rooms.map(() => new Float32Array(MAXL));
  const saveE = [], saveL = shared.uLC.value.map(() => new THREE.Vector4()), never = () => false, tc = new THREE.Vector3();
  const seenBy = []; function capture({ r, l, i }, cam, target, face, part = 0, parts = 1) {
    rooms.forEach((o, k) => { saveW[k].set(o.weights); o.weights.fill(0); if (o.lm) o.lm.uLw.value.fill(0); }); lampMats.forEach((m, k) => { saveE[k] = m.e.own.uEmW.value; m.e.own.uEmW.value = !m.e.src.userData.lamp && m.room === r && m.layer === l ? 1 : 0; }); shared.uLC.value.forEach((x, k) => { saveL[k].copy(x); x.set(0, 0, 0, 0); });      // bulbs and flames shine through lamps() in the shader, not through the reflection pictures
    r.weights[i] = 1; const via = /^via_(.+)/.exec(l), d = via && plan.doors.find((x) => x.id === via[1]), other = d && rooms.byId[d.a === r.id ? d.b : d.a]; if (other) { const k = other.layers.indexOf('lamps'); if (k >= 0) other.weights[k] = 1; }
    const day = sky?.u.uI.value, wasDay = day?.toArray(), wasGold = sky?.gold; sky?.set(l === 'night' ? 1 : 0, l === 'dawn' ? 1 : 0, l === 'arc' ? 1 : 0, l === 'gold' ? 1 : 0); rooms.forEach(lmWeights);
    const hid = [...dynamic].map((o) => [o, o.visible]); hid.forEach(([o]) => { o.visible = false; }); tc.copy(shared.uTC.value); shared.uTC.value.set(0, 0, 0); shared.uEnc.value = 0; mirrors.live(false); swap('main');
    field.started = false; field.setWeights(); field.update(0, false); const back = only(new Set([r.id]), cam, null, 0.03, 'main', never, 4);
    // part k of n: a share of the solid things each time, glass and everything see-through in the last one
    seenBy.length = 0; if (parts > 1) { let n = 0; scene.traverseVisible((o) => { if (!o.isMesh || !(o.layers.mask & 1)) return; const soft = [].concat(o.material)[0]?.transparent || o.renderOrder > 0, first = o.renderOrder < 0; if (first ? part > 0 : soft ? part < parts - 1 : n++ % parts !== part) seenBy.push(o, o.layers.mask); }); for (let k = 0; k < seenBy.length; k += 2) seenBy[k].layers.mask = 0; }
    renderer.autoClear = part === 0; renderer.setRenderTarget(target, face); renderer.render(scene, cam); renderer.autoClear = true; for (let k = 0; k < seenBy.length; k += 2) seenBy[k].layers.mask = seenBy[k + 1]; back(); renderer.setRenderTarget(null);
    field.started = false; shared.uEnc.value = 1; shared.uTC.value.copy(tc); hid.forEach(([o, v]) => { o.visible = v; }); rooms.forEach((o, k) => { o.weights.set(saveW[k]); lmWeights(o); }); lampMats.forEach((m, k) => { m.e.own.uEmW.value = saveE[k]; }); shared.uLC.value.forEach((x, k) => x.copy(saveL[k])); if (day) sky.set(...wasDay, wasGold);
  }

  // ---- graphics-card time ----
  const tq = gl.getExtension('EXT_disjoint_timer_query_webgl2'), asked = []; let timing = null; const stats = { calls: 0, triangles: 0, cpuMs: 0 }, passes = {}; E.stats = stats; let mark = 0, markT = 0; const split = (n) => { if (timing) { gl.endQuery(tq.TIME_ELAPSED_EXT); asked.push(Object.assign(timing, { tag: n })); timing = null; } timing = gl.createQuery(); gl.beginQuery(tq.TIME_ELAPSED_EXT, timing); };
  const pass = (n) => { if (E.split && tq) split(n); const c = renderer.info.render.calls, t = performance.now(); E.now = n; passes[n] = [c - mark, +(t - markT).toFixed(2)]; mark = c; markT = t; };
  const startTimer = () => { if (!tq || E.split || asked.length > 4) return; timing = gl.createQuery(); gl.beginQuery(tq.TIME_ELAPSED_EXT, timing); };
  const stopTimer = () => { if (timing) { if (E.split) timing.tag = 'post'; gl.endQuery(tq.TIME_ELAPSED_EXT); asked.push(timing); timing = null; } while (asked.length && gl.getQueryParameter(asked[0], gl.QUERY_RESULT_AVAILABLE)) { const a = asked.shift(); if (!gl.getParameter(tq.GPU_DISJOINT_EXT)) { const ms = gl.getQueryParameter(a, gl.QUERY_RESULT) / 1e6; if (a.tag) (E.split?.[a.tag] ?? []).push(ms); else gpuMs = gpuMs ? gpuMs * 0.9 + ms * 0.1 : ms; } gl.deleteQuery(a); } };

  const LV = Object.values(plan.levels ?? { ground: 0 }).sort((a, b) => b - a), floorOf = (y) => LV.find((l) => y > l + 0.05) ?? LV.at(-1);
  // moving figures: a few spheres each, they take away the light under and beside them
  const box3 = new THREE.Box3();
  function contacts() {
    let n = 0; const put = (x, y, z, r) => { if (n < NOCC) shared.uOcc.value[n++].set(x, y, z, r); }, b = ctx.body;
    if (b?.root && b.visible !== false && shownAll(b.root)) for (const p of (b.points ?? []).slice(0, 7)) put(p.x, p.y, p.z, 0.17);
    for (const o of dynamic) { if (o === b?.root || !o.userData.contact || !shownAll(o)) continue; box3.setFromObject(o); const s = box3.getSize(new THREE.Vector3()), c = box3.getCenter(new THREE.Vector3()), r = Math.max(0.03, Math.min(s.x, s.z) / 2), k = Math.min(3, Math.max(1, Math.round(s.y / (2 * r)))); for (let i = 0; i < k; i++) put(c.x, box3.min.y + r + (k > 1 ? i * (s.y - 2 * r) / (k - 1) : 0), c.z, r); }
    shared.uOccN.value = n;
  }
  const shownAll = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
  // ---- rooms behind walls and shut doors are not drawn ----
  const portals = new Portals(plan, rooms), clipM = new THREE.Matrix4(), eyeV = new THREE.Vector3();
  const shut = (id) => { const d = ctx.world?.doors?.get?.(id); if (!d || d.plan?.kind?.includes('no door') || d.open > 0.001 || d.moving) return false; const l = plan.doors.find((x) => x.id === id); return !!(rooms.byId[l.a]?.loaded && rooms.byId[l.b]?.loaded); };
  function only(from, cam, mirrorY = null, small = 0, kind = 'main', closed = shut, fine = 0.5) {                          // fine: how many picture points a thing must have to be drawn                         // hides the others, returns the undo
    const see = portals.see(from, clipM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), closed, mirrorY), undo = []; batches.cull(cam, see, small, kind, fine * dot); if (sky) sky.mesh.visible = (kind === 'main') && see.has('outside');
    for (const g of scene.children) { const r = g.userData.room; if (!r || !g.visible) continue; const id = typeof r === 'string' ? r : r.id, o = batches.over.get(id); if (!see.has(id) && !(o && see.has(o.id))) { g.visible = false; undo.push(g); } }
    E.seen = see; return () => undo.forEach((g) => { g.visible = true; });
  }
  const solo = (on) => { mirrors.hideAll(on); for (const r of recs.values()) if (r.skip && r.mesh) { if (on && !r.hid) { r.hid = true; r.was = r.mesh.visible; r.mesh.visible = false; } else if (!on && r.hid) { r.hid = false; r.mesh.visible = r.was; } } };
  const noSmall = (size) => { const undo = []; for (const r of recs.values()) if (r.size < size && !r.batched && r.mesh.visible) { r.mesh.visible = false; undo.push(r.mesh); } return () => undo.forEach((m) => { m.visible = true; }); };   // a teaspoon does not show in the varnish
  E.beforeMirror = (m, cam) => only([m.room], cam, null, 0, 'main', shut, 0.8);
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(); const arrived = []; let dot = 5e-4, time = 0, waiters = [], stopped = false;
  const doorOpen = (d) => { const w = ctx.world?.doors?.get?.(d.id); return w ? (d.kind?.includes('no door') ? 1 : Math.min(1, (w.open ?? 1) * 1.6)) : 1; };
  // which frame took too long, and what was going on in it: engine.info().hitches
  let lastT = 0, lastEnd = 0, had = {}; function hitch(t0, dt) { const i = renderer.info, n = { programs: i.programs?.length ?? 0, textures: i.memory.textures, shapes: i.memory.geometries, sent: loader.sent, warmed: warm.drawn }, gap = t0 - lastT; if (lastT && dt > 0 && gap > 25) { const d = {}; for (const k in n) if (n[k] !== had[k]) d[k] = n[k] - had[k]; E.hitches.push({ t: +(t0 / 1000).toFixed(2), ms: +gap.toFixed(1), engine: +(lastEnd - lastT).toFixed(1), rest: +(t0 - lastEnd).toFixed(1), play: E.playing(), ...d, ...(E.notes.length ? { notes: E.notes.slice(0, 6) } : {}) }); if (E.hitches.length > 400) E.hitches.splice(0, 100); } E.notes.length = 0; had = n; lastT = t0; }
  function render(dt = 0) {
    if (stopped) return; const t0 = performance.now(); hitch(t0, dt); frame++; time += dt; renderer.info.reset(); mark = 0; markT = t0; swap('main'); scan(); pass('scan'); mats.syncAll(look || frame - lastNew < 6); pass('mats'); counted.seen = counted.done = 0; move(scene, false); camera.updateMatrixWorld(); batches.count = 0; batches.update(); pass('places');
    while (arrived.length) { const r = arrived.shift(), t = performance.now(); if (!r.baked) standInLight([r], plan); if (!field.refresh(r)) { standInLight(rooms, plan); field.rebuild(); } rooms.forEach(apply); note(`light of ${r.id}`, t); }
    if (!field.visReady && (ctx.world?.boxes || frame > 30)) field.buildVisibility((ctx.world?.boxes ?? []).filter((b) => b.kind === 'wall' || b.kind === 'slab' || b.kind === 'stair'));
    if (firstVis && recs.size && frame - lastNew > 4) { firstVis = false; reflections.ask(); }
    eye.setFromMatrixPosition(camera.matrixWorld); lateLayers(dt || 0.016); pace(dt); lightSizes(dt || 0.016); dot = 1 / (camera.projectionMatrix.elements[5] * RH); contacts(); pass('sync'); loader.flush(warm.tick()); pass('warm'); startTimer(); field.setConnections(plan, doorOpen);
    for (let k = look ? 24 : E.playing() ? 1 : 4; k > 0 && reflections.busy; k--) reflections.step(capture); pass('reflections');
    const inRoom = mirrors.exclusive(), lit = torch.update(dt, camera); if (lit) { const back = only(portals.start(torch.cam.position), torch.cam, null, 0.004, 'depth', shut, 1.5); torch.render(scene, swap, solo); back(); } swap('main'); { const b = ctx.body, pts = b?.root && b.visible !== false && shownAll(b.root) ? b.points : null, on = pts?.length && eye.distanceTo(pts[0]) < 7; under.update(E.seen, q.lite); under.cover(on ? b.root : null, pts, on ? nearestRoom(rooms, pts[0]) : null, swap); } pass('torch');
    field.setWeights(); field.update(dt, lit); reflections.update(); post.expose(dt);
    frustum.setFromProjectionMatrix(pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    renderer.setClearColor(0x000000, 1); renderer.autoClear = true;
    pass('light'); const list = mirrors.visible(camera, frustum); mirrors.live(false); shared.uQ.value.w = (time * 7.31) % 1; shared.uQ.value.y = 0; shared.uPlane.value.y = 0; shared.tPlanar.value = null; if (list.length) mirrors.render(scene, camera, list, E.beforeMirror); mirrors.live(true); shared.uQ.value.y = q.air; pass('mirrors');
    const here = portals.start(eyeV.copy(eye)), fy = floorOf(eyeV.y); if (q.floor) mirrors.floor(scene, camera, fy, shared, (c) => { const a = only(here, c, fy, 0.16, 'main', shut, 4), b = noSmall(0.16); return () => { b(); a(); }; });
    pass('floor'); const back = only(here, camera); if (q.air) air?.update(time, RH, E.seen.has('outside')); renderer.setRenderTarget(post.main); renderer.clear(); renderer.render(scene, camera); back(); inRoom(); pass('picture'); post.meter(); post.finish(time, null); renderer.setRenderTarget(null); stopTimer();
    stats.calls = renderer.info.render.calls; stats.triangles = renderer.info.render.triangles; stats.pieces = batches.count; stats.cpuMs = stats.cpuMs * 0.9 + (performance.now() - t0) * 0.1;
    lastEnd = performance.now(); if (waiters.length) { const idle = !reflections.busy && !warm.busy && !loader.ups.length && !E.resizing && !loader.pending && !firstVis && !needed(); waiters = waiters.filter((w) => { if (!idle && (w.late = (w.late ?? 0) + 1) < 400) return true; if (w.n === 0) post.jump(); return ++w.n < 14 || (post.snap > 0 && w.n < 60) ? true : (w.res(), false); }); }
  }

  const engine = {
    renderer, scene, camera, render, resize,
    setQuality(name) { auto = !QUALITY[name]; judged = 0; E.fell = false; choose(auto ? guess(gpuName) : name); }, get quality() { return level; }, small: small(gpuName), get automatic() { return auto; },
    // everything that is in the scene now, seen or not, gets ready. The engine also does it by itself, a little per frame
    async warmup() { scan(); mats.syncAll(); while (warm.busy) await warm.nextFrame(); },
    settle: () => new Promise((res) => waiters.push({ n: 0, res })),
    async loadRoom(id, entry) {
      const r = rooms.byId[id]; if (!r || !entry?.file) return null; loader.pending++; try { const got = await loader.load(r, entry), g = got.group, breathe = warm.slice(), pics = []; g.userData.room = r; g.visible = false;
      g.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) pics.push(m.map, m.normalMap, m.roughnessMap, m.metalnessMap, m.emissiveMap, m.alphaMap, m.userData.macroMap); }); await warm.pictures(pics); let t0 = performance.now();
      r.loaded = g; r.lm = got.lm; if (got.layers.length && (got.probes || got.lm)) { if (got.probes) { r.baked = true; r.data = got.probes.data; r.n = got.probes.n; r.gmin = got.probes.min; r.gmax = got.probes.max; r.layers = got.layers; if (r.outside && entry.box) outsideBox(r, entry.box); } else for (const l of got.layers) if (!r.layers.includes(l)) r.layers.push(l); }
      if (r.lm) { const order = got.layers.map((l) => r.layers.indexOf(l)); if (order.some((o, i) => o !== i)) { r.layers = [...got.layers, ...r.layers.filter((l) => !got.layers.includes(l))].slice(0, MAXL); r.baked = false; } }
      g.traverse((o) => { if (/^(co|sp)_/.test(o.name) && o.isMesh) { o.visible = false; o.userData.engine = true; } if (o.isMesh && /^mi_/.test(o.name)) mirrors.adopt(o); });
      r.lights = (entry.lights ?? []).filter((x) => ['point', 'flame', 'tube'].includes(x.type) && x.size && r.lm).map((x) => { const [a, b, c] = x.size, flat = Math.max((a + b) / 2 * c, Math.max(a, b) * c) * (x.type === 'tube' ? 1 : 0.76); return { ...x, I: x.power / (4 * Math.PI), rad: Math.sqrt(flat / Math.PI), L: x.power / (4 * Math.PI) / flat }; });
      for (const x of (entry.lights ?? []).filter((q) => ['point', 'flame', 'tube'].includes(q.type) && q.size)) { const [a, b, c] = x.size, L = x.power / (4 * Math.PI) / (Math.max(a, b) * c * 0.76); g.getObjectByName(x.id)?.traverse((o) => { if (o.isMesh && o.material?.emissive && o.material.emissiveIntensity > 0) { const m = o.material = o.material.clone(); m.userData.lamp = true; m.emissive.setRGB(...x.color); m.emissiveIntensity = Math.min(L, 900); } });
        if (x.type === 'flame') g.traverse((o) => { if (!o.isMesh || !/wickglow/.test(o.material?.name ?? '')) return; const m = o.material = o.material.clone(); m.userData.lamp = true; m.emissive.setRGB(1, 0.36, 0.08); m.emissiveIntensity = L * 0.05; m.emissiveMap = waxGlow(); o.userData.glow = x.layer; }); }      // the wax round the wick glows through
      lampTable();
      g.updateMatrixWorld(true); { const solid = []; g.traverse((o) => { if (/^co_/.test(o.name) && o.isMesh) solid.push(new THREE.Box3().setFromObject(o)); }); r.solid = solid; if (r.data) field.heal(r, solid); } g.traverse((o) => { for (let p = o; p && p !== g; p = p.parent) if (/^(dy|ac|la|mi)_/.test(p.name)) return; o.matrixAutoUpdate = false; });
      // what never moves need not be looked through in every frame: the whole room file minus doors, lamps and mirrors. A child added to it later wakes it up again
      g.userData.house = true; g.updateMatrixWorld = function (force) { for (const c of this.children) if (force === true || c.still === undefined || c.children.length !== c.still) c.updateMatrixWorld(force); };
      note(`room ${id}`, t0); const meshes = [], mine = []; g.traverse((o) => { if (o.isMesh && !o.userData.engine) meshes.push(o); }); for (const o of meshes) { register(o, mine); await breathe(); } mats.syncAll(); await breathe(); await batches.build(id, g, breathe); for (const c of g.children) if (/^(st|co|sp)_/.test(c.name)) { let ok = true; c.traverse((o) => { if (/^(dy|ac|la|mi)_/.test(o.name) || (o.isMesh && !o.userData.engine && !recs.get(o)?.batched && !recs.get(o)?.es?.[0]?.soft)) ok = false; }); if (ok) c.still = c.children.length; }
      scene.add(g); await build(mine);
      arrived.push(r); reflections.ask(r); return { group: g, layers: got.layers }; } finally { loader.pending--; }
    },
    unloadRoom(id) { const r = rooms.byId[id]; if (!r?.loaded) return; batches.drop(id); scene.remove(r.loaded); r.loaded.traverse((o) => { recs.delete(o); o.geometry?.dispose(); }); if (r.lm) r.lm.gone = true; r.lm?.tLmE.value.dispose(); r.lm?.tLmW.value.dispose(); r.loaded = null; r.lm = null; },
    setLayer,
    addDynamic(o, opt = {}) { dynamic.add(o); o.userData.contact = !!opt.contact; if (opt.shadow === false) o.traverse((m) => { m.userData.noShadow = true; }); if (!o.parent) scene.add(o); return o; }, removeDynamic(o) { dynamic.delete(o); o.removeFromParent(); },
    torch: { set({ on, intensity, pose } = {}) { if (on !== undefined) torch.on = !!on; if (intensity !== undefined) torch.intensity = intensity; if (pose !== undefined) torch.pose = pose; }, get on() { return torch.on; }, light: torch, get near() { return torch.near; } },
    mirror: (id) => mirrors.handle(id),
    exposure: { kick: (ev, s) => post.kick(ev, s), reset: () => post.jump(), set fixed(v) { post.fixed = v; }, get value() { return post.exposure; }, set bias(v) { post.bias = v; }, get user() { return post.user; }, set user(v) { post.user = Math.max(-1, Math.min(1, +v || 0)); } },
    info: () => ({ backend: 'webgl2', places: [counted.seen, counted.done], calls: stats.calls, triangles: stats.triangles, pieces: stats.pieces, cpuMs: +stats.cpuMs.toFixed(2), gpuMs: +gpuMs.toFixed(2), textures: renderer.info.memory.textures, textureMB: textureMB(), size: [W, H], drawn: [RW, RH], seen: [...(E.seen ?? [])], passes: { ...passes }, ev: +post.ev.toFixed(2), metered: +post.metered.toFixed(2), reflections: reflections.queue.length, gpu: gpuName, quality: level, automatic: auto, step, memory: memory(), hitches: E.hitches.length }),
    texture: (url, o) => loader.texture(url, o).then((t) => { warm.pictures([t]).catch(() => {}); return t; }), light: (p) => seen.light(p), recapture: (id) => reflections.ask(id ? rooms.byId[id] : undefined), internals: E,
  };
  const seen = new Seen(E); engine.isSeen = (o, opt) => seen.isSeen(o, opt); engine.isSeenInMirror = (o, id, opt) => (typeof id === 'object' && id ? seen.isSeenInMirror(o, null, id) : seen.isSeenInMirror(o, id, opt));
  // what the game holds on the card, counted from everything we made ourselves, in MB
  function memory() {
    const M = { light: 0, pictures: 0, shapes: 0, targets: 0 }, T = new Set(), Gm = new Set(), pic = (t) => { if (t && !T.has(t.source)) { T.add(t.source); M.pictures += bytesOf(t); } }, geo = (g) => { if (!g || Gm.has(g)) return; Gm.add(g); if (g.userData.bytes) { M.shapes += g.userData.bytes; return; } for (const k in g.attributes) M.shapes += g.attributes[k].array?.byteLength ?? 0; M.shapes += g.index?.array.byteLength ?? 0; for (const k in g.morphAttributes) for (const m of g.morphAttributes[k]) M.shapes += m.count * 16; };
    for (const e of mats.list) for (const k of ['tMap', 'tNrm', 'tOrm', 'tMacro', 'tEmap', 'tAlpha']) pic(e.own[k].value); for (const s of batches.sets.values()) { for (const m of s.meshes) geo(m.x.geometry); geo(s.proxy?.x.geometry); } for (const r of recs.values()) if (!r.batched && r.mesh) geo(r.mesh.geometry);
    for (const r of rooms) { M.light += r.lm?.bytes ?? 0; if (r.refl) M.targets += r.refl.width * r.refl.height * r.refl.depth * 8; } const ms = (w, h, n) => w * h * (8 + (n ? n * 12 : 4));
    M.targets += ms(RW, RH, q.samples) * 1.4 + (mirrors.rt ? ms(mirrors.w, mirrors.h, q.samples) : 0) + (mirrors.fl ? ms(mirrors.fl.width, mirrors.fl.height, 2) * 1.2 : 0) + 2048 * 2048 * 5 + 256 * 256 * 6 * 8 * 1.6 + W * H * 8 + (sky?.bytes ?? 0) + under.bytes + under.got.filter((g) => g.rt).length * 384 * 384 * 20; let total = 0; for (const k in M) { M[k] = Math.round(M[k] / 1048576); total += M[k]; } M.total = total; return M; }
  const textureMB = () => { const m = memory(); return m.light + m.pictures + m.targets; };
  setInterval(() => { if (document.hidden && !stopped) { loader.flush(64e6); warm.tick(); } }, 400);      // a hidden tab gets no frames, loading goes on all the same
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); stopped = true; console.error('[engine] graphics context lost', JSON.stringify({ frame, pass: Object.keys(passes).at(-1), now: E.now, rooms: rooms.filter((r) => r.loaded).map((r) => r.id).join(' ') })); }); canvas.addEventListener('webglcontextrestored', () => { if (!look) location.reload(); });
  ctx.events?.on?.('settings', ({ key, value }) => { if (key === 'quality') engine.setQuality(value); if (key === 'resolution') resize(cssW, cssH); });
  return engine;
}
export { nearestRoom };
