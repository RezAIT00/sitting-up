// CHECK: the house behind the main menu is alive. The camera breathes a little, the clocks tick, and about every 40 seconds one small thing happens
// that a visitor may or may not notice. Nothing here survives: a new night and "Go on" both set the house up again.
export function makeBackdrop(ctx) {
  let on = false, t = 0, next = 0, n = 0, base = null, undo = []; const cam = () => ctx.camera, W = () => ctx.world, L = () => ctx.lights;
  const door = (id, open, speed, sound) => { const d = W().doors.get(id); if (!d) return false; W().doors.set(id, open, { by: 'nana', speed, silent: !sound }); return true; };
  const say = (id, at, o) => { try { ctx.audio.play?.(id, { at, ...o }); } catch { /* no such sound yet */ } }, P = (x, y, z) => ctx.P(x, y, z);
  const tilt = (id, deg) => { const o = ctx.objects.get?.(id); if (!o) return false; const z = o.rotation.z; let k = 0; const step = (dt) => { k = Math.min(1, k + dt / 1.6); o.rotation.z = z + deg / 57.3 * (1 - (1 - k) ** 3); return k < 1; }; running.push(step); undo.push(() => { o.rotation.z = z; }); return true; };
  let running = [];
  // in this order the first time, so that the first 40 seconds always have the door; then on and on
  const LIST = [
    () => { door('mudroom', .13, .07, true); },                                                         // the door at the end of the hall comes open a hand's breadth
    () => { L().flicker('hall', { seconds: .5, depth: .3, rate: 7 }); },                                // the lamp sinks once
    () => { say('her_step_ceiling', P(5.3, 3.2, 2.9)); setTimeout(() => on && say('her_step_ceiling', P(5.3, 3.9, 2.9)), 1300); },   // two steps on the floor above
    () => { L().set('landing', 'lamps', 0, { fade: .15 }); setTimeout(() => on && L().set('landing', 'lamps', 1, { fade: .4 }), 2600); }, // the light at the top of the stairs goes out, and comes back
    () => { door('mudroom', 0, .16, true); },                                                           // and the door is shut again
    () => { tilt('dy_photo_p4', 2.4) || tilt('dy_frame_p4', 2.4) || L().dip(.5, .35); },                // a picture hangs crooked
    () => { say('bed_spring', P(1.4, 2.2, 3.4), { gain: .8 }); },                                        // somebody turns over in bed upstairs
  ];
  const stop = () => { on = false; running = []; while (undo.length) try { undo.pop()(); } catch { /* gone */ } base = null; };
  return {
    get list() { return LIST.length; }, get state() { return { on, t, n, next }; }, fire(i) { LIST[i % LIST.length](); },
    update(dt, showing) {
      if (!showing) { if (on) stop(); return; }
      if (!on) { on = true; t = 0; n = 0; next = 14; const c = cam(); base = c ? { p: c.position.clone(), x: c.rotation.x, y: c.rotation.y } : null; }
      t += dt; if (!ctx.story?.playing) try { ctx.objects.update?.(dt); } catch { /* the doors and the clock hands only move when somebody asks them to */ } running = running.filter((f) => f(dt)); const c = cam(), k = +(ctx.settings.get('headSway') ?? 1);
      if (c && base) { c.position.set(base.p.x + Math.sin(t * .21) * .012 * k, base.p.y + Math.sin(t * .34) * .006 * k, base.p.z); c.rotation.x = base.x + Math.sin(t * .27 + 1) * .0028 * k; c.rotation.y = base.y + Math.sin(t * .17) * .0045 * k; }
      if (t > next) { try { LIST[n % LIST.length](); } catch (e) { console.warn('menu: ' + e.message); } n++; next = t + 34 + ctx.rand() * 12; }
    },
  };
}
