// Rooms as the light sees them: boxes, probe grids, the shared probe atlas layout, and stand-in light for rooms that are not baked yet.
import * as THREE from 'three';

export const MAXL = 10;                       // light layers per room
export const VIS = 12;                        // octahedral distance map per probe (texels per side)
const P = (a) => new THREE.Vector3(a[0], a[2], -a[1]);
const WARM = [1, 0.60, 0.30], COLD = [0.36, 0.52, 1.0], DAWN = [1, 0.72, 0.5];

// stand-in lamps, plan coordinates (from DOWN, UP, HOUSE)
const LAMP = {
  hall: { p: [5.38, 2.48, 2.29], i: 0.75 }, kitchen: { p: [2.25, 7.1, 1.78], i: 0.8 }, living: { p: [3.84, 1.11, 1.22], i: 0.55 },
  bath: { p: [4.95, 8.0, 4.93], i: 0.7, c: [0.86, 1, 0.86] }, closet: { p: [5.52, 0.92, 5.1], i: 0.35 }, mudroom: { p: [5.8, 8.3, 2.3], i: 0.45 },
  landing: { p: [5.3, 4.7, 5.0], i: 0.45 }, sewing: { p: [2.4, 7.6, 5.0], i: 0.5 }, basement: { p: [3.7, 2.8, -0.55], i: 0.5 }, nana: { p: [1.1, 4.6, 4.3], i: 0.3 },
};
const EXTRA = {
  living: { tv: { p: [1.7, 4.3, 0.75], i: 0.25, c: [0.5, 0.7, 1] } }, nana: { candle: { p: [0.565, 3.111, 3.98], i: 0.16, c: [1, 0.5, 0.18] } },
  basement: { furnace: { p: [1.62, 4.2, -1.7], i: 0.14, c: [1, 0.36, 0.1] } }, kitchen: { fridge: { p: [4.1, 9.0, 1.1], i: 0.12, c: [1, 0.94, 0.8] } },
};

export function makeRooms(plan) {
  const rooms = Object.entries(plan.rooms).map(([id, r], index) => {
    const [x0, y0, x1, y1] = r.rect;
    const min = new THREE.Vector3(x0, r.z, -y1), max = new THREE.Vector3(x1, r.z + r.h, -y0);
    const inset = 0.14, gmin = min.clone().addScalar(inset), gmax = max.clone().addScalar(-inset), size = gmax.clone().sub(gmin);
    const n = ['x', 'y', 'z'].map((a) => Math.max(2, Math.ceil(size[a] / 0.42) + 1));
    return { id, index, min, max, gmin, gmax, n, layers: [], weights: new Float32Array(MAXL), lmScale: new Float32Array(MAXL).fill(1), data: null, baked: false, loaded: null, cap: capturePos(id, min, max) };
  });
  if (plan.doors?.some((d) => d.b === 'outside')) {                 // the yard: what every window looks at. Always the last one, see findRooms
    const min = new THREE.Vector3(-14, -0.6, -24), max = new THREE.Vector3(21, 9, 14);
    rooms.push({ id: 'outside', index: rooms.length, outside: true, min, max, gmin: min.clone(), gmax: max.clone(), n: [2, 2, 2], layers: [], weights: new Float32Array(MAXL), lmScale: new Float32Array(MAXL).fill(1), data: null, baked: false, loaded: null, cap: new THREE.Vector3(5.4, 1.7, 3) });
  }
  rooms.byId = Object.fromEntries(rooms.map((r) => [r.id, r]));
  return rooms;
}
function capturePos(id, min, max) {
  const c = min.clone().add(max).multiplyScalar(0.5);
  if (id === 'hall') { c.x = 5.35; c.y = 1.35; }
  if (id === 'landing') { c.x = 5.35; c.y = min.y + 1.45; }
  if (id === 'basement') c.y = min.y + 1.35;
  return c;
}

export function roomDistance(r, p) {
  const dx = Math.max(r.min.x - p.x, 0, p.x - r.max.x), dy = Math.max(r.min.y - p.y, 0, p.y - r.max.y), dz = Math.max(r.min.z - p.z, 0, p.z - r.max.z);
  return Math.hypot(dx, dy, dz);
}
export function nearestRoom(rooms, p) { let b = rooms[0], d = 1e9; for (const r of rooms) { if (r.outside) { if (d > 0.35) b = r; break; } const e = roomDistance(r, p); if (e < d) { d = e; b = r; } } return b; }

