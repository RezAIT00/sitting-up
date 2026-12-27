// SCARES: her brain. Becomes ctx.nana. No DOM, runs in node.
// Three rules, never broken in the hunt:
//   1. seen in the direct view, in light: she stands still.   2. dark or out of sight: she comes.   3. a mirror is not looking.
// She walks every metre herself. Nothing here moves her while she is seen.
import * as THREE from 'three';
import { clamp, wrap, lerp, DEG } from '../scares/kit.js';

export const CFG = {
  startDelay: 0.18,          // s unseen before she starts
  far: 0.62, near: 0.95, mirror: 0.8, rush: 2.3, retreat: 1.35, hurryStairs: 0.85,   // m/s
  rushDist: 2.4, rushUnseen: 2.6,                                                     // m, s
  reach: 0.62, reachDy: 0.6,
  arm: 1.35,                 // m: her way ends here (he stands in a corner, behind the sofa): she reaches over
  stride: { walk: 0.42, rush: 0.7 },
  doorTime: 1.05,            // s with her hand on the door
  heardFirst: 2, heardWithin: 7,       // steps that must have been audible before she may come closer than quietDist
  quietDist: 2.5,
  stareFlicker: [8, 3.6],    // s of staring before the light gives her a step (anger 0..1)
  flickerFor: [0.26, 0.42],
  lurkMax: 55, lurkPause: 80,
  minLight: 0.1,
  hearStop: 3.2,
  hear: { from: 0.45, hurry: 1.45, seconds: [3, 9], stay: 2.5 },                          // a thrown door: she comes to it, faster for a while
  extraStep: { within: 7.5, after: 0.34, pause: [0.8, 1.5], every: 8, walked: 0.9 },     // he stops, she takes one step more, then stops too
};

// where it hurts. pose, plan position, direction she looks (plan yaw, degrees), how she may leave
export const LURK = {
  landing_end: { room: 'landing', at: [5.3, 6.22, 2.95], yaw: -90, pose: 'stand' },
  tub: { room: 'bath', at: [6.52, 8.05, 2.95], yaw: 180, pose: 'stand', via: [5.85, 8.05, 2.95] },
  row: { room: 'basement', at: [3.9, 1.8, -2.45], yaw: -128, pose: 'hang' },
  recliner: { room: 'living', at: [3.72, 4.55, 0], yaw: -120, pose: 'chair', via: [3.3, 3.85, 0] },
  nana_door: { room: 'nana', at: [4.2, 1.2, 2.95], yaw: 118, pose: 'stand' },
  bed: { room: 'nana', at: [1.37, 2.35, 2.95], yaw: 0, pose: 'lie', via: [2.75, 2.2, 2.95] },
  coats: { room: 'mudroom', at: [6.45, 7.85, 0], yaw: 180, pose: 'stand' },
  sofa: { room: 'living', at: [2.3, 0.5, 0], yaw: 80, pose: 'stand', via: [3.75, 0.7, 0] },
  sewing: { room: 'sewing', at: [3.55, 6.0, 2.95], yaw: 20, pose: 'stand' },
};
const AWAY = ['bed', 'tub', 'sewing', 'coats', 'row', 'landing_end', 'sofa'];

