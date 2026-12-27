// Few draw calls: everything rigid in a room that shares a material becomes one mesh, sent with one command (multi draw). Every piece keeps
// its own range in it, so it can still be moved, hidden, thrown out of view and left out, and it stays an ordinary object for everybody else:
// GAME and SCARES move and hide the original, this file copies its matrix into a small table (tObj) that the vertex shader reads.
// A second melt of the whole room (all opaque pieces, one mesh) serves the torch's shadow, its bounce picture and the depth-first pass.
import * as THREE from 'three';

const COLS = 256, ROWS = 8, V = () => new THREE.Vector3(), v = V(), nm = new THREE.Matrix3(), m4 = new THREE.Matrix4(), crop = new THREE.Matrix4(), MOVES = /^(dy|ac|la)_/;

export const OBJ_VERT = /* glsl */`
#ifdef USE_BATCHING
in float obj; uniform highp sampler2D tObj;
mat4 objM(out float moved){ int i=int(obj+.5); ivec2 p=ivec2((i&255)*4,i>>8); vec4 a=texelFetch(tObj,p,0); moved=a.w; a.w=0.; return mat4(a,texelFetch(tObj,p+ivec2(1,0),0),texelFetch(tObj,p+ivec2(2,0),0),texelFetch(tObj,p+ivec2(3,0),0)); }
#define MODEL(m) objM(m)
#else
#define MODEL(m) modelMatrix
#endif
`;
export function objTable() { const t = new THREE.DataTexture(new Float32Array(COLS * 4 * ROWS * 4), COLS * 4, ROWS, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }

// a mesh that three sends with multi draw; the ranges are ours
export function ranged(geo, mat, n) { const x = new THREE.Mesh(geo, mat); Object.assign(x, { isBatchedMesh: true, _multiDrawStarts: new Int32Array(n), _multiDrawCounts: new Int32Array(n), _multiDrawCount: 0, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, frustumCulled: false, matrixAutoUpdate: false }); x.userData.engine = true; x.visible = false; return x; }

export class Batches {
  constructor(scene, table, proxies, recs, doors) { this.holder = new THREE.Group(); this.holder.name = 'batches'; this.holder.userData.batches = true; scene.add(this.holder); this.doors = new Map(doors.map((d) => [d.id, [d.a, d.b]])); this.full = new THREE.Frustum(); this.count = 0; this.scene = scene; this.tex = table; this.data = table.image.data; this.proxies = proxies; this.recs = recs; this.sets = new Map(); this.free = []; this.top = 0; this.loose = 0; this.draws = 0; this.fr = new THREE.Frustum(); }
  fits(o, r) { if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o.isBatchedMesh || o.userData.engine || !r || r.skip || Array.isArray(r.main) || o.layers.mask === 0 || o.geometry.morphAttributes?.position) return false; const e = r.main.userData.sit; return !!e && !e.soft; }
  build(id, root) { this.drop(id); const parts = []; root.updateMatrixWorld(true); root.traverse((o) => { const r = this.recs.get(o); if (this.fits(o, r)) parts.push({ o, r }); }); return this.make(id, root, parts); }
  make(id, root, parts) {
    if (!parts.length || this.top - this.free.length + parts.length > COLS * ROWS) return null;
    const set = { id, root, parts, meshes: [], proxy: null }, by = new Map();
    for (const p of parts) {
      const { o, r } = p, g = o.geometry, e = r.main.userData.sit; p.e = e; p.root = root; p.mask = o.layers.mask; p.slot = this.free.pop() ?? this.top++; if (!g.boundingSphere) g.computeBoundingSphere(); p.c = V(); p.moves = false; p.door = null; for (let q = o; q && q !== root; q = q.parent) { if (MOVES.test(q.name)) p.moves = true; const d = /^dy_(?:door_)?(\w+?)(?:_knob)?(?:\.\d+)?$/.exec(q.name); if (d && this.doors.has(d[1])) p.door = this.doors.get(d[1]); } if (root === this.scene) p.moves = true;
      this.place(p); const a = g.attributes, key = `${e.main.id}|${a.uv ? 1 : 0}${a.uv1 ? 1 : 0}${a.uv2 ? 1 : 0}${a.color ? 1 : 0}|${p.mask}`; if (!by.has(key)) by.set(key, []); by.get(key).push(p);
    }
    for (const list of by.values()) { list.sort((a, b) => a.moves - b.moves); const e = list[0].e, b = e.batch(), g = this.melt(list, 'main'), x = ranged(g, b.main, list.length); x.name = `batch_${id}_${e.src.name}`; x.layers.mask = list[0].mask; this.holder.add(x); set.meshes.push({ x, list, b, cut: e.cut, near: g.attributes }); }
    const solid = parts.filter((p) => !p.e.cut && !p.o.userData.noShadow && (p.mask & 1)); if (solid.length) { solid.sort((a, b) => a.moves - b.moves); const g = this.melt(solid, 'proxy'), x = ranged(g, this.proxies.depth, solid.length); x.name = `proxy_${id}`; x.renderOrder = -100; this.holder.add(x); set.proxy = { x, list: solid }; }
    for (const p of parts) { p.o.layers.mask = 0; p.r.batched = p; p.o.geometry.dispose(); }
    this.tex.needsUpdate = true; this.sets.set(id, set); return set;
  }
  melt(list, kind) {
    let nv = 0, ni = 0; for (const { o } of list) { const g = o.geometry; nv += g.attributes.position.count; ni += g.index?.count ?? g.attributes.position.count; }
    const main = kind === 'main', a0 = list[0].o.geometry.attributes, P = new Float32Array(nv * 3), N = new Int16Array(nv * 4), O = new Uint16Array(nv), I = new Uint32Array(ni), M = main ? null : new Uint16Array(nv), ex = main ? ['uv', 'uv1', 'uv2', 'color'].filter((n) => a0[n]).map((n) => ({ n, k: n === 'color' ? 3 : 2, d: new Float32Array(nv * (n === 'color' ? 3 : 2)) })) : [];
    let a = 0, b = 0;
    for (const p of list) {
      const g = p.o.geometry, q = g.attributes.position, n = g.attributes.normal, i0 = a, c = main ? 0 : this.proxies.colour(p.e), flip = p.o.matrixWorld.determinant() < 0, cnt = g.index?.count ?? q.count;
      for (let i = 0; i < q.count; i++, a++) { P[a * 3] = q.getX(i); P[a * 3 + 1] = q.getY(i); P[a * 3 + 2] = q.getZ(i); N[a * 4] = n.getX(i) * 32767; N[a * 4 + 1] = n.getY(i) * 32767; N[a * 4 + 2] = n.getZ(i) * 32767; O[a] = p.slot; if (M) M[a] = c; for (const x of ex) { const s = g.attributes[x.n]; x.d[a * x.k] = s.getX(i); x.d[a * x.k + 1] = s.getY(i); if (x.k === 3) x.d[a * 3 + 2] = s.getZ(i); } }
      p[main ? 'at' : 'pat'] = b * 4; p.count = cnt; for (let i = 0; i < cnt; i++) { const k = flip ? i - (i % 3) + [0, 2, 1][i % 3] : i; I[b++] = i0 + (g.index ? g.index.getX(k) : k); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('obj', new THREE.BufferAttribute(O, 1)); if (M) g.setAttribute('mat', new THREE.BufferAttribute(M, 1)); for (const x of ex) g.setAttribute(x.n, new THREE.BufferAttribute(x.d, x.k)); g.setIndex(new THREE.BufferAttribute(I, 1));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4); return g;
  }
  // the free corner of the matrix says how far the piece has left the place it was baked in (0 to 1): an open door takes its light from the air, not from its closed place
  place(p) { const w = p.o.matrixWorld; w.toArray(this.data, p.slot * 16); p.rest ??= w.clone(); this.data[p.slot * 16 + 3] = p.moves ? moved(p, w) : 0; const s = p.o.geometry.boundingSphere; p.c.copy(s.center).applyMatrix4(w); p.rad = s.radius * w.getMaxScaleOnAxis(); }
  // once per frame, after the matrices are up to date
  update() {
    let changed = false; const out = [];
    for (const set of this.sets.values()) for (const p of set.parts) {
      if (p.dead) continue; const o = p.o; if (o.layers.mask !== 0 || o.material !== p.r.main || p.left) { out.push(p); continue; } if (!p.moves) continue; let top = o; while (top && top !== p.root) top = top.parent; if (!top) { out.push(p); continue; }
      const e = o.matrixWorld.elements, d = this.data, k = p.slot * 16; for (let i = 0; i < 16; i++) if (i !== 3 && d[k + i] !== Math.fround(e[i])) { this.place(p); changed = true; break; }
    }
    for (const p of out) this.eject(p); if (changed) this.tex.needsUpdate = true;
  }
  // somebody took the piece out of the room, gave it another material or another layer: it gets a small mesh of its own
  eject(p) {
    p.dead = true; p.r.batched = null; this.free.push(p.slot); if (p.o.layers.mask === 0) p.o.layers.mask = p.mask; if (p.root === this.scene) { const id = [...this.sets].find(([, s]) => s.parts.includes(p))?.[0]; if (id) this.drop(id); }
    let top = p.o; while (top.parent) top = top.parent; if (top !== this.scene) { this.recs.delete(p.o); return; } const r = this.recs.get(p.o); if (this.fits(p.o, r) && r.main === p.o.material) { const x = this.make(`loose${this.loose++}`, this.scene, [{ o: p.o, r, rest: p.rest }]); if (x) this.fresh?.(x); }
  }
  shown(p) { for (let o = p.o; o; o = o.parent) { if (!o.visible) return false; if (o === p.root) return true; } p.left = true; return false; }
  // before every picture: which pieces does this camera need? see: rooms (with the part of the picture their doorway leaves), small: skip smaller things
  cull(cam, see, small = 0, kind = 'main') {
    const pv = m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).clone(); this.full.setFromProjectionMatrix(pv);
    for (const set of this.sets.values()) {
      const loose = set.root === this.scene, here = loose || !see || see.has(set.id), rect = see?.rect?.get(set.id); let on = false; if (here) { if (rect) { const [x0, y0, x1, y1] = rect, sx = 2 / (x1 - x0), sy = 2 / (y1 - y0); crop.set(sx, 0, 0, -(x0 + x1) / (x1 - x0), 0, sy, 0, -(y0 + y1) / (y1 - y0), 0, 0, 1, 0, 0, 0, 0, 1); this.fr.setFromProjectionMatrix(m4.multiplyMatrices(crop, pv)); } else this.fr.setFromProjectionMatrix(pv); }
      for (const p of set.parts) { const door = p.door && see && (see.has(p.door[0]) || see.has(p.door[1])); p.on = (here || door) && !p.dead && p.rad >= small && inside(p, door ? this.full : this.fr) && this.shown(p); if (p.on) on = true; }
      for (const q of set.meshes) { const want = on && (kind === 'main' || (q.cut && kind !== 'pre')); if (want) q.x.material = q.b[kind === 'rsm' ? 'rsm' : kind === 'depth' ? 'depth' : 'main']; this.fill(q.x, q.list, want, 'at'); }
      if (set.proxy) { const k = kind === 'main' ? (this.E?.pre ? 'pre' : null) : kind; if (k) set.proxy.x.material = this.proxies[k]; this.fill(set.proxy.x, set.proxy.list, on && !!k, 'pat'); }
    }
  }
  // the torch's second picture uses the same pieces with another material
  use(kind) { for (const set of this.sets.values()) { for (const q of set.meshes) if (q.cut) q.x.material = q.b[kind]; if (set.proxy && kind !== 'main') set.proxy.x.material = this.proxies[kind]; } }
  all() { for (const set of this.sets.values()) { for (const p of set.parts) p.on = !p.dead && this.shown(p); for (const q of set.meshes) { q.x.material = q.b.main; this.fill(q.x, q.list, true, 'at'); } if (set.proxy) set.proxy.x.visible = false; } }
  fill(x, list, on, at) {
    let n = 0; if (on) { const S = x._multiDrawStarts, C = x._multiDrawCounts; let end = -1; for (const p of list) { if (!p.on) continue; const s = p[at]; if (s === end) C[n - 1] += p.count; else { S[n] = s; C[n++] = p.count; } end = s + p.count * 4; } }
    x._multiDrawCount = n; x.visible = n > 0; this.count += n;
  }
  drop(id) { const s = this.sets.get(id); if (!s) return; for (const q of [...s.meshes, ...(s.proxy ? [s.proxy] : [])]) { q.x.removeFromParent(); q.x.geometry.dispose(); } for (const p of s.parts) if (!p.dead) { p.dead = true; p.o.layers.mask = p.mask; p.r.batched = null; this.free.push(p.slot); } this.sets.delete(id); }
}
const inside = (p, fr) => { const c = p.c, r = -p.rad, P = fr.planes; for (let i = 0; i < 6; i++) if (P[i].normal.dot(c) + P[i].constant < r) return false; return true; };
const A = V(), B = V(), moved = (p, w) => { const s = p.o.geometry.boundingSphere; let far = 0; for (let i = 0; i < 4; i++) { A.copy(s.center); if (i) A.setComponent(i - 1, A.getComponent(i - 1) + s.radius); far = Math.max(far, B.copy(A).applyMatrix4(p.rest).distanceTo(A.applyMatrix4(w))); } const t = Math.min(1, Math.max(0, (far - 0.015) / 0.2)); return t * t * (3 - 2 * t); };
