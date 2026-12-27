// Everything with a name: finding it in the room files, moving it on its hinge, and using it with the hand.
import * as THREE from 'three';
import { P, clamp, smooth, lerp } from './core.js';
import { makeGrip } from './grip.js';

const v = new THREE.Vector3(), q = new THREE.Vector3(), AX = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 0, -1), z: new THREE.Vector3(0, 1, 0) }; // Blender's own axes in three.js

export function makeObjects(ctx) {
  const w = ctx.world, U = 2.95, B = -2.45, nodes = new Map(), things = new Map(), poses = new Map(), moving = new Map();
  let near = null, hold = 0, holding = null, cool = 0, early = 0, lastFired = null;

  // ---- where a thing is, even if no model exists yet (plan space) and how big it is for the eye ----
  const T = (id, pos, half, o = {}) => things.set(id, { id, pos: P(...pos), half: new THREE.Vector3(half[0], half[2], half[1]), word: 'Use', hold: 0, reach: 1.15, enabled: false, handlers: new Set(), ...o });
  T('card', [4.12, 9.18, 1.32], [0.08, 0.02, 0.06], { word: 'Take', node: 'dy_card', reach: 1.7 });
  T('clock_kitchen', [2.4, 5.33, 1.95], [0.16, 0.04, 0.16], { word: 'Stop', hold: 1.8, reach: 1.45 });
  T('clock_mantel', [0.6, 3.2, 1.41], [0.08, 0.17, 0.14], { word: 'Stop', hold: 1.8, reach: 1.35 });
  T('clock_grandfather', [4.95, 4.76, 1.45], [0.2, 0.06, 0.45], { word: 'Stop', hold: 2.2, reach: 1.35 });
  T('machine', [4.44, 7.67, 1.06], [0.1, 0.12, 0.05], { word: 'Play', node: 'ac_machine', reach: 1.25 });
  T('phone', [4.46, 7.67, 1.45], [0.07, 0.11, 0.14], { word: 'Answer', reach: 1.3 });
  T('sheets', [6.6, 0.9, U + 1.05], [0.3, 0.4, 0.2], { word: 'Take', reach: 1.5 });
  for (const m of ctx.plan.mirrors) T('mirror_' + m.id, [m.pos[0], m.pos[1], (m.room === 'basement' ? B : ctx.plan.rooms[m.room].z) + m.pos[2]], m.normal[0] && m.normal[1] ? [m.size[0] * 0.4, m.size[0] * 0.4, m.size[1] / 2] : Math.abs(m.normal[0]) > 0.5 ? [0.03, m.size[0] / 2, m.size[1] / 2] : [m.size[0] / 2, 0.03, m.size[1] / 2], { word: 'Cover', hold: 2.5, reach: m.id === 'mantel' ? 1.55 : m.id === 'vanity' ? 1.45 : 1.3, mirror: m });
  T('cabinet_bath', [5.0, 7.78, U + 1.55], [0.22, 0.1, 0.3], { word: 'Close', hold: 0, reach: 1.3 });
  T('pennies', [0.62, 3.3, U + 0.68], [0.06, 0.06, 0.03], { word: 'Take', node: 'ac_pennies', reach: 1.3 });
  T('blanket', [1.0, 2.35, U + 0.8], [0.12, 0.25, 0.1], { word: 'Fold down', hold: 1.8, reach: 1.45 });
  T('eyes', [0.72, 2.35, U + 0.83], [0.09, 0.09, 0.07], { word: 'Close her eyes', hold: 1.6, reach: 1.4 });
  T('penny_1', [0.72, 2.39, U + 0.83], [0.09, 0.09, 0.07], { word: 'Lay the penny', hold: 1.5, reach: 1.4 });
  T('penny_2', [0.72, 2.31, U + 0.83], [0.09, 0.09, 0.07], { word: 'Lay the penny', hold: 2.4, reach: 1.4 });
  T('breaker', [2.95, 0.4, B + 1.42], [0.2, 0.03, 0.26], { word: 'Throw', hold: 0.45, reach: 1.25 });
  const PH = { p1: [0.64, 2.707, 1.4], p2: [1.51, 4.63, 1.197], p3: [2.763, 4.644, 0.711], p4: [6.92, 2.825, 2.345], p5: [6.92, 4.325, 3.44], p6: [4.72, 5.09, 4.49], p7: [0.5, 3.4, U + 0.76] };
  const PHN = { p1: [1, 0], p2: [0, -1], p3: [0, -1], p4: [-1, 0], p5: [-1, 0], p6: [1, 0], p7: [1, 0] };
  for (const [id, pos] of Object.entries(PH)) T('photo_' + id, pos, [0.09, 0.09, 0.09], { word: 'Turn down', hold: 0.9, reach: 1.45, node: 'dy_photo_' + id, wall: ['p4', 'p5', 'p6'].includes(id), normal: PHN[id] });
  T('vigil_chair', [1.65, 3.45, U + 0.5], [0.28, 0.28, 0.35], { word: 'Sit down', hold: 0.6, reach: 1.6 });
  T('sofa', [2.3, 1.42, 0.48], [0.75, 0.3, 0.12], { word: 'Sit down', reach: 1.5, low: true, enabled: true });
  T('window_nana', [2.1, 0.28, U + 1.2], [0.5, 0.05, 0.5], { word: 'Open', hold: 1, reach: 1.4 });
  for (const d of w.doors.all()) things.set('door_' + d.id, { id: 'door_' + d.id, door: d, pos: new THREE.Vector3(), half: new THREE.Vector3(0.1, 0.42, 0.1), word: 'Open', hold: 0, reach: 1.35, enabled: true, handlers: new Set(), low: true });

  // ---- nodes from room files (several may carry one name: both halves of a door, grey stand-in and real one) ----
  const has = (name) => nodes.get(name)?.some((n) => !n.grey);
  function bind(room, group, { grey = false } = {}) {
    const extra = [], boxes = [];
    group.updateMatrixWorld(true);
    group.traverse((o) => { const n = o.name?.replace(/^dy_door_/, 'dy_').replace(/\.\d+$/, ''); if (!n) return;
      if (/^co_/.test(n)) { const b = new THREE.Box3().setFromObject(o); if (!b.isEmpty()) boxes.push({ x0: b.min.x, x1: b.max.x, y0: -b.max.z, y1: -b.min.z, z0: b.min.y, z1: b.max.y, id: n }); o.visible = false; return; }
      if (/^sp_/.test(n)) { const p = o.getWorldPosition(new THREE.Vector3()), id = n.slice(3), old = w.spots.get(id); w.spots.set(id, { id, pos: p, yaw: old?.yaw ?? 90, room }); return; }
      if (!/^(dy|ac|mi|la)_/.test(n)) return;
      if (!nodes.has(n)) nodes.set(n, []); const rec = { node: o, room, grey, rest: { p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() } }; nodes.get(n).push(rec); o.userData.contract = n;
      if (!grey) for (const g of nodes.get(n)) if (g.grey) g.node.visible = false; if (o.userData.initially_hidden) o.visible = false;
      if (grey && has(n)) o.visible = false;
      const e = o.userData; if (!grey && /^dy_/.test(n) && e.open !== undefined && !things.has(n) && !w.doors.get(n.slice(3)) && !/clock|photo|cabinet|breaker|bolt|fusebox/.test(n)) extra.push(n);
    });
    for (const n of extra) addTouch(n);
    // loose knobs hang on their door
    group.traverse((o) => { const m = /^dy_(?:door_)?(\w+)_knob/.exec(o.name ?? ''); if (m && o.parent && !/^dy_/.test(o.parent.name)) { const d = nodes.get('dy_' + m[1])?.find((r) => r.room === room)?.node; if (d) queueMicrotask(() => d.attach(o)); } });
    if (group.getObjectByName('dy_bolt_basement')) { const o = group.getObjectByName('dy_bolt_basement'), d = nodes.get('dy_basement')?.find((r) => r.room === room)?.node; if (d && o.parent !== d) queueMicrotask(() => d.attach(o)); }
    if (boxes.length && !grey) w.useRoomBoxes(room, boxes);
    return { boxes: boxes.length };
  }
  function unbind(group) { const gone = new Set(); group.traverse((o) => gone.add(o)); for (const [n, l] of nodes) { const k = l.filter((r) => !gone.has(r.node)); if (k.length) nodes.set(n, k); else nodes.delete(n); if (!k.some((r) => !r.grey)) for (const r of k) r.node.visible = true; } }
  const best = (n) => { const l = nodes.get(n); return l ? (l.find((r) => !r.grey) ?? l[0]) : null; };
  function addTouch(n) { const r = best(n), b = new THREE.Box3().setFromObject(r.node), c = b.getCenter(new THREE.Vector3()), h = b.getSize(new THREE.Vector3()).multiplyScalar(0.5); let on = 0;
    things.set(n, { id: n, pos: c, half: h, word: r.node.userData.word ?? 'Open', hold: 0, reach: 1.2, enabled: true, low: true, handlers: new Set([() => { on = on ? 0 : 1; O.pose(n, on, 0.6); const s = /drawer/.test(n) ? 'drawer' : /fridge/.test(n) ? 'fridge' : null; if (s) ctx.audio.play(`${s}_${on ? 'open' : 'close'}`, { at: c }); if (/fridge/.test(n)) ctx.lights.set('kitchen', 'fridge', on); ctx.events.emit('touch', { id: n, on: !!on }); things.get(n).word = on ? 'Close' : 'Open'; }]) }); }

  // ---- poses ----
  const TABLE = { dy_cabinet_bath: ['z', -105, 'hinge'], dy_nana_s: ['z', 0.45, 'slide'], dy_bolt_basement: ['x', -0.09, 'slide'], dy_clock_grandfather_door: ['z', 100, 'hinge'], dy_clock_mantel_door: ['z', 100, 'hinge'], dy_fusebox_door: ['z', 110, 'hinge'] };
  function applyPose(name) { const k = poses.get(name) ?? 0, l = nodes.get(name); if (!l) return; const t = things.get(name.replace(/^dy_/, ''));
    for (const r of l) { const o = r.node, e = o.userData; o.position.copy(r.rest.p); o.quaternion.copy(r.rest.q);
      if (/^dy_photo_/.test(name) && e.open === undefined) { if (t.wall) { o.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(AX.z, Math.PI * k)); const a = Math.sin(Math.PI * k) * 0.13; o.position.x += t.normal[0] * a; o.position.z -= t.normal[1] * a; } else { const [nx, ny] = t.normal, axis = new THREE.Vector3(-ny * -1, 0, 0).set(-ny, 0, -nx); o.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(axis, 1.47 * k)); o.position.y += 0.012 * k; } continue; }
      const [ax, open, kind] = [e.axis ?? TABLE[name]?.[0] ?? 'z', e.open ?? TABLE[name]?.[1] ?? 90, e.kind ?? TABLE[name]?.[2] ?? 'hinge'], axis = AX[String(ax).replace('-', '')] ?? AX.z, s = String(ax).startsWith('-') ? -1 : 1;
      if (kind === 'slide') o.position.add(v.copy(axis).applyQuaternion(r.rest.q).multiplyScalar(open * k * s)); else o.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(axis, (open * k * s * Math.PI) / 180)); } }

  const O = {
    nodes, things, bind, unbind, has,
    get: (name) => best(name)?.node ?? null, all: (name) => (nodes.get(name) ?? []).map((r) => r.node),
    pos(id) { const t = things.get(id) ?? things.get(id.replace(/^(ac|dy|mi)_/, '')); if (t?.door) return knob(t.door, new THREE.Vector3()); const n = best(id) ?? best(t?.node ?? 'ac_' + id); if (n && !n.grey) { const b = new THREE.Box3().setFromObject(n.node); if (!b.isEmpty()) return b.getCenter(new THREE.Vector3()); return n.node.getWorldPosition(new THREE.Vector3()); } return t ? t.pos.clone() : (best('mi_' + id)?.node.getWorldPosition(new THREE.Vector3()) ?? new THREE.Vector3()); },
    on(id, fn) { const t = things.get(id); if (!t) { ctx.report('objects.on', new Error('unknown thing ' + id)); return () => {}; } t.handlers.add(fn); return () => t.handlers.delete(fn); },
    enable(id, on, o = {}) { const t = things.get(id); if (!t) return; t.enabled = !!on; Object.assign(t, o); },
    disableAll() { for (const t of things.values()) if (!t.low) t.enabled = false; near = holding = null; hold = 0; grip?.drop(); },
    get near() { return near?.id ?? null; }, get holding() { return holding?.id ?? (grip?.active ? 'door_' + grip.door.id : null); }, get holdValue() { return hold; },
    pose(id, k, seconds = 0) { const n = nodes.has(id) || /^dy_/.test(id) ? id : 'dy_' + id; if (seconds <= 0) { moving.delete(n); poses.set(n, k); applyPose(n); return Promise.resolve(); } moving.set(n, { a: poses.get(n) ?? 0, b: k, t: 0, d: seconds }); return ctx.wait(seconds); },
    poseOf: (n) => poses.get(n) ?? 0,
    reapply() { for (const n of poses.keys()) applyPose(n); },
    show(id, on) { for (const r of nodes.get(id) ?? []) r.node.visible = on && !(r.grey && has(id)); hidden.set(id, !on); }, isHidden: (id) => !!hidden.get(id),
    resetPoses() { moving.clear(); for (const n of [...poses.keys()]) { poses.set(n, 0); applyPose(n); } for (const n of [...hidden.keys()]) O.show(n, true); hidden.clear(); },
    useDoor, knob: (d) => knob(d, new THREE.Vector3()), get grip() { return grip; }, use(id) { const t = things.get(id); if (!t) return false; fire(t); return true; },
    // now = the true time, goes with the times of Ruth's messages (ui/messages.js); time = the same on the scale audio/house.js was built for (evening = 23:08)
    clocks: { now: 78060, get time() { return this.now + 5260; }, running: { kitchen: true, mantel: true, grandfather: true }, stoppedAt: {} },
    approach(id) { const t = things.get(id); return t; },
    update,
  };
  const hidden = new Map(); let grip = null;
  function fire(t) { if (t.hold) ctx.events.emit('use', { id: t.id, phase: 'done', value: 1 }); else ctx.events.emit('use', { id: t.id, phase: 'done', value: 1 }); if (t.door) useDoor(t.door); for (const h of [...t.handlers]) try { h(t); } catch (e) { ctx.report('use ' + t.id, e); } }
  function useDoor(d) { if (d.locked) { ctx.events.emit('door', { id: d.id, open: d.open, by: 'player', kind: 'locked' }); ctx.player.kick({ pitch: 0.5, ms: 260 }); return; } const opening = d.goal < 0.3; w.doors.toggle(d.id, { by: 'player' }); ctx.hands?.act?.('door', 1, { target: knob(d, new THREE.Vector3()), id: d.id, tap: true }); if (opening) stepBack(d); }
  // you pull a door towards you and take a step back, out of its way
  function stepBack(d) { const p = ctx.toPlan(ctx.player.pos), rx = p[0] - d.hx, ry = p[1] - d.hy, front = (p[0] - d.cx) * d.into[0] + (p[1] - d.cy) * d.into[1]; if (front <= 0 || Math.hypot(rx, ry) > d.len + 0.3 || ctx.player.sitting) return; const tx = -d.into[1], ty = d.into[0]; let best = null;
    for (let f = d.len + 0.34; f > front + 0.05 && !best; f -= 0.06) for (const s of [0, 0.12, -0.12, 0.24, -0.24]) { const q = P(d.cx + d.into[0] * f + tx * s, d.cy + d.into[1] * f + ty * s, p[2]); if (!w.blockedAt(q, 0.23) && w.lineClear(q.clone().setY(q.y + 1.2), ctx.player.pos.clone().setY(q.y + 1.2))) { best = q; break; } }
    if (best) ctx.player.moveTo(best, 0.35 + 0.45 * best.distanceTo(ctx.player.pos)); }
  function knob(d, out) { const a = d.a0 + d.angle, l = d.len - 0.08; return out.copy(P(d.hx + Math.cos(a) * l, d.hy + Math.sin(a) * l, d.z + 0.98)); }

  // the thing the eye rests on: angle to its box, not to its middle
  // What the story asks for comes first: a little easier to catch, and drawers and fridge doors around it keep quiet.
  function look() { const p = ctx.player; let bestT = null, bestA = 1e9, quiet = false; const wanted = ctx.story?.objective.targets ?? [], isWanted = (t) => wanted.some((o) => o.id === t.id);
    for (const o of wanted) { const t = things.get(o.id); if (!t?.enabled || t.door) continue; q.copy(t.pos).sub(p.eye); const l = q.length(); if (l < t.reach + 0.25 && q.dot(p.forward) / l > 0.72) quiet = true; }
    for (const t of things.values()) { if (!t.enabled || (quiet && t.low && !isWanted(t))) continue; if (t.door) { knob(t.door, t.pos); if (t.door.moving) continue; t.word = t.door.bolt && t.door.id !== 'basement' ? 'Locked' : t.door.open > 0.12 ? 'Close' : 'Open'; }
      const c = t.pos; if (Math.abs(c.x - p.eye.x) > 3 || Math.abs(c.z - p.eye.z) > 3 || Math.abs(c.y - p.eye.y) > 2.4) continue;
      let d = Math.max(0.05, q.copy(c).sub(p.eye).dot(p.forward)); for (let i = 0; i < 3; i++) { v.copy(p.eye).addScaledVector(p.forward, d); v.x = clamp(v.x, c.x - t.half.x, c.x + t.half.x); v.y = clamp(v.y, c.y - t.half.y, c.y + t.half.y); v.z = clamp(v.z, c.z - t.half.z, c.z + t.half.z); d = Math.max(0.05, q.copy(v).sub(p.eye).dot(p.forward)); }
      const dist = q.copy(v).sub(p.eye).length(); if (dist > t.reach + (holding === t ? 0.25 : 0)) continue; const cos = q.dot(p.forward) / Math.max(dist, 1e-3), ang = Math.acos(clamp(cos, -1, 1)), want = isWanted(t), tol = holding === t ? 0.5 : (t.door ? 0.2 : 0.14) + (want ? 0.08 : 0) + 0.05 / Math.max(dist, 0.25);
      if (ang > tol) continue; const score = ang + dist * 0.05 + (t.low ? 0.09 : 0) - (want ? 0.2 : 0); if (score < bestA && ctx.world.lineClear(p.eye, q.copy(p.eye).lerp(v, Math.max(0, 1 - 0.12 / Math.max(dist, 0.13))))) { bestA = score; bestT = t; } }
    return bestT; }

  const HANDS = [['clock', 'clock'], ['mirror', 'cover'], ['photo', 'photo'], ['penny', 'penny'], ['eyes', 'eyelid'], ['blanket', 'blanket'], ['breaker', 'breaker'], ['vigil', 'sit']];
  function update(dt) {
    for (const [n, m] of moving) { m.t += dt; poses.set(n, lerp(m.a, m.b, smooth(m.t / m.d))); applyPose(n); if (m.t >= m.d) moving.delete(n); }
    for (const d of w.doors.all()) for (const r of nodes.get('dy_' + d.id) ?? []) if (r.angle !== d.angle) { r.angle = d.angle; r.node.quaternion.setFromAxisAngle(AX.z, d.angle).multiply(r.rest.q); }
    const C = O.clocks; C.now += dt; for (const id of ['kitchen', 'mantel', 'grandfather']) { const t = C.running[id] ? C.now : C.stoppedAt[id] ?? C.now, s = Math.floor(t); for (const [part, turn] of [['hour', t / 43200], ['minute', t / 3600], ['second', s / 60], ['pendulum', 0]]) for (const r of nodes.get(`dy_clock_${id}_${part}`) ?? []) { const a = part === 'pendulum' ? (C.running[id] ? Math.sin((Math.PI * 2 * t) / (id === 'grandfather' ? 2 : 1)) * 0.075 : 0) : -(turn % 1) * Math.PI * 2; const ax = r.node.userData.axis ? AX[String(r.node.userData.axis).replace('-', '')] : clockAxis(id); const sg = String(r.node.userData.axis ?? '').startsWith('-') ? -1 : 1; r.node.quaternion.setFromAxisAngle(ax, a * sg); if (r.node.userData.axis) r.node.quaternion.premultiply(r.rest.q); else r.node.quaternion.multiply(r.rest.q); } }
    const inp = ctx.input.state, busy = !ctx.player.controlled || !ctx.story?.playing; cool = Math.max(0, cool - dt);
    grip ??= makeGrip(ctx); grip.update(dt); // a door in the hand goes on moving whatever else happens
    if (busy && !holding) { near = null; ctx.ui.dot(null); return; }
    if (grip.active) { near = things.get('door_' + grip.door.id); ctx.ui.dot({ word: '', hold: 0, hot: true, id: near.id }); return; }
    const t = busy ? null : look(); if (t !== near) near = t;
    if (holding && (holding !== t || !inp.use)) { ctx.events.emit('use', { id: holding.id, phase: 'cancel', value: hold }); holding.progress?.(0, 'cancel'); ctx.hands.done?.(); ctx.player.lean(null); holding = null; hold = 0; }
    // a press that comes a moment too early is remembered, not swallowed
    const press = ctx.input.pressed('use'); early = Math.max(0, early - dt); if (press && cool > 0) early = 0.6;
    if (t && !holding && cool <= 0) { const now = press || (early > 0 && (t.hold > 0 || t.id !== lastFired)); if (t.hold > 0 ? inp.use && (now || O.sticky) : now) { early = 0; lastFired = t.id; if (t.hold > 0) { holding = t; hold = 0; ctx.events.emit('use', { id: t.id, phase: 'start', value: 0 }); t.progress?.(0, 'start'); if (!t.noLean) ctx.player.lean(t.pos, t.leanK ?? 0.7); } else if (t.door && !t.door.locked && !t.handlers.size && inp.use) grip.start(t.door); else { fire(t); cool = 0.35; } } }
    if (holding) { hold = Math.min(1, hold + dt / holding.hold); ctx.events.emit('use', { id: holding.id, phase: 'hold', value: hold }); holding.progress?.(hold, 'hold'); const h = HANDS.find(([a]) => holding.id.startsWith(a)); ctx.hands.act?.(h?.[1] ?? 'push', hold, { target: holding.pos, id: holding.id }); if (hold >= 1) { const d = holding; holding = null; hold = 0; cool = 0.25; ctx.player.lean(null); ctx.hands.done?.(); fire(d); near = null; } }
    ctx.ui.dot(near ? { word: near.word, hold, hot: !!holding, id: near.id } : null);
  }
  const clockAxis = (id) => ({ kitchen: new THREE.Vector3(0, 0, -1), mantel: new THREE.Vector3(1, 0, 0), grandfather: new THREE.Vector3(0, 0, 1) })[id];
  // new files move the reach points to where the models really are
  O.refresh = () => { for (const t of things.values()) { if (t.door || t.low) continue; const n = t.node ? best(t.node) : best('ac_' + t.id) ?? (t.mirror && t.mirror.id !== 'vanity' ? best('mi_' + t.mirror.id) : null); if (!n || n.grey || (t.id.startsWith('mirror_bath') && false)) continue; const b = new THREE.Box3().setFromObject(n.node); if (b.isEmpty()) continue; b.getCenter(t.pos); b.getSize(t.half).multiplyScalar(0.5); t.half.clampScalar(0.02, 1.2); } };
  return O;
}