export async function init(ctx) {
  const v = new THREE.Vector3(), w = new THREE.Vector3(), W = () => ctx.world, B = () => ctx.body;
  const pos = ctx.P(1.37, 2.35, 2.95);
  let yaw = 0, mode = 'off', pose = 'lie', frozen = false, anger = 0, leash = 0;
  let goal = null, path = null, pathI = 0, pathAt = -9, pathFor = null, fails = 0, stuckT = 0, lastPos = pos.clone();
  let unseen = 9, seenT = 0, mirrorT = 0, moving = false, speed = 0, strideD = 0, foot = 0, dragT = 0, door = null;
  let heard = 0, calmUntil = 0, darkUntil = -1, lastSeenAt = -99, lurkAt = null, lurkT = 0, lurkSeen = false, nextLurk = 25, reachSent = false, breathT = 0, holdUntil = -1, sinceMoved = 0, stareNext = 0;
  let per = { seen: false, mirror: false, lit: 0, inView: false }, puppetPath = null, hisWalk = 0, haltAt = -1, haltTill = -1, haltNext = 0, armT = 0, hurryTill = -1;

  const setPose = (p, o) => { if (p === pose && !o?.again) return; pose = p; B()?.play?.(p, { fade: 0.18, ...o }); };
  const freeze = (f) => { if (f === frozen) return; frozen = f; B()?.freeze?.(f); };
  const apply = () => { B()?.setPosition?.(pos); B()?.setDirection?.(yaw); };
  const planYaw = (deg) => { const a = deg * DEG; return Math.atan2(Math.cos(a), -Math.sin(a)); };       // plan degrees -> rotation.y with +Z as front
  const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
  const toP = () => flat(pos, ctx.player.pos);
  const sameFloor = () => Math.abs(pos.y - ctx.player.pos.y) < CFG.reachDy;

  // ---- does he see her
  function points() { const p = B()?.points; if (p?.length) return p; const h = pose === 'chair' ? 1.15 : pose === 'lie' ? 0.75 : 1.5; return [h, h * 0.75, h * 0.45, 0.1].map((y) => new THREE.Vector3(pos.x, pos.y + y, pos.z)); }
  function ownSight(list, margin) { // when the engine can't answer
    const cam = ctx.camera; cam.updateMatrixWorld?.(); const e = ctx.player.eye ?? cam.position; let clear = 0, inView = false;
    for (const q of list) { v.copy(q).project(cam); const m = 1 + margin; if (v.z > 1 || Math.abs(v.x) > m || Math.abs(v.y) > m) continue; w.copy(q).sub(e); cam.getWorldDirection(v); if (v.dot(w) <= 0) continue; inView = true; if (W()?.lineClear?.(e, q) ?? true) clear++; }
    const lit = Math.max(ctx.lights?.level?.(list[1]) ?? 1, torchOn(list[1]) ? 1 : 0); return { seen: clear > 0 && lit >= CFG.minLight, inView, clear: clear / list.length, lit }; }
  function torchOn(q) { if ((ctx.player.torchLevel ?? (ctx.player.torchOn ? 1 : 0)) < 0.6 * (ctx.scares?.kit?.torchCap ?? 1)) return false; const e = ctx.player.eye ?? ctx.camera.position; w.copy(q).sub(e); const d = w.length(); ctx.camera.getWorldDirection(v); return d < 9 && v.angleTo(w) < 24 * DEG; }
  function look() {
    if (mode === 'off' || B()?.visible === false) return { seen: false, mirror: false, lit: 0, inView: false };
    const list = points(); let r = null; try { r = ctx.engine?.isSeen?.(list, { minLight: CFG.minLight, margin: 0.14 }); } catch { /* own answer below */ }
    if (!r || typeof r.seen !== 'boolean') r = ownSight(list, 0.14);
    let seen = r.seen; if (seen && ctx.time.now < darkUntil && !list.some(torchOn)) seen = false;
    let m = null; if (!seen) try { m = ctx.engine?.isSeenInMirror?.(list); } catch { /* none */ }
    return { seen, mirror: !!m?.seen, lit: r.lit ?? 1, inView: !!r.inView, clear: r.clear ?? 0 }; }

  // ---- walking
  function doorAhead(next) { for (const d of W()?.doors?.all?.() ?? []) { if (d.open > 0.45 || Math.abs(pos.y - d.z) > 1.2) continue; const cx = d.cx, cz = -d.cy; const near = Math.hypot(pos.x - cx, pos.z - cz); if (near > 0.95) continue;
      const ax = d.plan.axis === 'x'; const s0 = ax ? pos.x - cx : pos.z - cz, s1 = ax ? next.x - cx : next.z - cz; if (s0 * s1 < 0 || (Math.abs(s1) < 0.2 && Math.abs(s0) > 0.05)) return d; } return null; }
  function setPath(to) { path = W()?.path?.(pos, to, { doors: true }) ?? null; pathI = 0; pathAt = ctx.time.now; pathFor = to.clone(); while (path && pathI < path.length - 1 && flat(path[pathI], pos) < 0.18) pathI++; if (!path) fails++; else fails = 0; return path; }
  function pathLeft() { if (!path) return Infinity; let d = pos.distanceTo(path[pathI] ?? pos); for (let i = pathI; i < path.length - 1; i++) d += path[i].distanceTo(path[i + 1]); return d; }
  function emitStep(sp) { foot = 1 - foot; const st = W()?.stairAt?.(pos); const surface = W()?.surfaceAt?.(pos) ?? 'wood'; const d = ctx.player.pos.distanceTo(pos); if (d < CFG.heardWithin) heard++;
    ctx.events.emit('nana:step', { pos: pos.clone(), surface, foot, speed: sp, stair: st ? st.n : null, stairs: st?.id ?? null }); if (d < 6) ctx.events.emit('nana:near', { distance: d }); }
  function advance(sp, dt) { // along the path; returns true when there
    if (door) { door.t += dt; if (door.d.open > 0.5 || door.t > CFG.doorTime + 1.2) door = null; else { if (!door.sent && door.t > CFG.doorTime * 0.35) { door.sent = true; if (door.d.locked) W().doors.lock(door.d.id, false); W().doors.set(door.d.id, true, { by: 'nana', speed: 0.85 }); } setPose('stand'); return false; } }
    if (!path || pathI >= path.length) return true;
    let left = sp * dt, moved = 0;
    while (left > 1e-5 && pathI < path.length) { const q = path[pathI], d = pos.distanceTo(q); const da = doorAhead(q); if (da) { door = { d: da, t: 0, sent: false }; break; }
      if (d < 1e-3 || (Math.hypot(q.x - pos.x, q.z - pos.z) < 0.02 && Math.abs(q.y - pos.y) < 0.4)) { pathI++; continue; } const s = Math.min(left, d), y0 = pos.y; const dir = Math.atan2(q.x - pos.x, q.z - pos.z);
      pos.lerp(q, s / d); const fy = W()?.floorY?.(v.set(pos.x, Math.max(y0, pos.y) + 0.12, pos.z)); if (fy != null && Math.abs(fy - pos.y) < 0.5) pos.y = fy;
      if (Math.hypot(q.x - pos.x, q.z - pos.z) > 0.02) yaw += wrap(dir - yaw) * clamp(dt * 9); left -= s; moved += s; if (s >= d - 1e-4) pathI++; }
    const onStairs = !!W()?.stairAt?.(pos); const st = onStairs ? 0.31 : sp > 1.5 ? CFG.stride.rush : CFG.stride.walk; strideD += moved; if (strideD >= st) { if (haltAt > ctx.time.now) strideD = st; else { strideD -= st; emitStep(sp); } }   // he just stopped: the one late step comes at haltAt, no other in between
    dragT -= dt; if (dragT <= 0 && moved > 0) { dragT = 0.25; ctx.events.emit('nana:drag', { pos: pos.clone(), speed: sp }); }
    setPose(onStairs ? 'stairs' : sp > 1.5 ? 'rush' : 'walk'); B()?.setSpeed?.(sp); speed = sp; return pathI >= path.length; }
  function follow(to, sp, dt) { // repath when needed, unstick
    if (!pathFor || pathFor.distanceTo(to) > 0.45 || ctx.time.now - pathAt > 2.5 || !path) { if (ctx.time.now - pathAt > 0.3) setPath(to); }
    if (!path) return fails > 6 ? 'lost' : false; const there = advance(sp, dt);
    if (!door) { stuckT = lastPos.distanceTo(pos) < sp * dt * 0.2 ? stuckT + dt : 0; lastPos.copy(pos); if (stuckT > 1.2) { stuckT = 0; path = null; fails++; if (fails > 3) { const q = W()?.path?.(pos, to); if (q?.[1]) pos.copy(q[1]); fails = 0; } } }
    return there; }

  // ---- what she wants
  const lurkPos = (s) => ctx.P(...s.at);
  function chooseLurk() { const pr = ctx.player.room, done = ctx.story?.state?.photos, left = done ? ctx.plan.photos.map((p) => p.id).filter((id) => !done[id]) : null; // near something he still has to do, never where he is
    const rooms = left?.length ? left.map((id) => ctx.plan.photos.find((p) => p.id === id)?.room) : []; const all = Object.entries(LURK).filter(([id, s]) => s.room !== pr && id !== lurkAt?.last && ctx.player.pos.distanceTo(lurkPos(s)) > 3.5);
    if (!all.length) return null; const weight = ([id, s]) => (rooms.includes(s.room) ? 3 : 1) * (id === 'landing_end' && rooms.some((r) => r === 'landing' || r === 'nana') ? 2 : 1) * (id === 'row' ? 0.25 : 1); let sum = all.reduce((a, e) => a + weight(e), 0), r = ctx.rand() * sum; for (const e of all) { r -= weight(e); if (r <= 0) return e[0]; } return all[0][0]; }
  function chooseAway() { let best = null, bs = -1e9; for (const id of AWAY) { const s = LURK[id], q = s.via ? ctx.P(...s.via) : lurkPos(s); const p = W()?.path?.(pos, q); if (!p) continue; let near = 9; for (const a of p) if (Math.abs(a.y - ctx.player.pos.y) < 1) near = Math.min(near, flat(a, ctx.player.pos)); const far = ctx.player.pos.distanceTo(q); const sc = Math.min(far, 9) - (near < 1.3 ? 6 : 0) - (p.cost ?? 0) * 0.12 + ctx.rand() * 2; if (sc > bs) { bs = sc; best = q; } } return best ?? ctx.P(1.6, 7.2, 2.95); }
  function setGoal(kind, o = {}) { goal = { kind, ...o }; path = null; pathFor = null; door = null; lurkT = 0; }

  function think(dt) {
    const now = ctx.time.now, d = toP();
    if (goal?.kind === 'retreat') { if (now > goal.until) setGoal('stalk'); return; }
    if (goal?.kind === 'lurk') return;
    if (goal?.kind === 'noise') { if (now > goal.until || goal.there) setGoal('stalk'); return; }
    if (!goal) setGoal('stalk');
    // when he is on another floor or far off she sometimes goes ahead of him and waits
    if (goal.kind === 'stalk' && now > nextLurk && (Math.abs(pos.y - ctx.player.pos.y) > 1.5 || d > 5.5) && api.pressure !== 'peak') { const id = chooseLurk(); nextLurk = now + CFG.lurkPause * (1.2 - 0.5 * anger); if (id) { setGoal('lurk', { id, spot: LURK[id], until: now + CFG.lurkMax }); lurkAt = { last: id }; lurkSeen = false; api.log('lurk', id); } }
  }
  function sit(spot) { pos.copy(lurkPos(spot)); yaw = planYaw(spot.yaw); setPose(spot.pose, { again: true }); }

  // he sees her: she stands. Asked before her step and again after it, because the step itself can carry her out of cover
  function sighted(dt) { unseen = 0; seenT += dt; lastSeenAt = ctx.time.now; if (moving) { moving = false; ctx.events.emit('nana:stop', { pos: pos.clone() }); if (toP() < CFG.hearStop) ctx.audio?.play?.('her_stop', { at: pos.clone() }); } freeze(true); }
  function hunt(dt) {
    const now = ctx.time.now; per = look(); if (per.seen) { sighted(dt); stare(dt); return; }
    unseen += dt; if (unseen > 0.6) seenT = 0; mirrorT = per.mirror ? mirrorT + dt : 0;
    if (unseen < CFG.startDelay) return;
    think(dt);
    const pd = toP();
    if (goal.kind === 'lurk') return lurking(dt, pd);
    if (goal.kind === 'retreat') { freeze(false); if (!goal.there) { goal.there = follow(goal.to, W()?.stairAt?.(pos) ? 1.1 : CFG.retreat, dt) === true; moving = !goal.there; if (goal.there) { setPose('stand'); goal.until = Math.max(goal.until, now + 4); } } return; }
    if (goal.kind === 'noise' && pd > CFG.rushDist) { freeze(false); if (!moving) { moving = true; sinceMoved = 0; } if (follow(goal.to, (W()?.stairAt?.(pos) ? CFG.hurryStairs : CFG.near) * CFG.hear.hurry, dt) === true) { goal.there = true; moving = false; setPose('stand'); hurryTill = Math.max(hurryTill, now + 1); } return; }
    // stalk
    if (now < calmUntil) { idle(); return; }
    { const X = CFG.extraStep, sp = ctx.player.speed ?? 0; if (sp > 0.6) hisWalk += dt; else if (sp < 0.12) { if (hisWalk > X.walked && moving && now > haltNext && toP() < X.within && toP() > 1.4) { haltAt = now + X.after; haltTill = haltAt + lerp(...X.pause, ctx.rand()); haltNext = haltTill + X.every; } hisWalk = 0; } if (haltAt > 0 && now >= haltAt) { if (now < haltTill) { if (moving) { strideD = 0; emitStep(0.6); api.extraSteps = (api.extraSteps ?? 0) + 1; } idle(); return; } haltAt = -1; } }
    if (sameFloor() && pd < CFG.reach && !reachSent) { reachSent = true; moving = false; mode = 'reach'; ctx.events.emit('nana:reach', { pos: pos.clone(), side: side() }); return; }
    const walk = pathFor && path ? pathLeft() : pos.distanceTo(ctx.player.pos); const keep = Math.max(leash, heard < CFG.heardFirst ? CFG.quietDist : 0);
    if (walk < keep) { idle(); if (heard < CFG.heardFirst && (api.knockT = (api.knockT ?? 0) + dt) > 1.1) { api.knockT = 0; heard++; emitStep(0.4); } if (pd < 3) face(ctx.player.pos, dt); return; }
    if (sameFloor() && pd < CFG.arm && !reachSent && path && pathI >= path.length && flat(pathFor, ctx.player.pos) < 0.45 && (armT += dt) > 0.35 && (W()?.lineClear?.(v.copy(pos).setY(pos.y + 1.3).clone(), ctx.player.eye) ?? true)) { armT = 0; reachSent = true; moving = false; mode = 'reach'; ctx.events.emit('nana:reach', { pos: pos.clone(), side: side() }); return; } else if (pd >= CFG.arm || !path || pathI < path.length) armT = 0;
    freeze(false); let sp = lerp(CFG.far, CFG.near, clamp(1 - (walk - 2) / 6)) * lerp(0.95, 1.3, anger); if (per.mirror) sp = CFG.mirror * lerp(1, 1.25, anger);
    else if (walk < CFG.rushDist && unseen > CFG.rushUnseen && leash <= 0) sp = CFG.rush; if (now < hurryTill && sp < CFG.rush) sp *= CFG.hear.hurry; if (W()?.stairAt?.(pos)) sp = Math.min(sp, CFG.hurryStairs);
    if (!moving) { moving = true; sinceMoved = 0; } sinceMoved += dt; follow(ctx.player.pos, sp, dt); if (sinceMoved > 1) { sinceMoved = 0; ctx.events.emit('nana:moved', { pos: pos.clone(), room: api.room }); } }
  function idle() { if (moving) ctx.events.emit('nana:stop', { pos: pos.clone() }); moving = false; freeze(false); if (!['chair', 'lie', 'hang'].includes(pose)) setPose('stand'); }
  function face(q, dt) { yaw += wrap(Math.atan2(q.x - pos.x, q.z - pos.z) - yaw) * clamp(dt * 4); }
  const side = () => { v.copy(pos).sub(ctx.player.pos); ctx.camera.getWorldDirection(w); return Math.sign(w.x * v.z - w.z * v.x) || 1; };        // +1 = she is on his right
  const now0 = () => ctx.time.now;
  function stare(dt) { // the light gives her a step when he only stares
    if (now0() < calmUntil || seenT < lerp(...CFG.stareFlicker, anger) || api.noFlicker) return; if (goal?.kind === 'lurk' && !lurkSeen) { lurkSeen = true; }
    if (now0() < stareNext) return; stareNext = now0() + lerp(...CFG.stareFlicker, anger) * Math.max(0.45, 1 - seenT * 0.012); const s = lerp(...CFG.flickerFor, ctx.rand()); api.blink(s, goal?.kind === 'retreat' ? 1.2 : 0.62); }
    function lurking(dt, pd) { const s = goal.spot, now = ctx.time.now;
    if (!goal.there) { freeze(false); const to = s.via ? ctx.P(...s.via) : lurkPos(s); moving = true; const sp = W()?.stairAt?.(pos) ? CFG.hurryStairs : CFG.near; if (goal.near || follow(to, sp, dt) === true) { goal.near = true; moving = false; if (per.mirror) { setPose('stand'); return; } goal.there = true; sit(s); goal.until = now + CFG.lurkMax; } else if (now > goal.until + 20) setGoal('stalk'); return; }
    lurkT += dt; freeze(false); if (pose !== s.pose) setPose(s.pose);
    const gone = lurkSeen && unseen > 0.9 && pd < 7, passed = pd < 1.5 && sameFloor() && !lurkSeen && (goal.passT = (goal.passT ?? 0) + dt) > 1.2;
    if (gone || passed || now > goal.until) { if (s.via && !per.mirror) { pos.copy(ctx.P(...s.via)); pos.y = W()?.floorY?.(pos) ?? pos.y; } setGoal('stalk'); setPose('stand', { again: true }); heard = Math.max(heard, passed ? 2 : 0); if (passed) ctx.audio?.play?.('her_breath_far', { at: pos.clone() }); } }

  const api = {
    get mode() { return mode; }, get pos() { return pos; }, get yaw() { return yaw; }, get room() { return W()?.roomAt?.(pos) ?? null; },
    get distance() { return W()?.pathDistance?.(pos, ctx.player.pos) ?? pos.distanceTo(ctx.player.pos); }, get straight() { return pos.distanceTo(ctx.player.pos); },
    get seen() { return per.seen; }, get inMirror() { return per.mirror; }, get moving() { return moving; }, get goal() { return goal?.kind ?? null; }, get lurk() { return goal?.kind === 'lurk' ? goal.id : null; }, get pose() { return pose; }, get anger() { return anger; }, get unseenFor() { return unseen; }, get side() { return side(); },
    pressure: 'build', noFlicker: false, CFG, LURK, log() {},
    get dbg() { return { now: ctx.time.now, darkUntil, holdUntil, haltAt, unseen, per, stepIn: api.stepIn, moving, path: path ? `${pathI}/${path.length}` : null, door: door?.d.id ?? null }; },
    setMode(m, o = {}) {
      if (o.anger != null) anger = clamp(o.anger); if (m === 'hunt' && mode === 'hunt' && !o.at) { if (o.calm != null) calmUntil = ctx.time.now + o.calm; return; } mode = m; reachSent = false; moving = false; door = null; path = null; pathFor = null; const at = typeof o.at === 'string' ? W()?.spots?.get?.(o.at)?.pos : o.at; if (at) { pos.copy(at); if (o.yaw != null) yaw = planYaw(o.yaw); }
      if (m === 'off') { freeze(false); if (B()) B().visible = false; return; }
      if (B()) B().visible = true; freeze(false);
      if (m === 'bed') { pos.copy(ctx.P(1.37, 2.35, 2.95)); yaw = planYaw(0); setPose('lie', { again: true }); }
      else if (m === 'still') { setPose(o.pose ?? 'stand', { again: true }); }
      else if (m === 'hunt') { goal = null; heard = 0; unseen = 0; if (o.calm != null) calmUntil = ctx.time.now + o.calm; if (['lie', 'chair', 'hang', 'sit_bed', 'situp'].includes(pose)) setPose('stand', { again: true }); }
      apply(); },
    setAnger(a) { anger = clamp(a); }, setLeash(m) { leash = Math.max(0, m); },
    backOff(seconds = 25) { if (mode !== 'hunt') { mode = 'hunt'; if (B()) B().visible = true; } reachSent = false; heard = 0; setGoal('retreat', { to: chooseAway(), until: ctx.time.now + seconds }); calmUntil = 0; nextLurk = Math.max(nextLurk, ctx.time.now + seconds + 20); },
    // a noise he made (0..1). Loud: her pause or retreat is over, she comes to that place, faster for some seconds. She still stands while he sees her
    hear(q, level = 0.5) { if (mode !== 'hunt' || level < CFG.hear.from || !q) return false; const now = ctx.time.now, u = clamp((level - CFG.hear.from) / (1 - CFG.hear.from)); calmUntil = 0; hurryTill = now + lerp(...CFG.hear.seconds, u); heard = Math.max(heard, 1); if (goal?.kind === 'lurk' && goal.there && goal.spot.via) { if (per.seen || per.mirror) return false; pos.copy(ctx.P(...goal.spot.via)); pos.y = W()?.floorY?.(pos) ?? pos.y; } setGoal('noise', { to: q.clone?.() ?? new THREE.Vector3(q.x, q.y, q.z), until: now + 14 }); api.log?.('hear', +level.toFixed(2)); return true; },
    // light goes for `s` seconds: she may use it for up to `metres`
blink(s, metres = 0.6) { if (ctx.lights?.cut) ctx.lights.cut('all', s); else { ctx.lights?.flicker?.('all', { seconds: s, depth: 1, rate: 0 }); ctx.lights?.dip?.(s, 1); } ctx.player.torchFail?.(s, 1); ctx.events.emit('dark', { room: 'all', seconds: s }); ctx.events.emit('nana:blink', { seconds: s }); api.stepIn = { at: ctx.time.now + s * 0.35, m: metres }; holdUntil = ctx.time.now + s + 0.02; },
    // ---- strings for the set pieces (mode 'scripted')
    place(p, deg, pz) { pos.copy(p); if (deg != null) yaw = planYaw(deg); if (pz) setPose(pz, { again: true }); path = null; puppetPath = null; apply(); return api; },
    turn(rad) { yaw = rad; apply(); }, faceTo(q) { yaw = Math.atan2(q.x - pos.x, q.z - pos.z); apply(); }, play(p, o) { freeze(false); return setPose(p, { again: true, ...o }); }, hold(f) { freeze(f); }, show(b) { if (B()) B().visible = b; },
    walkTo(q, sp, o = {}) { puppetPath = { to: q.clone(), sp, ...o }; path = null; pathFor = null; },
    get arrived() { return !puppetPath; }, stepNow(sp = 0.5) { emitStep(sp); },
    perceive: () => (per = look()),
    reset() { goal = null; path = null; door = null; puppetPath = null; heard = 0; unseen = 9; seenT = 0; calmUntil = 0; darkUntil = -1; holdUntil = -1; leash = 0; hurryTill = -1; reachSent = false; nextLurk = ctx.time.now + 25; api.stepIn = null; freeze(false); api.setMode('bed'); },
    update(dt) {
      if (mode === 'off' || dt <= 0) return;
      if (mode === 'hunt') { if (api.stepIn) { const s = api.stepIn; if (ctx.time.now >= s.at) { api.stepIn = null; per = look(); if (!per.seen) { const back = goal?.kind === 'retreat', to = back ? goal.to : ctx.player.pos; if (goal?.kind === 'lurk') setGoal('stalk'); if (!path || !back) setPath(to); const d = sameFloor() ? toP() : 9; if (d < 1.15) api.closeSteps = (api.closeSteps ?? 0) + 1; else api.closeSteps = 0; const room = back ? s.m : Math.min(s.m, Math.max(0, pathLeft() - leash), Math.max(0, d - (api.closeSteps >= 3 ? 0.55 : 1.0))); if (room > 0.02) { freeze(false); advance(room / dt, dt); } freeze(true); if (!back && sameFloor() && toP() < CFG.reach && !reachSent) { reachSent = true; mode = 'reach'; ctx.events.emit('nana:reach', { pos: pos.clone(), side: side() }); } } } else { freeze(true); breathe(dt); apply(); return; } } if (ctx.time.now < holdUntil && mode === 'hunt') { freeze(true); breathe(dt); apply(); return; } hunt(dt); if (moving && mode === 'hunt') { apply(); const p = look(); if (p.seen) { per = p; sighted(0); } } }
      else if (mode === 'scripted' && puppetPath) { freeze(false); const p = puppetPath; if (p.direct) { path = [p.to.clone()]; pathI = 0; pathFor = p.to.clone(); pathAt = ctx.time.now; if (advance(p.sp, dt)) { puppetPath = null; } } else if (follow(p.to, p.sp, dt) === true) puppetPath = null; if (!puppetPath) setPose(p.end ?? 'stand'); }
      breathe(dt); apply(); },
  };
  function breathe(dt) { breathT += dt; const d = pos.distanceTo(ctx.player.pos); const near = clamp(1.25 - d / 4.5); const cyc = Math.pow(0.5 + 0.5 * Math.sin(breathT * 2.5), 2); if (api.breath != null) B()?.breathe?.(api.breath); else B()?.breathe?.(mode === 'bed' || pose === 'lie' ? 0 : cyc * near);
    const st = B()?.set; if (st && mode === 'hunt' && pose !== 'lie') { const a = wrap(Math.atan2(ctx.player.pos.x - pos.x, ctx.player.pos.z - pos.z) - yaw); if (!per.seen) api.turnNow = lerp(api.turnNow ?? 0, clamp(a, -1.15, 1.15), clamp(dt * 3)); st({ turn: api.turnNow ?? 0 }); } }
  ctx.events.on('dark', (e) => { if (!e.room || e.room === 'all' || e.room === api.room || e.room === ctx.player.room) darkUntil = ctx.time.now + (e.seconds ?? 0.2); });
  ctx.events.on('respawn', () => { reachSent = false; });
  return api;
}
