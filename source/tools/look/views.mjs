// Turns "hall from the door", "30 cm from the fridge" into a camera, in plan metres.
import fs from 'node:fs';
import path from 'node:path';
import { ROOT } from '../serve.mjs';
export const plan = JSON.parse(fs.readFileSync(path.join(ROOT, 'plan.json'), 'utf8'));
const EYE = plan.eye, D = 180 / Math.PI;
const mid = (r) => [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2];
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export function roomCentre(id) {
  const r = plan.rooms[id]; if (!r) throw new Error(`no room "${id}". Rooms: ${Object.keys(plan.rooms).join(' ')}`);
  if (id === 'landing') return [5.35, 4.1, r.z + EYE];       // the walkway, not the stair hole
  if (id === 'hall') return [5.4, 3.4, r.z + EYE];           // the passage, not inside the stairs
  if (id === 'basement') return [1.9, 2.6, r.z + EYE];       // between furnace and lines
  if (id === 'bath') return [5.7, 7.6, r.z + EYE];
  const [x, y] = mid(r.rect); return [x, y, r.z + EYE];
}
export function roomAt([x, y, z]) {
  return Object.entries(plan.rooms).find(([, r]) => x >= r.rect[0] - .15 && x <= r.rect[2] + .15 && y >= r.rect[1] - .15 && y <= r.rect[3] + .15 && z >= r.z - .1 && z < r.z + r.h + .2)?.[0];
}
export function doorOf(room, id) {
  const list = plan.doors.filter((d) => (d.a === room || d.b === room) && (!id || d.id === id));
  const d = list.find((d) => d.id === room) ?? list.find((d) => d.b === room) ?? list[0];
  if (!d) throw new Error(`room "${room}" has no door "${id ?? ''}". Doors: ${plan.doors.map((d) => d.id).join(' ')}`);
  return d;
}
const doorPoint = (d) => { const a = (d.at[0] + d.at[1]) / 2, s = (d.span[0] + d.span[1]) / 2; return d.axis === 'y' ? [s, a] : [a, s]; };

// a named thing -> {p: point to look at, n: direction from it into its room, room, w: how deep it stands}
export function thing(id, roomHint) {
  const [name, ro] = id.includes('/') ? id.split('/').reverse() : [id, roomHint];
  const pick = (a) => a.filter((t) => t.id === name).sort((a, b) => (b.room === ro) - (a.room === ro))[0];
  const m = name.startsWith('mirror:') ? plan.mirrors.find((t) => t.id === name.slice(7)) : null;
  if (m) return { p: [m.pos[0], m.pos[1], m.pos[2] + plan.rooms[m.room].z], n: m.normal, room: m.room, h: m.size[1] };
  const c = name.startsWith('clock:') ? plan.clocks.find((t) => t.id === name.slice(6)) : null;
  if (c) { const r = plan.rooms[c.room]; const n = c.id === 'grandfather' ? [0, -1, 0] : c.id === 'mantel' ? [1, 0, 0] : [0, 1, 0]; /* DOWN 21:39: the grandfather clock faces south */ return { p: c.id === 'grandfather' ? [4.95, 4.76, r.z + 1.7] : [c.pos[0], c.pos[1], c.pos[2] + r.z + 0.1], n, room: c.room, h: .4 }; }
  const w = name.startsWith('window:') ? plan.windows.find((t) => t.id === name.slice(7)) : null;
  if (w) { const r = plan.rooms[w.room], s = (w.span[0] + w.span[1]) / 2, z = r.z + (w.bottom + w.top) / 2; const c0 = mid(r.rect); const inner = w.axis === 'y' ? (w.at[0] < c0[1] ? w.at[1] : w.at[0]) : (w.at[0] < c0[0] ? w.at[1] : w.at[0]); return w.axis === 'y' ? { p: [s, inner, z], n: [0, Math.sign(c0[1] - inner), 0], room: w.room, h: 1 } : { p: [inner, s, z], n: [Math.sign(c0[0] - inner), 0, 0], room: w.room, h: 1 }; }
  const d = name.startsWith('door:') ? plan.doors.find((t) => t.id === name.slice(5)) : null;
  if (d) { const room = ro ?? (d.a === 'outside' ? d.b : d.a), r = plan.rooms[room], q = doorPoint(d), c0 = roomCentre(room); const n = d.axis === 'y' ? [0, Math.sign(c0[1] - q[1]), 0] : [Math.sign(c0[0] - q[0]), 0, 0]; return { p: [q[0] + n[0] * .07, q[1] + n[1] * .07, r.z + 1.05], n, room, h: d.top }; }
  const f = pick(plan.furniture);
  if (f) {
    const r = plan.rooms[f.room], [x0, y0, x1, y1] = f.rect, [cx, cy] = mid(r.rect), [fx, fy] = mid(f.rect);
    // the side that faces the free room: the one farthest from its wall
    const gaps = [[x0 - r.rect[0], [-1, 0, 0]], [r.rect[2] - x1, [1, 0, 0]], [y0 - r.rect[1], [0, -1, 0]], [r.rect[3] - y1, [0, 1, 0]]].sort((a, b) => b[0] - a[0]);
    const n = gaps[0][1]; const z = r.z + clamp(f.h * .8, .35, 1.5);
    return { p: [n[0] ? (n[0] > 0 ? x1 : x0) : fx, n[1] ? (n[1] > 0 ? y1 : y0) : fy, z], n, room: f.room, h: f.h };
  }
  const any = pick(plan.mirrors); if (any) return thing('mirror:' + name); const cl = pick(plan.clocks); if (cl) return thing('clock:' + name);
  if (plan.doors.some((t) => t.id === name)) return thing('door:' + name, ro); if (plan.windows.some((t) => t.id === name)) return thing('window:' + name);
  if (plan.rooms[name]) return { p: roomCentre(name), n: [0, 0, 0], room: name, h: 2 };
  throw new Error(`I don't know a thing called "${id}". Known: furniture ${plan.furniture.map((f) => f.id).join(' ')}; mirror:${plan.mirrors.map((f) => f.id).join('|')}; clock:${plan.clocks.map((f) => f.id).join('|')}; door:${plan.doors.map((f) => f.id).join('|')}; window:${plan.windows.map((f) => f.id).join('|')}; or a point x,y,z`);
}
const nums = (s) => { const a = String(s).split(',').map(Number); if (a.some((v) => !Number.isFinite(v))) throw new Error(`"${s}" is not a list of numbers`); return a; };
const isPoint = (s) => /^\s*-?[\d.]+\s*,/.test(String(s));
export function aim(pos, to) { const v = to.map((t, i) => t - pos[i]); return { yaw: Math.atan2(v[1], v[0]) * D, pitch: Math.atan2(v[2], Math.hypot(v[0], v[1])) * D }; }

