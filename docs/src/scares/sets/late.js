// Chapters 4 to 7: she's up, the basement, the hunt, the message, two endings. Timing in ../beats.js, thinking in ../SCRIPT.md.
import * as THREE from 'three';
import { clamp, smooth, lerp, wrap, DEG } from '../kit.js';
import { hush } from './early.js';
const ms = (x) => (x ?? 0) / 1000;
const stairOf = (k) => { const q = k.ctx.world.stairAt(k.ctx.player.pos); return q?.id === 'main' ? q.n : null; };
const stairPos = (k, n) => { const w = k.ctx.world, r = 2.95 / 16; n = clamp(n, 0, 16); return k.P(6.47, n >= 16 ? 5.62 : n <= 0 ? 1.42 : 1.7 + (n - 0.5) * 0.25, n * r); };
// In the glass his own head covers 4 degrees to each side. So on the last stairs she keeps to one side and looks over his shoulder. The wall side while there is room, and she never changes sides on the way
const overShoulder = (k) => { let side = 0; const f = (n) => { const q = stairPos(k, n), x = k.ctx.player.pos.x, to = Math.max(6.14, Math.min(6.72, x + side * 0.3)); q.x = lerp(q.x, to, clamp((9 - n) / 5)); return q; }; return (n) => { const x = k.ctx.player.pos.x; if (n >= 9 || !side || (side > 0 ? x > 6.56 : x < 6.38)) side = x <= 6.48 ? 1 : -1; return f(n); }; };

// The penny from behind the old fuse. It falls out of the box, rolls past his boots into the dark behind him, and his eyes go with it:
// it stops at her bare toes. He is only helped to look (B.gaze), his own hand on the mouse always wins.
function* pennyRolls(k, her) { const B = k.T('feet'), c = k.ctx, P = k.P, box = P(2.98, 0.43, -1.12), hit = P(3.06, 0.72, -2.45), R = 0.0125; yield ms(B.pennyAfter); const p = k.fx.penny(box), m = p.mesh, floor = (v) => (c.world.floorY(v.clone().setY(-2.2)) ?? -2.45); k.pool.later(() => p.dispose());
  const dir = c.player.pos.clone().sub(her).setY(0), far = dir.length(), go = Math.max(0.2, Math.min(B.pennyMax, far - B.pennyFromHim)), to = her.clone().addScaledVector(dir.normalize(), go); k.flags.pennyAt = to.clone(); const side = new THREE.Vector3(c.player.pos.x + 0.34, 0, c.player.pos.z - 0.05), lay = (tilt, spin) => { m.rotation.set(0, spin, 0); m.rotateX(tilt); };
  k.play('penny_drop', { at: hit, bus: 'hit', gain: 1 }); hush(k, 3.6, ['penny_drop', 'penny_roll', 'penny_settle']); yield* k.ramp(ms(B.fall), (t) => { m.position.lerpVectors(box, hit, t); m.position.y = lerp(box.y, floor(hit) + R, t * t); lay(t * 9, t * 4); }, (t) => t);
  const roll = k.play('penny_roll', { at: hit, bus: 'hit' }), y = floor(hit) + R, a = new THREE.Vector3(), b = new THREE.Vector3(), way = (t, o) => { const q = 1 - t; return o.set(q * q * hit.x + 2 * q * t * side.x + t * t * to.x, y, q * q * hit.z + 2 * q * t * side.z + t * t * to.z); };   // a curve round his left boot
  k.after(ms(B.gazeAfter), () => { if (c.player.controlled !== false && !k.looksAt(her.clone().setY(-2.3), 24, false)) c.player.lookAt?.(m, ms(B.roll + B.spin) - ms(B.gazeAfter), { force: B.gaze }); });
  let gone = 0; yield* k.ramp(ms(B.roll), (t) => { way(t, a); way(Math.min(1, t + 0.01), b); gone += m.position.distanceTo(a); m.position.copy(a); roll?.move?.(a); const yaw = Math.atan2(b.x - a.x, b.z - a.z); if (t < 1) { m.rotation.set(0, yaw, 0); m.rotateZ(Math.PI / 2 + 0.12 * Math.sin(t * 9)); m.rotateY(gone / R); } }, (t) => 1 - (1 - t) ** 1.7);
  k.play('penny_settle', { at: to, bus: 'hit' }); yield* k.ramp(ms(B.spin), (t) => { const w = (1 - t) ** 2; m.position.y = floor(to) + 0.001 + R * Math.sin(w * 1.35); lay(w * 1.35, t * 30 * (1 + t)); }, (t) => t); }

