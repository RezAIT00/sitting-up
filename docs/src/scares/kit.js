// SCARES: small tools every set piece uses. No DOM, runs in node.
// A beat is a generator. `yield 0.12` waits 0.12 s after the LAST mark (no drift), `yield fn` waits until fn() is true,
// `yield 'frame'` = next frame. `yield [fn, 2.5]` the same but at most 2.5 s (returns false when it gave up). Everything stops cleanly: `finally` always runs.
import * as THREE from 'three';

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const wrap = (a) => { a = (a + Math.PI) % (2 * Math.PI); if (a < 0) a += 2 * Math.PI; return a - Math.PI; };
export const DEG = Math.PI / 180;
const dead = { stop() {}, gain() {}, move() {}, ended: Promise.resolve(), duration: 0 };

class Co {
  constructor(gen, name) { this.gen = gen; this.name = name; this.t = 0; this.mark = 0; this.wait = null; this.kids = []; this.done = false; this.promise = new Promise((r) => (this.res = r)); }
  start() { this.pump(undefined); return this; }
  pump(v) {
    for (let i = 0; i < 200 && !this.done; i++) {
      let r; const was = Co.now; Co.now = this;
      try { r = this.gen.next(v); } catch (e) { Co.now = was; this.finish(undefined); throw e; }
      Co.now = was;
      if (r.done) return this.finish(r.value);
      const w = r.value;
      if (typeof w === 'number') { this.mark += w; if (this.mark <= this.t) { v = undefined; continue; } this.wait = { at: this.mark }; return; }
      if (w === 'frame') { this.wait = { frame: true }; return; }
      const [fn, max] = Array.isArray(w) ? w : [w, Infinity];
      if (fn && typeof fn.then === 'function') { const box = { ok: false, v: undefined }; fn.then((x) => { box.ok = true; box.v = x; }, () => { box.ok = true; }); this.wait = { fn: () => box.ok, val: () => box.v, end: this.t + max }; return; }
      const got = fn?.(); if (got) { this.mark = this.t; v = got; continue; }
      this.wait = { fn, end: this.t + max }; return;
    }
  }
  tick(dt) {
    if (this.done) return; this.t += dt;
    for (const k of [...this.kids]) k.tick(dt);
    this.kids = this.kids.filter((k) => !k.done);
    const w = this.wait; if (!w || this.done) return;
    if (w.frame) { this.wait = null; this.mark = this.t; this.pump(undefined); return; }
    if (w.at != null) { if (this.t >= w.at - 1e-6) { this.wait = null; this.pump(undefined); } return; }
    const got = w.fn?.(); if (got) { this.wait = null; this.mark = this.t; this.pump(w.val ? w.val() : got); } else if (this.t >= w.end) { this.wait = null; this.mark = this.t; this.pump(false); }
  }
  finish(v) { if (this.done) return; this.done = true; for (const k of this.kids) k.kill(); this.kids = []; this.res(v); }
  kill() { if (this.done) return; try { this.gen.return(); } catch (e) { console.error('[scares] cleanup', e); } this.finish(undefined); }
}

