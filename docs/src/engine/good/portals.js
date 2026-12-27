// Which rooms can a camera see? Flood through door openings, clipped to what is left of the picture each time.
// Generous on purpose (openings are a little larger than the real ones), so nothing can blink when you walk through a door.
import * as THREE from 'three';
const q = new THREE.Vector4(), M = 0.12;

export class Portals {
  constructor(plan, rooms) {
    this.rooms = rooms; this.links = new Map(rooms.map((r) => [r.id, []]));
    const link = (id, a, b, x0, y0, z0, x1, y1, z1) => { if (!this.links.has(a) || !this.links.has(b)) return; const box = { x0: x0 - M, x1: x1 + M, y0: z0 - M, y1: z1 + M, z0: -y1 - M, z1: -y0 + M }; this.links.get(a).push({ id, to: b, box }); this.links.get(b).push({ id, to: a, box }); };
    for (const d of plan.doors) { const z = d.id === 'basement' ? 0 : plan.rooms[d.a].z; d.axis === 'x' ? link(d.id, d.a, d.b, d.at[0], d.span[0], z, d.at[1], d.span[1], z + d.top) : link(d.id, d.a, d.b, d.span[0], d.at[0], z, d.span[1], d.at[1], z + d.top); }
    for (const w of plan.windows ?? []) { const z = w.room === 'basement' ? 0 : plan.rooms[w.room].z; w.axis === 'x' ? link(null, w.room, 'outside', w.at[0], w.span[0], z + w.bottom, w.at[1], w.span[1], z + w.top) : link(null, w.room, 'outside', w.span[0], w.at[0], z + w.bottom, w.span[1], w.at[1], z + w.top); }
    const s = plan.stairs?.find((t) => t.id === 'main'); if (s) link(null, 'hall', 'landing', s.x[0], s.y_bottom, 2.6, s.x[1], s.y_top, 3.0);
    this.base = plan.stairs?.find((t) => t.id === 'basement');
  }
  // rooms the camera stands in (two when in a doorway or on the stairs)
  start(p) { const s = new Set(); for (const r of this.rooms) if (!r.outside && p.x > r.min.x - 0.3 && p.x < r.max.x + 0.3 && p.y > r.min.y - 0.35 && p.y < r.max.y + 0.35 && p.z > r.min.z - 0.3 && p.z < r.max.z + 0.3) s.add(r.id); if (!s.size) this.rooms.forEach((r) => s.add(r.id)); if (s.has('basement') && p.y > -1.4) s.add('hall'); return s; }
  // pv: projection x view. mirrorY: floor height when looking from under the floor (openings then also reach downwards)
  see(from, pv, isShut, mirrorY = null) {
    const out = new Set(), rect = out.rect = new Map(), go = (id, x0, y0, x1, y1, depth, path) => {
      out.add(id); const k = rect.get(id); if (!k) rect.set(id, [x0, y0, x1, y1]); else { k[0] = Math.min(k[0], x0); k[1] = Math.min(k[1], y0); k[2] = Math.max(k[2], x1); k[3] = Math.max(k[3], y1); } if (depth > 6 || (id === 'outside' && depth)) return;
      for (const l of this.links.get(id) ?? []) {
        if (path.includes(l.to) || (l.id && isShut(l.id))) continue; const b = l.box; let a0 = 1e9, b0 = 1e9, a1 = -1e9, b1 = -1e9, near = false, any = false, L = 0, Rr = 0, Bo = 0, To = 0; const lo = mirrorY === null ? b.y0 : Math.min(b.y0, 2 * mirrorY - b.y1);
        for (let i = 0; i < 8; i++) { q.set(i & 1 ? b.x1 : b.x0, i & 2 ? b.y1 : lo, i & 4 ? b.z1 : b.z0, 1).applyMatrix4(pv); if (q.x < x0 * q.w) L++; if (q.x > x1 * q.w) Rr++; if (q.y < y0 * q.w) Bo++; if (q.y > y1 * q.w) To++; if (q.w < 0.02) { near = true; continue; } any = true; const x = q.x / q.w, y = q.y / q.w; a0 = Math.min(a0, x); a1 = Math.max(a1, x); b0 = Math.min(b0, y); b1 = Math.max(b1, y); }
        if (!any || L === 8 || Rr === 8 || Bo === 8 || To === 8) continue; if (near) { a0 = x0; a1 = x1; b0 = y0; b1 = y1; } a0 = Math.max(a0, x0); b0 = Math.max(b0, y0); a1 = Math.min(a1, x1); b1 = Math.min(b1, y1); if (a1 <= a0 || b1 <= b0) continue; go(l.to, a0, b0, a1, b1, depth + 1, [...path, id]);
      } };
    for (const id of from) go(id, -1, -1, 1, 1, 0, []); return out;
  }
}