export const late = {
  bed_empty: { title: 'Her bed is empty', stage: (k) => { k.put('bed_foot', 180, -12); k.ctx.lights.power(true, { instant: true }); k.ctx.nana.setMode('off'); k.light('nana', 'candle', 1); },
    *run(k) { const B = k.T('bed_empty'), c = k.ctx, pillow = k.P(0.75, 2.3, 3.7); if (c.nana.mode === 'bed') c.nana.setMode('off'); const looked = yield [() => k.looksAt(pillow, 26, false), ms(B.latest)]; if (looked) { hush(k, 1.6); yield ms(B.look); }
      k.go(k.arc(B.arc)); k.play('arc_far', { at: k.P(9, 4, 5) }); k.hit('bed_empty', 'power_down', { size: 0.5 }); c.lights.power(false, { fade: 0.5 }); k.startle(0.7);
      yield 1.9; hush(k, 1.3, ['her_blow']); yield ms(B.candleOut) - 1.9; k.play('her_blow', { at: k.P(0.6, 3.15, 3.8), bus: 'hit' }); yield 0.06; k.light('nana', 'candle', 0, 0); const o = c.objects?.get?.('dy_vigil_chair'); if (o && k.flags.chairTurned == null) { k.flags.chairTurned = o.rotation.y; k.pool.change(o, (q) => { q.rotation.y += 1.9; }); } c.events.emit('dark', { room: 'all', seconds: ms(B.black) });
      yield 0.9; k.play('cloth_brush', { at: k.P(3.6, 2.2, 3.6), gain: 0.55 }); yield ms(B.black) - 0.9; if (c.story?.state && !c.story.playing) c.player.torch?.(true); k.flags.empty = true; return 'dark'; } },

  // SCREAM 3
  stairs_mirror: { title: 'SCREAM 3: the second pair of feet', stage: (k) => { k.ctx.lights.power(false, { instant: true }); k.light('nana', 'candle', 0); k.ctx.cloth?.cover?.('hall', 1, { instant: true }); k.ctx.engine?.mirror?.('hall')?.on?.(false); k.ctx.player.torch?.(true); k.put('stairs_top', -90, -28); },
    *run(k) { const B = k.T('stairs_mirror'), c = k.ctx, N = c.nana, PL = c.player, head = () => N.pos.clone().setY(N.pos.y + 1.35), foot = k.mirror('hall').pos.clone().setY(0.05); const lane = overShoulder(k); let slid = false, heap = false, step = 99, target = null, moving = false, hitAt = 0, offs = [], floorT = 0; const t0 = c.time.now;
      const seesHer = () => N.perceive().seen; N.setMode('scripted'); N.show(false);
      const goTo = function* (n, wait) { if (moving) return; moving = true; yield wait; const a = N.pos.clone(), b = (stairOf(k) ?? 0) > 0 ? stairPos(k, n) : lane(n); N.play(n <= 0 ? 'walk' : 'stairs'); let u = 0; while (u < 1) { yield 'frame'; if (seesHer()) { N.hold(true); } else { N.hold(false); u = Math.min(1, u + c.time.dt / 0.3); const p = a.clone().lerp(b, smooth(u)); N.place(p); } } N.stepNow(0.5); step = n; moving = false; };
      const glass = () => { const p = k.inMirror('hall', head()) ?? k.inMirror('hall', N.pos.clone().setY(N.pos.y + 0.3)); return !!p && k.angleTo(p) < 44 && c.world.lineClear(k.eye(), p.clone().addScaledVector(k.mirror('hall').n, 0.05)); };
      const over = () => c.time.now - t0 > ms(B.max) || PL.pos.y < -0.6;   // he is in the basement: another scene's turn
      try {
        while (true) { const n = stairOf(k), y = PL.pos.y; if (!slid && (n ?? 16) <= B.clothSlides && y < 2.4) { slid = true; k.flags.hallBare = true; c.engine?.mirror?.('hall')?.on?.(true); c.cloth?.slide?.('hall'); k.play('cloth_slide_heap', { at: foot }); } if (slid && !heap && (n ?? 0) <= B.heapSettles) { heap = true; k.play('cloth_settle', { at: foot, gain: 0.6 }); }
          if (step === 99 && (n ?? 0) <= B.feetFrom + 1 && y < 1.2 && slid) { const at = stairPos(k, B.feetFrom + B.behind + 1); if (!k.looksAt(at.clone().setY(at.y + 1), 62, false)) { step = B.feetFrom + B.behind + 1; N.place(at, -90, 'stand'); N.show(true); N.setAnger(0.3); k.emit('stairs_mirror', 'start'); } }
          if (step !== 99) { const want = Math.max((n ?? 0) + B.behind, 5); if (!moving && step > want) k.go(goTo(step - 1, ms(B.answer))); if (seesHer()) break; }
          if (n == null && y < 0.3) { if (step === 99) { step = 5; const at = stairPos(k, 5); if (!k.looksAt(at.clone().setY(1.6), 60, false)) { N.place(at, -90, 'stand'); N.show(true); } else { step = 99; } } floorT += c.time.dt; if (step <= 5 && floorT > ms(B.stopThenGroan) && !moving) break; } else floorT = 0;
          if (y > 2.9 && step !== 99 && !moving && !seesHer()) { step = 99; N.show(false); }                                   // back up again: she is gone, and there when he comes down
          if (over()) return 'missed'; yield 'frame'; }
        if (!seesHer()) { // the fourth step, without you
          hush(k, ms(B.hush), ['stair4_groan']); yield ms(B.hush); yield* goTo(4, 0); const t1 = c.time.now; yield ms(B.hitAfterGroan); let calls = 0; const t2 = c.time.now;
          while (!glass() && !seesHer()) { if (over()) return 'missed'; if (c.time.now - t2 > ms(B.waitForGlass) * (1 + calls * 3) && calls < 3 && PL.room === 'hall') { calls++; k.play(calls === 1 ? 'her_breath_far' : 'her_knuckle', { at: head(), gain: 0.8 }); } yield 'frame'; } }   // no scream for a wall: she waits, and makes herself heard
        // HIT
        k.go(k.arc(B.arc, ['landing', 'hall'])); k.hit('stairs_mirror', 'hit_mirror_stairs'); k.startle(B.fear); k.play('you_gasp', { delay: 0.12 }); hitAt = c.time.now; { const p = k.inMirror('hall', N.pos.clone().setY(N.pos.y + 0.95)); if (p && !seesHer() && PL.controlled !== false) PL.lookAt?.(p, 0.4, { force: 0.7 }); }   // her chest to the middle of the glass, so the frame never cuts her head
        if (step > 3 && !seesHer()) k.go(goTo(3, 0));
        for (let i = 0; i < B.nearerSteps; i++) { yield ms(B.nearer); if (seesHer()) break; if (step > 1 && !moving && glass()) k.go(goTo(step - 1, 0)); } c.nana.breath = 1;
        // he turns: rule learnt
        let learn = 0, still = 0; while (c.time.now - hitAt < 11) { if (seesHer()) { if (!learn) { N.play('stand'); N.hold(true); k.play('her_stop', { at: head() }); k.play('her_breath_far', { at: head(), gain: 0.9 }); } learn += c.time.dt; if (learn > ms(B.learn) * 2.2) break; } else { if (learn > ms(B.learn)) break; still += c.time.dt; if (still > 1.5 && !k.flags.earOnce) { k.flags.earOnce = true; k.play('her_breath_ear_R', { bus: 'hit' }); } if (learn === 0 && still > 3.2) break; } yield 'frame'; }
        k.go(k.blackout(ms(B.letGoDark))); yield 0.3; N.show(false); N.setMode('off'); yield ms(B.letGoDark) - 0.3; k.play('board_landing', { at: k.P(5.2, 3, 2.95), delay: 1.2, gain: 0.7 }); return learn ? 'learnt' : 'hit';
      } finally { c.nana.breath = null; offs.forEach((f) => f()); if (c.nana.mode === 'scripted') { N.show(false); N.setMode('off'); } } } },

  breaker: { title: 'Breakers: light, for a moment', stage: (k, a) => { k.ctx.lights.power(false, { instant: true }); k.put('fusebox', -90, -6); k.ctx.player.torch?.(true); },
    *run(k, a = {}) { const B = k.T('breaker'), n = a.n ?? 3; if (n !== 3 && n !== 6) return; yield ms(B.flashDelay); const s = k.wallShadows([{ x: 0.05, top: 1.72, w: 0.6 }], n === 3 ? B.flash3 : B.flash6); k.play('bulb_flicker', { at: k.P(2.3, 3, -0.5) }); yield* s; k.play('bulb_die', { at: k.P(2.3, 3, -0.5), gain: 0.6 }); k.ctx.cloth?.laundry?.push?.(k.P(3.9, 2, -1.6), 0.4); } },

  feet: { title: 'Two shadows. One of the sheets has feet', stage: (k) => late.breaker.stage(k),
    *run(k) { const B = k.T('feet'), b = k.T('breaker'), c = k.ctx, N = c.nana, at = k.P(3.9, 1.8, -2.45); N.setMode('scripted'); N.place(at, -128, 'hang'); N.show(k.canAppear(at)); if (!c.body.visible) k.spawn((function* () { const ok = yield [() => k.canAppear(at) || N.mode !== 'scripted', 60]; if (ok && N.mode === 'scripted' && N.pose === 'hang') N.show(true); })(), 'feet_show'); c.cloth?.laundry?.feet?.(2);
      yield ms(b.flashDelay); k.play('bulb_flicker', { at: k.P(4.8, 2.6, -0.5) }); hush(k, 1.6, ['bulb_flicker', 'bulb_die']); yield* k.wallShadows([{ x: 0.03, top: 1.7, w: 0.58 }, { x: 0.47, top: 1.87, w: 0.6 }], b.flash9); k.play('bulb_die', { at: k.P(4.8, 2.6, -0.5), gain: 0.6 }); k.emit('feet', 'shadow'); k.director?.small(20); N.breath = 1; k.spawn(pennyRolls(k, at), 'feet_penny');
      // he may look as long as he likes. The last breaker is behind him.
      let off = c.events.on('use', (e) => { if (e.id === 'breaker' && e.phase === 'hold' && (e.value ?? 0) > B.stepAt && !k.flags.feetStep) { k.flags.feetStep = true; k.play('her_step_concrete', { at: k.P(3.4, 1.3, -2.4), bus: 'hit' }); } });
      k.spawn((function* () { try { yield [() => (c.story?.state?.breakers ?? 0) >= 10 || k.flags.lightsBack, 240]; } finally { off(); N.breath = null; c.cloth?.laundry?.feet?.(null); if (N.mode === 'scripted' && N.pose === 'hang') { N.show(false); N.setMode('off'); } } })(), 'feet_wait');
      // the feet wait for his eyes, however long that takes. He looks for a while, the flashlight fails for a blink: now she stands ON the penny
      const toes = at.clone().setY(-2.35), here = () => N.mode === 'scripted' && N.pose === 'hang' && c.body.visible, step = () => { const p = k.flags.pennyAt ?? at, d = p.clone().sub(at).setY(0), n = Math.max(0, d.length() - B.toe), q = at.clone().addScaledVector(d.normalize(), n); return Math.hypot(q.x - c.player.pos.x, q.z - c.player.pos.z) > 0.5 ? q : at.clone().addScaledVector(d, 0.11); }, lean = (on) => c.player.lean?.(on ? toes : null, on); let seen = false;
      k.spawn((function* () { try { yield [() => (here() && k.looksAt(toes, 28)) || k.flags.lightsBack, 240]; if (!here() || k.flags.lightsBack) return; seen = true; k.emit('feet', 'hit'); k.startle(1.6); k.play('you_breath_held', { gain: 0.8 }); lean(0.8);
        let look = 0; const t0 = c.time.now; while (look < ms(B.still) && c.time.now - t0 < 40) { if (!here() || k.flags.lightsBack) return; if (k.looksAt(toes, 40)) { look += c.time.dt; lean(0.8); } else lean(0); yield 'frame'; }
        const dark = k.looksAt(at.clone().setY(-1.4), 62) ? k.go(k.blackout(ms(B.blink))) : null; if (dark) yield 0.07; if (here() && !k.flags.lightsBack) { const q = step(); N.place(q, -128, 'hang'); toes.copy(q).setY(-2.4); k.play('her_step_concrete', { at: q.clone(), bus: 'hit', gain: 0.9 }); if (dark) yield [() => dark.done, 1]; k.emit('feet', 'nearer'); k.startle(1.2); for (let t = 0; t < 1.6 && here() && k.looksAt(toes, 45); t += c.time.dt) yield 'frame'; } } finally { lean(0); } })(), 'feet_look');
      yield [() => seen, ms(B.max)]; if (seen) yield 1.2; return seen ? 'seen' : 'unseen'; } },

  breakers_done: { title: 'Light. Only sheets', stage: (k) => { late.breaker.stage(k); }, *run(k) { const B = k.T('breakers_done'), c = k.ctx; if (c.nana.pose === 'hang' && c.nana.perceive().seen) { yield* k.blackout(0.22); } c.nana.show(false); c.nana.setMode('off'); c.cloth?.laundry?.feet?.(null); k.flags.lightsBack = true; if (!c.lights.mains) c.lights.power(true, { circuits: ['hall', 'kitchen', 'basement', 'bath', 'landing'] }); k.play('power_partial', { gain: 0.9 }); yield 0.8; k.ctx.scares.run('sheet_over'); yield 0.6; } },

  // SCREAM 4
  sheet_over: { title: 'SCREAM 4: the sheet comes down over YOU', stage: (k) => { k.ctx.lights.power(true, { instant: true }); k.ctx.lights.set('basement', 'lamps', 1); k.put(k.P(4.95, 2.7, -2.45), 0); k.flags.soloSheet = true; },
    *run(k) { const B = k.T('sheet_over'), c = k.ctx, PL = c.player, solo = k.flags.soloSheet; k.flags.soloSheet = false; const x = () => PL.pos.x, y = () => -PL.pos.z, down = () => PL.pos.y < -1.9; let last = x();
      const native = k.real('cloth', 'over'), o = native ? null : k.fx.over(), off = o ? k.every((dt) => { o.t += dt; o.update(); }) : null;   // built now, long before the hit: it hangs above his view
      try {
      if (solo) yield 0.8; else { const ok = yield [() => { const was = last; last = x(); if (!down()) return PL.pos.y > -1.4 ? 'gone' : false; const row = was < 5.3 && last >= 5.3 && y() > 1.1 && y() < 4.5, foot = last > 5.95 && y() < 2.6; return row || foot ? 'now' : false; }, ms(B.max)]; if (ok !== 'now') return 'left'; }
      c.cloth?.laundry?.push?.(PL.pos, 1); k.play('cloth_brush', { gain: 0.8 }); yield ms(B.hitAfterTouch - B.hush); hush(k, ms(B.hush)); yield ms(B.hush);
      PL.control(false); k.hit('sheet_over', 'hit_sheet_over'); k.startle(B.fear); c.events.emit('sheet:over', { on: true });
      const drive = (key, v) => { if (o) o[key] = v; else c.cloth.over?.({ [key]: v }); };
      try { yield* k.ramp(ms(B.fall), (t) => drive('fall', t)); const breath = k.go((function* () { while (true) { k.play('you_breath_held', { gain: 1 }); yield* k.ramp(ms(B.suck) * 0.42, (t) => drive('suck', t)); yield* k.ramp(ms(B.suck) * 0.58, (t) => drive('suck', 1 - 1.5 * t)); } })());
        yield ms(B.headFrom - B.fall); k.go(k.ramp(ms(B.headFor), (t) => drive('head', t), (t) => t));                                    // somebody comes between him and the bulb
        const air = k.go((function* () { yield 0.45; while (true) { k.play('her_breath_far', { at: PL.eye.clone().addScaledVector(PL.forward, 0.35), bus: 'hit', gain: 1 }); yield* k.ramp(0.5, (t) => drive('breath2', t)); yield* k.ramp(0.6, (t) => drive('breath2', 1 - t)); } })());
        yield ms(B.hand - B.headFrom); air.kill(); k.emit('sheet_over', 'hand'); k.play('hand_on_sheet', { bus: 'hit' }); k.startle(3); PL.kick?.({ back: 0.05, pitch: 1.5, ms: 300 }); yield* k.ramp(ms(B.handIn), (t) => drive('hand', t), (t) => 1 - (1 - t) ** 2);   // and lays her hand on his face
        yield ms(B.off - B.hand - B.handIn); breath.kill(); k.play('cloth_tear', { gain: 0.6 }); k.play('cloth_throw', { gain: 1 }); drive('head', 0); drive('hand', 0); yield* k.ramp(ms(B.offFor), (t) => drive('off', t));                 // he tears it off: nobody
      } finally { if (o) o.rig.visible = false; if (native) c.cloth.over?.(null); PL.control(true); c.events.emit('sheet:over', { on: false }); }
      k.play('you_breath_after'); yield ms(B.door); c.world.doors.set('basement', 0, { by: 'nana', speed: 0.7 }); return 'hit'; } finally { off?.(); o?.dispose(); } } },

  // ------------------------------------------------------------------ hunt
  hunt_start: { title: 'She stands at the front door', stage: (k) => { k.put('basement_door', 90); k.ctx.lights.power(true, { circuits: ['hall', 'kitchen', 'basement', 'bath', 'landing'], instant: true }); },
    *run(k) { const B = k.T('hunt_start'), c = k.ctx, N = c.nana, at = k.P(5.42, 0.95, 0), chest = at.clone().setY(1.2); if (!k.looksAt(chest, 60)) { N.setMode('scripted'); N.place(at, 90, 'stand'); N.show(true); k.play('board_landing', { at, gain: 0.7, delay: 0.6 }); const seen = yield [() => k.looksAt(chest, 34), ms(B.arm)]; if (seen) { k.director?.small(15); k.play('her_stop', { at }); N.breath = 0.6; yield ms(B.stand); } }
      k.go(k.blackout(ms(B.blink))); yield ms(B.blink) * 0.4; N.breath = null; N.show(false); N.setMode('off'); yield ms(B.blink) * 0.6; yield ms(B.penny); k.play('penny_full', { at: k.P(3.2, 2.4, 2.97), bus: 'hit' }); N.place(k.P(2.9, 3.0, 2.95), 0, 'stand'); yield 0.6; } },

  photo: { title: 'A photograph goes face down', stage: (k, a) => { const id = a?.id ?? 'p2'; k.put({ p4: 'stairs_step5', p5: 'stairs_step11' }[id] ?? 'photo_' + id); },
    *run(k, a) { const B = k.T('photo'), c = k.ctx, N = c.nana, id = a.id ?? 'p2', far = () => N.straight > 5.5 && !N.seen; k.director?.small(6);
      if (id === 'p2') { const rec = k.P(3.72, 4.55, 0), sit = far() && N.mode === 'hunt', was = sit; k.play('tv_static_burst', { at: k.P(1.7, 4.4, 0.8), bus: 'hit' }); if (sit && !k.looksAt(rec.clone().setY(0.8), 45)) { N.setMode('scripted'); N.place(rec, -120, 'chair'); N.show(true); } for (const [s, v] of k.calmFlash ? [[0.35, 0.5]] : [[0.07, 1], [0.05, 0.1], [0.13, 0.9]]) { k.light('living', 'tv', v); yield s; } k.light('living', 'tv', 0); if (was) { const look = yield [() => k.looksAt(rec.clone().setY(0.8), 24), 2.2]; if (look) { k.startle(1); yield 0.7; } yield* k.blackout(0.3); N.setMode('hunt'); N.backOff(14); } }
      else if (id === 'p1') { yield 0.7; k.play('cloth_brush', { at: k.mirror('mantel').pos, gain: 0.7 }); k.breatheCover('mantel', 1); }
      else if (id === 'p4' || id === 'p5') { yield 1.0; if (far()) k.play('stair4_groan', { at: k.P(6.47, 2.6, 0.75), gain: 0.9 }); else k.play('board_landing', { at: k.P(5.4, 5.6, 2.95) }); }
      else if (id === 'p6') { const d = c.objects?.get?.('dy_dressform'); yield 0.4; if (d && !k.looksAt(k.P(3.15, 5.57, 3.9), 40)) d.rotation.y += Math.PI; k.play('chair_scrape_small', { at: k.P(3.15, 5.57, 2.95), gain: 0.5 }); }
      else if (id === 'p7') { yield 0.6; k.play('penny_full', { at: k.P(4.2, 1.4, 2.97), bus: 'hit' }); }
      else if (id === 'p3') { yield ms(B.lens); k.play('recliner_creak', { at: k.P(3.72, 4.55, 0.4) }); }
      yield 0.2; } },

  hunt_end: { title: 'All mirrors breathe out', stage: (k) => k.put('landing_end', -90), *run(k) { const B = k.T('hunt_end'), c = k.ctx, N = c.nana; if (N.mode === 'hunt' && N.perceive().seen) { yield* k.blackout(0.35); } N.setMode('off'); hush(k, ms(B.nothing) - 0.2); yield ms(B.nothing); for (const m of ['hall', 'mantel', 'bath', 'cheval', 'vanity']) k.play('cloth_settle', { at: k.mirror(m).pos, gain: 0.9 }); k.play('her_breath_far', { gain: 0.5 }); yield ms(B.breathe); k.play('power_partial', { at: k.P(1, 4.2, -1.5), gain: 0.5 }); yield ms(B.furnace); } },

  caught: { title: 'She has you', stage: (k) => { const p = k.ctx.player; k.ctx.nana.setMode('scripted'); k.ctx.nana.show(true); if (k.ctx.nana.straight > 3) k.put('bed_foot', 0); },
    *run(k, a = {}) { const B = k.T('caught'), c = k.ctx, PL = c.player, N = c.nana; N.setMode('scripted'); const f = PL.forward.clone().setY(0).normalize(), rx = -f.z, rz = f.x, side = N.straight < 2 ? N.side : k.rnd() < 0.5 ? -1 : 1, yaw0 = PL.yaw; // right hand = (-f.z, f.x)
      const spotAt = (deg, d, base = f) => { const s = Math.sin(deg * DEG) * side, q = Math.cos(deg * DEG); return PL.pos.clone().add(new THREE.Vector3((base.x * q - base.z * s) * d, 0, (base.z * q + base.x * s) * d)); };
      const room = (q) => { const y = c.world.floorY(q.clone().setY(PL.pos.y + 0.3)); if (y != null && Math.abs(y - PL.pos.y) < 0.4) q.y = y; return !c.world.blockedAt?.(q, 0.1) && c.world.lineClear(PL.pos.clone().setY(PL.pos.y + 1.25), q.clone().setY(q.y + 1.25)); };
      const free = (degs, ds, base) => { for (const d of ds) for (const g of degs) { const q = spotAt(g, d, base); if (room(q)) return q; } return null; };       // never inside a wall or a table, he may stand anywhere
      const seenNow = () => N.perceive().seen; if (seenNow()) { N.backOff(6); return 'saved'; } N.place(free([140, 165, 180, -165, -140, 120, -120], [0.55, 0.42]) ?? N.pos); N.faceTo(PL.pos); N.play('look'); N.breath = 1; PL.control(false);
      const vol = hush(k, 1.4, ['her_breath_ear_L', 'her_breath_ear_R']); PL.control(true); PL.limit?.({ move: 0 }); k.play(side > 0 ? 'her_breath_ear_R' : 'her_breath_ear_L', { bus: 'hit' }); c.engine?.exposure?.kick?.(-1.2, 1.4); k.duck(-14, 1.4); const lamps = c.lights.master ? (v) => c.lights.master(v) : () => {}; k.go(k.ramp(0.35, (t) => lamps(lerp(1, B.sink, t))));
      try { k.after(ms(B.white), () => { const q = free([76, 88, 100, -76, -88, 115, -115], [0.62, 0.5]); if (q && !seenNow()) { N.place(q); N.faceTo(PL.eye); } });   // white at the edge of the picture, on the side of the breath
        const turned = yield [() => Math.abs(wrap(PL.yaw - yaw0)) > B.turnDeg * DEG && Math.sign(wrap(PL.yaw - yaw0)) === -side || (Math.abs(wrap(PL.yaw - yaw0)) > 115 * DEG), ms(B.window)];
        if (turned) { lamps(1); N.faceTo(PL.pos); N.play('stand'); N.hold(true); k.hit('caught', 'her_stop', { size: 0.6, at: N.pos.clone().setY(N.pos.y + 1.4) }); k.startle(1.2); yield ms(B.saved); return 'saved'; }
        // too late
        const kind = Math.min(3, a.deaths ?? k.flags.caughtN ?? 0); k.flags.caughtN = kind + 1; PL.control(false); c.body.set?.({ lidL: 1, lidR: 1, jaw: 1 });
        const model = c.body.caught && ((on) => { try { c.body.caught(on ? kind : null); return true; } catch { return false; } });   // NANA's lit face right in front of the lens
        if (kind === 3) { lamps(0); k.play('her_blow', { bus: 'hit' }); yield ms(B.dead); if (!model) return 'dead'; }
        if (model) { const back = free([180, 160, -160, 140, -140], [0.9, 0.6]); if (back) N.place(back); try { if (model(true)) { lamps(B.behind); k.hit('caught', 'hit_caught'); k.startle(3); PL.kick?.({ back: 0.05, roll: 3.5, ms: 520 }); PL.shake?.(0.8, 0.5); c.hands?.act?.('startle', 3); yield ms(kind === 3 ? B.faceLast : B.face); lamps(0); } } finally { model(false); } yield ms(B.black); return 'dead'; }
        if (kind === 1) { const o = k.fx.over(); const off = k.every((dt) => { o.t += dt; o.update(); }); try { k.hit('caught', 'hit_caught'); k.startle(3); yield* k.ramp(0.14, (t) => { o.fall = t; }); o.head = 1; k.go(k.ramp(0.1, (t) => { o.hand = t; })); yield ms(B.face); lamps(0); } finally { off(); o.dispose(); } yield ms(B.black); return 'dead'; }
        const fw = PL.forward.clone().setY(0).normalize(); N.place(free([0, 25, -25, 50, -50, 80, -80, 115, -115, 150, 180], [0.36, 0.3], fw) ?? N.pos); N.faceTo(PL.pos); N.play('look'); c.body.face?.(kind === 0 ? 1 : 0); c.body.eyes?.(1); const face = k.headOf(N); PL.lookAt?.(face, 0.07, { force: 1 }); lamps(1); if ((c.lights.level?.(face) ?? 1) < 0.6) PL.torch?.(true); k.go(k.inHerFace(face, ms(B.face) + 0.02, kind === 0 ? 52 : 58)); k.hit('caught', 'hit_caught'); PL.kick?.({ back: 0.05, roll: 3.5, ms: 520 }); PL.shake?.(0.8, 0.5); c.hands?.act?.('startle', 3); if (kind === 0) k.expo(0.5, 0.08); yield ms(B.face); lamps(0); c.body.face?.(0); yield ms(B.black); return 'dead';
      } finally { lamps(1); N.breath = null; PL.limit?.(null); PL.control(true); } } },

  // ------------------------------------------------------------------ message
  message_waiting: { title: 'The machine blinks again', *run(k) { k.play('machine_beep', { at: k.obj('ac_machine') ?? k.P(4.48, 7.68, 1.15) }); yield 0.2; } },
  message: { title: 'We collected your grandmother at four', stage: (k) => k.put('machine', 0),
    *run(k) { const B = k.T('message'), at = k.obj('ac_machine') ?? k.P(4.48, 7.68, 1.15); k.duck(-4, 14); const v = k.say('voice_hal_full', "Hi, this is Hal from the funeral home, just calling to confirm we collected your grandmother at four this afternoon. She's resting here with us. We're sorry for your loss.", 'HAL', { at, seconds: 12.3 }); yield v.seconds; k.play('machine_beep', { at }); yield ms(B.after); k.play('chair_scrape_small', { at: k.obj('dy_chair_1') ?? k.P(3.33, 7.12, 0.3), gain: 0.35 }); yield 0.4; } },

  // SCREAM 5
  kitchen_chair: { title: 'SCREAM 5: the black phone screen', stage: (k) => { k.put('machine', 25); k.ctx.hands?.hold?.('phone'); k.flags.soloPhone = true; },
    *run(k) { const B = k.T('kitchen_chair'), c = k.ctx, N = c.nana, PL = c.player, chair = (k.obj('dy_chair_1') ?? k.P(3.335, 7.122, 0)).clone(); chair.y = 0; const solo = k.flags.soloPhone; k.flags.soloPhone = false; let screen = false, glass = null, offG = null;
      yield solo ? 0.6 : 7.4; const seen = () => N.perceive().seen; let chest = chair.clone().setY(0.95);
      // he may have walked off by now, or have the chair out of sight: then she stands behind him, wherever he is
      const eyes = () => PL.eye.distanceTo(chest) < 4.6 && c.world.lineClear(k.eye(), chest); let stands = false; if (!eyes()) { let q = null; yield [() => eyes() || (q = k.behindHim()), 25]; if (q && !eyes()) { stands = true; chest = q.clone().setY(q.y + 1.2); N.setMode('scripted'); N.place(q, null, 'stand'); N.faceTo(PL.pos); N.show(true); N.breath = 0; } }
      const placed = !k.looksAt(chest, 50); if (stands) { /* she is there already */ } else if (placed) { N.setMode('scripted'); N.place(chair, 173, 'chair'); N.show(true); N.breath = 0; }
      else { yield* k.blackout(0.3); N.setMode('scripted'); N.place(chair, 173, 'chair'); N.show(true); }
      // while the text still glows the hand already turns the glass towards her: in the first dark frame she is in it
      const aim = () => { if (glass || c.engine?.handMirror) return; glass = k.fx.blackPhone(() => N.pos.clone().setY(N.pos.y + (N.pose === 'chair' ? 0.98 : 1.3))); if (glass) offG = k.every((dt) => glass.update(dt)); };
      const phone = (on) => { screen = on; c.hands?.phone?.off?.(on); if (c.engine?.handMirror) c.engine.handMirror({ on, holder: c.hands?.phone?.mesh ?? null }); else if (on) { aim(); glass?.show(true); } else { offG?.(); glass?.dispose(); glass = null; } c.events.emit('phone:screen', { off: on }); };
      try { yield Math.max(0, ms(B.screenOff) - 0.8); aim(); yield Math.min(0.8, ms(B.screenOff)); phone(true); hush(k, 3.2, ['chair_scrape_small', 'chair_scrape']); k.emit('kitchen_chair', 'start'); const early = yield [seen, ms(B.see)]; let hit = early;
        if (!early) { if (stands) { const q = k.behindHim(1.5, 0.9); k.play('board_landing', { at: N.pos.clone(), gain: 0.8 }); if (q && !seen()) { N.place(q); N.faceTo(PL.pos); } } else { k.play('chair_scrape_small', { at: chair, gain: 0.6 }); N.play('stand', { fade: ms(B.rise) }); } const turned = yield [seen, ms(B.hitAfterRise)]; if (!turned) { const back = PL.forward.clone().setY(0).normalize(); const q0 = PL.pos.clone().addScaledVector(back, -0.72); q0.x += back.z * 0.22; q0.z -= back.x * 0.22; const q = c.world.blockedAt?.(q0, 0.12) ? k.behindHim(0.95, 0.6) ?? N.pos.clone() : q0; N.place(q, null, 'stand'); N.faceTo(PL.pos); N.breath = 1; } else hit = true; }
        k.hit('kitchen_chair', 'hit_chair', { gain: hit ? 0.6 : 1, at: N.pos.clone().setY(1) }); if (hit) c.lights.dip?.(0.35, 0.7); k.startle(hit ? 1.4 : B.fear); k.play('you_gasp', { delay: 0.1 }); yield 0.12; c.hands?.hold?.(null); if (!hit) k.lookAt(N.pos.clone().setY(N.pos.y + 1.36), 0.42, 0.85);   // round to her, the short way: she fills the picture before half a second is over
      } finally { if (screen || glass) phone(false); }
      // the exam: walk backwards out of here
      const chr = stands ? null : c.objects?.get?.('dy_chair_1'); if (chr) k.go(k.ramp(1.6, (t) => { chr.rotation.x = 0.05 * Math.sin(t * 24) * (1 - t); }, (t) => t)); yield [seen, 3]; N.hold(true); k.play('her_breath_far', { at: N.pos.clone().setY(1.4) }); yield 1.2; N.breath = null; N.setMode('hunt', { anger: 0.15, calm: 2.5 }); k.flags.ownLeash = true; N.setLeash(1.0);
      k.spawn((function* () { try { yield [() => PL.room !== 'kitchen', 40]; yield 1.5; if (N.mode !== 'hunt') return; yield [() => !N.seen, 6]; if (N.mode === 'hunt') N.backOff(600); } finally { k.flags.ownLeash = false; } })(), 'kitchen_leave'); return 'hit'; } },

  // ------------------------------------------------------------------ ending A
  vigil: { title: 'Till it is light', stage: (k) => { k.put('vigil_chair', -115, -14); k.ctx.nana.setMode('bed'); },
    *run(k) { const B = k.T('vigil'), c = k.ctx, L = c.lights; const total = ms(B.blue + B.grey + B.gold); hush(k, 4); k.go(k.ramp(total, (t) => { L.dawn(t, { fade: 0.4 }); }, (t) => t * t * (2.2 - 1.2 * t))); k.go((function* () { yield ms(B.blue) * 0.7; k.play('ice_tick', { at: k.P(2.1, 0.1, 5) }); yield ms(B.blue) * 0.3; k.light('nana', 'candle', 0, 6); k.play('dawn_chord', { gain: 0.8 }); yield ms(B.grey) * 0.6; k.play('bird', { at: k.P(3, -3, 5), gain: 0.5 }); })());
      yield ms(B.callAt); k.play('phone_buzz', { gain: 0.5 }); yield 2.6; k.play('phone_buzz', { gain: 0.5 }); yield 1.4; const v = k.say('voice_hal_dawn', "We're so sorry, just checking you got our message. We collected her yesterday at four.", 'HAL', { gain: 0.9, seconds: 6.2 }); yield v.seconds; } },

  // SCREAM 6
  bed_sits_up: { title: 'SCREAM 6: she sits up while you look at her, in the sun', stage: (k) => { late.vigil.stage(k); k.ctx.lights.dawn(1, { instant: true }); k.light('nana', 'candle', 0); k.ctx.player.stance?.(1.16, 0.01); },
    *run(k) { const B = k.T('bed_sits_up'), c = k.ctx, N = c.nana, at = k.P(1.0, 2.35, 3.9), sit = (v) => { if (c.body.setPhase) c.body.setPhase('situp', v); else c.body.set?.({ sit: v }); }; N.setMode('scripted'); N.place(k.P(1.37, 2.35, 2.95), 0, 'lie'); N.show(true); c.body.face?.(0); yield ms(B.hit - B.hush); hush(k, ms(B.hush) + 0.02); yield ms(B.hush);
      if (!k.looksAt(at, B.gazeDeg, false)) { k.play('bed_spring', { at, gain: 0.5 }); k.lookAt(at, 1.4, 0.55); yield [() => k.looksAt(at, B.gazeDeg, false), ms(B.waitForGaze)]; }
      k.hit('bed_sits_up', 'hit_situp', { at }); k.startle(1.6); N.play('situp', { duration: ms(B.up), speed: 1 }); yield* k.ramp(ms(B.up), sit, (t) => t); sit(1); yield ms(B.headDelay); const yaw = clamp(wrap(Math.atan2(c.player.pos.x - at.x, c.player.pos.z - at.z) - Math.PI / 2), -1.3, 1.3); yield* k.ramp(ms(B.head), (t) => c.body.set?.({ sit: 1, turn: yaw * t, headYaw: yaw * t })); k.go(k.ramp(ms(B.breath), (t) => { N.breath = t; c.body.set?.({ breath: t }); }));
      yield ms(B.black - B.hit - B.up - B.headDelay - B.head); c.ui?.fade?.(1, 0); k.ctx.audio?.stopAll?.(0); yield 0.05; N.breath = null; return 'black'; } },

  // ------------------------------------------------------------------ ending B
  mirror_finale: { title: 'Show her herself', stage: (k) => { k.put('hall_mirror', -90); k.ctx.cloth?.uncover?.('hall', 1); k.ctx.engine?.mirror?.('hall')?.on?.(true); k.ctx.nana.setMode('off'); },
    *run(k) { const B = k.T('mirror_finale'), c = k.ctx, N = c.nana, PL = c.player, mark = k.P(6.45, 1.15, 0), meet = k.P(6.48, 0.72, 0), M = k.mirror('hall'); N.setMode('scripted'); N.show(false); k.lookAt(k.P(6.48, 0.27, 1.47), 1.1, 0.5);   // the stairs behind him fill the glass, her feet come in at the top
      const lane = overShoulder(k); let step = 17, spent = 0, offT = 0, asideT = 0, stareT = 0;                                      // step = stair she stands on, 17 = not there yet, 0 = floor
      const seen = () => N.perceive().seen, facing = () => k.looksAt(M.pos, 48, false), onMark = () => k.distTo(mark) < 0.75, gap = () => k.distTo(N.pos);
      const aside = () => PL.pos.y < 0.3 && Math.abs(PL.pos.x - meet.x) > B.side && PL.pos.distanceTo(meet) < 3.2;                             // the way to the glass is free
      const offS = k.every((dt) => { if (onMark() && facing()) { spent += dt; offT = 0; } else offT += dt; asideT = aside() ? asideT + dt : 0; stareT = c.body.visible && N.seen ? stareT + dt : 0; });
      const freed = () => step <= B.asideFrom && asideT > (seen() ? ms(B.asideSeen) : ms(B.asideUnseen));                                      // looking at her does not spoil it
      const move = function* (to, s) { const a = N.pos.clone(); let u = 0; N.play(to.y > 0.02 || a.y > 0.02 ? 'stairs' : 'walk'); while (u < 1) { yield 'frame'; if (freed()) return false; if (seen() || !facing()) N.hold(true); else { N.hold(false); u = Math.min(1, u + c.time.dt / s); N.place(a.clone().lerp(to, smooth(u))); } if (spent > ms(B.max) || offT > ms(B.away)) return false; } N.stepNow(0.5); return true; };
      const upstairs = function* (n) { N.setMode('scripted'); N.hold(true); k.go(k.blackout(0.45)); yield 0.2; step = clamp(n, 1, 16); N.place(lane(step), -90, 'stand'); N.show(true); offT = stareT = 0; yield 0.6; };
      const hand = function* () { const r = yield* k.scene('caught', { deaths: 0 }); if (r === 'dead') { k.mercy = (k.mercy ?? 0) + 1; return true; } yield* upstairs(B.savedBack); return false; };
      try { yield () => onMark() && facing(); yield ms(B.firstFeet); yield () => k.canAppear(stairPos(k, 16)); N.place(stairPos(k, 16), -90, 'stand'); N.show(true); N.breath = 0.8; k.dread(0.4); c.nana.noFlicker = true; step = 16; offT = 0;
        while (spent < ms(B.max)) {
          if (freed()) { // she meets herself, whether he watches or not
            k.limit({ move: 0.2 }); c.ui?.dot?.(null); const a = N.pos.clone(), long = a.distanceTo(meet); N.setMode('scripted'); N.hold(false); if (seen()) { k.go(k.blackout(0.16)); yield 0.08; N.place(meet, -90, 'stand'); } else { N.play('walk'); yield* k.ramp(0.25 + 0.22 * long, (t) => N.place(a.clone().lerp(meet, t), -90)); N.play('stand'); }
            if (k.angleTo(M.pos) > 30) k.lookAt(M.pos.clone().setY(1.35), 0.6, 0.45); hush(k, ms(B.meet + B.trueFace) - 0.02); yield ms(B.meet); c.body.face?.(1); c.body.trueReflection?.(true); yield ms(B.trueFace);
            k.hit('mirror_finale', 'cloth_tear', { at: M.pos }); k.startle(2.4); c.cloth?.torn?.('hall'); yield ms(B.crack); k.play('hit_glass_crack', { at: M.pos, bus: 'hit' }); k.crack('hall'); k.expo(0.35, 0.09); k.go(k.blackout(0.36)); yield 0.14; N.show(false); N.setMode('off'); c.body.face?.(0); c.body.trueReflection?.(false); k.limit(null); hush(k, ms(B.quiet)); k.dread(0); yield ms(B.quiet);
            for (const [i, p] of [[0, [4.95, 4.95, 1.7]], [0.4, [0.55, 3.2, 1.3]], [0.9, [2.4, 5.3, 1.95]]]) k.after(i, () => k.play('clock_tick', { at: k.P(...p) })); yield ms(B.clocks); return 'won'; }
          if (step > B.asideFrom && step <= B.earlyFrom && asideT > ms(B.early)) { // too early: she stops, looks after him, and is further up again
            k.play('her_stop', { at: N.pos }); if (!seen()) N.faceTo(PL.pos); yield 0.8; yield* upstairs(step + B.tooEarlyBack); yield [() => onMark() && facing(), ms(B.away) - 0.7]; continue; }
          if (offT > ms(B.away)) { // he walked off: she waits on a staircase for nobody
            k.flags.ownLeash = true; N.hold(false); N.setMode('hunt', { anger: 0.5, calm: 0.5 }); N.setLeash(B.awayLeash); k.dread(0.7); stareT = 0; let idleT = 0;
            yield () => { const was = idleT; idleT = (PL.speed ?? 0) < 0.15 ? idleT + c.time.dt : 0; if ((was > ms(B.awayPatience)) !== (idleT > ms(B.awayPatience))) N.setLeash(idleT > ms(B.awayPatience) ? 0 : B.awayLeash);   // he only stands there, face to the wall: she does not wait for ever
              return N.mode === 'reach' || (onMark() && facing() && offT === 0 && !seen()) || stareT > ms(B.stare); }; k.flags.ownLeash = false; if (N.mode === 'reach') { if (yield* hand()) return 'caught'; } else yield* upstairs(B.awayBack); continue; }
          if (gap() > B.stand + 0.03) { // one stair down, or one stride on the floor
            if (step > 0) { const n = step - 1; if (yield* move(lane(n), lerp(ms(B.quick), ms(B.slow), n / 15))) step = n; yield 0.06; k.dread(lerp(1, 0.4, step / 16)); }
            else { const dir = PL.pos.clone().setX(lerp(PL.pos.x, lane(0).x, 0.8)).sub(N.pos).setY(0).normalize(); yield* move(N.pos.clone().addScaledVector(dir, Math.min(B.floorStride, gap() - B.stand + 0.01)).setY(0), ms(B.floorStep)); yield 0.02; } continue; }
          // right behind him. She stands there and breathes: now he has to step aside
          N.play('stand'); k.emit('mirror_finale', 'behind'); const wait = ms(B.wait) + Math.min(ms(B.mercyMax), (k.mercy ?? 0) * ms(B.mercy)); let t = 0, breath = 0; while (t < wait && !freed() && offT <= ms(B.away) && gap() < B.stand + 0.35) { if (!seen() && facing()) t += c.time.dt; if ((breath -= c.time.dt) <= 0) { breath = 1.25; k.play('her_breath_ear_' + (N.side > 0 ? 'R' : 'L'), { gain: 0.75 }); } yield 'frame'; }
          if (t < wait) continue; if (yield* hand()) return 'caught'; }
        yield* k.scene('caught', { deaths: 0 }); return 'caught';
      } finally { offS(); N.breath = null; c.nana.noFlicker = false; k.flags.ownLeash = false; k.dread(0); k.limit(null); } } },

  dawn_call: { title: 'Who let you in?', *run(k) { yield 3; k.play('phone_buzz', { gain: 0.6 }); yield 2.4; k.play('phone_buzz', { gain: 0.6 }); yield 1.2; const v = k.say('voice_ruth_dawn', "I'm twenty minutes away. Honey, who let you in?", 'AUNT RUTH', { seconds: 6.9 }); yield v.seconds + 1; } },
  reflection_stays: { title: 'Your reflection stays', stage: (k) => { k.put('front_door', -90); k.ctx.lights.dawn(1, { instant: true }); k.ctx.engine?.mirror?.('hall')?.on?.(true); },
    *run(k) { const B = k.T('reflection_stays'), c = k.ctx, PL = c.player, M = k.mirror('hall'); PL.control(false); hush(k, 3); c.hands?.body?.detach?.(ms(B.turn + B.stays + B.head) + 1); k.emit('reflection_stays', 'start'); PL.lookAt?.(M.pos.clone().setY(1.5), ms(B.turn), { force: 1 }); c.hands?.act?.('door', 1); yield ms(B.turn) * 0.6; c.hands?.done?.(); PL.moveTo?.(PL.pos.clone().add(k.P(-0.12, 0.05, 0)), 0.9); yield ms(B.turn) * 0.4; yield ms(B.stays); c.hands?.body?.turnHead?.(1, ms(B.head)); yield ms(B.head) + ms(B.black); return 'end'; } },
};
export { stairOf, stairPos, DEG };
