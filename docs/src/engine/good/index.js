// ENGINE. Becomes ctx.engine (CONTRACT section 4). three 0.188, WebGL2, own shaders.
// One frame: torch shadow -> light field (probes + bounce) -> reflections -> mirrors -> picture -> camera (exposure, glare, tone curve).
import * as THREE from 'three';
import { makeRooms, standInLight, nearestRoom, MAXL } from './house.js';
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
import { blockOf } from './glsl.js';

const NOCC = 12;                              // spheres that shade the ground under moving figures
export const QUALITY = {
  low: { samples: 2, scale: 0.75, taps: 8, mirror: 0.7, floor: false }, medium: { samples: 4, scale: 0.85, taps: 12, mirror: 0.85, floor: true },
  high: { samples: 4, scale: 1, taps: 16, mirror: 1, floor: true }, ultra: { samples: 8, scale: 1, taps: 28, mirror: 1, floor: true },
};

let wax = null; const waxGlow = () => { if (wax) return wax; const d = new Uint8Array(32 * 4); for (let i = 0; i < 32; i++) d.fill(Math.round(255 * (1 - (i + 0.5) / 32) ** 3.75), i * 4, i * 4 + 4); wax = new THREE.DataTexture(d, 1, 32); wax.minFilter = wax.magFilter = THREE.LinearFilter; wax.needsUpdate = true; return wax; };
export async function init(ctx) {
  if (ctx.flags?.sim || typeof document === 'undefined') return null;
  const plan = ctx.plan, canvas = ctx.canvas ?? document.querySelector('canvas') ?? document.body.appendChild(document.createElement('canvas')), look = !!ctx.flags?.look;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: look });
  renderer.setPixelRatio(1); renderer.info.autoReset = false; renderer.toneMapping = THREE.NoToneMapping; renderer.setClearColor(0x000000, 1); renderer.debug.checkShaderErrors = true;
  const gl = renderer.getContext(); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear'); gl.getExtension('EXT_color_buffer_half_float');
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(70, 16 / 9, 0.03, 120); camera.layers.enable(1); scene.add(camera); scene.matrixWorldAutoUpdate = false;                 // once per frame here, not once per pass
  const rooms = makeRooms(plan), NR = rooms.length, shared = { tObj: { value: objTable() }, uExposure: { value: 1 }, uEnc: { value: 1 }, tPlanar: { value: null }, uPlane: { value: new THREE.Vector4() }, uPlM: { value: new THREE.Matrix4() }, uOcc: { value: Array.from({ length: NOCC }, () => new THREE.Vector4()) }, uOccN: { value: 0 }, uLP: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, uLC: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, uSky: { value: new THREE.Vector3() } };
  let q = QUALITY[ctx.settings?.get?.('quality')] ?? QUALITY.high; const NIN = rooms.filter((r) => !r.outside).length, defs = { NR, NIN, NOCC, MAXL, SHADOW_TAPS: q.taps };
  standInLight(rooms, plan);
  const torch = new Torch(renderer, shared), field = new LightField(renderer, rooms, shared); Object.defineProperty(shared, 'block', { value: blockOf(shared, THREE.UniformsGroup), enumerable: false });
  const reflections = new Reflections(renderer, rooms, shared), mirrors = new Mirrors(renderer, plan, shared, `${NR}\n#define NIN ${NIN}\n#define NOCC ${NOCC}`), post = new Post(renderer, shared), mats = new Materials(shared, defs), loader = new RoomLoader(renderer), proxies = new Proxies(renderer, shared, NR, NIN, NOCC), air = NIN < NR && new URLSearchParams(globalThis.location?.search ?? '').has('air') ? new Air(scene, shared, defs, plan) : null;   // ?air=1 until it is proven safe
  if (!ctx.flags?.noMirrors) scene.add(mirrors.group);
  const E = { pre: true, proxies, ctx, renderer, scene, camera, rooms, shared, torch: null, mirrors, field, reflections, post, mats, loader };

  // ---- strengths of the light layers ----
  const want = new Map(rooms.map((r) => [r.id, new Map()])), lampMats = [];
  for (const r of rooms) { want.get(r.id).set('night', 1); want.get(r.id).set('lamps', 1); }
  const lmWeights = (r) => { if (r.lm) for (let i = 0; i < r.lm.count; i++) r.lm.uLw.value[i] = r.lm.late?.has(i) ? 0 : r.weights[i] * (r.lm.scale?.[i] ?? 1); };
  const apply = (r) => { const w = want.get(r.id); r.layers.forEach((l, i) => { r.weights[i] = w.get(l) ?? 0; }); r.weights.fill(0, r.layers.length); lmWeights(r); if (r.index === 0) { const n = w.get('night') ?? 1, d = w.get('dawn') ?? 0, a = w.get('arc') ?? 0; shared.uSky.value.set(0.0022 * n + 0.75 * d + 0.4 * a, 0.0030 * n + 0.62 * d + 0.55 * a, 0.0050 * n + 0.52 * d + 0.7 * a); } for (const m of lampMats) if (m.room === r) m.e.own.uEmW.value = m.layer === 'glow' ? 1 : w.get(m.layer) ?? 0; };
  const setLayer = (room, layer, v) => { for (const r of room === '*' || room === 'all' ? rooms : [rooms.byId[room]]) { if (!r) continue; want.get(r.id).set(layer, Math.max(0, +v || 0)); apply(r); } lampStrength(); };
  rooms.forEach(apply);
  // lamps as light sources: place, size and strength from LIGHT's list; the strength follows the layer
  let lampList = [];
  function lampTable() { lampList = []; for (const r of rooms) { const l = (r.lights ?? []).slice(0, 4), s = lampList.length; if (s + l.length > 24) break; lampList.push(...l.map((x) => ({ ...x, r }))); r.lampRef = s * 8 + l.length; shared.uRc.value[r.index].w = r.lampRef; }
    lampList.forEach((x, i) => shared.uLP.value[i].set(x.pos[0], x.pos[2], -x.pos[1], x.rad)); lampStrength(); }
  function lampStrength() { lampList.forEach((x, i) => { const w = want.get(x.r.id).get(x.layer) ?? 0; shared.uLC.value[i].set(x.I * x.color[0] * w, x.I * x.color[1] * w, x.I * x.color[2] * w, 0); }); }

  // ---- every mesh in the scene gets our material, whoever put it there ----
  const recs = new Map(), dynamic = new Set(), batches = new Batches(scene, shared.tObj.value, proxies, recs, plan.doors); batches.E = E; E.batches = batches; let lastNew = 0, frame = 0, firstVis = true;
  function register(mesh) {
    const g = mesh.geometry; if (!g?.attributes?.position) return; if (!g.attributes.normal) g.computeVertexNormals(); if (/^mi_/.test(mesh.name)) { mirrors.adopt(mesh); return; }
    let room = null, isLamp = mesh.userData.glow ?? null, solid = false, inMap = null; for (let o = mesh; o; o = o.parent) { if (inMap === null && o.userData.lm !== undefined) inMap = !!o.userData.lm; if (/^st_/.test(o.name)) solid = true; if (o.userData.room) room = typeof o.userData.room === 'string' ? rooms.byId[o.userData.room] : o.userData.room; if (!isLamp && /^la_/.test(o.name)) isLamp = /^la_([a-z]+)/.exec(o.name)?.[1]; if (o.userData.fresh) mesh.userData.fresh = true; }
    const baked = room?.lm && g.attributes.uv1 && inMap !== false ? room : null, own = isLamp ? `${room?.id}:${isLamp}` : room?.loaded ? 'dead' : '';   // in a room file only la_ parts glow
    const list = [].concat(mesh.material).map((m) => { if (!m || m.userData?.sit) return m?.userData?.sit ?? null; if (m.isShaderMaterial || m.isRawShaderMaterial || m.isNodeMaterial) return null; const e = mats.get(m, { mesh, lm: baked, own, solid: solid && !!room?.loaded }); if (own === 'dead') e.own.uEmW.value = 0; if (isLamp && !lampMats.some((x) => x.e === e)) { lampMats.push({ e, room: room ?? rooms[0], layer: isLamp }); if (room) apply(room); } return e; });
    if (list.some((e) => !e)) { recs.set(mesh, { skip: true, mesh, main: mesh.material }); return; } fresh.push([mesh, list[0]]);
    const pick = (k) => Array.isArray(mesh.material) ? list.map((e) => e[k]) : list[0][k], rec = { mesh, main: pick('main'), depth: mesh.userData.noShadow ? list.map((e) => e.depth && none)[0] : pick('depth'), rsm: pick('rsm') }; if (!g.boundingSphere) g.computeBoundingSphere(); rec.size = g.boundingSphere.radius * mesh.matrixWorld.getMaxScaleOnAxis(); recs.set(mesh, rec); mesh.material = rec.main; lastNew = frame;
  }
  // shaders of new things are built while the room is still loading, in the background
  const fresh = []; async function build() {
    const seenK = new Set(), g = new THREE.Group(); if (!E.compiled) { E.compiled = true; for (const m of [proxies.depth, proxies.pre, proxies.rsm]) g.add(ranged(new THREE.PlaneGeometry(), m, 1)); g.children.forEach((c) => { c.visible = true; }); }
    for (const [mesh, e] of fresh.splice(0)) { if (recs.get(mesh)?.batched) { for (const m of e.ball) { const k = `b${JSON.stringify(m.defines)}${m.vertexColors}${m.side}`; if (seenK.has(k)) continue; seenK.add(k); const c = ranged(mesh.geometry, m, 1); c.visible = true; g.add(c); } continue; } const kind = mesh.isSkinnedMesh ? 's' : mesh.isInstancedMesh ? 'i' : mesh.geometry.morphAttributes?.position ? 'm' : ''; for (const m of e.all) { if (e.ball?.includes(m)) continue; const k = `${kind}${JSON.stringify(m.defines)}${m.vertexColors}${m.side}`; if (seenK.has(k)) continue; seenK.add(k); const c = kind ? mesh.clone(false) : new THREE.Mesh(mesh.geometry); c.material = m; g.add(c); } }
    if (!g.children.length) return; renderer.setRenderTarget(post.main); const p = renderer.compileAsync(g, camera, scene); renderer.setRenderTarget(null); await Promise.race([p, new Promise((r) => setTimeout(r, 20000))]); }
  const none = Object.assign(new THREE.MeshBasicMaterial(), { visible: false });
  const scan = () => scene.traverse((o) => { if (!o.isMesh || o.userData.engine) return; const r = recs.get(o); if (!r || o.material !== r.main) register(o); });
  let current = 'main'; const swap = (k) => { if (k === current) return; current = k; batches.use(k); for (const r of recs.values()) if (!r.skip && !r.batched) r.mesh.material = r[k]; };

  // lightning, dawn and gold: fetched when somebody needs them, else quietly once all rooms stand
  let quiet = 0; const needed = () => rooms.some((r) => r.lm?.late && [...r.lm.late].some((i) => r.weights[i] > 0));
  function lateLayers(dt) {
    if (E.fetching) return; quiet = loader.pending || firstVis ? 0 : quiet + dt; let pick = null; for (const r of rooms) for (const i of r.lm?.late ?? []) if (r.weights[i] > 0) { pick = [r, i]; break; } if (!pick && quiet > 3) for (const r of rooms) if (r.lm?.late?.size) { pick = [r, [...r.lm.late][0]]; break; }
    if (!pick) return; const [r, i] = pick, lm = r.lm; E.fetching = true; lm.fetch(i).then(() => { if (r.lm === lm) { lmWeights(r); reflections.queue.push({ r, l: r.layers[i], i }); } }, (e) => { console.warn(`light layer ${r.id}.${r.layers[i]}: ${e.message}`); lm.late.delete(i); }).finally(() => { E.fetching = false; }); }

  // ---- size ----
  let W = 1, H = 1, RW = 1, RH = 1, cssW = 0, cssH = 0, step = 0, paceT = 0;                 // W H: the canvas, always full size. RW RH: what is really drawn
  const STEPS = [1, 0.9, 0.81, 0.73, 0.66, 0.59];
  function resize(w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight) {
    cssW = w; cssH = h; const s = look ? 1 : Math.min(devicePixelRatio || 1, 2); W = Math.max(16, Math.round(w * s)); H = Math.max(16, Math.round(h * s));
    renderer.setSize(W, H, false); inner(); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  function inner() { const k = q.scale * (ctx.settings?.get?.('resolution') ?? 1) * STEPS[step], a = Math.max(16, Math.round(W * k)), b = Math.max(16, Math.round(H * k)); if (a === RW && b === RH && E.samples === q.samples && E.mk === q.mirror) return; RW = a; RH = b; E.samples = q.samples; E.mk = q.mirror; post.size(RW, RH, q.samples, W, H); mirrors.size(Math.round(RW * q.mirror), Math.round(RH * q.mirror), q.samples); }
  // keeps the pace on weaker cards: too slow for a while = a tenth fewer pixels, lots of room for a while = back up. Never in still pictures
  function pace(dt) {
    if (look || E.noPace || !(dt > 0)) return; paceT += dt; E.dt = (E.dt ?? dt) * 0.95 + dt * 0.05; const ms = tq ? gpuMs : E.dt * 1000 > 19 ? 16 : 10; if (paceT < 2 || !ms) return;
    if (ms > 14 && step < STEPS.length - 1) step++; else if (ms < 8.5 && step > 0 && paceT > 10 && tq) step--; else return; paceT = 0; gpuMs = 0; inner(); }
  resize();

  // ---- one picture of the scene without the mirrors' live glass and without moving things (for reflections) ----
  const saveW = rooms.map(() => new Float32Array(MAXL));
  function capture({ r, l, i }, cubeCam) {
    rooms.forEach((o, k) => { saveW[k].set(o.weights); o.weights.fill(0); if (o.lm) o.lm.uLw.value.fill(0); }); const em = lampMats.map((m) => m.e.own.uEmW.value); lampMats.forEach((m) => { m.e.own.uEmW.value = !m.e.src.userData.lamp && m.room === r && m.layer === l ? 1 : 0; }); const lc = shared.uLC.value.map((x) => x.clone()); shared.uLC.value.forEach((x) => x.set(0, 0, 0, 0));      // bulbs and flames shine through lamps() in the shader, not through the reflection pictures
    r.weights[i] = 1; const via = /^via_(.+)/.exec(l), d = via && plan.doors.find((x) => x.id === via[1]), other = d && rooms.byId[d.a === r.id ? d.b : d.a]; if (other) { const k = other.layers.indexOf('lamps'); if (k >= 0) other.weights[k] = 1; }
    rooms.forEach(lmWeights);
    const hid = [...dynamic].map((o) => [o, o.visible]); hid.forEach(([o]) => { o.visible = false; }); const tc = shared.uTC.value.clone(); shared.uTC.value.set(0, 0, 0); shared.uEnc.value = 0; mirrors.live(false); swap('main');
    const wasStarted = field.started; field.started = false; field.setWeights(); field.update(0, false); renderer.autoClear = true; batches.all(); cubeCam.update(renderer, scene);
    field.started = false; shared.uEnc.value = 1; shared.uTC.value.copy(tc); hid.forEach(([o, v]) => { o.visible = v; }); rooms.forEach((o, k) => { o.weights.set(saveW[k]); lmWeights(o); }); lampMats.forEach((m, k) => { m.e.own.uEmW.value = em[k]; }); shared.uLC.value.forEach((x, k) => x.copy(lc[k])); void wasStarted;
  }

  // ---- graphics-card time ----
  const tq = gl.getExtension('EXT_disjoint_timer_query_webgl2'), asked = []; let gpuMs = 0, timing = null; const stats = { calls: 0, triangles: 0, cpuMs: 0 }, passes = {}; E.stats = stats; let mark = 0, markT = 0; const split = (n) => { if (timing) { gl.endQuery(tq.TIME_ELAPSED_EXT); asked.push(Object.assign(timing, { tag: n })); timing = null; } timing = gl.createQuery(); gl.beginQuery(tq.TIME_ELAPSED_EXT, timing); };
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
  function only(from, cam, mirrorY = null, small = 0, kind = 'main') {                         // hides the others, returns the undo
    const see = portals.see(from, clipM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), shut, mirrorY), undo = []; batches.cull(cam, see, small, kind);
    for (const g of scene.children) { const r = g.userData.room; if (!r || !g.visible) continue; if (!see.has(typeof r === 'string' ? r : r.id)) { g.visible = false; undo.push(g); } }
    E.seen = see; return () => undo.forEach((g) => { g.visible = true; });
  }
  const solo = (on) => { mirrors.hideAll(on); for (const r of recs.values()) if (r.skip && r.mesh) { if (on && !r.hid) { r.hid = true; r.was = r.mesh.visible; r.mesh.visible = false; } else if (!on && r.hid) { r.hid = false; r.mesh.visible = r.was; } } };
  const noSmall = (size) => { const undo = []; for (const r of recs.values()) if (r.size < size && r.mesh.visible) { r.mesh.visible = false; undo.push(r.mesh); } return () => undo.forEach((m) => { m.visible = true; }); };   // a teaspoon does not show in the varnish
  E.beforeMirror = (m, cam) => only([m.room], cam);
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(); let time = 0, rebuild = false, waiters = [], stopped = false;
  const doorOpen = (d) => { const w = ctx.world?.doors?.get?.(d.id); return w ? (d.kind?.includes('no door') ? 1 : Math.min(1, (w.open ?? 1) * 1.6)) : 1; };
  function render(dt = 0) {
    if (stopped) return; const t0 = performance.now(); frame++; time += dt; renderer.info.reset(); mark = 0; markT = t0; swap('main'); scan(); mats.syncAll(look || frame - lastNew < 6); scene.updateMatrixWorld(); camera.updateMatrixWorld(); batches.count = 0; batches.update();
    if (rebuild) { rebuild = false; standInLight(rooms, plan); field.rebuild(); rooms.forEach(apply); }
    if (!field.visReady && (ctx.world?.boxes || frame > 30)) field.buildVisibility((ctx.world?.boxes ?? []).filter((b) => b.kind === 'wall' || b.kind === 'slab' || b.kind === 'stair'));
    if (firstVis && recs.size && frame - lastNew > 4) { firstVis = false; reflections.ask(); }
    lateLayers(dt || 0.016); pace(dt); pass('sync'); startTimer(); field.setConnections(plan, doorOpen);
    for (let k = look ? 6 : 1; k > 0 && reflections.queue.length; k--) reflections.step(capture);
    const inRoom = mirrors.exclusive(), lit = torch.update(dt, camera); if (lit) { const back = only(portals.start(torch.cam.position), torch.cam, null, 0, 'depth'); torch.render(scene, swap, solo); back(); } swap('main'); pass('torch');
    field.setWeights(); field.update(dt, lit); reflections.update(); post.expose(dt);
    frustum.setFromProjectionMatrix(pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    renderer.setClearColor(0x000000, 1); renderer.autoClear = true;
    pass('light'); contacts(); const list = mirrors.visible(camera, frustum); mirrors.live(false); shared.uPlane.value.y = 0; shared.tPlanar.value = null; if (list.length) mirrors.render(scene, camera, list, E.beforeMirror); mirrors.live(true); pass('mirrors');
    const here = portals.start(eyeV.setFromMatrixPosition(camera.matrixWorld)), fy = floorOf(eyeV.y); if (q.floor) mirrors.floor(scene, camera, fy, shared, (c) => { const a = only(here, c, fy, 0.11), b = noSmall(0.11); return () => { b(); a(); }; });
    pass('floor'); const back = only(here, camera); air?.update(time, RH, E.seen.has('outside')); renderer.setRenderTarget(post.main); renderer.clear(); renderer.render(scene, camera); back(); inRoom(); pass('picture'); post.meter(); post.finish(time, null); renderer.setRenderTarget(null); stopTimer();
    stats.calls = renderer.info.render.calls; stats.triangles = renderer.info.render.triangles; stats.pieces = batches.count; stats.cpuMs = stats.cpuMs * 0.9 + (performance.now() - t0) * 0.1;
    if (waiters.length) { const idle = !reflections.queue.length && !loader.pending && !firstVis && !needed(); waiters = waiters.filter((w) => { if (!idle && (w.late = (w.late ?? 0) + 1) < 400) return true; if (w.n === 0) post.jump(); return ++w.n < 14 || (post.snap > 0 && w.n < 60) ? true : (w.res(), false); }); }
  }

  const engine = {
    renderer, scene, camera, render, resize,
    setQuality(name) { q = QUALITY[name] ?? q; if (defs.SHADOW_TAPS !== q.taps) { defs.SHADOW_TAPS = q.taps; for (const e of mats.list) for (const m of e.all) { m.defines.SHADOW_TAPS = q.taps; m.needsUpdate = true; } } resize(cssW, cssH); },
    async warmup() { scan(); mats.syncAll(); await build(); },
    settle: () => new Promise((res) => waiters.push({ n: 0, res })),
    async loadRoom(id, entry) {
      const r = rooms.byId[id]; if (!r || !entry?.file) return null; const got = await loader.load(r, entry); const g = got.group; g.userData.room = r; g.visible = false; scene.add(g);
      r.loaded = g; r.lm = got.lm; if (got.layers.length && (got.probes || got.lm)) { if (got.probes) { r.baked = true; r.data = got.probes.data; r.n = got.probes.n; r.gmin = got.probes.min; r.gmax = got.probes.max; r.layers = got.layers; if (r.outside && entry.box) { r.min.set(entry.box[0][0], entry.box[0][2], -entry.box[1][1]); r.max.set(entry.box[1][0], entry.box[1][2], -entry.box[0][1]); } } else for (const l of got.layers) if (!r.layers.includes(l)) r.layers.push(l); }
      if (r.lm) { const order = got.layers.map((l) => r.layers.indexOf(l)); if (order.some((o, i) => o !== i)) { r.layers = [...got.layers, ...r.layers.filter((l) => !got.layers.includes(l))].slice(0, MAXL); r.baked = false; } }
      g.traverse((o) => { if (/^(co|sp)_/.test(o.name) && o.isMesh) { o.visible = false; o.userData.engine = true; } if (o.isMesh && /^mi_/.test(o.name)) mirrors.adopt(o); });
      r.lights = (entry.lights ?? []).filter((x) => ['point', 'flame', 'tube'].includes(x.type) && x.size && r.lm).map((x) => { const [a, b, c] = x.size, flat = Math.max((a + b) / 2 * c, Math.max(a, b) * c) * (x.type === 'tube' ? 1 : 0.76); return { ...x, I: x.power / (4 * Math.PI), rad: Math.sqrt(flat / Math.PI), L: x.power / (4 * Math.PI) / flat }; });
      for (const x of (entry.lights ?? []).filter((q) => ['point', 'flame', 'tube'].includes(q.type) && q.size)) { const [a, b, c] = x.size, L = x.power / (4 * Math.PI) / (Math.max(a, b) * c * 0.76); g.getObjectByName(x.id)?.traverse((o) => { if (o.isMesh && o.material?.emissive && o.material.emissiveIntensity > 0) { const m = o.material = o.material.clone(); m.userData.lamp = true; m.emissive.setRGB(...x.color); m.emissiveIntensity = Math.min(L, 900); } });
        if (x.type === 'flame') g.traverse((o) => { if (!o.isMesh || !/wickglow/.test(o.material?.name ?? '')) return; const m = o.material = o.material.clone(); m.userData.lamp = true; m.emissive.setRGB(1, 0.36, 0.08); m.emissiveIntensity = L * 0.05; m.emissiveMap = waxGlow(); o.userData.glow = x.layer; }); }      // the wax round the wick glows through
      lampTable();
      g.updateMatrixWorld(true); g.traverse((o) => { for (let p = o; p && p !== g; p = p.parent) if (/^(dy|ac|la|mi)_/.test(p.name)) return; o.matrixAutoUpdate = false; });
      g.traverse((o) => { if (o.isMesh && !o.userData.engine) register(o); }); mats.syncAll(); batches.build(id, g); await build();
      rebuild = true; reflections.ask(r); return { group: g, layers: got.layers };
    },
    unloadRoom(id) { const r = rooms.byId[id]; if (!r?.loaded) return; batches.drop(id); scene.remove(r.loaded); r.loaded.traverse((o) => { recs.delete(o); o.geometry?.dispose(); }); r.lm?.tLmE.value.dispose(); r.lm?.tLmW.value.dispose(); r.loaded = null; r.lm = null; },
    setLayer,
    addDynamic(o, opt = {}) { dynamic.add(o); o.userData.contact = !!opt.contact; if (opt.shadow === false) o.traverse((m) => { m.userData.noShadow = true; }); if (!o.parent) scene.add(o); return o; }, removeDynamic(o) { dynamic.delete(o); o.removeFromParent(); },
    torch: { set({ on, intensity, pose } = {}) { if (on !== undefined) torch.on = !!on; if (intensity !== undefined) torch.intensity = intensity; if (pose !== undefined) torch.pose = pose; }, get on() { return torch.on; }, light: torch },
    mirror: (id) => mirrors.handle(id),
    exposure: { kick: (ev, s) => post.kick(ev, s), reset: () => post.jump(), set fixed(v) { post.fixed = v; }, get value() { return post.exposure; }, set bias(v) { post.bias = v; } },
    info: () => ({ backend: 'webgl2', calls: stats.calls, triangles: stats.triangles, pieces: stats.pieces, cpuMs: +stats.cpuMs.toFixed(2), gpuMs: +gpuMs.toFixed(2), textures: renderer.info.memory.textures, textureMB: textureMB(), size: [W, H], drawn: [RW, RH], seen: [...(E.seen ?? [])], passes: { ...passes }, ev: +post.ev.toFixed(2), metered: +post.metered.toFixed(2), reflections: reflections.queue.length, gpu: gpuName }),
    texture: (url, o) => loader.texture(url, o), light: (p) => seen.light(p), recapture: (id) => reflections.ask(id ? rooms.byId[id] : undefined), internals: E,
  };
  E.torch = torch; const seen = new Seen(E); engine.isSeen = (o, opt) => seen.isSeen(o, opt); engine.isSeenInMirror = (o, id, opt) => (typeof id === 'object' && id ? seen.isSeenInMirror(o, null, id) : seen.isSeenInMirror(o, id, opt));
  const dbg = gl.getExtension('WEBGL_debug_renderer_info'), gpuName = gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
  function textureMB() { let b = 0; const seenT = new Set(); for (const e of mats.list) for (const k of ['tMap', 'tNrm', 'tOrm', 'tMacro', 'tEmap', 'tAlpha']) { const t = e.own[k].value; if (!t || seenT.has(t.source)) continue; seenT.add(t.source); const i = t.image; b += t.isCompressedTexture ? (t.mipmaps ?? []).reduce((s, m) => s + (m.data?.byteLength ?? 0), 0) : (i?.width ?? 0) * (i?.height ?? 0) * 5.33; } for (const r of rooms) b += r.lm?.bytes ?? 0; b += RW * RH * 8 * (q.samples + 1) * 2 + RW * RH * 4 * q.samples * 2; return Math.round(b / 1048576); }
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); stopped = true; console.error('[engine] graphics context lost', JSON.stringify({ frame, pass: Object.keys(passes).at(-1), now: E.now, rooms: rooms.filter((r) => r.loaded).map((r) => r.id).join(' ') })); }); canvas.addEventListener('webglcontextrestored', () => { if (!look) location.reload(); });
  ctx.events?.on?.('settings', ({ key, value }) => { if (key === 'quality') engine.setQuality(value); if (key === 'resolution') resize(cssW, cssH); });
  return engine;
}
export { nearestRoom };
