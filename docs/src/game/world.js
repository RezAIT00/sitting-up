// The house as numbers, generated from plan.json: walls, floors, stairs, doors, collision, sight, paths.
// Works in plan space inside (x east, y north, z up) and speaks three.js space outside. No drawing, runs in node.
import * as THREE from 'three';
import { P, clamp, smooth, wrap } from './core.js';

const R = 0.22, TALL = 1.7, STEP = 0.36, EPS = 1e-4;
const overlap = (a0, a1, b0, b1) => a0 < b1 - EPS && b0 < a1 - EPS;

export function buildWorld(ctx) {
  const plan = ctx.plan, [OX0, OY0, OX1, OY1] = plan.outer, L = plan.levels;
  const rooms = Object.entries(plan.rooms).map(([id, r]) => ({ id, ...r }));
  const boxes = [];                                   // {x0,y0,z0,x1,y1,z1,kind,room,move,sight}
  const box = (x0, y0, z0, x1, y1, z1, kind, o = {}) => { const b = { x0, y0, z0, x1, y1, z1, kind, move: true, sight: true, ...o }; boxes.push(b); return b; };

  const main = plan.stairs.find((s) => s.id === 'main'), base = plan.stairs.find((s) => s.id === 'basement');
  const well = { x0: main.x[0], x1: main.x[1], y0: main.y_bottom, y1: main.y_top };

  // ---- walls: every cell of a level that is not room, door or window is solid ----
  const levels = [
    { id: 'basement', z: L.basement, top: L.basement + 2.15 }, { id: 'ground', z: L.ground, top: L.ground + 2.65 }, { id: 'upper', z: L.upper, top: L.upper + 2.5 },
  ];
  const inRect = (x, y, r) => x > r[0] && x < r[2] && y > r[1] && y < r[3];
  for (const lv of levels) {
    const rs = rooms.filter((r) => r.floor === lv.id), depth = lv.id === 'basement' ? 5.35 : OY1;
    const rects = rs.map((r) => r.rect);
    if (lv.id === 'basement') rects.push([base.x[0] - 0.05, 5.0, 6.95, 5.45]);     // stair head behind the north wall
    if (lv.id === 'upper') { /* landing covers the well already */ }
    const open = [];
    for (const d of plan.doors) { const lvl = d.id === 'basement' ? 'ground' : plan.rooms[d.a].floor; if (lvl !== lv.id || d.id === 'basement') continue;
      open.push({ r: d.axis === 'x' ? [d.at[0], d.span[0], d.at[1], d.span[1]] : [d.span[0], d.at[0], d.span[1], d.at[1]], b: 0, t: d.top }); }
    for (const w of plan.windows) { if (plan.rooms[w.room].floor !== lv.id) continue;
      open.push({ r: w.axis === 'x' ? [w.at[0], w.span[0], w.at[1], w.span[1]] : [w.span[0], w.at[0], w.span[1], w.at[1]], b: w.bottom, t: w.top, win: w }); }
    const uniq = (a) => [...new Set(a.map((v) => +v.toFixed(4)))].sort((p, q) => p - q);
    const xs = uniq([OX0, OX1, ...rects.flatMap((r) => [r[0], r[2]]), ...open.flatMap((o) => [o.r[0], o.r[2]])]);
    const ys = uniq([OY0, depth, ...rects.flatMap((r) => [r[1], r[3]]), ...open.flatMap((o) => [o.r[1], o.r[3]])]).filter((y) => y <= Math.max(depth, 5.45));
    const cols = xs.length - 1, rowsN = ys.length - 1, solid = [];
    for (let j = 0; j < rowsN; j++) { solid[j] = []; for (let i = 0; i < cols; i++) {
      const cx = (xs[i] + xs[i + 1]) / 2, cy = (ys[j] + ys[j + 1]) / 2;
      const op = open.find((o) => inRect(cx, cy, o.r));
      solid[j][i] = rects.some((r) => inRect(cx, cy, r)) ? 0 : op ? op : 1;
    } }
    const done = solid.map((r) => r.map(() => false));
    for (let j = 0; j < rowsN; j++) for (let i = 0; i < cols; i++) {
      const s = solid[j][i]; if (!s || done[j][i]) continue;
      let i1 = i; while (i1 + 1 < cols && solid[j][i1 + 1] === s && !done[j][i1 + 1]) i1++;
      let j1 = j; grow: while (j1 + 1 < rowsN) { for (let k = i; k <= i1; k++) if (solid[j1 + 1][k] !== s || done[j1 + 1][k]) break grow; j1++; }
      for (let b = j; b <= j1; b++) for (let a = i; a <= i1; a++) done[b][a] = true;
      const q = [xs[i], ys[j], xs[i1 + 1], ys[j1 + 1]], o = { level: lv.id };
      if (s === 1) box(q[0], q[1], lv.z, q[2], q[3], lv.top, 'wall', o);
      else {
        if (s.b > 0) box(q[0], q[1], lv.z, q[2], q[3], lv.z + s.b, 'wall', o);
        if (s.win) box(q[0], q[1], lv.z + s.b, q[2], q[3], lv.z + s.t, 'glass', { ...o, sight: false, id: s.win.id });
        if (s.t < lv.top - lv.z) box(q[0], q[1], lv.z + s.t, q[2], q[3], lv.top, 'wall', o);
      }
    }
  }
  // stair cupboard wall with the basement door in it
  const bd = plan.doors.find((d) => d.id === 'basement');
  box(main.x[0], bd.at[0], 0, bd.span[0], bd.at[1], 2.65, 'wall', { level: 'ground' });
  box(bd.span[1], bd.at[0], 0, main.x[1], bd.at[1], 2.65, 'wall', { level: 'ground' });
  box(bd.span[0], bd.at[0], bd.top, bd.span[1], bd.at[1], 2.65, 'wall', { level: 'ground' });

  // ---- slabs (ceilings and floors) with the two stair holes ----
  const slab = (z0, z1, hole, y1 = OY1) => {
    if (!hole) return box(OX0, OY0, z0, OX1, y1, z1, 'slab', { move: false });
    box(OX0, OY0, z0, hole.x0, y1, z1, 'slab', { move: false }); box(hole.x1, OY0, z0, OX1, y1, z1, 'slab', { move: false });
    box(hole.x0, OY0, z0, hole.x1, hole.y0, z1, 'slab', { move: false }); box(hole.x0, hole.y1, z0, hole.x1, y1, z1, 'slab', { move: false });
  };
  const holeB = { x0: base.x[0] - 0.05, x1: base.x[1], y0: base.y_bottom, y1: 5.45 };
  slab(L.basement - 0.2, L.basement, null, 5.45);
  slab(L.basement + 2.15, 0, holeB);
  slab(2.65, L.upper, well);
  slab(L.upper + 2.5, L.upper + 2.75, null);

  // ---- stairs: treads as boxes for drawing and sight, a ramp for walking ----
  const steps = [];
  const rise = (main.z1 - main.z0) / main.risers, riseB = (base.z1 - base.z0) / base.risers;
  for (let i = 1; i < main.risers; i++) { const y = main.y_bottom + (i - 1) * main.going, z = main.z0 + i * rise;
    steps.push(box(main.x[0], y, z - rise - 0.12, main.x[1], y + main.going + 0.02, z, 'stair', { move: false, stair: 'main', n: i })); }
  for (let i = 1; i < base.risers; i++) { const y = base.y_bottom + (i - 1) * base.going, z = base.z0 + i * riseB;
    steps.push(box(base.x[0], y, z - 0.04, base.x[1], y + base.going + 0.02, z, 'stair', { move: false, stair: 'basement', n: i })); }
  const RAIL = 0.03;
  box(main.x[0] - RAIL, main.y_bottom + 0.12, 0, main.x[0] + RAIL, main.y_top + 0.0, L.upper + 0.9, 'rail', { sight: false });
  box(base.x[0] - 0.05 - RAIL, base.y_bottom + 0.12, L.basement, base.x[0] - 0.05 + RAIL, 5.45, 0, 'rail', { sight: false });
  box(main.x[0] - 0.02, main.y_bottom, 0, main.x[0], main.y_bottom + 0.1, 0, 'rail', { move: false, sight: false });
  box(main.x[0], main.y_bottom - 0.03, L.upper, main.x[1], main.y_bottom + 0.0, L.upper + 0.9, 'rail', { sight: false });      // over the bottom end of the well
  // under the main stairs, seen from the hall: closed panel
  for (let i = 1; i < main.risers; i++) { const y = main.y_bottom + (i - 1) * main.going; box(main.x[0] - 0.02, y, 0, main.x[0], y + main.going, i * rise - 0.02, 'panel', { move: false }); }
  box(main.x[0], base.y_bottom - 0.3, 0, main.x[1], base.y_bottom - 0.2, 0.55, 'panel', { move: false });

  // ---- furniture ----
  const furniture = plan.furniture.map((f) => ({ ...f }));
  furniture.push({ id: 'grandfather', room: 'hall', rect: [4.7, 4.74, 5.19, 5.16], h: 2.1 });
  furniture.push({ id: 'hall_chair', room: 'hall', rect: [4.7, 1.32, 5.186, 2.5], h: 0.9 }, { id: 'coffee_table', room: 'living', rect: [1.68, 2.09, 2.98, 2.68], h: 0.43 }, { id: 'side_table', room: 'living', rect: [2.5, 4.31, 3.12, 4.95], h: 0.64 }, { id: 'lamp_table', room: 'living', rect: [3.54, 0.81, 4.14, 1.42], h: 0.62 }, { id: 'china', room: 'living', rect: [4.17, 1.56, 4.55, 2.41], h: 1.9 });
  furniture.push({ id: 'cheval', room: 'sewing', rect: [3.72, 9.17, 4.2, 9.65], h: 1.6 });
  furniture.push({ id: 'shelves', room: 'basement', rect: [0.25, 1.25, 0.7, 2.15], h: 1.7 });
  const NOBLOCK = new Set(['laundry_lines', 'phone', 'kitchen_table_top']);
  const CHAIRS = { chair_1: [3.12, 6.91, 3.54, 7.33], chair_2: [2.15, 7.59, 2.57, 8.0], chair_3: [1.99, 6.2, 2.41, 6.61], chair_4: [1.14, 6.85, 1.56, 7.27] };   // as DOWN builds them
  for (const [id, rect] of Object.entries(CHAIRS)) furniture.push({ id, room: 'kitchen', rect, h: 0.9 });
  for (const f of furniture) { const z = plan.rooms[f.room].z; if (f.id === 'laundry_lines') continue;
    const z0 = f.id === 'phone' ? z + 1.1 : f.id === 'fusebox' ? z + 1.1 : f.id === 'coat_hooks' ? z + 0.7 : z;
    const low = f.h < 1.2;
    f.box = box(f.rect[0], f.rect[1], z0, f.rect[2], f.rect[3], z + f.h, 'furniture', { room: f.room, id: f.id, move: !NOBLOCK.has(f.id), sight: !low && f.id !== 'cheval' && f.id !== 'shelves', plan: true }); }
  const lines = [5.38, 3.9, 2.42].map((x, i) => ({ id: i + 1, x, y0: 1.2, y1: 4.4, z: L.basement + 2.0 }));

  // ---- walking surfaces ----
  const ramp = (s, y) => clamp((y - s.y_bottom) / (s.y_top - s.y_bottom));
  const onMain = (x, y) => x > main.x[0] - 0.02 && y > main.y_bottom - main.going && y < main.y_top;
  const onBase = (x, y) => x > base.x[0] - 0.07 && y > base.y_bottom - base.going && y < 5.45;
  // smooth line through the nosings plus a little of the real step, so that the head goes up in steps you can feel
  const stairZ = (s, y) => { const n = s.risers, h = (s.z1 - s.z0) / n, u = (y - (s.y_bottom - s.going)) / s.going; if (u <= 0) return s.z0; if (u >= n) return s.z1;
    const i = Math.floor(u), f = u - i; return s.z0 + h * (i + 0.45 * f + 0.55 * smooth((f - 0.35) / 0.65)); };
  function surfaces(x, y) { const out = [];
    if (y < 5.45) out.push({ z: L.basement, k: 'floor' });
    if (onBase(x, y)) out.push({ z: stairZ(base, y), k: 'basement' });
    if (!(x > base.x[0] - 0.05 && y > base.y_bottom && y < 5.45)) out.push({ z: 0, k: 'floor' });
    if (onMain(x, y)) out.push({ z: stairZ(main, y), k: 'main' });
    if (!(x > well.x0 && y > well.y0 && y < well.y1)) out.push({ z: L.upper, k: 'floor' });
    return out; }
  function groundAt(x, y, z) { let best = null; for (const s of surfaces(x, y)) if (s.z <= z + STEP && (!best || s.z > best.z)) best = s; return best ?? { z: L.basement, k: 'floor' }; }

  function roomAtPlan(x, y, z) {
    if (z < -0.25) return y < 5.45 ? 'basement' : null;
    const up = z > (onMain(x, y) && y < 5.45 ? 1.75 : 2.6);
    const fl = up ? 'upper' : 'ground'; let best = null, bd2 = 0.3;
    for (const r of rooms) { if (r.floor !== fl) continue; const [a, b, c, d] = r.rect;
      const dx = Math.max(a - x, 0, x - c), dy = Math.max(b - y, 0, y - d), dd = Math.hypot(dx, dy);
      if (dd < bd2) { bd2 = dd; best = r.id; if (dd === 0) break; } }
    return best; }
  const SURF = { hall: 'wood', living: 'carpet', kitchen: 'lino', mudroom: 'tile', landing: 'wood', closet: 'wood', nana: 'carpet', sewing: 'wood', bath: 'tile', basement: 'concrete' };

  // ---- doors ----
  const doors = new Map();
  for (const d of plan.doors) { if (!d.hinge) continue;
    const mid = (d.at[0] + d.at[1]) / 2, other = d.span[0] === d.hinge[0] ? d.span[1] : d.span[0], z = d.id === 'basement' ? 0 : plan.rooms[d.a].z;
    const hx = d.axis === 'x' ? mid : d.hinge[0], hy = d.axis === 'x' ? d.hinge[0] : mid;
    const a0 = d.axis === 'x' ? Math.atan2(other - d.hinge[0], 0) : Math.atan2(0, other - d.hinge[0]);
    // which way it swings: into which side of the wall
    const into = { front: [0, 1], kitchen: [-1, 0], mudroom: [0, 1], back: [0, -1], basement: [0, 1], nana: [-1, 0], closet: [0, 1], sewing: [-1, 0], bath: [0, 1] }[d.id];
    const s = Math.sign(Math.cos(a0) * into[1] - Math.sin(a0) * into[0]) || 1;
    const max = { front: 105, back: 92, basement: 98, closet: 105, nana: 165, bath: 100, kitchen: 165, sewing: 165, mudroom: 100 }[d.id] ?? 100;
    doors.set(d.id, { id: d.id, a: d.a, b: d.b, plan: d, open: 0, goal: 0, speed: 1.4, bolt: d.id === 'front' || d.id === 'back', get locked() { return this.bolt || !!ctx.rooms?.waiting(this); }, set locked(v) { this.bolt = v; }, /* also shut as long as the room behind it is still on its way (rooms.js) */ moving: false, by: 'player',
      hx, hy, z, len: Math.abs(other - d.hinge[0]), a0, sign: s, rest: max > 120 ? 1 : Math.min(1, 98 / max), max: (max * Math.PI) / 180, top: d.top,
      cx: d.axis === 'x' ? mid : (d.span[0] + d.span[1]) / 2, cy: d.axis === 'x' ? (d.span[0] + d.span[1]) / 2 : mid, into,
      pos: P(d.axis === 'x' ? mid : (d.span[0] + d.span[1]) / 2, d.axis === 'x' ? (d.span[0] + d.span[1]) / 2 : mid, z + 1),
      get angle() { return this.sign * this.max * this.open; } }); }
  const leaf = (d) => { const a = d.a0 + d.angle; return [d.hx, d.hy, d.hx + Math.cos(a) * d.len, d.hy + Math.sin(a) * d.len]; };
  const doorApi = {
    get: (id) => doors.get(id), all: () => [...doors.values()],
    set(id, open, o = {}) { const d = doors.get(id); if (!d) return; const goal = clamp(open === true ? d.rest : +open);
      if (d.locked && goal > 0.02 && !o.force) { ctx.events.emit('door', { id, open: d.open, by: o.by ?? 'player', kind: 'locked' }); return false; }
      if (Math.abs(goal - d.goal) < 0.01 && !d.moving) return true;
      d.by = o.by ?? 'player'; d.speed = o.speed ?? (d.by === 'player' ? 0.92 : 1.25); d.silent = !!o.silent; d.slammed = !!o.slam;
      if (o.instant) { d.open = d.goal = goal; d.moving = false; d.put = true; return true; }
      if (!d.silent) ctx.events.emit('door', { id, open: goal, by: d.by, kind: o.slam ? 'slam' : goal > d.open ? 'open' : 'close' });
      d.goal = goal; d.moving = true; return true; },
    slam(id, o = {}) { return doorApi.set(id, 0, { speed: 9, slam: true, by: 'nana', ...o }); },
    // moved by his hand: straight to that angle, no goal, no sound (grip.js does that). Clicks shut or knocks against its stop with the speed it has (m/s at the knob)
    hand(d, open, speed = 0) { const was = d.open; d.moving = false; d.by = 'player'; d.open = d.goal = clamp(open); if (was > 0.004 && open <= 0.004) { d.open = d.goal = 0; ctx.events.emit('door', { id: d.id, open: 0, by: 'player', kind: speed > 1.5 ? 'slam' : 'latch', speed }); return 'shut'; } if (was < 1 && open >= 1) { return 'stop'; } return null; },
    leafDistance(d, v) { const [ax, ay, bx, by] = leaf(d), vx = bx - ax, vy = by - ay, x = v.x - ax, y = -v.z - ay, t = clamp((x * vx + y * vy) / (vx * vx + vy * vy)); return Math.hypot(x - vx * t, y - vy * t); },
    lock(id, v = true) { const d = doors.get(id); if (d) d.locked = v; },
    toggle(id, o) { const d = doors.get(id); return doorApi.set(id, d.goal > 0.3 ? 0 : true, o); },
    reset() { for (const d of doors.values()) { d.open = d.goal = 0; d.moving = d.held = false; d.put = true; d.locked = d.id === 'front' || d.id === 'back'; } },
  };
  function updateDoors(dt) { for (const d of doors.values()) { if (!d.moving) continue;
    const dir = Math.sign(d.goal - d.open), left = Math.abs(d.goal - d.open), v = d.slammed ? d.speed : d.speed * clamp(0.25 + 2.2 * left, 0.25, 1);
    d.open += dir * Math.min(left, v * dt);
    if (Math.abs(d.goal - d.open) < 1e-3) { d.open = d.goal; d.moving = false; if (d.open === 0 && !d.silent) ctx.events.emit('door', { id: d.id, open: 0, by: d.by, kind: 'latch' }); } } }

  // ---- sliding along things ----
  function push(p, z, r) { let hit = false;
    for (const b of boxes) { if (!b.move || !overlap(b.z0, b.z1, z + STEP, z + TALL)) continue;
      const cx = clamp(p.x, b.x0, b.x1), cy = clamp(p.y, b.y0, b.y1); let dx = p.x - cx, dy = p.y - cy, dd = dx * dx + dy * dy;
      if (dd >= r * r) continue; hit = true;
      if (dd > 1e-12) { const d = Math.sqrt(dd), k = (r - d) / d; p.x += dx * k; p.y += dy * k; }
      else { const l = p.x - b.x0, rr = b.x1 - p.x, f = p.y - b.y0, n = b.y1 - p.y, m = Math.min(l, rr, f, n);
        if (m === l) p.x = b.x0 - r; else if (m === rr) p.x = b.x1 + r; else if (m === f) p.y = b.y0 - r; else p.y = b.y1 + r; } }
    return hit; }
  function pushLeaf(p, z, r) { for (const d of doors.values()) { if (z < d.z - 0.5 || z > d.z + 1.5) continue; const [ax, ay, bx, by] = leaf(d);
      const vx = bx - ax, vy = by - ay, t = clamp(((p.x - ax) * vx + (p.y - ay) * vy) / (vx * vx + vy * vy)), dx = p.x - ax - vx * t, dy = p.y - ay - vy * t, dd = Math.hypot(dx, dy), rr = (d.open < 0.12 ? r : r * 0.62) + 0.02;
      if (dd >= rr) continue;
      if (dd < 1e-6) { p.x -= d.into[0] * rr; p.y -= d.into[1] * rr; continue; }
      const side = Math.sign(vx * dy - vy * dx) || 1, want = -side * d.sign * ((rr - dd) / (t * d.len)) / d.max;
      if (!d.moving && !d.held && t > 0.12 && (d.open > 0.16 || (d.open > 0.025 && want > 0))) { // an open door gives way to a body, one that stands ajar can be pushed on
        const was = d.open; d.open = d.goal = clamp(d.open + want, Math.min(was, 0.16), 1); if (Math.abs(d.open - was) > Math.abs(want) * 0.9) continue; }
      p.x += (dx / dd) * (rr - dd); p.y += (dy / dd) * (rr - dd); } }
  const blocked = (x, y, z, r) => { for (const b of boxes) { if (!b.move || !overlap(b.z0, b.z1, z + STEP, z + TALL)) continue; const dx = x - clamp(x, b.x0, b.x1), dy = y - clamp(y, b.y0, b.y1); if (dx * dx + dy * dy < r * r - 1e-6) return true; } return false; };

  function move(pos, delta, radius = R, o = {}) {
    const p = { x: pos.x, y: -pos.z }, z = pos.y, dx = delta.x, dy = -delta.z, n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 0.08));
    let zz = z;
    for (let i = 0; i < n; i++) { const from = { ...p }; p.x += dx / n; p.y += dy / n;
      for (let k = 0; k < 4; k++) if (!push(p, zz, radius)) break;
      if (!o.ghostDoors) { const q = { ...p }; pushLeaf(q, zz, radius); for (let k = 0; k < 3; k++) if (!push(q, zz, radius)) break; if (!blocked(q.x, q.y, zz, radius * 0.9)) { p.x = q.x; p.y = q.y; } else { const c = closedBetween(from, q, zz); if (c) { p.x = from.x; p.y = from.y; } } }
      if (blocked(p.x, p.y, zz, radius * 0.8)) { p.x = from.x; p.y = from.y; }
      const g = groundAt(p.x, p.y, zz); if (g.z < zz - 0.7) { p.x = from.x; p.y = from.y; } else zz = g.z; }
    return new THREE.Vector3(p.x, zz, -p.y); }
  const segCross = (ax, ay, bx, by, cx, cy, dx, dy) => { const d = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx); if (Math.abs(d) < 1e-9) return -1; const t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / d, u = ((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / d; return t >= 0 && t <= 1 && u >= 0 && u <= 1 ? t : -1; };
  const closedBetween = (a, b, z) => { for (const d of doors.values()) if (d.open < 0.12 && Math.abs(z - d.z) < 1 && segCross(a.x, a.y, b.x, b.y, ...leaf(d)) >= 0) return d; return null; };

  // ---- sight ----
  function lineHit(a, b, { doorsToo = true } = {}) {
    const ax = a.x, ay = -a.z, az = a.y, dx = b.x - ax, dy = -b.z - ay, dz = b.y - az; let best = 1, who = null;
    for (const q of boxes) { if (!q.sight) continue; let t0 = 0, t1 = best;
      if (Math.abs(dx) < 1e-9) { if (ax < q.x0 || ax > q.x1) continue; } else { let u = (q.x0 - ax) / dx, v = (q.x1 - ax) / dx; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) continue; }
      if (Math.abs(dy) < 1e-9) { if (ay < q.y0 || ay > q.y1) continue; } else { let u = (q.y0 - ay) / dy, v = (q.y1 - ay) / dy; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) continue; }
      if (Math.abs(dz) < 1e-9) { if (az < q.z0 || az > q.z1) continue; } else { let u = (q.z0 - az) / dz, v = (q.z1 - az) / dz; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) continue; }
      if (t0 < best - 1e-6) { best = t0; who = q; } }
    if (doorsToo) for (const d of doors.values()) { const t = segCross(ax, ay, ax + dx, ay + dy, ...leaf(d)); if (t < 0 || t >= best) continue; const z = az + dz * t; if (z > d.z + 0.015 && z < d.z + d.top) { best = t; who = d; } }
    return who ? { t: best, what: who } : null; }
  const lineClear = (a, b) => { const h = lineHit(a, b); return !h || h.t > 0.995; };

  // ---- paths: a 10 cm grid per floor, stairs as links ----
  const G = 0.1, GX = Math.round((OX1 - OX0) / G), GY = Math.round((OY1 - OY0) / G); let grids = null;
  const LV = [L.basement, 0, L.upper];
  function makeGrids() { grids = LV.map((z, k) => { const g = new Uint8Array(GX * GY);
      for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) { const x = OX0 + (i + 0.5) * G, y = OY0 + (j + 0.5) * G;
        const s = surfaces(x, y).some((q) => q.k === 'floor' && Math.abs(q.z - z) < 0.01); if (!s || (k === 0 && y > 5.05)) continue;
        if (k === 1 && x > main.x[0] - 0.12 && y > main.y_bottom - 0.1 && y < bd.at[1]) continue;                 // stairs and cupboard are links
        if (k === 0 && x > base.x[0] - 0.2 && y > base.y_bottom - 0.05) continue;
        const wide = !blocked(x, y, z, 0.3); if (wide) g[j * GX + i] = 1; else if (!blocked(x, y, z, 0.225)) g[j * GX + i] = 2; else { let ok = false; for (const [a, b] of [[-0.03, 0], [0.03, 0], [0, -0.03], [0, 0.03]]) if (!blocked(x + a, y + b, z, 0.221)) { ok = true; break; } if (ok) g[j * GX + i] = 3; } } return g; }); }
  const LINKS = [
    { a: [6.47, 1.42, 1], b: [6.47, 5.62, 2], via: [[6.47, main.y_bottom - 0.1], [6.47, main.y_top - 0.05]], s: main, cost: 5.2 },
    { a: [6.45, 2.0, 0], b: [6.42, 5.85, 1], via: [[6.48, base.y_bottom - 0.1], [6.45, 5.25]], s: base, cost: 4.8, door: 'basement' },
  ];
  const cellOf = (x, y) => [clamp(Math.floor((x - OX0) / G), 0, GX - 1), clamp(Math.floor((y - OY0) / G), 0, GY - 1)];
  function nearest(k, x, y) { const g = grids[k], [i, j] = cellOf(x, y); if (g[j * GX + i]) return j * GX + i; let best = -1, bd2 = 1e9;
    for (let r = 1; r < 14 && best < 0; r++) for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { if (Math.max(Math.abs(a), Math.abs(b)) !== r) continue; const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= GX || v >= GY || !g[v * GX + u]) continue; const d = a * a + b * b; if (d < bd2 && !wallBetween(k, x, y, OX0 + (u + 0.5) * G, OY0 + (v + 0.5) * G)) { bd2 = d; best = v * GX + u; } }
    return best; }
  const wallBetween = (k, x0, y0, x1, y1) => { const z = LV[k] + 1; for (const b of boxes) { if (b.kind !== 'wall' && b.kind !== 'rail') continue; if (b.z0 > z || b.z1 < z) continue; let t0 = 0, t1 = 1; const dx = x1 - x0, dy = y1 - y0;
      if (Math.abs(dx) < 1e-9) { if (x0 < b.x0 || x0 > b.x1) continue; } else { let u = (b.x0 - x0) / dx, v = (b.x1 - x0) / dx; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) continue; }
      if (Math.abs(dy) < 1e-9) { if (y0 < b.y0 || y0 > b.y1) continue; } else { let u = (b.y0 - y0) / dy, v = (b.y1 - y0) / dy; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) continue; }
      return true; } return false; };
  function flood(k, start, goal, shut) { // A* on one floor; returns {cost, cells}
    const g = grids[k], N = GX * GY, cost = new Float32Array(N).fill(1e9), from = new Int32Array(N).fill(-1), heap = [];
    const gx = goal % GX, gy = (goal / GX) | 0, h = (c) => Math.hypot((c % GX) - gx, ((c / GX) | 0) - gy);
    const up = (f, c) => { heap.push([f, c]); let i = heap.length - 1; while (i) { const q = (i - 1) >> 1; if (heap[q][0] <= heap[i][0]) break; [heap[q], heap[i]] = [heap[i], heap[q]]; i = q; } };
    const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { let l = 2 * i + 1, m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; l++; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; };
    cost[start] = 0; up(h(start), start);
    while (heap.length) { const [f, c] = pop(); if (c === goal) break; if (f > cost[c] + h(c) + 1e-3) continue; const i = c % GX, j = (c / GX) | 0;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (!a && !b) continue; const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= GX || v >= GY) continue; const n = v * GX + u; if (!g[n] || shut?.has(n)) continue; if (a && b && (!g[j * GX + u] || !g[v * GX + i])) continue;
        const w = cost[c] + (a && b ? 1.414 : 1) * (g[n] === 1 ? 1 : g[n] === 2 ? 1.8 : 3); if (w < cost[n]) { cost[n] = w; from[n] = c; up(w + h(n), n); } } }
    if (cost[goal] >= 1e9) return null; const cells = []; for (let c = goal; c >= 0; c = from[c]) cells.push(c); return { cost: cost[goal] * G, cells: cells.reverse() }; }
  function straighten(k, cells, shut) { const g = grids[k], pt = (c) => [OX0 + ((c % GX) + 0.5) * G, OY0 + (((c / GX) | 0) + 0.5) * G], out = [pt(cells[0])]; let i = 0;
    while (i < cells.length - 1) { let j = Math.min(cells.length - 1, i + 60); for (; j > i + 1; j--) { const [x0, y0] = pt(cells[i]), [x1, y1] = pt(cells[j]), n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.05); let ok = true; for (let s = 1; s < n && ok; s++) { const [a, b] = cellOf(x0 + ((x1 - x0) * s) / n, y0 + ((y1 - y0) * s) / n); if (!g[b * GX + a] || shut?.has(b * GX + a)) ok = false; } if (ok) break; } out.push(pt(cells[j])); i = j; } return out; }
  const levelOf = (z) => (z < -1.2 ? 0 : z < 1.5 ? 1 : 2);
  // open door leaves stand in the way; if there is no way round them, the way through is taken
  function leafCells(out) { for (const d of doors.values()) { if (d.open < 0.16) continue; const k = levelOf(d.z), [ax, ay, bx, by] = leaf(d); for (let i = 0; i <= 10; i++) { const x = ax + ((bx - ax) * i) / 10, y = ay + ((by - ay) * i) / 10; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { if (Math.hypot(a, b) * G > 0.17) continue; const [u, v] = cellOf(x + a * G, y + b * G); out[k].add(v * GX + u); } } } return out; }
  function path(from, to, o = {}) { if (!grids) makeGrids(); const base = o.doors === false ? closedCells() : null; return find(from, to, o, leafCells(base ? base.map((s) => new Set(s)) : [new Set(), new Set(), new Set()])) ?? find(from, to, o, base); }
  function find(from, to, o, shut) {
    const ends = (v) => { const x = v.x, y = -v.z, z = v.y, g = groundAt(x, y, z + 0.1); // on a stair: both ends are ways out
      for (const l of LINKS) if (g.k === (l.s === main ? 'main' : 'basement') && y > l.s.y_bottom - 0.2) { const u = ramp(l.s, y); return [{ k: l.a[2], x: l.a[0], y: l.a[1], c: u * l.cost, l }, { k: l.b[2], x: l.b[0], y: l.b[1], c: (1 - u) * l.cost, l }]; }
      return [{ k: levelOf(z), x, y, c: 0 }]; };
    const fs = ends(from), ts = ends(to); if (fs[0].l && fs[0].l === ts[0].l) return [from.clone(), to.clone()];
    let best = null;
    for (const f of fs) for (const t of ts) { const legs = [], dir = Math.sign(t.k - f.k); let k = f.k, x = f.x, y = f.y, cost = f.c + t.c, ok = true;
      while (ok) { const link = k === t.k ? null : LINKS.find((l) => (dir > 0 ? l.a[2] === k : l.b[2] === k)), gx = link ? (dir > 0 ? link.a : link.b) : [t.x, t.y]; if (link?.door && o.doors === false && doors.get(link.door).open < 0.5) { ok = false; break; }
        const s = nearest(k, x, y), e = nearest(k, gx[0], gx[1]); const r = s < 0 || e < 0 ? null : flood(k, s, e, shut?.[k]); if (!r) { ok = false; break; } cost += r.cost; legs.push({ k, cells: r.cells }); if (!link) break; cost += link.cost; const out = dir > 0 ? link.b : link.a; legs.push({ link, dir }); k = out[2]; x = out[0]; y = out[1]; if (cost > 1e8) ok = false; }
      if (ok && (!best || cost < best.cost)) best = { cost, legs, onStair: !!t.l }; }
    if (!best) return null; const pts = [];
    for (const g of best.legs) if (g.cells) for (const [x, y] of straighten(g.k, g.cells, shut?.[g.k])) pts.push(P(x, y, LV[g.k])); else { const v = g.dir > 0 ? g.link.via : [...g.link.via].reverse(); for (const [x, y] of v) pts.push(P(x, y, stairZ(g.link.s, y))); }
    if (best.onStair) pts.push(to.clone()); else if (Math.hypot(pts.at(-1).x - to.x, pts.at(-1).z - to.z) < 0.35 && !blocked(to.x, -to.z, to.y, 0.2)) pts[pts.length - 1] = to.clone();
    pts.cost = best.cost; return pts; }
  function closedCells() { const out = [new Set(), new Set(), new Set()]; for (const d of doors.values()) { if (d.open > 0.5) continue; const k = levelOf(d.z), r = d.plan.axis === 'x' ? [d.plan.at[0], d.plan.span[0], d.plan.at[1], d.plan.span[1]] : [d.plan.span[0], d.plan.at[0], d.plan.span[1], d.plan.at[1]]; const [i0, j0] = cellOf(r[0], r[1]), [i1, j1] = cellOf(r[2], r[3]); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) out[k].add(j * GX + i); } return out; }
  function pathDistance(a, b) { const p = path(a, b); return p ? p.cost : a.distanceTo(b) * 2; }

  // ---- how sound travels: rooms and openings ----
  const portals = plan.doors.filter((d) => d.b !== 'outside').map((d) => ({ id: d.id, a: d.a, b: d.b, pos: P(d.axis === 'x' ? (d.at[0] + d.at[1]) / 2 : (d.span[0] + d.span[1]) / 2, d.axis === 'x' ? (d.span[0] + d.span[1]) / 2 : (d.at[0] + d.at[1]) / 2, (d.id === 'basement' ? 0 : plan.rooms[d.a].z) + 1.2) }));
  portals.push({ id: null, a: 'hall', b: 'landing', pos: P(6.47, 3.4, 2.6) });
  function soundPath(from, to) { const ra = roomAt(from), rb = roomAt(to), straight = from.distanceTo(to);
    if (!ra || !rb || ra === rb) return { distance: straight, walls: 0, floors: 0, closedDoors: 0, portal: from.clone(), direct: true };
    const dist = new Map([['start', 0]]), open = [{ key: 'start', room: ra, pos: from, d: 0, shut: 0, last: null }]; let best = null;
    while (open.length) { open.sort((p, q) => p.d - q.d); const n = open.shift(); if (best && n.d >= best.d) break; if (n.room === rb) { const d = n.d + n.pos.distanceTo(to); if (!best || d < best.d) best = { ...n, d }; continue; }
      for (const q of portals) { if (q.a !== n.room && q.b !== n.room) continue; const o = q.id ? doors.get(q.id)?.open ?? 1 : 1, d = n.d + n.pos.distanceTo(q.pos) + (1 - o) * 4, room = q.a === n.room ? q.b : q.a, key = q.id + room; if (d < (dist.get(key) ?? 1e9)) { dist.set(key, d); open.push({ key, room, pos: q.pos, d, shut: n.shut + (1 - o), last: q }); } } }
    const fl = (r) => ({ basement: 0, ground: 1, upper: 2 })[plan.rooms[r].floor]; const floors = Math.abs(fl(ra) - fl(rb)); let walls = 0; const o = { t: 0 };
    { const a = from.clone(), d = to.clone().sub(from); let t = 0; for (let i = 0; i < 6; i++) { const h = lineHit(a.clone().addScaledVector(d, t), to, { doorsToo: false }); if (!h) break; if (h.what.kind === 'wall') walls++; const step = (h.t * (1 - t)) + 0.35 / Math.max(straight, 0.4); t += step; if (t >= 1) break; } }
    return { distance: best ? best.d : straight * 2, walls, floors, closedDoors: best ? best.shut : 1, portal: (best?.last?.pos ?? from).clone(), direct: false, o }; }

  // ---- named places ----
  const Z = L.upper, B = L.basement, spots = new Map();
  const spot = (id, x, y, z, yaw = 90) => spots.set(id, { id, pos: P(x, y, z), yaw });
  spot('start', ...plan.start.pos, plan.start.yaw_deg); spot('card', 4.12, 8.7, 0, 90); spot('clock_kitchen', 2.4, 5.72, 0, -90); spot('clock_mantel', 1.12, 3.2, 0, 180); spot('clock_grandfather', 5.1, 4.13, 0, 90);
  spot('machine', 4.0, 7.68, 0, 0); spot('phone', 4.0, 7.68, 0, 0); spot('closet', 5.25, 1.0, Z, 0); spot('nana_door', 5.25, 2.35, Z, 180); spot('bed_foot', 2.85, 2.15, Z, 180); spot('bedside', 1.07, 3.22, Z, -115); spot('vigil_chair', 1.65, 3.45, Z, -115);
  spot('vanity', 3.6, 3.95, Z, 0); spot('bath_mirror', 5.5, 8.0, Z, 180); spot('cheval', 3.4, 8.85, Z, 45); spot('hall_mirror', 6.42, 1.0, 0, -90); spot('stairs_bottom', 6.47, 1.42, 0, 90); spot('stairs_top', 6.47, 5.75, Z, -90);
  spot('stairs_step5', 6.35, 1.7 + 4.5 * 0.25, 5 * rise, 0); spot('stairs_step11', 6.35, 1.7 + 10.5 * 0.25, 11 * rise, 0); spot('basement_door', 6.42, 6.0, 0, -90); spot('basement_bottom', 6.48, 1.9, B, 180); spot('fusebox', 2.95, 0.82, B, -90); spot('crawl', 1.86, 4.55, B, 100);
  spot('front_door', 5.42, 0.7, 0, -90); spot('back_door', 5.85, 9.5, 0, 90); lines.forEach((l) => spot(`laundry_${l.id}`, l.x, 2.8, B, 0)); spot('landing_end', 5.3, 6.2, Z, -90); spot('mirror_basement', 0.95, 1.05, B, 215);
  spot('photo_p1', 1.05, 2.72, 0, 180); spot('photo_p2', 1.6, 4.05, 0, 90); spot('photo_p3', 2.76, 3.86, 0, 90); spot('photo_p6', 5.15, 5.09, Z, 180); spot('photo_p7', 1.07, 3.6, Z, 200);
  for (const [id, r] of Object.entries(CHAIRS)) spot(id, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 0, id === 'chair_1' ? 180 : id === 'chair_2' ? -90 : id === 'chair_3' ? 90 : 0);
  const roomAt = (v) => roomAtPlan(v.x, -v.z, v.y);

  return {
    plan, rooms, boxes, steps, lines, furniture, main, base, well, rise, riseB, levels: L, R, RAIL, leaf, CHAIRS,
    doors: doorApi, spots, move, lineHit, lineClear, path, pathDistance, soundPath, roomAt, stairZ,
    floorY: (v) => groundAt(v.x, -v.z, v.y).z,
    stairAt(v) { const g = groundAt(v.x, -v.z, v.y); if (g.k === 'floor') return null; const s = g.k === 'main' ? main : base; const n = Math.round((v.y - s.z0) / ((s.z1 - s.z0) / s.risers)); return n <= 0 || n >= s.risers ? null : { id: g.k, n }; },
    surfaceAt(v) { if (groundAt(v.x, -v.z, v.y).k !== 'floor') return 'stairs'; return SURF[roomAt(v)] ?? 'wood'; },
    blockedAt: (v, r = R) => blocked(v.x, -v.z, v.y, r),
    // a delivered room brings its own collision boxes: plan furniture of that room steps aside
    useRoomBoxes(room, list) { const names = new Set(list.map((q) => q.id.replace(/^co_/, '').replace(/_\d+$/, ''))); for (let i = boxes.length - 1; i >= 0; i--) if (boxes[i].room === room && (boxes[i].co || (boxes[i].plan && names.has(boxes[i].id)))) boxes.splice(i, 1); for (const q of list) boxes.push({ kind: 'furniture', move: true, sight: q.z1 - q.z0 > 1.2, room, co: true, ...q }); grids = null; },
    rebuildPaths() { grids = null; },
    grid(k) { if (!grids) makeGrids(); return { g: grids[k], GX, GY, G }; },
    update: updateDoors, wrap,
  };
}
