// You: a body in a house. Walking, stairs, head, leaning in, sitting down.
import * as THREE from 'three';
import { clamp, damp, smooth, lerp, wrap, P } from './core.js';

const EYE = 1.62, DEG = Math.PI / 180;
const v0 = new THREE.Vector3(), v1 = new THREE.Vector3();

export function makePlayer(ctx) {
  const w = ctx.world, s = ctx.settings;
  const st = { vx: 0, vz: 0, phase: 0, foot: 0, sway: 0, eyeY: EYE, baseY: 0, lean: null, leanK: 0, leanGoal: 0, kick: [], shake: null, look: null, walk: null, free: 0, limit: null, limitYaw: 0, breathe: 0, lastStair: null, still: 0, height: EYE, torchDip: null, heave: 0, turnV: 0, roll: 0, wind: 0, air: 0, blow: 0, amp: 1, ampTo: 1, stride: 1, side: 1, brushT: 0, lagY: 0, lagP: 0, fear: 0, dread: 0 };
  const p = {
    arm: { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0 }, lookScale: 1, get wind() { return st.wind; }, get fear() { return st.fear; },
    pos: new THREE.Vector3(), eye: new THREE.Vector3(), forward: new THREE.Vector3(0, 0, -1), yaw: 0, pitch: 0, room: 'hall', speed: 0, moving: false,
    torchOn: false, torchLevel: 0, controlled: true, height: EYE, sitting: false, cameraFree: false, state: st,
    control(on) { p.controlled = !!on; if (!on) { st.vx = st.vz = 0; } },
    place(v, yawDeg, pitchDeg = 0) { p.pos.copy(v); p.pos.y = w.floorY(v0.copy(v).setY(v.y + 0.1)); st.baseY = p.pos.y; st.vx = st.vz = 0; if (yawDeg !== undefined) p.yaw = (yawDeg - 90) * DEG; p.pitch = pitchDeg * DEG; st.look = st.walk = st.lean = null; st.leanK = st.leanGoal = 0; st.kick.length = 0; st.limit = null; st.roll = 0; p.sitting = false; st.height = p.height = EYE; p.cameraFree = false; const r = w.roomAt(p.pos); if (r) p.room = r; compose(0); },
    lookAt(v, seconds = 0.6, o = {}) { const force = o.force ?? 1; st.look = { v: v.isObject3D ? v : v.clone(), t: 0, d: Math.max(0.01, seconds), force, y0: p.yaw, p0: p.pitch, keep: !!o.keep }; return ctx.wait(seconds); },
    release() { st.look = null; st.walk = null; },
    moveTo(v, seconds = 1, o = {}) { st.walk = { a: p.pos.clone(), b: v.clone(), t: 0, d: Math.max(0.01, seconds), raw: !!o.raw }; return ctx.wait(seconds); },
    lean(v, amount = 1) { st.lean = v ? (st.lean ?? new THREE.Vector3()).copy(v.isObject3D ? v.getWorldPosition(v1) : v) : st.lean; st.leanGoal = v ? amount : 0; },
    stance(h, seconds = 0.8) { st.height = h; st.stanceRate = 3 / Math.max(0.05, seconds); },
    shake(strength = 0.5, seconds = 0.4) { st.shake = { a: strength, t: 0, d: seconds }; },
    kick(a = 2, yaw = 0) { const o = typeof a === 'object' ? a : { pitch: a, yaw }; st.kick.push({ pitch: (o.pitch ?? (o.up ?? 0)) * DEG, yaw: (o.yaw ?? 0) * DEG, roll: (o.roll ?? 0) * DEG, back: o.back ?? 0, t: 0, d: (o.ms ?? 450) / 1000 }); },
    startle(n = 1) { p.kick({ pitch: 1.6 * n, roll: (ctx.rand() - 0.5) * 2.4 * n, back: 0.035 * n, ms: 420 + 120 * n }); p.shake(0.18 * n, 0.5); st.dread = Math.max(st.dread, clamp(0.45 * n)); ctx.hands?.act?.('startle', n); ctx.events.emit('startle', { strength: n }); },
    limit(o) { st.limit = o; st.limitYaw = p.yaw; },
    torchFail(seconds = 0.5, depth = 1) { st.torchDip = { t: 0, d: seconds, k: depth }; ctx.events.emit('dark', { room: p.room, seconds, torch: true }); },
    torch(on) { if (on === p.torchOn) return; p.torchOn = on; ctx.audio?.play?.('torch_click', { gain: 0.6 }); ctx.events.emit('torch', { on }); },
    look: (o) => p.lookAt(o.at, (o.ms ?? 600) / 1000, { force: o.strength ?? 1 }), lock: (o) => p.limit(o),
    get kicked() { return st.kick.length > 0; },
  };

  function compose(dt) {
    const h = p.height, sway = ctx.flags.look ? 0 : s.get('headSway') ?? 1, still = clamp(1 - p.speed / 0.4), t = ctx.time.now;
    const k = clamp(p.speed / 1.35, 0, 1.35) * sway * st.amp, f = st.phase * Math.PI * 2;                   // one phase = one step
    let bobY = -Math.abs(Math.sin(f / 2)) * 0.0 + (Math.cos(f) * -0.0092 - 0.0035) * k, bobX = Math.sin(f / 2) * 0.0075 * k * st.side;
    if (k > 0.01) { bobX += Math.sin(t * 2.3 + Math.sin(t * 0.9) * 2) * 0.0026 * k; bobY += Math.sin(t * 3.7 + Math.sin(t * 1.3)) * 0.0011 * k; }
    bobY += Math.sin(st.air * Math.PI * 2) * 0.0065 * st.wind * sway + Math.sin(t * 1.55) * 0.0022 * still * sway; bobX += Math.sin(t * 0.61 + 1) * 0.0016 * still * sway;
    let yaw = p.yaw, pitch = p.pitch, roll = st.roll + Math.sin(f / 2) * 0.0022 * k, back = 0;
    pitch += Math.cos(f + 0.6) * 0.0016 * k + Math.sin(t * 0.83) * 0.0011 * still * sway; yaw += Math.sin(t * 0.47) * 0.0013 * still * sway;
    for (const q of st.kick) { const u = q.t / q.d, e = u < 0.16 ? smooth(u / 0.16) : Math.exp(-(u - 0.16) * 4.2) * Math.cos((u - 0.16) * 5) * (1 - clamp((u - 0.7) / 0.3)); pitch += q.pitch * e; yaw += q.yaw * e; roll += q.roll * e; back += q.back * e; }
    if (st.shake) { const u = 1 - st.shake.t / st.shake.d, a = st.shake.a * u * u * 0.02; pitch += Math.sin(t * 71) * a; yaw += Math.sin(t * 57 + 2) * a * 0.8; roll += Math.sin(t * 43) * a * 0.6; }
    p.eye.set(p.pos.x + Math.cos(yaw) * bobX, st.baseY + h + bobY + st.heave, p.pos.z - Math.sin(yaw) * bobX);
    if (st.lean && st.leanK > 0.002) { v0.copy(st.lean).sub(p.eye); const d = v0.length(), go = Math.min(0.42, Math.max(0, d - 0.42)) * st.leanK; if (d > 0.01) p.eye.addScaledVector(v0, go / d); }
    p.forward.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
    if (back) p.eye.addScaledVector(p.forward, -back);
    if (!p.cameraFree) { const c = ctx.camera; c.position.copy(p.eye); c.rotation.set(pitch, yaw, roll, 'YXZ'); const fov = s.get('fov') - 3.2 * st.leanK; if (Math.abs(c.fov - fov) > 0.01 && !p.fovLocked) { c.fov = fov; c.updateProjectionMatrix(); } c.updateMatrixWorld(); }
  }

  p.update = (dt) => {
    if (dt <= 0) { compose(0); return; }
    const inp = ctx.input.state, can = p.controlled && !st.walk, lim = st.limit;
    // --- head ---
    let dy = 0, dp = 0;
    if (p.controlled) { dy = -inp.lookX * p.lookScale; dp = -inp.lookY * p.lookScale; }
    if (st.look) { const L = st.look; L.t += dt; const target = L.v.isObject3D ? L.v.getWorldPosition(v1) : L.v; v0.copy(target).sub(p.eye); const ty = Math.atan2(-v0.x, -v0.z), tp = Math.atan2(v0.y, Math.hypot(v0.x, v0.z)), u = clamp(L.t / L.d);
      if (L.force >= 1) { const e = smooth(u); p.yaw = L.y0 + wrap(ty - L.y0) * e; p.pitch = lerp(L.p0, tp, e); dy = dp = 0; } else { const r = (L.force * 4.5) / L.d; dy += wrap(ty - p.yaw) * (1 - Math.exp(-r * dt)); dp += (tp - p.pitch) * (1 - Math.exp(-r * dt)); }
      if (u >= 1 && !L.keep) st.look = null; }
    p.yaw = wrap(p.yaw + dy); p.pitch = clamp(p.pitch + dp, -1.42, 1.38);
    if (lim?.turnDeg !== undefined) { const m = lim.turnDeg * DEG, d = wrap(p.yaw - st.limitYaw); if (Math.abs(d) > m) p.yaw = wrap(st.limitYaw + clamp(d, -m, m)); }
    st.turnV = damp(st.turnV, dy / dt, 10, dt);
    // --- legs ---
    const onStair = w.stairAt(p.pos); let fx = 0, fz = 0; { const s = Math.hypot(st.vx, st.vz), a = v1.copy(p.pos); if (!onStair && s > 0.2) { a.x += (st.vx / s) * 0.42; a.z += (st.vz / s) * 0.42; a.y = w.floorY(a.setY(p.pos.y + 0.2)); } st.stairK = damp(st.stairK ?? 0, onStair || (s > 0.2 && w.stairAt(a)) ? 1 : 0, 11, dt); } // you see the first step coming
    if (can && !p.sitting) { let f = clamp(inp.forward, -1, 1), r = clamp(inp.right, -1, 1); const l = Math.hypot(f, r); if (l > 1) { f /= l; r /= l; }
      const slow = (lim?.move ?? 1) * (st.lean && st.leanGoal > 0.5 ? 0.35 : 1), stairs = (inp.run ? 1.0 : climbing(f) ? 0.5 : 0.56) * (1 - (onStair ? 0.2 : 0) * Math.cos(st.phase * Math.PI * 2)),   // two steps a second up, a little faster down, each step takes your weight
        v = lerp(inp.run ? 2.25 - 0.4 * smooth((st.wind - 0.6) / 0.4) : 1.34, stairs, st.stairK) * (f < -0.1 ? 0.72 : 1) * slow;
      fx = (-Math.sin(p.yaw) * f + Math.cos(p.yaw) * r) * v; fz = (-Math.cos(p.yaw) * f - Math.sin(p.yaw) * r) * v; }
    const rate = Math.hypot(fx, fz) > Math.hypot(st.vx, st.vz) ? 7.5 : 10.5; st.vx = damp(st.vx, fx, rate, dt); st.vz = damp(st.vz, fz, rate, dt); if (Math.hypot(st.vx, st.vz) < 0.004) st.vx = st.vz = 0;
    const old = v1.copy(p.pos), ox = old.x, oz = old.z;
    if (st.walk) { const q = st.walk; q.t += dt; const e = smooth(q.t / q.d); p.pos.lerpVectors(q.a, q.b, e); if (!q.raw) p.pos.y = w.floorY(v0.copy(p.pos).setY(p.pos.y + 0.2)); if (q.t >= q.d) st.walk = null; }
    else if (!p.sitting) { p.pos.copy(w.move(p.pos, v0.set(st.vx * dt, 0, st.vz * dt))); shoulder(dt, ox, oz); }
    const dist = Math.hypot(p.pos.x - ox, p.pos.z - oz); p.speed = damp(p.speed, dist / dt, 14, dt); p.moving = p.speed > 0.12;
    if (!st.walk && dist / dt < Math.hypot(st.vx, st.vz) * 0.4) { st.vx *= 0.6; st.vz *= 0.6; }
    // --- steps ---
    const now = w.stairAt(p.pos), rate2 = (inp.run ? 0.82 : 0.68) * st.stride;
    if (now || st.lastStair) { const n = now?.n ?? (st.lastStair?.n ?? 0), was = st.lastStair?.n; st.phase += (dist / 0.25) * 1; if (now && was !== undefined && n !== was) step(now); else if (!!now !== !!st.lastStair) step(now); st.lastStair = now; }
    else if (dist > 0) { const a = Math.floor(st.phase); st.phase += dist / rate2; if (Math.floor(st.phase) !== a) step(null); st.still = 0; }
    if (p.speed < 0.08) { st.still += dt; if (st.still > 0.25 && st.phase % 1 > 0.35 && st.stepping) { step(null, 0.4); } if (st.still > 0.2) { st.phase = Math.round(st.phase); st.stepping = false; } } else st.stepping = true;
    // --- height, lean, knocks ---
    st.baseY = damp(st.baseY, p.pos.y, onStair ? 11 : 16, dt); if (Math.abs(st.baseY - p.pos.y) > 0.6) st.baseY = p.pos.y;
    p.height = damp(p.height, st.height, st.stanceRate ?? 5, dt); st.leanK = damp(st.leanK, st.leanGoal, 5.5, dt); if (st.leanGoal === 0 && st.leanK < 0.003) { st.lean = null; st.leanK = 0; }
    const side = clamp(-(st.vx * Math.cos(p.yaw) - st.vz * Math.sin(p.yaw)) * 0.004 + st.turnV * 0.0012, -0.012, 0.012); st.roll = damp(st.roll, side * (s.get('headSway') ?? 1), 6, dt);
    for (const q of st.kick) q.t += dt; st.kick = st.kick.filter((q) => q.t < q.d); if (st.shake && (st.shake.t += dt) >= st.shake.d) st.shake = null;
    const r = w.roomAt(p.pos); if (r && r !== p.room) { const from = p.room; p.room = r; ctx.events.emit('room', { id: r, from, to: r }); }
    lungs(dt, inp); arms(dt, dy, dp);
    // --- flashlight ---
    let level = p.torchOn ? 1 : 0; if (st.torchDip) { st.torchDip.t += dt; const u = st.torchDip.t / st.torchDip.d; if (u >= 1) st.torchDip = null; else level *= st.torchDip.k >= 1 ? 0 : 1 - st.torchDip.k * (0.75 + 0.25 * Math.sign(Math.sin(u * 40))); } p.torchLevel = st.torchDip?.k >= 1 ? 0 : damp(p.torchLevel, level, 45, dt); if (p.torchLevel < 0.002) p.torchLevel = 0;
    compose(dt); ctx.hands?.step?.(st.phase, p.speed);
  };
  // both stairs climb north on the map (main) and north from the basement: up means walking towards -z
  const climbing = (f) => (Math.cos(p.yaw) * f > 0);
  // running takes breath, on stairs more; you hear it best when you stop
  function lungs(dt, inp) { const hard = p.speed > 1.55 || (inp.run && p.speed > 0.7 && w.stairAt(p.pos)); st.wind = clamp(st.wind + (hard ? dt / (w.stairAt(p.pos) ? 5 : 8) : -dt / (p.speed < 0.2 ? 13 : 18)));
    if (st.wind < 0.02) { st.air = 0; st.blow = 0; return; } const was = st.air; st.air += dt / lerp(3.2, 1.3, st.wind); if (st.air >= 1) st.air -= 1; if (st.wind < 0.2 || ctx.scares?.kit?.big?.()) return;
    const k = clamp((st.wind - 0.2) / 0.6) * (hard ? 0.55 : 1), at = (x) => (was < x && st.air >= x) || (was > st.air && (x > was || x <= st.air)); for (const [x, phase] of [[0.02, 'in'], [0.46, 'out']]) if (at(x)) { ctx.events.emit('breath', { phase, k }); if (!ctx.audio?.foley?.has?.('breath')) ctx.audio?.play?.('you_breath_after', { gain: k * (phase === 'in' ? 0.7 : 1.15), rate: phase === 'in' ? 1.22 : 0.92 }); if (k > 0.5 && phase === 'out') ctx.events.emit('noise', { pos: p.pos, level: 0.12 + 0.2 * k, what: 'breath', by: 'player' }); } }
  // you do not stop dead at a door frame: the shoulder slides along it and the frame turns you through
  function shoulder(dt, ox, oz) { st.brushT = Math.max(0, st.brushT - dt); const v = Math.hypot(st.vx, st.vz); if (v < 0.35 || dt <= 0) return; const nx = st.vx / v, nz = st.vz / v, gone = ((p.pos.x - ox) * nx + (p.pos.z - oz) * nz) / (v * dt); if (gone > 0.93) return; const door = doorway(p.pos); if (!door) return;
    const rx = -nz, rz = nx; if (gone < 0.8) for (const s of [0.05, -0.05, 0.1, -0.1, 0.16, -0.16, 0.22, -0.22, 0.28, -0.28]) { v0.set(p.pos.x + rx * s + nx * 0.17, p.pos.y, p.pos.z + rz * s + nz * 0.17); if (w.blockedAt(v0)) continue; const go = Math.sign(s) * Math.min(Math.abs(s), 0.85 * dt); p.pos.copy(w.move(p.pos, v0.set(rx * go + nx * v * dt * 0.55, 0, rz * go + nz * v * dt * 0.55))); hit(-Math.sign(s), v); return; }
    if (gone < 0.93) { v0.set(p.pos.x + rx * 0.03, p.pos.y, p.pos.z + rz * 0.03); hit(w.blockedAt(v0, 0.225) ? 1 : -1, v * 0.7); } }
  function hit(side, v) { if (st.brushT > 0) return; st.brushT = 0.9; const strength = clamp(v / 1.6); p.kick({ roll: side * 0.55 * strength, yaw: side * 0.5 * strength, ms: 420 }); ctx.events.emit('brush', { pos: p.pos.clone().setY(p.pos.y + 1.3), side, strength }); if (!ctx.audio?.foley?.has?.('brush')) ctx.audio?.play?.('cloth_brush', { at: p.pos.clone().setY(p.pos.y + 1.3), gain: 0.35 + 0.5 * strength, rate: 1.1 }); }
  const frames = ctx.plan.doors.map((d) => { const c = (a) => (a[0] + a[1]) / 2, z = d.id === 'basement' ? 0 : ctx.plan.rooms[d.a].z, h = P(d.axis === 'x' ? c(d.at) : c(d.span), d.axis === 'x' ? c(d.span) : c(d.at), z); return { h, r: Math.abs(d.span[1] - d.span[0]) / 2 + 0.34 }; });
  const doorway = (q) => frames.find((f) => Math.abs(q.y - f.h.y) < 0.6 && Math.hypot(q.x - f.h.x, q.z - f.h.z) < f.r);
  // your arms hang behind the view a little, swing with the step, and tremble when you are afraid. The hands and the beam use this.
  function arms(dt, dy, dp) { const a = p.arm, t = ctx.time.now, N = ctx.nana, hunt = N?.mode === 'hunt', close = hunt ? clamp(1.2 - (N.straight ?? N.distance ?? 9) / 6) : 0; st.dread = Math.max(0, st.dread - dt / 9); const f = clamp(Math.max((ctx.director?.tension ?? 0) / 130, close, st.dread) * (ctx.flags.look ? 0 : 1)); st.fear = damp(st.fear, f, f > st.fear ? 3 : 0.7, dt); const F = st.fear * st.fear, sway = ctx.settings.get('headSway') ?? 1;
    st.lagY = damp(clamp(st.lagY - dy * 0.62, -0.16, 0.16), 0, 7.5, dt); st.lagP = damp(clamp(st.lagP - dp * 0.55, -0.11, 0.11), 0, 8.5, dt); st.amp = damp(st.amp, st.ampTo, 7, dt); const k = clamp(p.speed / 1.35, 0, 1.4) * st.amp * sway, w2 = st.phase * Math.PI, b = Math.sin(st.air * Math.PI * 2) * st.wind;
    const n = (q, s) => Math.sin(t * q + s) * 0.6 + Math.sin(t * q * 1.73 + s * 2.1) * 0.4;
    a.yaw = st.lagY + Math.sin(w2) * 0.011 * k + n(0.7, 1) * 0.004 + F * (n(8.7, 2) * 0.0085 + n(2.1, 5) * 0.012); a.pitch = st.lagP + Math.cos(w2 * 2) * 0.008 * k + n(0.9, 3) * 0.003 + b * 0.012 + F * (n(9.9, 4) * 0.0085 + n(1.7, 7) * 0.009); a.roll = st.lagY * 0.35 + F * n(7.3, 6) * 0.01;
    a.x = Math.sin(w2) * 0.0055 * k - st.lagY * 0.05; a.y = -Math.abs(Math.cos(w2)) * 0.006 * k + b * 0.005 + n(1.5, 2) * 0.0012 + F * n(11, 1) * 0.0012; a.z = 0; ctx.hands?.fear?.(st.fear); reach(dt); }
  // Close to a wall your hands come in. Hand, phone, card and lamp shrink towards the eye: in the picture they stay exactly as they are, but nothing can cut through them any more.
  const RAYS = [[0, 0], [0.3, 0], [-0.3, 0], [0, -0.3], [0.28, -0.28], [-0.28, -0.28]]; let near = 1;
  function reach(dt) { const h = ctx.hands, act = h?.action && h.action !== 'startle' && !h.held, need = h?.held && !p.torchOn ? 0.35 : 0.44; let air = 0.8; const to = p.eye.clone();
    for (const [dy, dp] of RAYS) { const yaw = p.yaw + dy, pit = clamp(p.pitch + dp, -1.5, 1.5), c = Math.cos(pit); to.set(p.eye.x - Math.sin(yaw) * c * 0.8, p.eye.y + Math.sin(pit) * 0.8, p.eye.z - Math.cos(yaw) * c * 0.8); const hit = w.lineHit(p.eye, to); if (hit) air = Math.min(air, hit.t * 0.8 * Math.cos(dy) * Math.cos(dp)); }
    p.air = air; const k = act ? 1 : clamp((air - 0.03) / need, 0.29, 1); near = damp(near, k, k < near ? 30 : 6, dt); if (near > 0.998) near = 1; p.arm.near = near; if (h?.root) { h.root.scale.setScalar(near); p.arm.x *= near; p.arm.y *= near; } }
  function step(stair, soft = 1) { st.foot ^= 1; st.ampTo = 0.72 + 0.5 * ctx.rand(); st.stride = 0.95 + 0.1 * ctx.rand(); st.side = 0.7 + 0.6 * ctx.rand(); if (!stair && p.speed > 1.7) ctx.events.emit('noise', { pos: p.pos, level: 0.3, what: 'run', by: 'player' }); ctx.events.emit('step', { pos: p.pos.clone(), surface: w.surfaceAt(p.pos), foot: st.foot, speed: p.speed * soft, stair: stair?.n ?? null, stairs: stair?.id ?? null, stairIndex: stair?.n ?? null, room: p.room }); }
  p.eyeAt = (yawDeg) => (yawDeg - 90) * DEG; p.P = P;
  return p;
}
