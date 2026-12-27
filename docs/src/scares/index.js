// SCARES: ctx.scares. run(id,args) for the story, trigger(id,args) puts everything in place first (test handle).
import * as THREE from 'three';
import beats from './beats.js';
import { makeKit, Co, clamp, lerp } from './kit.js';
import { makeFx } from './fx.js';
import { makeDirector } from './director.js';
import { makePool } from './pool.js';
import { early } from './sets/early.js';
import { late } from './sets/late.js';

const SETS = { ...early, ...late };
const BIG = new Set(['bath_face', 'vanity', 'penny_first', 'phone_ring', 'phone_call', 'bed_empty', 'stairs_mirror', 'feet', 'sheet_over', 'hunt_start', 'kitchen_chair', 'message', 'vigil', 'bed_sits_up', 'mirror_finale', 'reflection_stays', 'caught', 'machine_dies', 'house_silent']);

export async function init(ctx) {
  const k = makeKit(ctx, beats), active = new Map(); k.fx = makeFx(ctx, k);

  // ---- helpers that need the house
  k.real = (mod, fn) => { const m = ctx[mod]; return !!m && !m.standin && typeof m[fn] === 'function' && !m[fn].standin; };
  // middle of her face in the pose she is in right now
  k.headOf = (N) => { const p = ctx.body?.points?.[0]; return p && Math.hypot(p.x - N.pos.x, p.z - N.pos.z) < 0.9 ? p.clone().add(new THREE.Vector3(0, -0.04, 0)) : N.pos.clone().setY(N.pos.y + 1.4); };
  // the torch in his hand jerks at her face for `s` seconds, and the picture tightens
  k.inHerFace = function* (point, s, fov) { const t = ctx.hands?.torchPose?.isObject3D ? ctx.hands.torchPose : null, q0 = t?.quaternion.clone(), cam = ctx.camera, f0 = ctx.settings?.get?.('fov') ?? cam.fov, a = new THREE.Vector3(), m = new THREE.Matrix4(), pq = new THREE.Quaternion(); let u = 0; ctx.player.fovLocked = true;
    try { while (u < s) { u += ctx.time.dt; if (t?.parent) { t.updateWorldMatrix(true, false); a.setFromMatrixPosition(t.matrixWorld); m.lookAt(a, point, new THREE.Vector3(0, 1, 0)); t.parent.getWorldQuaternion(pq).invert(); t.quaternion.setFromRotationMatrix(m).premultiply(pq); } cam.fov = lerp(f0, fov, clamp(u / 0.09)); cam.updateProjectionMatrix(); yield 'frame'; } }
    finally { if (t && q0) t.quaternion.copy(q0); ctx.player.fovLocked = false; cam.fov = f0; cam.updateProjectionMatrix(); } };
  // a free place to stand behind him, in his room and out of his picture: metres from..to, null when there is none
  k.behindHim = (from = 2.6, to = 1.2) => { const pl = ctx.player, w = ctx.world, f = pl.forward.clone().setY(0).normalize(), chest = pl.pos.clone().setY(pl.pos.y + 1.2);
    for (let d = from; d >= to - 0.01; d -= 0.35) for (const a of [180, 160, 200, 142, 218, 125, 235]) { const r = a * Math.PI / 180, q = new THREE.Vector3(pl.pos.x + (f.x * Math.cos(r) - f.z * Math.sin(r)) * d, pl.pos.y, pl.pos.z + (f.z * Math.cos(r) + f.x * Math.sin(r)) * d); const y = w.floorY(q.clone().setY(pl.pos.y + 0.3)); if (y == null || Math.abs(y - pl.pos.y) > 0.45) continue; q.y = y; if (w.blockedAt?.(q, 0.24) || !w.roomAt(q) || !w.lineClear(chest, q.clone().setY(q.y + 1.2)) || !k.hidden(q)) continue; return q; } return null; };
  k.after = (s, fn) => k.go((function* () { yield s; fn(); })(), 'after');
  k.big = () => [...active.keys()].some((id) => BIG.has(id));
  k.scene = (id, args) => SETS[id].run(k, args ?? {});
  k.put = (where, yaw, pitch = 0) => { const s = typeof where === 'string' ? ctx.world.spots.get(where) : { pos: where, yaw: 0 }; if (!s) return; ctx.player.place(s.pos, yaw ?? s.yaw, pitch); };
  k.candleLean = (t) => { k.light('nana', 'candle', 1 - 0.38 * t); ctx.engine?.candle?.lean?.(t, 0); const f = ctx.objects?.get?.('la_candle_1'); if (f) f.rotation.z = 0.5 * t; };
  // NANA's own cloth with a face in it, driven by the numbers in beats.js; same handle as fx.clothFace
  k.pressed = (id, dy = 0) => { const h = { press: 0, mouth: 0, hollow: 0, sway: 1, t: 0, update() { ctx.cloth.pressPose(id, { press: h.press, mouth: h.mouth, hollow: h.hollow, sway: h.sway, t: h.t, dy }); }, dispose() { ctx.cloth.pressPose(id, {}); } }; return h; };
  k.hideCover = (id) => { if (!ctx.cloth?.standin) return null; ctx.cloth.cover(id, 0); return () => ctx.cloth.cover(id, 1); };
  k.breatheCover = (id, n) => { ctx.cloth?.breathe?.(id, n); };
  k.blackout = function* (s) { if (ctx.lights.cut) ctx.lights.cut('all', s); else { ctx.lights.flicker?.('all', { seconds: s, depth: 1, rate: 0 }); ctx.lights.dip?.(s, 1); ctx.events.emit('dark', { room: 'all', seconds: s }); } ctx.player.torchFail?.(s, 1); k.play('bulb_flicker', { gain: 0.35 }); yield s; };
  k.wallShadows = function* (list, msOn) { const L = ctx.lights, was = L.mains, s = k.fx.shadow(k.P(2.55, 0.268, -2.45), new THREE.Vector3(0, 0, -1), 1.5, 2.05, list); try { if (L.flash) L.flash('basement', msOn / 1000); else if (!was) { L.set('basement', 'lamps', 1); L.power(true, { circuits: ['basement'], instant: true }); } s.set(k.calmFlash ? 0.6 : 0.85); yield msOn / 1000; } finally { s.dispose(); if (!L.flash && !was) L.power(false, { instant: true }); } };
  k.doorFeet = function* () { const B = k.T('door_feet'), f = k.fx.gapFeet('nana'), pl = ctx.player; try { const n = () => { const q = ctx.world.stairAt(pl.pos); return q?.id === 'main' ? q.n : 0; }; const ok = yield [() => n() >= B.fromStep || pl.pos.y > 2.6, 150]; if (!ok) return; yield [() => n() > B.toStep || pl.pos.y > 2.6, 40]; k.director.small(14); yield* k.ramp(B.leave / 1000, (() => { let p = 0; return (t) => { f.move((t - p) * 0.9); p = t; }; })()); } finally { f.dispose(); } };
  // her steps on the ceiling: out of her room, over his head, and then wherever he goes
  k.stepsAbove = function* (B) { const pl = ctx.player, lift = 2.95, over = () => new THREE.Vector3(pl.pos.x, lift, pl.pos.z), lamp = ctx.objects?.get?.('dy_lamp_kitchen'), lampAt = k.obj('dy_lamp_kitchen') ?? k.P(2.25, 7.1, 2.6); let p = k.P(2.75, 2.2, 2.95), sway = 0, t = 0, still = 0, extra = false, foot = 0; const off = k.every((dt) => { t += dt; sway *= Math.exp(-dt * 0.35); if (lamp) { lamp.rotation.x = 0.09 * sway * Math.sin(t * 3.1); lamp.rotation.z = 0.06 * sway * Math.sin(t * 2.7 + 1); } });
    const step = (gain = 1) => { foot ^= 1; k.play('her_step_ceiling', { at: p.clone().setY(2.8), bus: 'hit', gain }); if (Math.hypot(p.x - lampAt.x, p.z - lampAt.z) < 1.3) { sway = Math.min(1, sway + 0.45); if (foot) k.play('dust_fall', { at: lampAt, gain: 0.5 }); ctx.events.emit('dust', { pos: lampAt.clone(), amount: 0.5 }); } };
    try { let path = ctx.world.path(p, over()) ?? [over()], i = 0; const walk = (len) => { while (len > 0 && i < path.length) { const q = path[i], d = p.distanceTo(q); if (d <= len) { p.copy(q); i++; len -= d; } else { p.lerp(q, len / d); len = 0; } } };
      while (i < path.length) { walk(0.5); step(); yield (B.stepEvery / 1000) * 0.82; }
      const end = ctx.time.now + B.follow / 1000; ctx.events.emit('scare', { id: 'steps_above', phase: 'hit' });
      while (ctx.time.now < end && pl.pos.y < 1.5) { const d = Math.hypot(p.x - pl.pos.x, p.z - pl.pos.z); if (d > 0.42) { still = 0; extra = false; yield B.followLag / 1000; path = ctx.world.path(p, over()) ?? [over()]; i = 0; walk(0.55); step(); yield 0.28; } else { still += ctx.time.dt; if (still > B.extraStep / 1000 && !extra) { extra = true; step(0.8); } if (still > 3.2) break; yield 'frame'; } } } finally { off(); if (lamp) k.spawn(k.ramp(4, (u) => { lamp.rotation.x *= 1 - u * 0.1; lamp.rotation.z *= 1 - u * 0.1; }), 'lamp'); } };
  k.crack = async (id) => { const m = k.mirror(id); if (!m || ctx.flags.sim) return; try { const tex = await ctx.engine.texture('assets/scares/cracks.png', { srgb: true }); const g = new THREE.Mesh(new THREE.PlaneGeometry(m.w, m.h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); g.name = 'fx_crack'; g.position.copy(m.pos).addScaledVector(m.n, 0.006); g.rotation.y = Math.atan2(m.n.x, m.n.z); g.renderOrder = 4; ctx.scene.add(g); k.cracked = g; } catch (e) { console.warn('[scares] cracks', e.message); } };

  k.director = ctx.director = makeDirector(ctx, k); k.pool = makePool(ctx, k);

  function run(id, args = {}) { const s = SETS[id]; if (!s) { console.warn('[scares] no scene', id); return Promise.resolve(); } scares.stop(id, true); k.emit(id, 'start'); let co = null; co = k.spawn((function* () { try { return yield* s.run(k, args); } finally { k.emit(id, 'end'); if (co && active.get(id) === co) active.delete(id); } })(), id); if (!co.done) active.set(id, co); return co.promise; }

  // the slab of ice belongs to nobody's list: it comes while he reads the card, or at the kitchen clock
  const ice = (wait) => { if (k.flags.ice || (ctx.story?.state?.chapter ?? 1) > 1) return; k.spawn((function* () { yield wait; const ok = yield [() => ctx.player.room === 'kitchen' && !k.big(), 90]; if (ok && !k.flags.ice) { k.flags.ice = true; run('ice_slab'); } })(), 'ice'); };
  ctx.events.on('task', (e) => { if (e.id === 'card') ice(3.4); if (e.id === 'clock:kitchen') ice(4.5); if (e.done) k.director.small(1); });
  // he is in the basement when chapter 5 begins: the chair he will wake and sit in stands as it should again
  ctx.events.on('chapter', (e) => { const y = k.flags.chairTurned, o = ctx.objects?.get?.('dy_vigil_chair'); if ((e.id ?? 0) >= 5 && y != null && o) { o.rotation.y = y; k.flags.chairTurned = null; } });
  ctx.events.on('use', (e) => { if (e.id === 'penny_2' && e.phase === 'start' && !ctx.story?.state?.ringing) k.hush(4, ['phone_bell_ext', 'phone_bell_kitchen', 'you_breath_held']); });

  const scares = {
    beats, kit: k, director: k.director, pool: k.pool, get active() { return [...active.keys()]; },
    list: Object.entries(SETS).map(([id, s]) => ({ id, title: s.title })),
    run,
    trigger(id, args = {}) { if (id.startsWith('pool:')) return Promise.resolve(k.pool.fire(id.slice(5))); const s = SETS[id]; if (!s) return Promise.resolve(); s.stage?.(k, args); return run(id, args); },
    stop(id, quiet) { const c = active.get(id); if (c) { active.delete(id); c.kill(); } if (id === 'phone_ring' && k.flags.ring) { k.flags.ring.kill(); k.flags.ring = null; } },
    reset(chapter) { k.killAll(); active.clear(); k.pool.reset(); k.flags = { ice: (chapter ?? 0) > 1 }; if (!chapter) { k.pool.fresh(); k.mercy = 0; } if (k.cracked) { k.cracked.removeFromParent(); k.cracked = null; } k.director.reset(); if (ctx.nana) { ctx.nana.breath = null; ctx.nana.noFlicker = false; } },
    update(dt) { if (dt <= 0) return; k.tick(dt); if (ctx.story?.playing !== false) k.director.update(dt); },
  };
  return scares;
}
export { SETS, BIG, Co, clamp };
