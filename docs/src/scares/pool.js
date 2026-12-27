// Small wrong things nobody points at. About half of them happen in one night, chosen by the seed of the night.
// ch = [from, to], room = where the thing is, w = weight, medium = one of at most three a night. can(k) must be true, run(k) does it.
// Rule: things change only while nobody looks, or in a blink of the light.
export function makePool(ctx, k) {
  const P = k.P, S = () => ctx.story?.state ?? {}, O = (id) => ctx.objects?.get?.(id) ?? null, here = () => ctx.player.room, undo = [];
  const unseen = (v, deg = 48) => !k.looksAt(v, deg), at = (id, fb) => k.obj(id) ?? fb; const far = (v, d) => ctx.player.pos.distanceTo(v) > d;
  const change = (o, fn) => { const p = o.position.clone(), q = o.quaternion.clone(), s = o.scale.clone(), vis = o.visible; undo.push(() => { o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); o.visible = vis; }); fn(o); };
  const sound = (id, v, o) => k.play(id, { at: v, ...o });
  const upstairs = () => ctx.player.pos.y > 2.4, ground = () => Math.abs(ctx.player.pos.y) < 1;
  const list = [
    // --- seen, if you look
    { id: 'chair_pulled_1', ch: [1, 2], w: 3, can: () => O('dy_chair_1') && here() !== 'kitchen', run: () => change(O('dy_chair_1'), (o) => { o.position.x += 0.12; o.rotation.y += 0.12; }) },
    { id: 'chair_pulled_2', ch: [3, 5], w: 3, after: 'chair_pulled_1', can: () => O('dy_chair_1') && here() !== 'kitchen', run: () => change(O('dy_chair_1'), (o) => { o.position.x += 0.14; o.rotation.y += 0.35; }) },
    { id: 'recliner_hollow', ch: [2, 6], w: 3, can: () => O('dy_recliner_seat') && here() !== 'living', run: () => change(O('dy_recliner_seat'), (o) => { o.scale.y *= 0.72; }) },
    { id: 'slippers', ch: [4, 5], w: 3, can: () => O('dy_slippers') && !upstairs(), run: () => change(O('dy_slippers'), (o) => { o.position.copy(P(6.45, 5.72, 2.955)); }) },
    { id: 'angels', ch: [2, 6], w: 2, can: () => O('dy_angel1') && here() !== 'living', run: () => { for (let i = 1; i <= 5; i++) { const o = O('dy_angel' + i); if (o) change(o, (q) => { q.rotation.y += Math.PI; }); } } },
    { id: 'dummy_turns', ch: [2, 5], w: 2, can: () => O('dy_dressform') && here() !== 'sewing', run: () => change(O('dy_dressform'), (o) => { o.rotation.y += 0.45; }) },
    { id: 'sixth_coat', ch: [1, 6], w: 2, can: () => O('dy_coat6') && here() !== 'mudroom', run: () => change(O('dy_coat6'), (o) => { o.visible = true; }) },
    { id: 'boots_apart', ch: [1, 6], w: 2, can: () => O('dy_boots') && here() !== 'hall', run: () => change(O('dy_boots'), (o) => { o.rotation.y += 1.9; }) },
    { id: 'receiver_hangs', ch: [4, 5], w: 2, can: () => O('dy_receiver') && here() !== 'kitchen', run: () => { change(O('dy_receiver'), (o) => { o.position.y -= 0.75; }); sound('receiver_cord_swing', at('ac_phone', P(4.5, 7.7, 0.7))); } },
    { id: 'door_shut', ch: [2, 5], w: 4, can: () => doorPick(true), run: () => { const d = doorPick(true); ctx.world.doors.set(d.id, 0, { by: 'nana', silent: ctx.player.pos.distanceTo(d.pos) > 6, speed: 0.55 }); } },
    { id: 'door_open', ch: [1, 5], w: 4, can: () => doorPick(false), run: () => { const d = doorPick(false); ctx.world.doors.set(d.id, 0.16, { by: 'nana', speed: 0.12, silent: true }); sound('door_hinge', d.pos, { gain: 0.5 }); } },
    { id: 'tap', ch: [2, 5], w: 2, can: () => here() !== 'bath', run: () => sound('water_drop', P(4.95, 8, 3.85), { gain: 1 }) },
    // --- heard
    { id: 'musicbox', ch: [2, 5], w: 3, can: () => true, run: () => sound('musicbox_three_notes', upstairs() ? P(2, 3, 0.8) : P(4.2, 4, 3.8), { gain: 0.7 }) },
    { id: 'knuckle_window', ch: [1, 5], w: 3, can: () => !upstairs(), run: () => sound('her_knuckle', P(2.1, 0.1, 4.4), { gain: 0.9 }) },
    { id: 'bedspring', ch: [1, 3], w: 4, can: () => here() !== 'nana', run: () => sound('bed_spring', P(1.4, 2.2, 3.4), { gain: 1 }) },
    { id: 'roof_half', ch: [3, 6], w: 4, can: () => true, run: () => { const h = sound('ice_slide', P(3.4, 5, 5.6), { gain: 0.9 }); k.after(0.62, () => h.stop?.(0.02)); } },
    { id: 'letter_slot', ch: [1, 5], w: 3, can: () => here() !== 'hall', run: () => sound('letter_slot', P(5.42, 0.25, 0.95)) },
    { id: 'hum', ch: [2, 5], w: 3, can: () => ground() || upstairs(), run: () => { const v = upstairs() ? P(5.8, 8.4, 4.2) : here() === 'living' ? P(2.6, 7.6, 1.4) : P(2.2, 2.6, 1.3); const room = ctx.player.room, h = sound('her_hum', v, { gain: 0.8 }); k.spawn((function* () { yield [() => ctx.player.room !== room, 9]; h.stop?.(0.05); })(), 'hum'); } },
    { id: 'step_above', ch: [1, 3], w: 3, can: () => ground() && ctx.nana.mode !== 'hunt', run: () => { const p = ctx.player.pos.clone().setY(2.8); sound('her_step_ceiling', p); k.after(0.9, () => sound('her_step_ceiling', p.clone().add(P(0.3, 0.4, 0)))); } },
    { id: 'cloth_behind', ch: [2, 5], w: 2, can: () => true, run: () => sound('cloth_brush', ctx.player.pos.clone().addScaledVector(ctx.player.forward, -1.6).setY(ctx.player.pos.y + 0.6), { gain: 0.6 }) },
    // --- medium: at most three a night
    { id: 'white_coat', ch: [1, 5], w: 3, medium: true, can: () => here() === 'mudroom' && ctx.nana.mode !== 'hunt' && !k.big() && unseen(P(6.6, 7.9, 1.2), 30), run: () => k.spawn(figure(P(6.62, 7.95, 0), 180, 'stand', 26, 3.5), 'white_coat') },
    { id: 'tub', ch: [3, 5], w: 3, medium: true, can: () => here() === 'landing' && ctx.nana.mode === 'off' && ctx.world.doors.get('bath').open > 0.4 && unseen(P(6.3, 8.05, 4.2), 40), run: () => k.spawn(figure(P(6.5, 8.05, 2.95), 180, 'stand', 24, 5), 'tub') },
    { id: 'sofa', ch: [2, 4], w: 3, medium: true, can: () => here() === 'hall' && ctx.nana.mode !== 'hunt' && ctx.nana.mode !== 'bed' && unseen(P(2.3, 0.5, 1.2), 40), run: () => k.spawn(figure(P(2.3, 0.5, 0), 80, 'stand', 22, 5), 'sofa') },
    { id: 'mirror_breathes', ch: [3, 6], w: 3, medium: true, can: () => S().mirrors?.mantel && here() === 'living' && k.distTo(P(0.62, 3.2, 0)) < 3, run: () => { k.breatheCover('mantel', 1); sound('her_breath_far', k.mirror('mantel').pos, { gain: 0.8 }); } },
    { id: 'knob', ch: [2, 5], w: 3, medium: true, can: () => nearDoor(), run: () => { const d = nearDoor(); sound('door_rattle', d.pos, { gain: 0.45, rate: 0.7 }); const o = O(`dy_${d.id}_knob`); if (o) k.spawn(k.ramp(2.4, (t) => { o.rotation.z = 1.1 * Math.sin(Math.PI * t); }), 'knob'); } },
    { id: 'bolt_open', ch: [4, 5], w: 2, medium: true, can: () => here() !== 'hall' && here() !== 'basement' && ctx.world.doors.get('basement').open < 0.1, run: () => { ctx.world.doors.set('basement', 0.75, { by: 'nana', speed: 0.3, silent: true }); sound('bolt_slide', ctx.world.doors.get('basement').pos); } },
  ];
  // she stands there for a moment, gone in a blink of the light
  function* figure(p, yaw, pose, deg, wait) { const N = ctx.nana, mode = N.mode; if (mode === 'hunt' || mode === 'bed') return; N.setMode('scripted'); N.place(p, yaw, pose); N.show(true); try { const seen = yield [() => k.looksAt(p.clone().setY(p.y + 1.2), deg), wait + 8]; if (seen) { k.director.small(18); yield 0.55; } yield* k.blackout(0.32); } finally { if (N.mode === 'scripted') { N.show(false); N.setMode(mode); } } }
  const doorPick = (open) => ctx.world.doors.all().filter((d) => ['kitchen', 'mudroom', 'nana', 'closet', 'sewing', 'basement'].includes(d.id) && !d.locked && !d.moving && (open ? d.open > 0.5 : d.open < 0.05) && far(d.pos, 2.4) && !k.looksAt(d.pos, 60) && !(d.id === 'basement' && here() === 'basement'))[0];
  const nearDoor = () => ctx.world.doors.all().find((d) => !['front', 'back'].includes(d.id) && d.open < 0.05 && !d.moving && d.pos.distanceTo(ctx.player.eye) < 2.6 && k.looksAt(d.pos, 30, false));
  let used = new Set(), night = null;
  const pool = {
    list, change, later(fn) { undo.push(fn); }, get used() { return [...used]; },
    fresh() { used = new Set(); night = null; ctx.director?.fresh?.(); },
    reset() { while (undo.length) try { undo.pop()(); } catch { /* gone */ } },
    // the seed of the night decides what exists tonight at all: about 60 %
    tonight() { return (night ??= new Set(list.filter(() => ctx.rand() < 0.62).map((i) => i.id))); },
    draw(medium) { const ch = S().chapter ?? 2, kept = list.filter((i) => pool.tonight().has(i.id) && !used.has(i.id) && i.ch[1] >= 5), save = ch < 5 && kept.length <= 3;   // three are kept back for the hunt
      const ok = list.filter((i) => !(save && i.ch[1] >= 5)).filter((i) => pool.tonight().has(i.id) && !used.has(i.id) && ch >= i.ch[0] && ch <= i.ch[1] && (!i.medium || medium) && (!i.after || used.has(i.after)) && safe(i)); if (!ok.length) return null; let sum = ok.reduce((a, i) => a + i.w * (i.medium ? 1.6 : 1), 0), r = ctx.rand() * sum; for (const i of ok) { r -= i.w * (i.medium ? 1.6 : 1); if (r <= 0) { pool.fire(i.id); return i.id; } } return null; },
    fire(id) { const i = list.find((q) => q.id === id); if (!i) return false; used.add(id); if (i.medium) k.director.tookMedium(); try { i.run(); } catch (e) { console.error('[scares] pool', id, e); } ctx.events.emit('scare', { id: 'pool:' + id, phase: 'start' }); k.after(1.5, () => ctx.events.emit('scare', { id: 'pool:' + id, phase: 'end' })); return true; },
  };
  const safe = (i) => { try { return !!i.can(); } catch { return false; } };
  return pool;
}
