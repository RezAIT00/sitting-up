// Numbers instead of opinions. In the page: (await import('./src/engine/selftest.js')).run(__game.ctx)  -> isSeen, mirrors, leaks, doorways, speed.
import * as THREE from 'three';
const half = THREE.DataUtils.fromHalfFloat;
const tick = () => new Promise((r) => requestAnimationFrame(r)), P = (x, y, z) => new THREE.Vector3(x, z, -y);
export async function run(ctx, { speed = [[2560, 1440]], frames = 30, only = null } = {}) {
  const e = ctx.engine, E = e.internals, R = e.renderer, cam = e.camera, out = {}, want = (k) => !only || only.includes(k), t = E.torch, old = { p: cam.position.clone(), q: cam.quaternion.clone(), pose: t.pose, on: t.on };
  const aim = (x, y, z, yaw, pitch = 0) => { cam.position.copy(P(x, y, z)); const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180; cam.lookAt(cam.position.clone().add(new THREE.Vector3(Math.cos(a) * Math.cos(b), Math.sin(b), -Math.sin(a) * Math.cos(b)))); cam.updateMatrixWorld(); };
  const draw = (n = 1, dt = 0.016) => { for (let i = 0; i < n; i++) e.render(dt); }, body = (x, y, z) => [0.15, 0.6, 1.1, 1.5].map((h) => P(x, y, z + h));
  const say = (r) => `${r.seen ? 'SEEN' : 'no'} view=${+r.inView} clear=${+r.clear} lit=${r.lit.toFixed(2)}${r.mirror ? ` in ${r.mirror}` : ''}`;
  if (want('seen')) {
    ctx.player?.torch?.(false); for (let i = 0; i < 10; i++) await tick(); t.on = false;      // the game sets the torch again every frame, so switch the player's own one off aim(5.4, 1.2, 1.62, 90); draw(2); const s = out.seen = {};
    s.hallInFront = say(e.isSeen(body(5.3, 4.0, 0))); s.hallBehindMe = say(e.isSeen(body(5.4, 0.5, 0))); s.kitchenBehindWall = say(e.isSeen(body(2.2, 7.5, 0)));
    ctx.lights?.power?.(false); draw(1); for (let i = 0; i < 40; i++) await tick(); aim(5.4, 1.2, 1.62, 90); draw(1); s.hallPowerOff = say(e.isSeen(body(5.3, 4.0, 0))); t.pose = null; t.on = true; t.intensity = 1; draw(8); s.hallPowerOffTorch = say(e.isSeen(body(5.4, 4.0, 0))); t.on = false; ctx.lights?.power?.(true);
    for (let i = 0; i < 20; i++) await tick(); aim(6.3, 2.2, 1.62, -85); draw(1); s.mirrorBehindMe = say(e.isSeenInMirror(body(6.0, 3.6, 0), 'hall')); s.mirrorInLivingRoom = say(e.isSeenInMirror(body(2, 2, 0), 'hall')); s.directBehindMe = say(e.isSeen(body(6.0, 3.6, 0)));
    aim(3.0, 3.95, 4.57, 0); draw(1); s.vanityBedBehindMe = say(e.isSeenInMirror(body(1.6, 3.6, 2.95), 'vanity')); s.vanityOutsideDoor = say(e.isSeenInMirror(body(5.5, 2, 2.95), 'vanity'));
  }
  if (want('leak')) {
    ctx.lights?.power?.(false); for (let i = 0; i < 10; i++) await tick(); t.pose = null; aim(5.4, 1.2, 1.5, 88, -12); t.on = true; t.k = 1; for (let i = 0; i < 30; i++) { aim(5.4, 1.2, 1.5, 88, -12); t.pose = null; t.on = true; t.intensity = 1; draw(1); }
    const rt = E.field.rt[0], w = rt.width, h = rt.height, b = new Uint16Array(w * h * 4); try { R.readRenderTargetPixels(rt, 0, 0, w, h, b, undefined, 0); } catch (x) { out.leakError = String(x); }
    const l = out.bounce = {}; for (const r of E.rooms) { let m = 0, s = 0, n = 0; for (let y = 0; y < r.at.h; y++) for (let x = 0; x < r.at.w; x++) { const o = ((r.at.y + y) * w + r.at.x + x) * 4, v = 0.2126 * half(b[o]) + 0.7152 * half(b[o + 1]) + 0.0722 * half(b[o + 2]); s += v; m = Math.max(m, v); n++; } l[r.id] = `mean ${(s / n).toExponential(1)} max ${m.toExponential(1)}`; }
    l.doors = Object.fromEntries((ctx.plan.doors ?? []).map((d) => [d.id, +(ctx.world.doors.get(d.id)?.open ?? -1).toFixed(2)])); ctx.lights?.power?.(true); t.on = false; for (let i = 0; i < 10; i++) await tick();
  }
  if (want('doorway')) {                                        // a hair to either side of a threshold: the picture must hardly change
    const gl = R.getContext(), size = R.getDrawingBufferSize(new THREE.Vector2()), grab = () => { const b = new Uint8Array(size.x * size.y * 4); R.setRenderTarget(null); gl.readPixels(0, 0, size.x, size.y, gl.RGBA, gl.UNSIGNED_BYTE, b); return b; }, d = out.doorway = {};
    for (const [n, a] of Object.entries({ livingHall: [4.68, 3.2, 1.62, 40], hallLanding: null, control: [2.5, 2.5, 1.62, 40] })) { if (!a) continue; const pics = []; e.exposure.fixed = 1; for (const k of [-0.02, 0, 0.02]) { aim(a[0] + k, a[1], a[2], a[3]); draw(2, 0); pics.push([grab(), [...E.seen].join(' ')]); } const diff = (p, q) => { let s = 0; for (let i = 0; i < p.length; i += 4) s += Math.abs(p[i + 1] - q[i + 1]); return +(s / (p.length / 4)).toFixed(2); }; d[n] = { step1: diff(pics[0][0], pics[1][0]), step2: diff(pics[1][0], pics[2][0]), rooms: pics.map((x) => x[1]) }; }
    e.exposure.fixed = null;
  }
  if (want('speed')) {
    out.speed = {}; const canvas = R.domElement, cw = canvas.clientWidth, ch = canvas.clientHeight;
    for (const pre of 'pre' in E ? [true, false] : [null]) for (const [w, h] of speed) for (const [name, a, torch] of [['hallMirror', [5.6, 3.4, 1.62, -75, -4], 0], ['hallTorch', [5.3, 1.2, 1.62, 80, -6], 1], ['livingTorch', [1.2, 2.2, 1.62, 45, -12], 1], ['nanaVanity', [3, 3.9, 4.57, 2, -8], 0]]) {
      if (pre === false && !/livingTorch|nanaVanity/.test(name)) continue; if (pre !== null) E.pre = pre; e.resize(w, h); const cpu = []; for (let i = 0; i < frames; i++) { aim(...a); t.pose = null; t.on = !!torch; t.intensity = 1; const t0 = performance.now(); e.render(0.016); cpu.push(performance.now() - t0); await tick(); } cpu.sort((x, y) => x - y); const i = e.info(); out.speed[`${name} ${w}x${h}${pre === false ? ' nopre' : ''}`] = { cpu: +cpu[cpu.length >> 1].toFixed(1), gpu: i.gpuMs, calls: i.calls, mtri: +(i.triangles / 1e6).toFixed(2), pieces: E.stats?.pieces, passes: i.passes };
      if (pre !== false && E.batches) { const S = E.split = { torch: [], light: [], mirrors: [], floor: [], picture: [], post: [] }; for (let i = 0; i < 24; i++) { aim(...a); t.on = !!torch; e.render(0.016); await tick(); } for (let i = 0; i < 6; i++) await tick(); e.render(0.016); E.split = null; out.speed[`${name} ${w}x${h}`].gpuPasses = Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v.length ? +v.sort((x, y) => x - y)[v.length >> 1].toFixed(2) : null])); }
    }
    if ('pre' in E) E.pre = true; e.resize(cw, ch); out.textureMB = e.info().textureMB; out.gpu = e.info().gpu;
  }
  cam.position.copy(old.p); cam.quaternion.copy(old.q); t.pose = old.pose; t.on = old.on; return JSON.stringify(out);
}
