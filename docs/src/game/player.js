// You: a body in a house. Walking, stairs, head, leaning in, sitting down.
import * as THREE from 'three';
import { clamp, damp, smooth, lerp, wrap, P } from './core.js';

const EYE = 1.62, DEG = Math.PI / 180;
const v0 = new THREE.Vector3(), v1 = new THREE.Vector3();

export function makePlayer(ctx) {
  const w = ctx.world, s = ctx.settings;
  const st = { vx: 0, vz: 0, phase: 0, foot: 0, sway: 0, eyeY: EYE, baseY: 0, lean: null, leanK: 0, leanGoal: 0, kick: [], shake: null, look: null, walk: null, free: 0, limit: null, limitYaw: 0, breathe: 0, lastStair: null, still: 0, height: EYE, torchDip: null, heave: 0, turnV: 0, roll: 0 };
  const p = {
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
    startle(n = 1) { p.kick({ pitch: 1.6 * n, roll: (ctx.rand() - 0.5) * 2.4 * n, back: 0.035 * n, ms: 420 + 120 * n }); p.shake(0.18 * n, 0.5); ctx.hands?.act?.('startle', n); ctx.events.emit('startle', { strength: n }); },
    limit(o) { st.limit = o; st.limitYaw = p.yaw; },
    torchFail(seconds = 0.5, depth = 1) { st.torchDip = { t: 0, d: seconds, k: depth }; ctx.events.emit('dark', { room: p.room, seconds, torch: true }); },
    torch(on) { if (on === p.torchOn) return; p.torchOn = on; ctx.audio?.play?.('torch_click', { gain: 0.6 }); ctx.events.emit('torch', { on }); },
    look: (o) => p.lookAt(o.at, (o.ms ?? 600) / 1000, { force: o.strength ?? 1 }), lock: (o) => p.limit(o),
    get kicked() { return st.kick.length > 0; },
  };

  function compose(dt) {
    const h = p.height, sway = ctx.flags.look ? 0 : s.get('headSway') ?? 1, still = clamp(1 - p.speed / 0.4), t = ctx.time.now;
    const k = clamp(p.speed / 1.35, 0, 1.35) * sway, f = st.phase * Math.PI * 2;                   // one phase = one step
    let bobY = -Math.abs(Math.sin(f / 2)) * 0.0 + (Math.cos(f) * -0.0115 - 0.004) * k, bobX = Math.sin(f / 2) * 0.0085 * k;
    bobY += Math.sin(t * 1.55) * 0.0022 * still * sway; bobX += Math.sin(t * 0.61 + 1) * 0.0016 * still * sway;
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
    if (p.controlled) { dy = -inp.lookX; dp = -inp.lookY; }
    if (st.look) { const L = st.look; L.t += dt; const target = L.v.isObject3D ? L.v.getWorldPosition(v1) : L.v; v0.copy(target).sub(p.eye); const ty = Math.atan2(-v0.x, -v0.z), tp = Math.atan2(v0.y, Math.hypot(v0.x, v0.z)), u = clamp(L.t / L.d);
      if (L.force >= 1) { const e = smooth(u); p.yaw = L.y0 + wrap(ty - L.y0) * e; p.pitch = lerp(L.p0, tp, e); dy = dp = 0; } else { const r = (L.force * 4.5) / L.d; dy += wrap(ty - p.yaw) * (1 - Math.exp(-r * dt)); dp += (tp - p.pitch) * (1 - Math.exp(-r * dt)); }
      if (u >= 1 && !L.keep) st.look = null; }
    p.yaw = wrap(p.yaw + dy); p.pitch = clamp(p.pitch + dp, -1.42, 1.38);
    if (lim?.turnDeg !== undefined) { const m = lim.turnDeg * DEG, d = wrap(p.yaw - st.limitYaw); if (Math.abs(d) > m) p.yaw = wrap(st.limitYaw + clamp(d, -m, m)); }
    st.turnV = damp(st.turnV, dy / dt, 10, dt);
    // --- legs ---
    const onStair = w.stairAt(p.pos); let fx = 0, fz = 0; { const s = Math.hypot(st.vx, st.vz), a = v1.copy(p.pos); if (!onStair && s > 0.2) { a.x += (st.vx / s) * 0.42; a.z += (st.vz / s) * 0.42; a.y = w.floorY(a.setY(p.pos.y + 0.2)); } st.stairK = damp(st.stairK ?? 0, onStair || (s > 0.2 && w.stairAt(a)) ? 1 : 0, 11, dt); } // you see the first step coming
    if (can && !p.sitting) { let f = clamp(inp.forward, -1, 1), r = clamp(inp.right, -1, 1); const l = Math.hypot(f, r); if (l > 1) { f /= l; r /= l; }
      const slow = (lim?.move ?? 1) * (st.lean && st.leanGoal > 0.5 ? 0.35 : 1), stairs = (inp.run ? 1.12 : climbing(f) ? 0.68 : 0.76) * (1 - (onStair ? 0.16 : 0) * Math.cos(st.phase * Math.PI * 2)),   // 2.7 steps a second up, a little faster down, each step takes your weight
        v = lerp(inp.run ? 2.25 : 1.38, stairs, st.stairK) * (f < -0.1 ? 0.72 : 1) * slow;
      fx = (-Math.sin(p.yaw) * f + Math.cos(p.yaw) * r) * v; fz = (-Math.cos(p.yaw) * f - Math.sin(p.yaw) * r) * v; }
    const rate = Math.hypot(fx, fz) > Math.hypot(st.vx, st.vz) ? 7.5 : 10.5; st.vx = damp(st.vx, fx, rate, dt); st.vz = damp(st.vz, fz, rate, dt); if (Math.hypot(st.vx, st.vz) < 0.004) st.vx = st.vz = 0;
    const old = v1.copy(p.pos), ox = old.x, oz = old.z;
    if (st.walk) { const q = st.walk; q.t += dt; const e = smooth(q.t / q.d); p.pos.lerpVectors(q.a, q.b, e); if (!q.raw) p.pos.y = w.floorY(v0.copy(p.pos).setY(p.pos.y + 0.2)); if (q.t >= q.d) st.walk = null; }
    else if (!p.sitting) p.pos.copy(w.move(p.pos, v0.set(st.vx * dt, 0, st.vz * dt)));
    const dist = Math.hypot(p.pos.x - ox, p.pos.z - oz); p.speed = damp(p.speed, dist / dt, 14, dt); p.moving = p.speed > 0.12;
    if (!st.walk && dist / dt < Math.hypot(st.vx, st.vz) * 0.4) { st.vx *= 0.6; st.vz *= 0.6; }
    // --- steps ---
    const now = w.stairAt(p.pos), rate2 = inp.run ? 0.82 : 0.68;
    if (now || st.lastStair) { const n = now?.n ?? (st.lastStair?.n ?? 0), was = st.lastStair?.n; st.phase += (dist / 0.25) * 1; if (now && was !== undefined && n !== was) step(now); else if (!!now !== !!st.lastStair) step(now); st.lastStair = now; }
    else if (dist > 0) { const a = Math.floor(st.phase); st.phase += dist / rate2; if (Math.floor(st.phase) !== a) step(null); st.still = 0; }
    if (p.speed < 0.08) { st.still += dt; if (st.still > 0.25 && st.phase % 1 > 0.35 && st.stepping) { step(null, 0.4); } if (st.still > 0.2) { st.phase = Math.round(st.phase); st.stepping = false; } } else st.stepping = true;
    // --- height, lean, knocks ---
    st.baseY = damp(st.baseY, p.pos.y, onStair ? 11 : 16, dt); if (Math.abs(st.baseY - p.pos.y) > 0.6) st.baseY = p.pos.y;
    p.height = damp(p.height, st.height, st.stanceRate ?? 5, dt); st.leanK = damp(st.leanK, st.leanGoal, 5.5, dt); if (st.leanGoal === 0 && st.leanK < 0.003) { st.lean = null; st.leanK = 0; }
    const side = clamp(-(st.vx * Math.cos(p.yaw) - st.vz * Math.sin(p.yaw)) * 0.004 + st.turnV * 0.0012, -0.012, 0.012); st.roll = damp(st.roll, side * (s.get('headSway') ?? 1), 6, dt);
    for (const q of st.kick) q.t += dt; st.kick = st.kick.filter((q) => q.t < q.d); if (st.shake && (st.shake.t += dt) >= st.shake.d) st.shake = null;
    const r = w.roomAt(p.pos); if (r && r !== p.room) { const from = p.room; p.room = r; ctx.events.emit('room', { id: r, from, to: r }); }
    // --- flashlight ---
    let level = p.torchOn ? 1 : 0; if (st.torchDip) { st.torchDip.t += dt; const u = st.torchDip.t / st.torchDip.d; if (u >= 1) st.torchDip = null; else level *= st.torchDip.k >= 1 ? 0 : 1 - st.torchDip.k * (0.75 + 0.25 * Math.sign(Math.sin(u * 40))); } p.torchLevel = st.torchDip?.k >= 1 ? 0 : damp(p.torchLevel, level, 45, dt); if (p.torchLevel < 0.002) p.torchLevel = 0;
    compose(dt); ctx.hands?.step?.(st.phase, p.speed);
  };
  // both stairs climb north on the map (main) and north from the basement: up means walking towards -z
  const climbing = (f) => (Math.cos(p.yaw) * f > 0);
  function step(stair, soft = 1) { st.foot ^= 1; ctx.events.emit('step', { pos: p.pos.clone(), surface: w.surfaceAt(p.pos), foot: st.foot, speed: p.speed * soft, stair: stair?.n ?? null, stairs: stair?.id ?? null, stairIndex: stair?.n ?? null, room: p.room }); }
  p.eyeAt = (yawDeg) => (yawDeg - 90) * DEG; p.P = P;
  return p;
}