// ---- stand-in light: soft point light plus a constant bounce, blocked by nothing (each grid lies inside its own room) ----
const FACES = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
export function standInLight(rooms, plan) {
  for (const r of rooms) {
    if (r.baked) continue;
    if (r.outside) { const C = { night: [0.0022, 0.0030, 0.0050], dawn: [0.75, 0.62, 0.52], arc: [0.4, 0.55, 0.7] }; r.layers = Object.keys(C); r.data = new Float32Array(3 * 8 * 18); r.layers.forEach((l, i) => { for (let k = 0; k < 144; k++) r.data[i * 144 + k] = C[l][k % 3]; }); continue; }
    const src = {};                              // layer -> [{pos,color,i,fill}]
    const add = (l, p, c, i, fill = 0.16) => (src[l] ??= []).push({ p, c, i, fill });
    const lamp = LAMP[r.id]; if (lamp) add('lamps', P(lamp.p), lamp.c ?? WARM, lamp.i);
    for (const [l, q] of Object.entries(EXTRA[r.id] ?? {})) add(l, P(q.p), q.c, q.i, 0.1);
    for (const w of plan.windows) {
      if (w.room !== r.id) continue;
      const z = r.id === 'basement' ? 0 : 0, u = (w.span[0] + w.span[1]) / 2, area = (w.span[1] - w.span[0]) * (w.top - w.bottom), h = plan.rooms[r.id].z + (w.bottom + w.top) / 2 + z;
      const inner = Math.abs(w.at[0] - (w.axis === 'x' ? 0 : 0)) < 1 ? Math.max(...w.at) : Math.min(...w.at);
      const pos = w.axis === 'x' ? [inner, u, h] : [u, inner, h];
      add('night', P(pos), COLD, 0.030 * area, 0.22);
      if (['nana', 'landing', 'hall', 'living', 'kitchen', 'sewing'].includes(r.id)) add('dawn', P(pos), DAWN, 0.8 * area, 0.2);
    }
    if (!src.night) add('night', r.cap.clone(), COLD, 0.008, 0.5);
    if (!src.dawn && r.id === 'hall') add('dawn', P([5.4, 0.5, 1.7]), DAWN, 0.5, 0.2);
    if (['hall', 'landing', 'nana'].includes(r.id)) add('arc', P([5.4, 0.6, plan.rooms[r.id].z + 1.8]), [0.6, 0.8, 1], 1.2, 0.2);
    for (const d of plan.doors) {
      if (d.a !== r.id && d.b !== r.id) continue; if (d.b === 'outside') continue;
      const u = (d.span[0] + d.span[1]) / 2, m = (d.at[0] + d.at[1]) / 2, z = d.id === 'basement' && r.id === 'basement' ? -0.6 : plan.rooms[r.id].z + 1.1;
      add(`via_${d.id}`, P(d.axis === 'x' ? [m, u, z] : [u, m, z]), WARM, 0.09, 0.05);
    }
    r.layers = Object.keys(src).slice(0, MAXL);
    const [nx, ny, nz] = r.n, data = new Float32Array(r.layers.length * nx * ny * nz * 18), st = gridStep(r), p = new THREE.Vector3();
    r.layers.forEach((l, li) => {
      let o = li * nx * ny * nz * 18;
      for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
        p.set(r.gmin.x + x * st.x, r.gmin.y + y * st.y, r.gmin.z + z * st.z);
        for (let f = 0; f < 6; f++, o += 3) for (const s of src[l]) {
          const dx = s.p.x - p.x, dy = s.p.y - p.y, dz = s.p.z - p.z, d2 = dx * dx + dy * dy + dz * dz + 0.06, d = Math.sqrt(d2);
          const c = Math.max(0, (dx * FACES[f][0] + dy * FACES[f][1] + dz * FACES[f][2]) / d), up = f === 3 ? 1.15 : f === 2 ? 0.75 : 1;
          const e = s.i * (c / d2 + s.fill * up / (1 + 0.12 * d2)) / 2;
          data[o] += e * s.c[0]; data[o + 1] += e * s.c[1]; data[o + 2] += e * s.c[2];
        }
      }
    });
    r.data = data;
  }
}
export function gridStep(r) { const s = r.gmax.clone().sub(r.gmin); return new THREE.Vector3(s.x / (r.n[0] - 1), s.y / (r.n[1] - 1), s.z / (r.n[2] - 1)); }

// shelf packing; items [{w,h}] get x,y. Returns total height
export function shelf(items, W) {
  let x = 0, y = 0, h = 0;
  for (const i of [...items].sort((a, b) => b.h - a.h)) { if (x + i.w > W) { x = 0; y += h; h = 0; } i.x = x; i.y = y; x += i.w; h = Math.max(h, i.h); }
  return y + h;
}

// light at a point on the CPU, white matt surface facing n (or the brightest side if n is null). Same numbers as the picture.
const g = new THREE.Vector3();
export function lightAt(r, p, out = [0, 0, 0]) {
  out[0] = out[1] = out[2] = 0; if (!r.data) return out;
  const st = gridStep(r), [nx, ny, nz] = r.n;
  g.set((p.x - r.gmin.x) / st.x, (p.y - r.gmin.y) / st.y, (p.z - r.gmin.z) / st.z);
  const x = Math.round(Math.min(nx - 1, Math.max(0, g.x))), y = Math.round(Math.min(ny - 1, Math.max(0, g.y))), z = Math.round(Math.min(nz - 1, Math.max(0, g.z)));
  for (let l = 0; l < r.layers.length; l++) {
    const w = r.weights[l]; if (w <= 0) continue;
    let o = (l * nx * ny * nz + z * ny * nx + y * nx + x) * 18;
    for (let f = 0; f < 6; f++, o += 3) { out[0] += w * r.data[o] / 6; out[1] += w * r.data[o + 1] / 6; out[2] += w * r.data[o + 2] / 6; }
  }
  return out;
}