export function makeKit(ctx, beats) {
  const v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), warned = new Set();
  const k = {
    ctx, beats, P: ctx.P, flags: {}, running: new Map(), frame: [],
    T: (id) => beats[id] ?? {},
    rnd: (a = 0, b = 1) => a + (b - a) * ctx.rand(),
    pick: (a) => a[Math.min(a.length - 1, Math.floor(ctx.rand() * a.length))],
    go(gen, name = 'side') { const c = new Co(gen, name); const p = Co.now; if (p && !p.done) p.kids.push(c); else k.running.set(c, c); c.start(); return c; },
    spawn(gen, name) { const c = new Co(gen, name); k.running.set(c, c); c.start(); return c; },     // lives on when the scene that started it is over
    every(fn) { k.frame.push(fn); return () => { k.frame = k.frame.filter((f) => f !== fn); }; },    // run each frame until switched off
    tick(dt) {
      for (const c of [...k.running.values()]) { try { c.tick(dt); } catch (e) { console.error(`[scares] ${c.name}`, e); k.lastError = e; } if (c.done) k.running.delete(c); }
      for (const f of k.frame) f(dt);
    },
    killAll() { for (const c of [...k.running.values()]) c.kill(); k.running.clear(); k.frame = []; },

    // ---- sound
    play(id, o) { try { return ctx.audio?.play?.(id, o) ?? dead; } catch (e) { if (!warned.has(id)) { warned.add(id); console.warn('[scares] sound', id, e.message); } return dead; } },
    loop(id, o) { try { return ctx.audio?.loop?.(id, o) ?? dead; } catch { return dead; } },
    hush(s, keep = []) { try { ctx.audio?.silence?.(s * 1000 > 20 ? s : 0.02, { keep }); } catch { /* no sound */ } },
    duck(db, s) { try { ctx.audio?.duck?.(db, s); } catch { /* no sound */ } },
    dread(v) { try { ctx.audio?.dread?.(v); } catch { /* no sound */ } },
    say(id, text, who, o = {}) { const h = k.play(id, { bus: 'voice', ...o }); const s = h.duration || ctx.audio?.duration?.(id) || o.seconds || Math.max(1.5, text.length * 0.065); if (text) ctx.ui?.subtitle?.(text, { who, seconds: s }); return { ...h, seconds: s }; },

    // ---- where is he looking
    angleTo(v) { ctx.camera.getWorldDirection(v1); return v1.angleTo(v2.copy(v).sub(k.eye())) / DEG; },
    eye: () => ctx.player.eye ?? ctx.camera.position,
    distTo(v) { return Math.hypot(v.x - ctx.player.pos.x, v.z - ctx.player.pos.z); },
    looksAt(v, deg = 25, clear = true) { return k.angleTo(v) < deg && (!clear || (ctx.world?.lineClear?.(k.eye(), v) ?? true)); },
    // may somebody appear at `pos` (feet) without him noticing: not in his picture, behind something, or in the dark
    hidden(pos) { return [0.12, 0.85, 1.5].every((y) => !k.looksAt(new THREE.Vector3(pos.x, pos.y + y, pos.z), 57)); },
    canAppear(pos) { if (k.hidden(pos)) return true; const q = new THREE.Vector3(pos.x, pos.y + 1, pos.z), torch = (ctx.player.torchLevel ?? 0) > 0.1 && k.angleTo(q) < 32 && ctx.player.eye.distanceTo(q) < 9; return !torch && (ctx.lights?.level?.(q) ?? 1) < 0.08; },
    // the point of a mirror in which he would see `target` (null = not in the glass), and is he looking there
    inMirror(id, target) { const m = k.mirror(id); if (!m) return null; const e = k.eye(), de = v1.copy(e).sub(m.pos).dot(m.n), dt = v2.copy(target).sub(m.pos).dot(m.n); if (de <= 0.02 || dt <= 0.02) return null;
      const q = e.clone().addScaledVector(m.n, -2 * de).sub(target); const p = target.clone().addScaledVector(q, dt / (dt + de)); const r = p.clone().sub(m.pos); return Math.abs(r.dot(m.u)) <= m.w / 2 && Math.abs(r.y) <= m.h / 2 ? p : null; },
    mirror(id) { const q = ctx.plan.mirrors.find((m) => m.id === id) ; if (!q) return null; const n = new THREE.Vector3(q.normal[0], q.normal[2], -q.normal[1]).normalize(); return { pos: ctx.P(q.pos[0], q.pos[1], q.pos[2] + ctx.plan.rooms[q.room].z), n, u: new THREE.Vector3(n.z, 0, -n.x), w: q.size[0], h: q.size[1], room: q.room }; },
    spot: (id) => { const s = ctx.world?.spots?.get?.(id); return s ? s.pos.clone() : null; },
    obj: (id) => ctx.objects?.pos?.(id) ?? null,

    // ---- camera and body of the player
    kick(p, y = 0) { ctx.player.kick?.(k.flags.calm ? p * 0.5 : p, y); },
    startle(n) { ctx.player.startle ? ctx.player.startle(n) : k.kick(3 * n, k.rnd(-1, 1) * n); },
    expo(ev, s) { if (!ctx.settings?.get?.('reducedFlashing')) ctx.engine?.exposure?.kick?.(ev, s); },
    lookAt(v, s, force = 0.6) { ctx.player.lookAt?.(v, s, { force }); },
    limit(o) { ctx.player.limit?.(o); },

    // ---- light
    light(room, layer, v, fade = 0) { ctx.lights?.set?.(room, layer, v, { fade }); },
    get calmFlash() { return !!ctx.settings?.get?.('reducedFlashing'); },
    *dark(seconds, room = 'all') {                                       // really dark, torch included; she may use it
      ctx.lights?.flicker?.(room, { seconds, depth: 1, rate: 0 }); ctx.player.torchFail?.(seconds, 1);
      ctx.events.emit('dark', { room, seconds }); yield seconds; },
    *arc(seq, rooms = ['landing', 'hall', 'nana']) {                     // transformer in the ice storm: [[ms, value], ...]
      const f = k.calmFlash ? 0.35 : 1; k.expo(0.25, 0.1);
      for (const [ms, val] of seq) { for (const r of rooms) k.light(r, 'arc', val * f); k.arcLevel = val * f; yield ms / 1000; }
      for (const r of rooms) k.light(r, 'arc', 0, 0.12); k.arcLevel = 0; },
    // number that runs from a to b in s seconds, calling fn each frame
*ramp(s, fn, ease = smooth) { const c = Co.now, t0 = c ? c.mark : 0; fn(ease(0)); if (!c) return; while (true) { const u = clamp((c.t - t0) / Math.max(1e-3, s)); fn(ease(u)); if (u >= 1) break; yield 'frame'; } c.mark = t0 + s; },
    emit(id, phase) { ctx.events.emit('scare', { id, phase }); },
    hit(id, sound, o = {}) { k.emit(id, 'hit'); k.lastHit = ctx.time.now; if (sound) k.play(sound, { bus: 'hit', ...o }); k.director?.hit(o.size ?? 1); },
  };
  return k;
}
export { Co };
