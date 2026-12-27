// CHECK: a player made of code. Uses only what a person has: turn the head, walk, hold the use key.
// Runs in the browser (tools/robot.mjs) and in node (GAME's tools/sim). Call tick(dt) once before every game step.
//   makeRobot(ctx, {ending:'sit'|'show', message:bool, careful:bool, seed})
const DEG = 180 / Math.PI, wrap = (a) => ((((a + 180) % 360) + 360) % 360) - 180, clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export function makeRobot(ctx, o = {}) {
  const opt = { ending: 'sit', message: true, careful: true, patience: 60, ...o }, W = ctx.world, PL = ctx.player, O = ctx.objects, tmp = PL.pos.clone();
  const R = { log: [], problems: [], tasks: [], scares: [], caught: 0, deaths: 0, walked: 0, ended: null, seconds: 0, chapters: {}, forced: [], nudges: 0 };
  let seedv = opt.seed ?? 7; const rnd = () => ((seedv = (seedv * 16807) % 2147483647) / 2147483647);
  const at = () => ctx.toPlan(PL.pos).map((v) => +v.toFixed(2)), t = () => +ctx.time.now.toFixed(1);
  const say = (what, x = {}) => R.log.push({ t: t(), room: PL.room, what, ...x });
  const problem = (kind, what) => { const p = { kind, what, t: t(), chapter: ctx.story?.state?.chapter, room: PL.room, pos: at(), yaw: Math.round(PL.yaw * DEG + 90) }; if (R.problems.length < 200) R.problems.push(p); say('PROBLEM ' + kind + ': ' + what); return p; };
  const offs = [
    ctx.events.on('task', (d) => { R.tasks.push({ t: t(), id: d.id }); goal.since = ctx.time.now; say('task ' + d.id); }), ctx.events.on('chapter', (d) => { R.chapters[d.id] ??= t(); say('chapter ' + d.id); goal.id = null; path = null; finale = null; }), ctx.events.on('scare', (d) => { if (d.id === 'mirror_finale') { if (d.phase === 'behind') behind = true; if (d.phase === 'start' || d.phase === 'end') { behind = false; if (d.phase === 'start') finale = null; } } }),
    ctx.events.on('scare', (d) => { R.scares.push({ t: t(), ...d }); if (d.id === 'caught' && d.phase === 'start') { R.caught++; turnAround = opt.careful && rnd() < .7 ? 1.4 : 0; } }),
    ctx.events.on('respawn', () => { R.deaths++; path = null; goal.id = null; say('died, woke up again'); }), ctx.events.on('use', (d) => { if (d.phase === 'done') press = 0; }), ctx.events.on('ending', (d) => { R.ended = d.id; say('ending ' + d.id); }),
  ];
  const goal = { id: null, since: 0, pos: null }; let path = null, wp = 0, pathAt = -9, still = 0, lastPos = PL.pos.clone(), nudge = 0, nudgeDir = 1, nudgeN = 0, turnAround = 0, press = 0, glance = 8, aimT = 0, finale = null, behind = false, wantYaw = null, doorWait = 0, noCtrl = 0;

  const SPOTS = { cabinet_bath: 'bath_mirror', mirror_bath: 'bath_mirror', mirror_hall: 'hall_mirror', mirror_mantel: 'clock_mantel', mirror_cheval: 'cheval', mirror_vanity: 'vanity', sheets: 'closet', pennies: 'bedside', blanket: 'bedside', eyes: 'bedside', penny_1: 'bedside', penny_2: 'bedside', breaker: 'fusebox', photo_p4: 'stairs_step5', photo_p5: 'stairs_step11', door_front: 'front_door', photo_p2: 'photo_p2' };
  const standFor = (g) => { const s = W.spots.get(SPOTS[g.id] ?? g.id); return s ? s.pos.clone() : tmp.set(g.pos.x, PL.pos.y, g.pos.z).clone().setY(W.floorY?.(g.pos) ?? g.pos.y); };
  function choose() {
    const ob = ctx.story?.objective ?? ctx.game?.objective?.() ?? { targets: [] }; let l = ob.targets ?? []; const S = ctx.story?.state;
    if (ob.id === 'finale') return { id: 'mark', pos: ctx.P(6.45, 1.15, 0) };
    if (ob.id === 'sit' || ob.id === 'choice') { const has = (id) => l.find((x) => x.id === id); const want = opt.ending === 'show' ? has('machine') ?? has('mirror_hall') : opt.message && has('machine') ? has('machine') : has('vigil_chair'); if (opt.ending === 'show' && S?.message && !S?.exam) return null; l = want ? [want] : l; }
    if (!l.length) return null; const cur = l.find((x) => x.id === goal.id); if (cur) return { id: cur.id, pos: O.things?.has?.(cur.id) ? O.pos(cur.id) : ctx.P(...cur.pos) };
    let best = null, bd = 1e9; for (const x of l) { const pos = O.things?.has?.(x.id) ? O.pos(x.id) : ctx.P(...x.pos), far = W.pathDistance?.(PL.pos, standFor({ id: x.id, pos })), d = Number.isFinite(far) ? far : pos.distanceTo(PL.pos); if (d < bd) { bd = d; best = { id: x.id, pos }; } } return best;
  }
  const yawTo = (v) => Math.atan2(-(v.z - PL.eye.z), v.x - PL.eye.x) * DEG, pitchTo = (v) => Math.atan2(v.y - PL.eye.y, Math.hypot(v.x - PL.eye.x, v.z - PL.eye.z)) * DEG;
  // one step of the hand: returns the held input
  function steer(yaw, pitch, dt, speed = 260) { const y = wrap(yaw - (PL.yaw * DEG + 90)), p = pitch - PL.pitch * DEG; return { err: Math.hypot(y, p), yerr: Math.abs(y), yaw: clamp(y / Math.max(dt, 1 / 60) * .22, -speed, speed), pitch: clamp(p / Math.max(dt, 1 / 60) * .22, -150, 150) }; }

  function tick(dt) {
    R.seconds += dt; const out = { forward: 0, right: 0, yaw: 0, pitch: 0, use: false, run: false }, send = () => ctx.input.robot(out); if (R.ended || dt <= 0) return send();
    const moved = Math.hypot(PL.pos.x - lastPos.x, PL.pos.z - lastPos.z); R.walked += moved; lastPos.copy(PL.pos);
    const y = PL.pos.y; if (y < -2.7 || y > 3.4 || !Number.isFinite(y)) problem('fell out of the house', `height ${y}`);
    if (!PL.controlled) { noCtrl += dt; goal.since += dt; if (noCtrl > 45 && !R.frozen) { R.frozen = true; problem('no control', `the player could not move for ${noCtrl.toFixed(0)} s (objective ${ctx.story?.objective?.id})`); } return send(); } noCtrl = 0; R.frozen = false;
    if (turnAround > 0) { turnAround -= dt; if (wantYaw == null) wantYaw = PL.yaw * DEG + 90 + 180; const s = steer(wantYaw, 0, dt, 420); out.yaw = s.yaw; out.pitch = s.pitch; if (turnAround <= 0) wantYaw = null; return send(); }
    const g = choose(); if (!g) { goal.id = null; goal.since = ctx.time.now; path = null; const s = steer(PL.yaw * DEG + 90 + 40, 0, dt, 40); out.yaw = s.yaw; out.pitch = s.pitch; return send(); }
    if (g.id !== goal.id) { goal.id = g.id; goal.since = ctx.time.now; path = null; nudgeN = 0; aimT = 0; press = 0; } goal.pos = g.pos;
    // the last stand at the hall mirror: hold out, step aside when she is close
    if (g.id === 'mark') { const d = Math.hypot(PL.pos.x - g.pos.x, PL.pos.z - g.pos.z); if (d < .55 && !finale) finale = { t: 0, go: false }; if (finale) { finale.t += dt; const N = ctx.nana.pos, near = Math.hypot(N.x - PL.pos.x, N.z - PL.pos.z); // he acts opt.asideDelay s after her breath is behind him (phase 'behind'), like a person would
        if (behind) finale.since = (finale.since ?? 0) + dt; if ((finale.since ?? 0) > (opt.asideDelay ?? .5)) { if (!finale.go) say('steps aside, she is ' + near.toFixed(2) + ' m away, height ' + N.y.toFixed(2)); finale.go = true; }
        const s = steer(-90, -4, dt); out.yaw = s.yaw; out.pitch = s.pitch; if (finale.go && Math.abs(PL.pos.x - g.pos.x) < .62) out.right = 1; if (finale.go && (finale.gone = (finale.gone ?? 0) + dt) > 12) { finale = null; behind = false; } if (finale) { finale.near = Math.min(finale.near ?? 9, near); R.finale = finale; } return send(); } }
    if (ctx.time.now - goal.since > (g.id === 'mark' ? 240 : opt.patience)) { const near = O.near; problem('could not do it', `"${g.id}" not done after ${g.id === 'mark' ? 240 : opt.patience} s. Under the dot: ${near ?? 'nothing'}, distance ${PL.eye.distanceTo(g.pos).toFixed(2)} m, sight ${W.lineClear(PL.eye, g.pos) ? 'clear' : 'blocked'}`); R.forced.push(g.id); goal.since = ctx.time.now; const th = O.things?.get(g.id); try { if (globalThis.__game?.use) globalThis.__game.use(g.id); else O.use?.(g.id); if (!th) PL.place(g.pos); } catch (e) { problem('use failed', String(e)); } return send(); }
    // she may be behind us: look back now and then during the hunt
    if (opt.careful && ctx.nana?.mode === 'hunt') { glance -= dt; if (glance < 0) { glance = 5 + rnd() * 4; turnAround = 1.1; wantYaw = null; return send(); } }
    const th = O.things?.get(g.id), reach = (th?.reach ?? 1.3) * .92, half = th?.half, q = tmp.copy(g.pos); if (half) q.set(clamp(PL.eye.x, g.pos.x - half.x, g.pos.x + half.x), clamp(PL.eye.y, g.pos.y - half.y, g.pos.y + half.y), clamp(PL.eye.z, g.pos.z - half.z, g.pos.z + half.z));
    const dist = PL.eye.distanceTo(q), stand = standFor(g), dStand = Math.hypot(stand.x - PL.pos.x, stand.z - PL.pos.z), sameFloor = Math.abs(stand.y - PL.pos.y) < .7;
    if (!th && dStand < .4 && sameFloor) { const s = steer(yawTo(g.pos), -10, dt); out.yaw = s.yaw; out.pitch = s.pitch; return send(); }
    if (th && sameFloor && dist < reach && (dStand < .45 || O.near === g.id || (path && wp >= path.length))) {
      aimT += dt; const wob = aimT > 2.5 ? Math.sin(aimT * 2.1) * Math.min(12, aimT * 2) : 0, s = steer(yawTo(g.pos) + wob, pitchTo(g.pos) + (aimT > 5 ? Math.cos(aimT * 1.3) * 8 : 0), dt, 200); out.yaw = s.yaw; out.pitch = s.pitch;
      if (O.near === g.id || O.holding?.id === g.id) { press += dt; out.use = th.hold > 0 ? press % (th.hold + 1.3) > .3 : press % .7 > .3 && press % .7 < .4; } else { press = 0; if (aimT > 4 && s.err < 6) { out.forward = Math.sin(aimT * 1.7) * .5; out.right = Math.cos(aimT) * .5; } } return send();
    }
    press = 0; aimT = 0;
    if (!path || (ctx.time.now - pathAt > 4 && !W.stairAt?.(PL.pos)) || path.goal !== g.id) { path = W.path(PL.pos, stand, { doors: true }); pathAt = ctx.time.now; wp = path && Math.hypot(path[0].x - PL.pos.x, path[0].z - PL.pos.z) > .3 ? 0 : 1; if (!path) { problem('no way', `no path to "${g.id}"`); goal.since -= opt.patience; path = null; return send(); } path.goal = g.id; }
    while (wp < path.length && Math.hypot(path[wp].x - PL.pos.x, path[wp].z - PL.pos.z) < (wp === path.length - 1 ? .16 : .24)) wp++;
    const to = path[Math.min(wp, path.length - 1)];
    // a shut door in the way: aim at the knob, press once, wait
    if (doorWait > 0) doorWait -= dt; const door = W.doors.all().find((d) => d.open < .5 && !d.moving && Math.abs((d.z ?? d.pos.y - 1) - PL.pos.y) < .5 && Math.hypot(d.pos.x - PL.pos.x, d.pos.z - PL.pos.z) < 1.25 && crosses(d, to));
    if (door && !door.locked) { door.pulls = 0; door.since = undefined; } if (door && doorWait <= 0) { if (door.locked) { door.pulls = (door.pulls ?? 0) + (O.near === 'door_' + door.id ? 1 : 0); door.since ??= ctx.time.now; if (!door.told && door.pulls > 5 && ctx.time.now - door.since > 25) { door.told = true; problem('locked door', `the way to "${g.id}" leads through the locked door ${door.id}`); } } const k = O.pos('door_' + door.id), s = steer(yawTo(k), pitchTo(k), dt, 220); out.yaw = s.yaw; out.pitch = s.pitch; if (O.near === 'door_' + door.id) { out.use = true; doorWait = 1; if (door.locked && door.pulls > 1) { turnAround = 1; wantYaw = null; } } else { const far = Math.hypot(k.x - PL.pos.x, k.z - PL.pos.z); if (far > .75 && s.yerr < 15) out.forward = .6; still += dt; if (still > 3) { out.forward = -1; if (still > 3.8) { still = 0; nudgeN++; } } } return send(); }
    const s = steer(yawTo(to.clone().setY(PL.eye.y)), -5, dt); out.yaw = s.yaw; out.pitch = s.pitch; out.forward = s.yerr < 35 ? 1 : s.yerr < 70 ? .35 : 0; out.run = opt.run ?? (ctx.nana?.mode === 'hunt' && !!opt.run);
    if (nudge > 0) { nudge -= dt; out.right = nudgeDir; out.forward = -.4; return send(); }
    if (out.forward > .3 && moved / dt < .12) still += dt; else still = Math.max(0, still - dt * 2);
    if (still > 1.6) { still = 0; nudge = .45; nudgeDir = rnd() < .5 ? -1 : 1; nudgeN++; R.nudges++; path = null; if (nudgeN === 4) problem('stuck', `cannot get on towards "${g.id}", next point ${ctx.toPlan(to).map((v) => v.toFixed(2))}`); if (nudgeN > 6) { problem('stuck for good', `moved by hand to go on towards "${g.id}"`); PL.place(to); nudgeN = 0; } }
    send();
  }
  function crosses(d, to) { const p = d.plan, a = p.axis === 'x' ? [(p.at[0] + p.at[1]) / 2, p.span[0], (p.at[0] + p.at[1]) / 2, p.span[1]] : [p.span[0], (p.at[0] + p.at[1]) / 2, p.span[1], (p.at[0] + p.at[1]) / 2], x0 = PL.pos.x, y0 = -PL.pos.z, x1 = to.x, y1 = -to.z, dx = x1 - x0, dy = y1 - y0, ex = a[2] - a[0], ey = a[3] - a[1], den = dx * ey - dy * ex; if (Math.abs(den) < 1e-9) return false; const u = ((a[0] - x0) * ey - (a[1] - y0) * ex) / den, v = ((a[0] - x0) * dy - (a[1] - y0) * dx) / den; return u >= -.05 && u <= 1.05 && v >= -.05 && v <= 1.05; }
  return { tick, result: R, stop() { offs.forEach((f) => f?.()); ctx.input.robot(null); } };
}
