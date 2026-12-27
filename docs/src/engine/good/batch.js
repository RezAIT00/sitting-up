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
  constructor(scene, table, proxies, recs, doors) { this.holder = new THREE.Group(); this.holder.name = 'batches'; this.holder.userData.batches = true; scene.add(this.holder); this.doors = new Map(doors.map((d) => [d.id, [d.a, d.b]])); this.full = new THREE.Frustum(); this.count = 0; this.scene = scene; this.tex = table; this.data = table.image.data; this.proxies = proxies; this.recs = recs; this.over = new Map(); this.sets = new Map(); this.free = []; this.top = 0; this.loose = 0; this.draws = 0; this.fr = new THREE.Frustum(); }
  fits(o, r) { if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o.isBatchedMesh || o.userData.engine || !r || r.skip || Array.isArray(r.main) || o.layers.mask === 0 || o.geometry.morphAttributes?.position) return false; const e = r.main.userData.sit; return !!e && !e.soft; }
  // a whole room, in bites: melting half a million triangles in one go is a hitch of 100 ms and more
  async build(id, root, breathe) { this.drop(id); const parts = []; root.updateMatrixWorld(true); root.traverse((o) => { const r = this.recs.get(o); if (this.fits(o, r)) parts.push({ o, r }); }); const g = this.work(id, root, parts); for (;;) { const { value, done } = g.next(); if (done) return value; await breathe?.(); } }
  make(id, root, parts) { const g = this.work(id, root, parts); for (;;) { const { value, done } = g.next(); if (done) return value; } }
  *work(id, root, parts) {
    if (!parts.length || this.top - this.free.length + parts.length > COLS * ROWS) return null;
    const set = { id, root, parts, meshes: [], proxy: null }, by = new Map(); let nth = 0;
    for (const p of parts) {
      const { o, r } = p, g = o.geometry, e = r.main.userData.sit; p.e = e; p.root = root; p.mask = o.layers.mask; p.slot = this.free.pop() ?? this.top++; if (!g.boundingSphere) g.computeBoundingSphere(); p.c = V(); p.chunks = [{ c: p.c, rad: 0, small: 0, from: 0, count: 0, at: 0, pat: 0, on: false }]; p.order = null; p.moves = false; p.door = null; for (let q = o; q && q !== root; q = q.parent) { if (MOVES.test(q.name)) p.moves = true; const d = /^dy_(?:door_)?(\w+?)(?:_knob)?(?:\.\d+)?$/.exec(q.name); if (d && this.doors.has(d[1])) p.door = this.doors.get(d[1]); } if (root === this.scene) p.moves = true;
      this.place(p); p.over = this.pokes(id, p); const a = g.attributes, key = `${e.main.id}|${a.uv ? 1 : 0}${a.uv1 ? 1 : 0}${a.uv2 ? 1 : 0}${a.color ? 1 : 0}|${p.mask}`; if (!by.has(key)) by.set(key, []); by.get(key).push(p); if ((++nth & 63) === 0) yield; if (!p.moves && root !== this.scene) yield* this.split(p);
    }
    for (const list of by.values()) { list.sort((a, b) => a.moves - b.moves); const e = list[0].e, b = e.batch(), g = yield* this.melt(list, 'main'), x = ranged(g, b.main, list.reduce((s, p) => s + p.chunks.length, 0)); x.name = `batch_${id}_${e.src.name}`; x.layers.mask = list[0].mask; this.holder.add(x); set.meshes.push({ x, list, b, cut: e.cut, near: g.attributes }); }
    const solid = parts.filter((p) => !p.e.cut && !p.o.userData.noShadow && (p.mask & 1)); if (solid.length) { solid.sort((a, b) => a.moves - b.moves); const g = yield* this.melt(solid, 'proxy'), x = ranged(g, this.proxies.depth, solid.reduce((s, p) => s + p.chunks.length, 0)); x.name = `proxy_${id}`; x.renderOrder = -100; this.holder.add(x); set.proxy = { x, list: solid }; }
    // the numbers of all chunks side by side: looking through thousands of them takes a few hundredths of a millisecond
    const nc = parts.reduce((n, p) => n + p.chunks.length, 0); set.F = new Float32Array(nc * 5); set.on = new Uint8Array(nc); set.at = new Int32Array(nc); set.pat = new Int32Array(nc); set.count = new Int32Array(nc); let ci = 0;
    for (const p of parts) { p.set = set; p.i0 = ci; p.nc = p.chunks.length; for (const c of p.chunks) { set.F.set([c.c.x, c.c.y, c.c.z, c.rad, c.small], ci * 5); set.at[ci] = c.at; set.pat[ci] = c.pat; set.count[ci++] = c.count; } p.chunks = null; }
    for (const p of parts) { p.order = null; p.o.layers.mask = 0; p.r.batched = p; p.o.geometry.dispose(); }
    this.tex.needsUpdate = true; this.sets.set(id, set); return set;
  }
  // In a room file everything still that shares a material is ONE shape, a spoon and the whole ceiling. Here it is taken apart again: what touches belongs
  // together, small things are gathered by size and place, large ones cut into blocks of a metre. Each chunk can then be out of view or too small to see
  *split(p) {
    const g = p.o.geometry, q = g.attributes.position, ix = g.index, nv = q.count, nt = Math.floor((ix?.count ?? nv) / 3); if (nt < 400) return; const e = p.o.matrixWorld.elements, X = new Float32Array(nv * 3), rep = new Int32Array(nv);
    let size = 1; while (size < nv * 2) size <<= 1; const table = new Int32Array(size).fill(-1), up = new Int32Array(nv), K = new Int32Array(nv * 3);
    for (let v = 0; v < nv; v++) { const x = q.getX(v), y = q.getY(v), z = q.getZ(v), a = X[v * 3] = e[0] * x + e[4] * y + e[8] * z + e[12], b = X[v * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13], c = X[v * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14], i = K[v * 3] = Math.round(a * 8e3), j = K[v * 3 + 1] = Math.round(b * 8e3), k = K[v * 3 + 2] = Math.round(c * 8e3);
      let h = (Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ Math.imul(k, 83492791)) & (size - 1); for (;;) { const t = table[h]; if (t < 0) { table[h] = v; rep[v] = v; break; } if (K[t * 3] === i && K[t * 3 + 1] === j && K[t * 3 + 2] === k) { rep[v] = t; break; } h = (h + 1) & (size - 1); } up[v] = v; if ((v & 16383) === 16383) yield; }
    const root = (v) => { while (up[v] !== v) { up[v] = up[up[v]]; v = up[v]; } return v; }, at = (t, c) => (ix ? ix.getX(t * 3 + c) : t * 3 + c);
    for (let t = 0; t < nt; t++) { const a = root(rep[at(t, 0)]), b = root(rep[at(t, 1)]), c = root(rep[at(t, 2)]); if (a !== b) up[b] = a; if (a !== c) up[c] = a; if ((t & 16383) === 16383) yield; }
    const lo = new Float32Array(nv * 3).fill(1e9), hi = new Float32Array(nv * 3).fill(-1e9); for (let v = 0; v < nv; v++) { const r = root(rep[v]) * 3; for (let k = 0; k < 3; k++) { const x = X[v * 3 + k]; if (x < lo[r + k]) lo[r + k] = x; if (x > hi[r + k]) hi[r + k] = x; } } yield;
    const by = new Map(), id = new Int32Array(nt), list = [];
    for (let t = 0; t < nt; t++) { const r = root(rep[at(t, 0)]) * 3, rad = Math.hypot(hi[r] - lo[r], hi[r + 1] - lo[r + 1], hi[r + 2] - lo[r + 2]) / 2; let x, y, z, k; if (rad > 0.7) { const a = at(t, 0) * 3, b = at(t, 1) * 3, c = at(t, 2) * 3; x = (X[a] + X[b] + X[c]) / 3; y = (X[a + 1] + X[b + 1] + X[c + 1]) / 3; z = (X[a + 2] + X[b + 2] + X[c + 2]) / 3; k = 9; } else { x = (lo[r] + hi[r]) / 2; y = (lo[r + 1] + hi[r + 1]) / 2; z = (lo[r + 2] + hi[r + 2]) / 2; k = rad < 0.006 ? 0 : rad < 0.012 ? 1 : rad < 0.025 ? 2 : rad < 0.05 ? 3 : rad < 0.11 ? 4 : rad < 0.3 ? 5 : 6; }
      const s = k > 5 ? 1.1 : 1.6, key = k + 10 * (Math.floor(x / s) + 64 + 128 * (Math.floor(y / s) + 64 + 128 * (Math.floor(z / s) + 64))); let n = by.get(key); if (n === undefined) { by.set(key, n = list.length); list.push({ small: 0, n: 0, k: key, a: 1e9, b: 1e9, c: 1e9, d: -1e9, e: -1e9, f: -1e9 }); } const w = id[t] = n, L = list[w]; L.n++; if (rad > L.small) L.small = rad;
      for (let c = 0; c < 3; c++) { const v = at(t, c) * 3, X0 = X[v], Y0 = X[v + 1], Z0 = X[v + 2]; if (X0 < L.a) L.a = X0; if (Y0 < L.b) L.b = Y0; if (Z0 < L.c) L.c = Z0; if (X0 > L.d) L.d = X0; if (Y0 > L.e) L.e = Y0; if (Z0 > L.f) L.f = Z0; } if ((t & 8191) === 8191) yield; }
    if (list.length < 2) return; const order = new Uint32Array(nt), line = list.map((_, i) => i).sort((a, b) => list[a].k - list[b].k); let o = 0; for (const i of line) { list[i].from = o; list[i].w = o; o += list[i].n; } for (let t = 0; t < nt; t++) order[list[id[t]].w++] = t;
    p.order = order; p.chunks = line.map((i) => { const L = list[i]; return { c: new THREE.Vector3((L.a + L.d) / 2, (L.b + L.e) / 2, (L.c + L.f) / 2), rad: Math.hypot(L.d - L.a, L.e - L.b, L.f - L.c) / 2, small: L.small, from: L.from * 3, count: L.n * 3, at: 0, pat: 0, on: false }; });
  }
  *melt(list, kind) {
    let nv = 0, ni = 0; for (const { o } of list) { const g = o.geometry; nv += g.attributes.position.count; ni += g.index?.count ?? g.attributes.position.count; }
    const main = kind === 'main', a0 = list[0].o.geometry.attributes, P = new Float32Array(nv * 3), N = new Int16Array(nv * 4), O = new Uint16Array(nv), I = new Uint32Array(ni), M = main ? null : new Uint16Array(nv), ex = main ? ['uv', 'uv1', 'uv2', 'color'].filter((n) => a0[n]).map((n) => ({ n, k: n === 'color' ? 3 : 2, d: new Float32Array(nv * (n === 'color' ? 3 : 2)) })) : [];
    let a = 0, b = 0, since = 0;
    for (const p of list) { if (since > 15000) { since = 0; yield; } since += p.o.geometry.attributes.position.count;
      const g = p.o.geometry, q = g.attributes.position, n = g.attributes.normal, i0 = a, c = main ? 0 : this.proxies.colour(p.e), flip = p.o.matrixWorld.determinant() < 0, cnt = g.index?.count ?? q.count;
      for (let i = 0; i < q.count; i++, a++) { P[a * 3] = q.getX(i); P[a * 3 + 1] = q.getY(i); P[a * 3 + 2] = q.getZ(i); N[a * 4] = n.getX(i) * 32767; N[a * 4 + 1] = n.getY(i) * 32767; N[a * 4 + 2] = n.getZ(i) * 32767; O[a] = p.slot; if (M) M[a] = c; for (const x of ex) { const s = g.attributes[x.n]; x.d[a * x.k] = s.getX(i); x.d[a * x.k + 1] = s.getY(i); if (x.k === 3) x.d[a * 3 + 2] = s.getZ(i); } }
      const key = main ? 'at' : 'pat', T = p.order; if (!T) p.chunks[0].count = cnt; for (const ch of p.chunks) ch[key] = (b + ch.from) * 4; for (let t = 0; t < cnt / 3; t++) { const k = (T ? T[t] : t) * 3, u = k + (flip ? 2 : 1), w = k + (flip ? 1 : 2); I[b++] = i0 + (g.index ? g.index.getX(k) : k); I[b++] = i0 + (g.index ? g.index.getX(u) : u); I[b++] = i0 + (g.index ? g.index.getX(w) : w); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('obj', new THREE.BufferAttribute(O, 1)); if (M) g.setAttribute('mat', new THREE.BufferAttribute(M, 1)); for (const x of ex) g.setAttribute(x.n, new THREE.BufferAttribute(x.d, x.k)); g.setIndex(new THREE.BufferAttribute(I, 1));
    g.userData.bytes = P.byteLength + N.byteLength + O.byteLength + I.byteLength + (M?.byteLength ?? 0) + ex.reduce((s, x) => s + x.d.byteLength, 0); for (const a of [...Object.values(g.attributes), g.index]) a.onUpload(gone);      // no second copy in memory
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4); return g;
  }
  // the free corner of the matrix says how far the piece has left the place it was baked in (0 to 1): an open door takes its light from the air, not from its closed place
  place(p) { const w = p.o.matrixWorld; w.toArray(this.data, p.slot * 16); p.rest ??= w.clone(); this.data[p.slot * 16 + 3] = p.moves ? moved(p, w) : 0; const s = p.o.geometry.boundingSphere; p.c.copy(s.center).applyMatrix4(w); p.rad = s.radius * w.getMaxScaleOnAxis(); if (p.chunks?.length === 1) p.chunks[0].rad = p.chunks[0].small = p.rad; if (p.set && p.nc === 1) { const F = p.set.F, k = p.i0 * 5; F[k] = p.c.x; F[k + 1] = p.c.y; F[k + 2] = p.c.z; F[k + 3] = F[k + 4] = p.rad; } }
  // once per frame, after the matrices are up to date
  update() {
    let changed = false; const out = [];
    for (const set of this.sets.values()) for (const p of set.parts) {
      if (p.dead) continue; const o = p.o; if (o.layers.mask !== 0 || o.material !== p.r.main || p.left) { out.push(p); continue; } if (!p.moves) continue; let top = o; while (top && top !== p.root) top = top.parent; if (!top) { out.push(p); continue; }
      const e = o.matrixWorld.elements, d = this.data, k = p.slot * 16; for (let i = 0; i < 16; i++) if (i !== 3 && d[k + i] !== Math.fround(e[i])) { this.place(p); changed = true; break; }
    }
    for (const p of out) this.eject(p); if (changed) this.tex.needsUpdate = true;
  }
  // Hall and landing share the air over the stairs. The hall's pictures at the top hang in the landing: they show whenever the landing does, not only through the opening in the floor.
  // Otherwise they went out as soon as he looked up, and what stayed was the wall under them, black in the baked light
  pokes(id, p) { const o = this.over.get(id); if (!o) return null; const q = p.o.geometry.attributes.position, b = o.box; for (let i = 0; i < q.count; i++) { v.fromBufferAttribute(q, i).applyMatrix4(p.o.matrixWorld); if (v.x > b.min.x && v.x < b.max.x && v.z > b.min.z && v.z < b.max.z && v.y > b.min.y + 0.1 && v.y < b.max.y) return o; } return null; }
  // somebody took the piece out of the room, gave it another material or another layer: it gets a small mesh of its own
  eject(p) {
    p.dead = true; p.r.batched = null; this.free.push(p.slot); if (p.o.layers.mask === 0) p.o.layers.mask = p.mask; for (let q = p.o; q; q = q.parent) if (q.still !== undefined) q.still = undefined; if (p.root === this.scene) { const id = [...this.sets].find(([, s]) => s.parts.includes(p))?.[0]; if (id) this.drop(id); }
    let top = p.o; while (top.parent) top = top.parent; if (top !== this.scene) { this.recs.delete(p.o); return; } const r = this.recs.get(p.o); if (this.fits(p.o, r) && r.main === p.o.material) { const x = this.make(`loose${this.loose++}`, this.scene, [{ o: p.o, r, rest: p.rest }]); if (x) this.fresh?.(x); }
  }
  shown(p) { for (let o = p.o; o; o = o.parent) { if (!o.visible) return false; if (o === p.root) return true; } p.left = true; return false; }
  // before every picture: which pieces does this camera need? see: rooms (with the part of the picture their doorway leaves), small: skip smaller things
  cull(cam, see, small = 0, kind = 'main', fine = 0) {      // fine: leave out what is smaller than this, seen from the camera (size through distance)
    const e = cam.matrixWorld.elements, ex = e[12], ey = e[13], ez = e[14], ff = fine * fine, pv = pvM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); planes(pv, FULL);
    for (const set of this.sets.values()) {
      const loose = set.root === this.scene, here = loose || !see || see.has(set.id), rect = see?.rect?.get(set.id), F = set.F, ON = set.on; let on = false, PL = FULL; if (here && rect) { const [x0, y0, x1, y1] = rect, sx = 2 / (x1 - x0), sy = 2 / (y1 - y0); crop.set(sx, 0, 0, -(x0 + x1) / (x1 - x0), 0, sy, 0, -(y0 + y1) / (y1 - y0), 0, 0, 1, 0, 0, 0, 0, 1); planes(m4.multiplyMatrices(crop, pv), PART); PL = PART; }
      for (const p of set.parts) {
        const door = !!p.door && !!see && (see.has(p.door[0]) || see.has(p.door[1])), over = !door && !!p.over && !!see && see.has(p.over.id), go = (here || door || over) && !p.dead && p.rad >= small, a = p.i0, b = a + p.nc; let any = false;
        if (!go) { for (let i = a; i < b; i++) ON[i] = 0; p.on = false; continue; }
        for (let i = a, k = a * 5; i < b; i++, k += 5) {
          const x = F[k], y = F[k + 1], z = F[k + 2], r = F[k + 3], s = F[k + 4], up = over && (p.nc === 1 || y + r > p.over.box.min.y + 0.1), P = door || up ? FULL : PL; let v = s >= small && (here || door || up) ? 1 : 0;
          for (let q = 0; v && q < 24; q += 4) if (P[q] * x + P[q + 1] * y + P[q + 2] * z + P[q + 3] < -r) v = 0;
          if (v && ff > 0) { const dx = x - ex, dy = y - ey, dz = z - ez, d = dx * dx + dy * dy + dz * dz; if (d > r * r * 4 && s * s < d * 0.25 * ff) v = 0; }      // d/4: never further off than half, so the near side of a chunk counts
          ON[i] = v; if (v) any = true;
        }
        p.on = any && this.shown(p); if (p.on) on = true; else if (any) for (let i = a; i < b; i++) ON[i] = 0;
      }
      for (const q of set.meshes) { const want = on && (kind === 'main' || (q.cut && kind !== 'pre')); if (want) q.x.material = q.b[kind === 'rsm' ? 'rsm' : kind === 'depth' ? 'depth' : 'main']; this.fill(q.x, q.list, want, set, set.at); }
      if (set.proxy) { const k = kind === 'main' ? (this.E?.pre ? 'pre' : null) : kind; if (k) set.proxy.x.material = this.proxies[k]; this.fill(set.proxy.x, set.proxy.list, on && !!k, set, set.pat); }
    }
  }
  // the torch's second picture uses the same pieces with another material
  use(kind) { for (const set of this.sets.values()) { for (const q of set.meshes) if (q.cut) q.x.material = q.b[kind]; if (set.proxy && kind !== 'main') set.proxy.x.material = this.proxies[kind]; } }
  fill(x, list, on, set, at) {
    let n = 0; if (on) { const S = x._multiDrawStarts, C = x._multiDrawCounts, ON = set.on, CN = set.count; let end = -1; for (const p of list) { if (!p.on) continue; for (let i = p.i0, b = i + p.nc; i < b; i++) { if (!ON[i]) continue; const s = at[i], c = CN[i]; if (s === end) C[n - 1] += c; else { S[n] = s; C[n++] = c; } end = s + c * 4; } } }
    x._multiDrawCount = n; x.visible = n > 0; this.count += n;
  }
  drop(id) { const s = this.sets.get(id); if (!s) return; for (const q of [...s.meshes, ...(s.proxy ? [s.proxy] : [])]) { q.x.removeFromParent(); q.x.geometry.dispose(); } for (const p of s.parts) if (!p.dead) { p.dead = true; p.o.layers.mask = p.mask; p.r.batched = null; this.free.push(p.slot); } this.sets.delete(id); }
}
const gone = function () { this.array = new this.array.constructor(0); }, pvM = new THREE.Matrix4(), FULL = new Float64Array(24), PART = new Float64Array(24);
// the six planes of a camera, x y z w each, length 1
function planes(m, out) { const e = m.elements; for (let i = 0; i < 6; i++) { const r = i >> 1, s = i & 1 ? -1 : 1, x = e[3] + s * e[r], y = e[7] + s * e[4 + r], z = e[11] + s * e[8 + r], w = e[15] + s * e[12 + r], l = 1 / (Math.sqrt(x * x + y * y + z * z) || 1); out[i * 4] = x * l; out[i * 4 + 1] = y * l; out[i * 4 + 2] = z * l; out[i * 4 + 3] = w * l; } }
const A = V(), B = V(), moved = (p, w) => { const s = p.o.geometry.boundingSphere; let far = 0; for (let i = 0; i < 4; i++) { A.copy(s.center); if (i) A.setComponent(i - 1, A.getComponent(i - 1) + s.radius); far = Math.max(far, B.copy(A).applyMatrix4(p.rest).distanceTo(A.applyMatrix4(w))); } const t = Math.min(1, Math.max(0, (far - 0.015) / 0.2)); return t * t * (3 - 2 * t); };
