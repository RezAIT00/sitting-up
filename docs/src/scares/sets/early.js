// Chapters 0 to 3: the clocks, the mirrors, the pennies. Timing lives in ../beats.js, the thinking in ../SCRIPT.md.
// Every entry: title, stage(k) = put house and player in place when fired alone, *run(k, args)
import * as THREE from 'three';
import { clamp, smooth, lerp } from '../kit.js';
const ms = (x) => (x ?? 0) / 1000;
const HITS = ['hit_cloth_face', 'hit_mirror_stairs', 'hit_sheet_over', 'hit_chair', 'hit_situp', 'hit_caught', 'hit_ice', 'hit_glass_crack', 'phone_bell_ext', 'phone_bell_kitchen'];
export const hush = (k, s, keep = []) => k.hush(s, [...HITS, ...keep]);

export const early = {
  arrive: { title: 'You come in', *run(k) { const B = k.T('arrive'); yield ms(B.board); k.play('board_landing', { at: k.P(5.2, 3.2, 2.95), gain: 0.35 }); yield 0.4; } },

  ice_slab: { title: 'A slab of ice falls past the kitchen window', stage: (k) => k.put('card', 100),
    *run(k) { const B = k.T('ice_slab'), win = k.P(2.2, 10.35, 1.6); hush(k, 0.5); k.play('ice_slide', { at: k.P(3.4, 4, 5.6) }); k.after(0.35, () => k.lookAt(k.P(2.2, 9.9, 1.75), 0.5, 0.25));
      yield ms(B.rumble); const s = k.fx.slab(k.P(2.2, 10.42, 2.9));
      try { k.hit('ice_slab', 'hit_ice', { at: win, size: B.size, gain: B.gain }); k.startle(B.kick); k.expo(0.2, ms(B.expoMs)); const y0 = s.mesh.position.y; yield* k.ramp(0.34, (t) => { s.mesh.position.y = y0 - 3.4 * t; s.mesh.rotation.z = 0.5 * t; s.mesh.rotation.x = 0.8 * t; }, (t) => 0.35 * t + 0.65 * t * t); } finally { s.dispose(); }
      hush(k, ms(B.silenceAfter)); k.play('you_breath_after', { delay: 0.8, gain: 0.7 }); yield 1.6; } },

  clock_stopped: { title: 'One clock less', *run(k, a) { const B = k.T('clock_stopped'); k.duck(-9, ms(B.listen)); yield ms(B.listen); } },
  house_silent: { title: 'The first silence', *run(k) { const B = k.T('house_silent'); hush(k, ms(B.nothing)); yield ms(B.nothing); k.play('board_landing', { at: k.P(5.1, 2.6, 2.95) }); yield ms(B.second); k.play('board_landing', { at: k.P(5.5, 4.4, 2.95), gain: 1.1, rate: 0.94 }); yield ms(B.wind); } },

  machine_dies: { title: 'The answering machine dies', stage: (k) => k.put('machine', 0),
    *run(k) { const B = k.T('machine_dies'), at = k.obj('ac_machine') ?? k.P(4.48, 7.68, 1.15); const v = k.say('voice_hal_cut', 'Hi, this is Hal from the funeral home, just calling to confirm we', 'HAL', { at }); yield v.seconds || 4.5;
      v.stop?.(0); k.play('power_down', { gain: 0.7 }); k.ctx.lights.dip?.(ms(B.dip), B.depth); yield ms(B.dip); for (const r of ['kitchen', 'hall', 'living', 'landing']) k.light(r, 'lamps', B.brown, 1.5); yield 1.4; } },

  nana_door: { title: 'First look into her room', stage: (k) => k.put('nana_door', 180),
    *run(k) { const B = k.T('nana_door'); k.duck(-10, 3); yield ms(B.lean); yield* k.ramp(0.35, (t) => { k.candleLean(t); }); yield ms(B.hold); yield* k.ramp(0.8, (t) => k.candleLean(1 - t)); } },

  // ------------------------------------------------------------------ mirrors
  mirror_hold: { title: 'What the glass shows while you cover it', stage: (k, a) => k.put({ hall: 'hall_mirror', mantel: 'clock_mantel', cheval: 'cheval' }[a?.id ?? 'mantel'] ?? 'clock_mantel'),
    *run(k, a) { const B = k.T('mirror_hold'); if (a.id === 'mantel') { yield 2.5 * B.mantelRock; const at = k.P(3.72, 4.55, 0.5), o = k.ctx.objects?.get?.('dy_recliner'); k.play('recliner_creak', { at, gain: 0.8 }); if (o) { const x0 = o.rotation.x; yield* k.ramp(1.5, (t) => { o.rotation.x = x0 + 0.035 * Math.sin(t * Math.PI * 2) * (1 - t); }, (t) => t); o.rotation.x = x0; } }
      else if (a.id === 'cheval') { yield 2.5 * B.chevalTip; const o = k.ctx.objects?.get?.('dy_cheval'), at = k.P(3.95, 9.4, 3.9); k.play('chair_scrape_small', { at, gain: 0.5, rate: 0.8 }); const d = k.ctx.objects?.get?.('dy_dressform'); if (d && !d.userData.moved) { const seen = k.looksAt(k.P(3.15, 5.57, 3.9), 40); if (!seen) { d.userData.moved = true; d.position.addScaledVector(k.P(0.12, 0.38, 0), 1); } }
        if (o) { const x0 = o.rotation.x; yield* k.ramp(0.5, (t) => { o.rotation.x = x0 + 0.21 * t; }); yield 0.35; yield* k.ramp(0.8, (t) => { o.rotation.x = x0 + 0.21 * (1 - t); }); } }
      else if (a.id === 'basement') { k.play('her_breath_far', { at: k.P(2.2, 3.4, -1.2), gain: 0.6 }); }
      yield 0.1; } },
  mirror_done: { title: 'One mirror less', *run(k, a) { if (a.id === 'hall' || a.id === 'mantel' || a.id === 'cheval') k.duck(-6, 1.2); if (a.id === 'cheval') { const d = k.ctx.objects?.get?.('dy_dressform'); if (d) d.rotation.y += 0.45; } yield 0.4; } },

  bath_cabinet: { title: 'You shut the cabinet: nothing', stage: (k) => k.put('bath_mirror', 180),
    *run(k) { const B = k.T('bath_cabinet'); hush(k, 0.5); yield 0.5; yield ms(B.dripAfter); k.play('water_drop', { at: k.P(6.55, 8.05, 3.2) }); yield 0.5; } },

  // SCREAM 1
  bath_face: { title: 'SCREAM 1: the face comes through the cloth', stage: (k) => { k.put('bath_mirror', 180); k.ctx.objects?.pose?.('dy_cabinet_bath', 0, 0); k.ctx.lights.set('bath', 'lamps', 1); k.ctx.cloth?.cover?.('bath', 1, { instant: true }); },
    *run(k) { const B = k.T('bath_face'), m = k.mirror('bath'), aim = m.pos.clone(), press = k.ctx.cloth?.pressPose, mine = !!press || !k.real('cloth', 'facePress'); let fc = null, quiet = false, kept = false;
      if (mine) { const dy = clamp(k.eye().y - 0.02 - aim.y, -0.16, 0.2); aim.y += dy; fc = press ? k.pressed('bath', dy) : k.fx.clothFace('bath', dy); }
      const hide = mine && !press ? k.hideCover('bath') : null; const f0 = fc, off = f0 ? k.every((dt) => { f0.t += dt; f0.update(); }) : null;
      k.play('cloth_settle', { at: aim, gain: 0.8 }); k.limit({ move: 0.2, turnDeg: B.gazeDeg + 14 }); if (k.distTo(aim) < 1.5) k.ctx.player.lean?.(aim, B.lean);   // he smooths the cloth: his face is near it
      try {
        yield ms(B.hitAfterDone - B.hush); hush(k, ms(B.hush)); yield ms(B.hush);
        if (!k.looksAt(aim, B.gazeDeg, false)) { k.limit(null); hush(k, ms(B.waitForGaze)); quiet = !(yield [() => k.looksAt(aim, B.gazeDeg, false), ms(B.waitForGaze)]); }
        if (quiet) { // he turned away: it is already out when he looks again, and it goes flat while he looks. The story goes on meanwhile
          const f = fc, stop = off, show = hide; fc = null; kept = true; if (f) { f.press = 0.8; f.mouth = 0.4; }
          k.spawn((function* () { try { const seen = yield [() => k.looksAt(aim, 38, true) && k.ctx.player.room === 'bath', 60]; if (seen) { k.hit('bath_face', 'cloth_brush', { at: aim, size: 0.7 }); k.play('you_gasp', { gain: 0.8 }); if (f) yield* k.ramp(ms(B.quietBulge), (t) => { f.press = 0.8 * (1 - t); f.mouth = 0.4 * (1 - t); }); } } finally { stop?.(); show?.(); f?.dispose(); } })(), 'bath_quiet'); return 'quiet'; }
        k.hit('bath_face', 'hit_cloth_face', { at: aim }); k.play('you_gasp', { delay: 0.09 }); k.expo(B.expo, 0.08); k.ctx.player.shake?.(0.7, 0.45); k.ctx.hands?.act?.('startle', B.fear); k.ctx.player.kick?.({ back: 0.035, pitch: 1, ms: 260 }); if (!mine) k.ctx.cloth.facePress('bath');
        // the tube (idea and test: UP). Its buzz and its restart are SOUND's, on the phases hit and tube_on
        k.go((function* () { const L = k.ctx.lights, level = L.goal?.('bath', 'lamps') ?? 1; if (level <= 0) return; const low = B.tube * level; k.light('bath', 'lamps', low, k.calmFlash ? 0.19 : 0.036); try { yield ms(B.out + B.hold + B.back); } finally { k.emit('bath_face', 'tube_on'); if (!L.goal || Math.abs(L.goal('bath', 'lamps') - low) < 1e-6) k.light('bath', 'lamps', level, 0.17); } })(), 'bath_tube');
        k.after(ms(B.leanBack), () => { k.ctx.player.lean?.(null); k.ctx.player.kick?.({ back: 0.1, pitch: 2, ms: 900 }); });
        k.go((function* () { yield ms(B.curtain); const at = k.P(6.2, 8.05, 4.6); k.play('curtain_rings', { at }); k.ctx.player.shake?.(0.35, 0.3); const c = k.ctx.objects?.get?.('dy_shower_curtain'); if (c) { const x = c.position.x; yield* k.ramp(0.9, (t) => { c.position.x = x + 0.05 * Math.sin(t * 22) * (1 - t); }, (t) => t); c.position.x = x; } })(), 'curtain'); k.limit(null);
        if (fc) { k.go(k.ramp(ms(B.out), (t) => { fc.mouth = Math.min(1, 0.4 + t * 1.5); }, (t) => t)); yield* k.ramp(ms(B.out), (t) => { fc.press = t; }, (t) => 1 - (1 - t) ** 3); yield ms(B.hold); yield* k.ramp(ms(B.back), (t) => { fc.press = 1 - t; fc.mouth = 1 - t * 0.5; fc.hollow = t; }); fc.mouth = 0; k.go(k.ramp(0.3, (t) => { fc.hollow = 1 - t; })); yield* k.ramp(ms(B.sway), (t) => { fc.sway = 1 - t; }, (t) => t); fc.sway = 0; } else yield ms(B.out + B.hold + B.back + B.sway);
        k.play('you_breath_after', { gain: 0.8 }); yield 0.8; k.flags.bathFace = true; return 'hit';
      } finally { k.limit(null); k.ctx.player.lean?.(null); if (!kept) { off?.(); hide?.(); fc?.dispose(); } } } },

  // the audience sees it first
  vanity: { title: 'Three glasses, one of them wrong', stage: (k) => k.put('vanity', 0),
    *run(k) { const B = k.T('vanity'), c = k.ctx, right = k.P(4.5, 3.575, 4.2), left = k.P(4.42, 4.31, 4.2), bed = k.P(1.2, 2.2, 3.8), E = c.engine, body = c.body, covered = () => !!c.story?.state?.mirrors?.vanity, near = () => k.distTo(k.spot('vanity') ?? right) < 1.7; const d = k.fx.double(); d.place(k.P(1.37, 2.35, 2.95), Math.PI / 2); d.play('sit_bed'); d.set({ sit: 1, turn: 0 }); const cage = new THREE.Group(); cage.name = 'fx_cage'; cage.visible = false; c.scene?.add?.(cage); cage.add(d.root); d.root.visible = true; let sits = false, noticed = false, returned = 0, leftIt = false; const busy = () => c.objects?.holding === 'mirror_vanity';      // he covers it at once: then she sits up beside his own face, while his hands are full
      const offU = k.every((dt) => d.update(dt)); const wrong = (on) => { sits = on; const R = E?.mirror?.('vanity_r'); if (on) { R?.show?.(cage); R?.hide?.(body.root); } else { R?.free?.(cage); R?.free?.(body.root); } };   // the cage opens only for this one glass, the room round her stays as it is
      try { yield [() => (k.looksAt(right, 11, false) && near()) || busy(), 12]; if (!busy()) yield [busy, ms(B.firstLook)]; let away = 0, t0 = c.time.now;
        while (!covered() && c.time.now - t0 < 55) { // she sits while nobody looks at that glass
          const onIt = k.looksAt(right, 17, false), turned = k.looksAt(bed, 55, false); away = onIt ? 0 : away + c.time.dt;
          if (!sits && !onIt && !turned && (away > ms(B.awayFor) || busy()) && near()) { d.set({ sit: 1, turn: 0 }); wrong(true); returned++; k.emit('vanity', 'sits'); }
          if (sits && busy() && !noticed) { yield 0.35; if (busy()) { noticed = leftIt = true; k.emit('vanity', 'hit'); k.director?.small(12); k.lookAt(right, 0.8, 0.45); yield* k.ramp(ms(B.headTurn) * 0.6, (t) => d.set({ sit: 1, turn: B.turn * t })); } }
          if (sits && onIt && !noticed) { yield ms(B.noticed); if (k.looksAt(right, 16, false)) { noticed = true; k.emit('vanity', 'hit'); k.director?.small(12); c.player.lean?.(right, B.lean); yield* k.ramp(ms(B.headTurn), (t) => d.set({ sit: 1, turn: B.turn * t })); } }
          if (noticed && !leftIt && !k.looksAt(right, 22, false)) { leftIt = true; c.player.lean?.(null, 0); }
          if (sits && turned) { wrong(false); body.play?.('lie'); k.play('cloth_settle', { at: bed, gain: 0.35 }); k.play('bed_spring', { at: bed, gain: 0.25 }); noticed = noticed || returned > 1; yield ms(B.settle); }
          yield 'frame'; }
        if (sits) { k.go(k.ramp(0.9, (t) => d.set({ sit: 1 - t, turn: B.turn * (1 - t) }))); yield 0.95; k.play('bed_spring', { at: bed, gain: 0.3 }); } if (!noticed) { k.light('nana', 'candle', 0.3, 0.1); yield ms(B.candleLow); k.light('nana', 'candle', 1, 0.5); k.play('bed_spring', { at: bed, gain: 0.45 }); }
        return noticed ? 'seen' : 'unseen';
      } finally { wrong(false); if (noticed && !leftIt) c.player.lean?.(null, 0); offU(); d.dispose(); cage.removeFromParent(); } } },

  // ------------------------------------------------------------------ pennies
  penny_first: { title: 'The long silence after the first penny', stage: (k) => { k.put('bedside', -115, -32); k.ctx.cloth?.blanket?.(1); k.ctx.body.face?.(1); k.ctx.body.penny?.(1, true); k.ctx.body.eyes?.(0); },
    *run(k) { const B = k.T('penny_first'), at = k.P(0.72, 2.35, 3.75); hush(k, ms(B.silence) - 0.3, ['her_sigh', 'you_breath_held', 'penny_lay', 'coin_skin']); k.play('you_breath_held', { gain: 0.6 }); k.go((function* () { yield 1.4; yield* k.ramp(2.6, (t) => k.ctx.body.eyes?.(0.3 * t)); })()); yield ms(B.sigh); k.play('her_sigh', { at, gain: 0.9 }); k.candleLean(0.5); yield 0.4; k.candleLean(0); yield ms(B.silence - B.sigh) - 0.4; } },

  // SCREAM 2
  phone_ring: { title: 'SCREAM 2: the bell, and the eye', stage: (k) => { early.penny_first.stage(k); },
    *run(k) { const B = k.T('phone_ring'), bell = k.P(4.75, 2.95, 4.95), phone = k.obj('ac_phone') ?? k.P(4.5, 7.68, 1.45), face = k.P(0.72, 2.35, 3.74), b = k.ctx.body, near = k.ctx.player.eye.distanceTo(face) < 1.3;
      const ring = k.spawn((function* () { try { k.loop('phone_bell_ext', { at: bell, bus: 'hit' }); k.loop('phone_bell_kitchen', { at: phone, bus: 'hit' }); while (true) { k.flags.bell = true; yield ms(B.ring); k.flags.bell = false; yield ms(B.pause); } } finally { k.flags.bell = false; for (const s of ['phone_bell_ext', 'phone_bell_kitchen']) k.ctx.audio?.stop?.(s, 0); } })(), 'phone_ring'); k.flags.ring = ring;
      k.hit('phone_ring', null); k.startle(B.fear);
      if (near) { k.light('nana', 'candle', B.candleLow, 0); yield ms(B.eyeOpen); b.eyes?.(1); b.set?.({ lidR: 1, lidL: 1, gazeX: 0, gazeY: 0, gaze: 1 }); b.lookAt?.(k.ctx.camera); yield ms(B.candleBack - B.eyeOpen); k.light('nana', 'candle', 1, 0.12); yield ms(B.eyeFor + B.eyeOpen - B.candleBack); b.eyes?.(0.35); b.set?.({ gaze: 0 }); }
      k.play('you_breath_after', { delay: 2.1, gain: 0.8 }); return 'ringing'; } },

  phone_call: { title: "Who's that up there with you?", stage: (k) => { k.put('phone', 0); k.ctx.scares?.stop?.('phone_ring'); },
    *run(k) { const B = k.T('phone_call'), c = k.ctx, P = k.P, ear = {}; k.ctx.scares?.stop?.('phone_ring'); k.play('phone_crackle', { ...ear, gain: 0.7 }); yield ms(B.crackle);
      const v = k.say('voice_nana_call', 'Honey? I can see the light on upstairs.', 'NANA', { ...ear, seconds: 10.76 }); k.after(ms(B.line2), () => c.ui?.subtitle?.("Who's that up there with you?", { who: 'NANA', seconds: 3.2 })); yield v.seconds; k.play('phone_dead', ear); hush(k, 1.6, ['phone_dead']); yield ms(B.deadLine);
      const bed = P(0.9, 2.95, 2.97), up = (id, at, o) => k.play(id, { at, bus: 'hit', ...o }); yield ms(B.penny1); hush(k, 2.4, ['penny_full', 'penny_drop', 'penny_roll', 'penny_settle']); up('penny_full', bed); k.emit('phone_call', 'hit'); yield ms(B.penny2); up('penny_full', P(1.25, 3.05, 2.97), { rate: 0.96 }); yield ms(B.spring); up('bed_spring', bed);
      yield ms(B.firstStep); if (c.player.pos.y < 2.4) { c.nana.setMode('off'); } yield* k.stepsAbove(B); yield ms(B.nothing); const over = c.player.pos.clone().setY(2.75); if (c.player.pos.y < 2) { up('her_knuckle', over); k.startle(0.8); } c.world.doors.set('nana', 0, { by: 'nana', silent: true, speed: 0.6 }); k.spawn(k.doorFeet(), 'door_feet'); yield ms(B.knockThenGo); } },
};
export { lerp, clamp, THREE };