// options -> {pos,yaw,pitch,fov,room} or null when the request doesn't ask for a camera
export function resolveCamera(o) {
  if (!o.room && !o.at && !o.near && !o.to && o.yaw == null) return null;
  let pos, look = null, room = o.room;
  if (o.near) {
    const t = isPoint(o.near) ? { p: nums(o.near), n: [0, 0, 0] } : thing(o.near, o.room); const dist = +(o.dist ?? 0.3);
    room ??= t.room; const c = t.room ? roomCentre(t.room) : null;
    let n = t.n; if (!n[0] && !n[1] && c) { const l = Math.hypot(c[0] - t.p[0], c[1] - t.p[1]) || 1; n = [(c[0] - t.p[0]) / l, (c[1] - t.p[1]) / l, 0]; }
    pos = [t.p[0] + n[0] * dist, t.p[1] + n[1] * dist, t.p[2] + Math.min(.12, dist * .3)]; look = t.p;
  } else if (o.at) {
    pos = nums(o.at); room ??= undefined;
    if (pos.length === 2) { const r = o.room ? plan.rooms[o.room] : plan.rooms[roomAt([...pos, .5])] ?? plan.rooms.hall; pos.push(r.z + EYE); }
  } else {
    room ??= 'hall'; const from = o.from ?? (o.to ? 'middle' : 'door'); const c = roomCentre(room), r = plan.rooms[room];
    if (from === 'middle') { pos = c; if (o.yaw == null) { const [x, y] = mid(r.rect); look = [r.rect[0], r.rect[3], c[2] - .4]; if (room === 'hall') look = [6.4, .5, c[2] - .3]; if (room === 'landing') look = [4.7, 2.2, c[2] - .3]; void x; void y; } }
    else if (from === 'start') { pos = [plan.start.pos[0], plan.start.pos[1], EYE]; look = [pos[0], pos[1] + 3, EYE - .15]; }
    else if (/^(sw|se|nw|ne)$/.test(from)) { const [x0, y0, x1, y1] = r.rect; pos = [from[1] === 'w' ? x0 + .35 : x1 - .35, from[0] === 's' ? y0 + .35 : y1 - .35, c[2]]; look = [mid(r.rect)[0], mid(r.rect)[1], c[2] - .45]; }
    else {
      const d = doorOf(room, from.startsWith('door:') ? from.slice(5) : null), q = doorPoint(d);
      if (room === 'basement') { pos = [6.5, 2.05, r.z + EYE]; look = [2.5, 1.6, r.z + 1.2]; }
      else if (room === 'landing' && from === 'door') { pos = [6.2, 5.95, r.z + EYE]; look = [5.1, 2.2, r.z + 1.15]; }
      else {
        const [cx, cy] = mid(r.rect); const s = d.axis === 'y' ? [0, Math.sign(cy - q[1])] : [Math.sign(cx - q[0]), 0];
        pos = [q[0] + s[0] * .15, q[1] + s[1] * .15, r.z + EYE];
        const far = room === 'landing' ? [5.35, 2.2] : room === 'hall' ? [5.5, d.id === 'front' ? 6.5 : .5] : [cx, cy]; look = [far[0], far[1], r.z + EYE - .35];
      }
    }
  }
  if (o.to) { const p = isPoint(o.to) ? nums(o.to) : thing(o.to, room).p; look = p.length === 2 ? [...p, pos[2]] : p; }
  const a = look ? aim(pos, look) : { yaw: 90, pitch: 0 };
  return { pos: pos.map((v) => +v.toFixed(4)), yaw: +(o.yaw != null ? +o.yaw : a.yaw).toFixed(3), pitch: +(o.pitch != null ? +o.pitch : a.pitch).toFixed(3), fov: o.fov != null ? +o.fov : 58, room: room ?? roomAt(pos) };
}
