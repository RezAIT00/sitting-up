// lit = 0..1: 0.1 black corner by night, 0.3 dim, 0.7 lamplight. minLight is on the same scale (default 0.09).
// "Does the player see this?" Pure arithmetic on the CPU: in the picture, nothing in between, enough light on it.
import * as THREE from 'three';
import { lightAt, nearestRoom } from './house.js';
const v = new THREE.Vector4(), a = new THREE.Vector3(), b = new THREE.Vector3(), rgb = [0, 0, 0];

export function pointsOf(o) {
  if (Array.isArray(o)) return o; if (o?.isVector3) return [o]; if (o?.points?.length) return o.points;
  const box = new THREE.Box3().setFromObject(o); if (box.isEmpty()) return []; const c = box.getCenter(new THREE.Vector3()), h = box.max.y - box.min.y;
  return [c, new THREE.Vector3(c.x, box.max.y - h * 0.08, c.z), new THREE.Vector3(c.x, box.min.y + h * 0.08, c.z), new THREE.Vector3(box.min.x, c.y, box.min.z), new THREE.Vector3(box.max.x, c.y, box.max.z), new THREE.Vector3(box.min.x, c.y, box.max.z), new THREE.Vector3(box.max.x, c.y, box.min.z)];
}
const scale = (e) => Math.min(1, Math.sqrt(e * 4));
export class Seen {
  constructor(engine) { this.e = engine; }
  light(p) {                                            // brightness of a white thing here, lamps + torch, scene units
    const e = this.e, r = nearestRoom(e.rooms, p); lightAt(r, p, rgb); let l = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
    const t = e.torch.at(p); if (t > 0 && this.clear(e.shared.uTP.value, p)) l += t; return l;
  }
  clear(p, q) { const w = this.e.ctx.world; return w?.lineClear ? w.lineClear(p, q) : true; }
  isSeen(o, { minLight = 0.09, margin = 0.02 } = {}) {
    const cam = this.e.camera, pts = pointsOf(o), pv = this.pv(cam); a.setFromMatrixPosition(cam.matrixWorld); return this.judge(pts, pts, pv, (p) => this.clear(a, p), minLight, margin);
  }
  isSeenInMirror(o, id, opt = {}) {
    const { minLight = 0.09, margin = 0.02 } = opt, cam = this.e.camera, pts = pointsOf(o), pv = this.pv(cam), M = this.e.mirrors; a.setFromMatrixPosition(cam.matrixWorld); let best = { seen: false, inView: false, clear: false, lit: 0, area: 0, mirror: null };
    for (const m of M.map.values()) {
      if (id && m.id !== id && m.set !== id) continue; if (!m.on || m.covered > 0.9) continue; M.frame(m); if (b.copy(a).sub(m.c).dot(m.n) <= 0.01) continue;
      const im = pts.map((p) => M.reflectPoint(m, p, new THREE.Vector3())), hit = new THREE.Vector3();
      const through = (q, i) => { if (b.copy(pts[i]).sub(m.c).dot(m.n) <= 0) return false; const da = b.copy(a).sub(m.c).dot(m.n), dq = b.copy(q).sub(m.c).dot(m.n), t = da / (da - dq); hit.copy(a).lerp(q, t); if (!inside(m, hit)) return false; b.copy(hit).addScaledVector(m.n, 0.03); const h = b.clone(); return this.clear(a, h) && this.clear(h, pts[i]); };
      const r = this.judge(im, pts, pv, through, minLight, margin); r.mirror = m.id; if ((r.seen && !best.seen) || (r.seen === best.seen && r.area > best.area)) best = r;
    } return best;
  }
  pv(cam) { cam.updateMatrixWorld(); return new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); }
  judge(pts, real, pv, clear, minLight, margin) {
    let inView = false, cl = false, seen = false, x0 = 1, x1 = -1, y0 = 1, y1 = -1, best = 0; const lim = 1 + margin;
    pts.forEach((p, i) => { v.set(p.x, p.y, p.z, 1).applyMatrix4(pv); if (v.w <= 0.02) return; const x = v.x / v.w, y = v.y / v.w; if (Math.abs(x) > lim || Math.abs(y) > lim) return; inView = true; if (!clear(p, i)) return; cl = true; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); const l = scale(this.light(real[i])); best = Math.max(best, l); if (l >= minLight) seen = true; });
    return { seen, inView, clear: cl, lit: best, area: cl ? Math.max(0, x1 - x0) * Math.max(0, y1 - y0) / 4 : 0 };
  }
}
function inside(m, p) { const l = m.mesh.worldToLocal(p.clone()), g = m.mesh.geometry.boundingBox; return l.x >= g.min.x - 0.01 && l.x <= g.max.x + 0.01 && l.y >= g.min.y - 0.01 && l.y <= g.max.y + 0.01 && l.z >= g.min.z - 0.05 && l.z <= g.max.z + 0.05; }
