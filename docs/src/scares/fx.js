// Stand-in pictures for the set pieces until NANA's cloth and ENGINE's mirrors do it, and small things nobody else owns
// (second shadow, feet in the gap under a door). Pure three.js, no DOM.
import * as THREE from 'three';
import { clamp, smooth, lerp } from './kit.js';

const G = (x, s) => Math.exp(-(x * x) / (s * s));
const smax = (a, b, r) => { const h = clamp(0.5 + 0.5 * (a - b) / r); return b + (a - b) * h + r * h * (1 - h); };
// A head behind stretched cotton, metres out of the cloth at (x, y) from the root of the nose. m = mouth open 0..1.
// Cloth spans the hollows: sockets stay shallow, everything runs out into a tent, no edge anywhere.
const OUT = 0.25;
function face(x, y, m) {
  const jaw = 0.1 * m * 0.35, yy = y < 0 ? y / (1 + jaw * 2.2) : y, wide = 0.079 - 0.016 * smooth(clamp((-yy - 0.02) / 0.1));
  const e = 1 - (x / wide) ** 2 - ((yy + 0.012) / 0.128) ** 2, r = Math.hypot(x / 0.1, (yy + 0.012) / 0.145);
  let h = smax(e > 0 ? OUT - 0.085 + 0.085 * Math.sqrt(e) : OUT - 0.085 + 0.06 * e, OUT * 0.72 * Math.exp(-Math.max(0, r - 0.72) * 1.75), 0.028);
  if (r < 2) {
    h += 0.0075 * G(yy - 0.036, 0.011) * (G(x - 0.027, 0.024) + G(x + 0.027, 0.024));                                                  // brows
    const t = clamp((0.03 - yy) / 0.052); if (yy < 0.05 && yy > -0.04) h += (0.007 + 0.021 * t) * G(x, 0.008 + 0.0065 * t) * smooth((yy + 0.038) / 0.014) * smooth((0.05 - yy) / 0.03);   // nose, runs down and ends
    h -= 0.017 * (G(x - 0.031, 0.0165) + G(x + 0.031, 0.0165)) * G(yy - 0.012, 0.0125);                                                 // sockets
    h += 0.007 * (G(x - 0.044, 0.017) + G(x + 0.044, 0.017)) * G(yy + 0.016, 0.015);                                                   // cheekbones
    h -= 0.012 * m * (G(x - 0.043, 0.012) + G(x + 0.043, 0.012)) * G(yy + 0.052, 0.024);                                               // cheeks fall in
    const my = yy + 0.064, o = 1 - (x / (0.017 + 0.008 * m)) ** 2 - (my / (0.004 + 0.024 * m)) ** 2; h -= (0.004 + 0.074 * m) * smooth(clamp(o * 1.5 + 0.35));     // mouth, sucked in
    h += 0.006 * (G(my - 0.011 - 0.024 * m, 0.006) + G(my + 0.011 + 0.024 * m, 0.006)) * G(x, 0.021);                                  // lips
    h += 0.007 * G(x, 0.018) * G(yy + 0.108, 0.012); }                                                                                  // chin
  return h; }
const FINGERS = []; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) FINGERS.push([s * (0.142 + 0.0225 * i), (s > 0 ? -0.05 : -0.018) + 0.02 * Math.sin(i * 1.15 + 0.5), 0.12 - i * 0.006, s * (i - 1.2) * 0.1]);

// ---- the sheet over his head: what never changes is worked out once
let OL = null, TH = null; const SHEET = { W: 0.46, H: 0.3, NX: 224, NY: 146 };   // metres and light pixels; at 13 cm the widest lens sees 0.37 x 0.21
const capsule = (x, y, ax, ay, bx, by, r0, r1) => { const vx = bx - ax, vy = by - ay, t = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)); return Math.hypot(x - ax - vx * t, y - ay - vy * t) - (r0 + (r1 - r0) * t); };
// an old left hand, thin, the fingers spread: metres on the cloth, distance to its edge (negative = inside). arm = with the wrist
const BONES = [[-0.026, 0.018, -0.052, 0.082, 0.0085, 0.0062], [-0.009, 0.026, -0.018, 0.103, 0.0088, 0.0064], [0.009, 0.024, 0.016, 0.096, 0.0085, 0.0062], [0.024, 0.014, 0.046, 0.07, 0.0075, 0.0056], [-0.03, -0.022, -0.078, 0.014, 0.0105, 0.0075]];
export function handShape(u, v, arm = false) { let d = (Math.hypot(u / 0.034, (v + 0.012) / 0.042) - 1) * 0.034; for (const p of BONES) d = Math.min(d, capsule(u, v, ...p)); return arm ? Math.min(d, capsule(u, v, 0, -0.05, 0.004, -0.2, 0.021, 0.026)) : d; }
function overLight() { if (OL) return OL; const { W, H, NX, NY } = SHEET, n = NX * NY, fold = new Float32Array(n), pull = new Float32Array(n), mouth = new Float32Array(n), hand = new Float32Array(n), ray = new Float32Array(n);
  for (let j = 0, q = 0; j < NY; j++) for (let i = 0; i < NX; i++, q++) { const x = (i / (NX - 1) - 0.5) * W, y = (j / (NY - 1) - 0.5) * H, r = Math.hypot(x, y + 0.085), a = Math.atan2(y + 0.085, x);
    const f1 = Math.sin(x * 47 + 1.9 * Math.sin(y * 11 + 0.6) + y * 13), f2 = Math.sin(x * 96 - y * 31 + 1.7 * Math.sin(y * 19 + x * 12)); fold[q] = clamp(Math.pow(Math.max(0, f1), 4) * 0.8 + Math.pow(Math.max(0, f2), 9) * 0.55);
    pull[q] = Math.pow(Math.abs(Math.sin(a * 6.5 + 0.8 * Math.sin(a * 3 + 1))), 5) * Math.exp(-r / 0.13) * smooth(clamp(r / 0.03)); mouth[q] = Math.exp(-((x / 0.055) ** 2 + ((y + 0.085) / 0.045) ** 2));
    const hx = (x - 0.066) / 0.92, hy = (y + 0.03) / 0.92, c = Math.cos(0.16), s = Math.sin(0.16), u = hx * c + hy * s, v = hy * c - hx * s; hand[q] = handShape(u, v, true); ray[q] = Math.sin(Math.atan2(v, u) * 17 + 2 * Math.sin(u * 90)); }
  return (OL = { fold, pull, mouth, hand, ray }); }
// linen held against a lamp: gaps let the light through, crossings do not, here and there a thick thread
function threads() { if (TH) return TH; const T = 128, S = 4, N = T * S, d = new Uint8Array(N * N * 4), R = (i, s) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); }, th = (s) => Array.from({ length: T }, (_, i) => 0.8 + 0.14 * R(i, s) + (R(i, s + 5) > 0.95 ? 0.13 : 0)), A = th(1), B = th(2), P = [0.12, 0.85, 1, 0.55];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = i >> 2, b = j >> 2, over = (a + b) & 1, slub = (t, u, s) => { const f = u / 14 + R(t, s) * 9, k = Math.floor(f), g = f - k, z = g * g * (3 - 2 * g); return R(t * 17 + k, s) * (1 - z) + R(t * 17 + k + 1, s) * z; }, wa = A[a] * (0.74 + 0.5 * slub(a, b, 9)), wb = B[b] * (0.74 + 0.5 * slub(b, a, 11)), u = P[i & 3] * wa, v = P[j & 3] * wb; const q = (j * N + i) * 4; d[q + 3] = Math.round(255 * clamp(0.52 * Math.max(over ? u : u * 0.72, over ? v * 0.72 : v) + 0.16 * u * v - 0.08, 0, 0.9)); }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(SHEET.W / 0.088, SHEET.H / 0.088); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return (TH = t); }

export function makeFx(ctx, k) {
  const add = (o, opt) => { ctx.scene?.add?.(o); ctx.engine?.addDynamic?.(o, { shadow: true, probe: true, contact: false, ...opt }); return o; };
  const drop = (o) => { if (!o) return; ctx.engine?.removeDynamic?.(o); o.removeFromParent(); };
  const cotton = () => { const m = new THREE.MeshStandardMaterial({ color: 0xece6da, roughness: 0.95, side: THREE.DoubleSide }); m.userData.translucency = 0.5; return m; };
  // cotton threads as a small picture made of numbers, so that cloth right in front of the eye is cloth
  const weave = (mat, rx, ry) => { const N = 64, d = new Uint8Array(N * N * 4); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = Math.floor(i / 4), b = Math.floor(j / 4), over = (a + b) & 1, u = (i % 4) / 3 - 0.5, q = (j % 4) / 3 - 0.5, r = over ? 1 - 0.55 * u * u * 4 * 0.5 : 0.86 - 0.5 * q * q * 4 * 0.5, n = 0.94 + 0.06 * Math.sin(a * 12.9 + b * 4.1) * Math.sin(b * 7.7 + a); const v = Math.round(255 * clamp(r * n)), o = (j * N + i) * 4; d[o] = v; d[o + 1] = v; d[o + 2] = Math.round(v * 0.985); d[o + 3] = 255; }
    const t = new THREE.DataTexture(d, N, N); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; mat.map = t; return mat; };
  overLight(); threads();        // 60 ms of sums while loading (once per page), not in the scream
  const fx = {
    // a covered mirror with somebody behind it. press 0..1, mouth 0..1, hollow 0..1 (sucked into the glass)
    clothFace(id, dy = 0) {
      const m = k.mirror(id); const w = m.w + 0.2, h = m.h + 0.26, nx = 124, ny = 170, geo = new THREE.PlaneGeometry(w, h, nx, ny), mesh = new THREE.Mesh(geo, cotton()); mesh.name = 'fx_cloth_face';
      mesh.position.copy(m.pos).addScaledVector(m.n, 0.045); mesh.rotation.y = Math.atan2(m.n.x, m.n.z); mesh.frustumCulled = false; const pos = geo.attributes.position, uv = geo.attributes.uv;
      // three times as many threads where the face comes
      const dense = (u) => u * (0.3 + 0.7 * u * u); for (let i = 0; i < pos.count; i++) { const u = uv.getX(i) * 2 - 1, q = uv.getY(i) * 2 - 1, y = dense(q); pos.setXY(i, dense(u) * w / 2, y > 0 ? dy + y * (h / 2 - dy) : dy + y * (h / 2 + dy)); uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5); }
      const n = pos.count, cols = nx + 1, rows = ny + 1, X = new Float32Array(cols), Y = new Float32Array(rows), col = new Float32Array(n * 3).fill(1), nor = geo.attributes.normal; for (let i = 0; i < cols; i++) X[i] = pos.getX(i); for (let j = 0; j < rows; j++) Y[j] = pos.getY(j * cols);
      geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); mesh.material.vertexColors = true; weave(mesh.material, w / 0.05, h / 0.05); add(mesh);
      // Four mouths worked out beforehand, a few rows per frame in the quiet second before. At the scream itself only blending is left (0.5 ms instead of 20).
      const KEYS = 4, shape = Array.from({ length: KEYS }, () => new Float32Array(n)), dark = Array.from({ length: KEYS }, () => new Float32Array(n)), rest = new Float32Array(n), calm = new Float32Array(n), pit = new Float32Array(n), low = new Float32Array(rows); let row = 0;
      const cr = Math.cos(0.07), sr = Math.sin(0.07);                                                       // the head is held a little crooked
      for (let j = 0; j < rows; j++) { const edge = clamp((Y[j] + h / 2) / h); low[j] = 1 - edge; for (let c = 0; c < cols; c++) rest[j * cols + c] = 0.012 * Math.sin(X[c] * 34 + Math.sin(Y[j] * 7) * 1.3) * (1.1 - 0.6 * edge) + 0.006 * Math.sin(X[c] * 71 + 2 + Y[j] * 9) * (1 - edge * 0.6); }
      const work = (count) => { for (const end = Math.min(rows, row + count); row < end; row++) { const y0 = Y[row] - dy;
        for (let c = 0; c < cols; c++) { const i = row * cols + c, x0 = X[c], x = x0 * cr + y0 * sr, y = y0 * cr - x0 * sr, r = Math.hypot(x / 0.1, (y + 0.012) / 0.145), a = Math.atan2(y + 0.012, x);
          calm[i] = 0.85 * Math.exp(-Math.max(0, r - 1.2)); pit[i] = 0.05 * Math.exp(-((x / 0.13) ** 2 + ((y + 0.03) / 0.16) ** 2));
          let hand = 0; for (const q of FINGERS) { const dx = x - q[0], dyy = y - q[1], tx = dx * Math.cos(q[3]) - dyy * Math.sin(q[3]), ty = dx * Math.sin(q[3]) + dyy * Math.cos(q[3]); if (Math.abs(tx) > 0.1 || Math.abs(ty) > 0.2) continue; const e = 1 - (tx / 0.0118) ** 2 - (ty / (ty < 0 ? 0.052 : 0.0135)) ** 2, len = 0.034 + 0.03 * clamp(1 + ty / 0.05), palm = 0.058 * Math.exp(-((tx / 0.03) ** 2 + ((ty + 0.035) / 0.055) ** 2)); hand = smax(hand, smax(palm, e > 0 ? len + 0.026 * Math.sqrt(e) : len + 0.02 * Math.max(-3, e), 0.012), 0.006); }
          const folds = Math.exp(-Math.abs(r - 1.95) * (r < 1.95 ? 3.2 : 1.3)) * (0.0075 * Math.abs(Math.sin(a * 7 + 0.7 * Math.sin(a * 3 + 1))) + 0.0035 * Math.sin(a * 19 + 2 * Math.sin(a * 4)));      // pulled folds run away from the face
          const so = Math.max(G(x - 0.031, 0.018), G(x + 0.031, 0.018)) * G(y - 0.01, 0.015);
          for (let q = 0; q < KEYS; q++) { const m = q / (KEYS - 1), my = (y < 0 ? y / (1 + 0.077 * m) : y) + 0.064, mo = 1 - (x / (0.02 + 0.008 * m)) ** 2 - (my / (0.005 + 0.025 * m)) ** 2; shape[q][i] = smax(r < 6 ? face(x, y, m) : 0, hand, 0.012) + folds; dark[q][i] = Math.max(0.9 * m * smooth(clamp(mo * 1.3 + 0.25)), 0.5 * so); } } } };
      let was = ''; const o = { mesh, press: 0, mouth: 0, hollow: 0, sway: 0, t: 0, dy, update() {
        if (row < rows && !ctx.flags.sim) work(o.press > 0 ? rows : 4);
        const now = [o.press, o.mouth, o.hollow, o.sway && o.t].map((v) => v.toFixed(4)).join(); if (now === was || (ctx.flags.sim && was)) return; was = now; if (ctx.flags.sim) return; if (row < rows) work(o.press > 0 ? rows : 0);
        const P1 = clamp(o.press, 0, 1.15), f = clamp(o.mouth) * (KEYS - 1), q = Math.min(KEYS - 2, Math.floor(f)), g = f - q, A = shape[q], B = shape[q + 1], DA = dark[q], DB = dark[q + 1], z = pos.array, N = nor.array, ho = o.hollow, sw = o.sway * 0.03;
        for (let j = 0, i = 0; j < rows; j++) for (let c = 0; c < cols; c++, i++) { let v = rest[i] * (1 - calm[i] * P1) + (A[i] + (B[i] - A[i]) * g) * P1; if (ho > 0) v = Math.max(-0.03, v - pit[i] * ho); if (sw) v += sw * low[j] * Math.sin(o.t * 6.5 + X[c] * 3); z[i * 3 + 2] = v; const d = 1 - P1 * (DA[i] + (DB[i] - DA[i]) * g), k3 = i * 3; col[k3] = d; col[k3 + 1] = d * (0.97 + 0.03 * d); col[k3 + 2] = d * (0.94 + 0.06 * d); }
        for (let j = 0, i = 0; j < rows; j++) { const j0 = j ? j - 1 : 0, j1 = j < ny ? j + 1 : ny, iy = 1 / (Y[j1] - Y[j0]); for (let c = 0; c < cols; c++, i++) { const c0 = c ? c - 1 : 0, c1 = c < nx ? c + 1 : nx, gx = (z[(j * cols + c1) * 3 + 2] - z[(j * cols + c0) * 3 + 2]) / (X[c1] - X[c0]), gy = (z[(j1 * cols + c) * 3 + 2] - z[(j0 * cols + c) * 3 + 2]) * iy, l = 1 / Math.sqrt(1 + gx * gx + gy * gy); N[i * 3] = -gx * l; N[i * 3 + 1] = -gy * l; N[i * 3 + 2] = l; } }
        pos.needsUpdate = geo.attributes.color.needsUpdate = nor.needsUpdate = true; }, dispose() { drop(mesh); geo.dispose(); } };
      o.update(); return o; },

    // The black phone. A dead screen is a mirror: real glass in his hand, and the hand turns it so that `target()` is in it,
    // wherever he stands. Uses ENGINE's own handMirror when there is one.
    blackPhone(target) {
      const phone = ctx.hands?.phone, ph = phone?.o ?? phone?.mesh, M = ctx.engine?.internals?.mirrors; if (!ph?.parent || !M?.plane || ctx.flags.sim) return null;
      const W2 = 0.0695, H2 = 0.1475; M.plane('hand', 'hand', new THREE.Vector3(), new THREE.Vector3(0, 0, 1), [W2, H2], 'kitchen'); const e = M.map.get('hand'), g = e.mesh, u = g.material.uniforms; u.uOld.value = 0;
      if (ctx.hands?.body?.root) e.hide.add(ctx.hands.body.root);                                  // his own dark head would stand exactly before her
      g.material.fragmentShader = g.material.fragmentShader.replace('o=vec4(encHdr(c),1.);', 'c=c*vec3(.42,.445,.49)+vec3(.0006,.0007,.0009)/max(uExposure,1e-3); o=vec4(encHdr(c),1.);'); g.material.needsUpdate = true;
      ph.add(g); g.position.set(0, 0, 0.0047); g.rotation.set(0, 0, 0); g.layers.set(1); g.renderOrder = 12; g.visible = false;
      // the whole left hand moves, the phone stays in its fingers: their common group is turned so that the glass shows her
      let arm = ph; while (arm && arm.name !== 'left') arm = arm.parent; arm ??= ph.parent; const p0 = arm.position.clone(), q0 = arm.quaternion.clone(), one = new THREE.Vector3(1, 1, 1);
      const rest = new THREE.Matrix4(), want = new THREE.Matrix4(), root = new THREE.Matrix4(), pr = new THREE.Vector3(), qr = new THREE.Quaternion(), sr = new THREE.Vector3(), at = new THREE.Vector3(), eye = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), n = new THREE.Vector3(), up = new THREE.Vector3(), q = new THREE.Quaternion(), rq = new THREE.Quaternion(), inv = new THREE.Matrix4(); let kk = 0;
      const back = () => { arm.position.copy(p0); arm.quaternion.copy(q0); };
      return { k: 1, close: 0, show(v) { g.visible = v; }, update(dt) { kk += (this.k - kk) * Math.min(1, dt * 4.5); back(); arm.parent.updateWorldMatrix(true, false); root.copy(arm.parent.matrixWorld); rest.identity(); for (let o = ph; o && o !== arm; o = o.parent) { o.updateMatrix(); rest.premultiply(o.matrix); }
          rest.decompose(pr, qr, sr); at.copy(pr).add(n.set(-0.012, 0.03, 0.022)); eye.copy(k.eye()); b.copy(at).applyMatrix4(root); if (this.close > 0) { const d = b.distanceTo(eye) * (1 - this.close); ctx.camera.getWorldDirection(n); b.sub(eye).normalize().lerp(n, 0.55).normalize().multiplyScalar(d).add(eye); at.copy(b).applyMatrix4(inv.copy(root).invert()); } a.copy(eye).sub(b).normalize(); n.copy(target()).sub(b).normalize().add(a).normalize(); up.set(0, 1, 0).transformDirection(root);
          const x = up.clone().cross(n).normalize(), y = n.clone().cross(x); want.makeBasis(x, y, n); q.setFromRotationMatrix(want).premultiply(rq.setFromRotationMatrix(want.extractRotation(root)).invert());      // from the world into the hand's own space
          pr.lerp(at, kk); qr.slerp(q, kk); want.compose(pr, qr, sr).multiply(rest.invert()); want.decompose(arm.position, arm.quaternion, one); },
        dispose() { back(); g.removeFromParent(); M.map.delete('hand'); g.geometry.dispose(); g.material.dispose(); } }; },

    // The sheet over his own head, 13 cm from the eye. All light comes from behind it: a bulb that swings, she in front of the bulb,
    // then her hand. The light is a small picture worked out every frame (224 x 146) and shown as own light, divided by the camera's
    // exposure, so it is equally bright everywhere. A second skin of threads lies on top.
    // fall 0..1 comes down, suck -0.5..1 his breath pulls the folds, head 0..1 she comes nearer, hand 0..1 presses in, off 0..1 torn away
    over() {
      const { W, H, NX, NY } = SHEET, gx = 80, gy = 52, geo = new THREE.PlaneGeometry(W, H, gx, gy), L = overLight(), px = new Uint8Array(NX * NY * 4).fill(255), tex = new THREE.DataTexture(px, NX, NY);
      tex.colorSpace = THREE.SRGBColorSpace; tex.magFilter = tex.minFilter = THREE.LinearFilter; const mat = new THREE.MeshStandardMaterial({ color: 0x050505, roughness: 1, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: tex });
      const mesh = new THREE.Mesh(geo, mat), skin = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x000000, map: threads(), transparent: true, depthWrite: false, toneMapped: false })), rig = new THREE.Group(); rig.name = 'fx_over'; skin.position.z = 0.0008; mesh.frustumCulled = skin.frustumCulled = false; mesh.renderOrder = 5; skin.renderOrder = 6; rig.add(mesh, skin); add(rig, { shadow: false });
      const pos = geo.attributes.position, base = Float32Array.from(pos.array), n = pos.count, near = new Int32Array(n); for (let i = 0; i < n; i++) near[i] = Math.min(NY - 1, Math.round((base[i * 3 + 1] / H + 0.5) * (NY - 1))) * NX + Math.min(NX - 1, Math.round((base[i * 3] / W + 0.5) * (NX - 1)));
      const o = { rig, fall: 0, suck: 0, head: 0, hand: 0, off: 0, breath2: 0, t: 0, side: 1, update() { const c = ctx.camera; rig.position.copy(c.position); rig.quaternion.copy(c.quaternion); if (ctx.flags.sim || (o.fall <= 0 && o.warm)) return; o.warm = true;   // waiting above his head: drawn, so that its shaders are ready, but not worked out
        const fall = (1 - smooth(o.fall)) * 0.42 + o.off * 0.6, su = o.suck, ha = smooth(o.hand), he = clamp(o.head), pa = pos.array;
        for (let i = 0; i < n; i++) { const x = base[i * 3], y0 = base[i * 3 + 1], q = near[i]; let z = -0.135 + 0.045 * (x / 0.3) ** 2 + 0.02 * (y0 / 0.23) ** 2 + 0.011 * L.fold[q] + 0.004 * Math.sin(x * 17 - y0 * 55 + o.t) + 0.05 * su * L.mouth[q] + 0.008 * Math.max(0, su) * L.pull[q]; z += ha * 0.052 * smooth(clamp((0.03 - L.hand[q]) / 0.036)); z += 0.012 * o.breath2 * he * L.mouth[q]; pa[i * 3] = x; pa[i * 3 + 1] = y0 + fall; pa[i * 3 + 2] = Math.min(-0.056, z); }
        // she: far = small and soft, near = large and sharp
        const E = 1 / Math.max(1e-4, ctx.engine?.exposure?.value ?? 1), sw = o.t * 2.3, bx = 0.055 * o.side + 0.05 * Math.sin(sw), by = 0.045 + 0.012 * Math.cos(sw * 2), sc = 0.5 + 0.95 * he * he, inv = 1 / sc, soft = 0.42 - 0.3 * he, cx = -0.02 - 0.05 * he * he + 0.35 * (0.02 - bx) * (1 - he), cy = -0.03 * (1 - he) + 0.006, dark = 0.95 * smooth(clamp(he * 3)), tl = 0.3 * he * he, tc = Math.cos(tl), ts = Math.sin(tl), W2 = (a) => 0.028 * Math.sin(a * 5 + 1.3) + 0.014 * Math.sin(a * 13 + 0.4); mat.emissiveIntensity = 0.62 * E;
        for (let j = 0, q = 0; j < NY; j++) { const y = (j / (NY - 1) - 0.5) * H, dy = y - by, hy = (y - cy) * inv; for (let i = 0; i < NX; i++, q++) { const x = (i / (NX - 1) - 0.5) * W, dx = x - bx;
          let v = 0.1 + 0.9 / (1 + (dx * dx + dy * dy) * 190); v *= 1 - 0.5 * L.fold[q] - 0.55 * Math.max(0, su) * L.pull[q];
          if (dark > 0) { const x1 = (x - cx) * inv, hx = x1 * tc + (hy + 0.06) * ts, y1 = (hy + 0.06) * tc - x1 * ts - 0.06, u = y1 - 0.012, wide = 0.05 - 0.017 * smooth(clamp(-u / 0.07)); let a = 1 - Math.sqrt((hx / wide) ** 2 + (u / 0.068) ** 2); if (u > -0.02 && a > -0.5 && a < 0.4) a += W2(Math.atan2(u, hx)); const neck = Math.min(1 - Math.abs(hx + 0.003) / (0.022 + 0.35 * Math.max(0, -0.052 - y1)), -y1 / 0.03), sh = (-0.066 - 0.42 * Math.abs(x1) - 1.6 * x1 * x1 - hy) / 0.05; const d = Math.max(a, neck, sh); v *= 1 - dark * smooth(clamp(d / soft + 0.5)); }
          if (ha > 0) { const s = L.hand[q], in1 = smooth(clamp((0.0075 + 0.004 * (1 - ha) - s) / (0.012 + 0.012 * (1 - ha)))), rim = Math.exp(-(((s - 0.011) / 0.007) ** 2)); v = v * (1 - 0.97 * ha * in1) * (1 + ha * rim * (0.12 + 0.45 * Math.abs(L.ray[q])) * (1 - in1)); }
          v = clamp(v); const g = 255 * Math.sqrt(v), k4 = q * 4; px[k4] = g; px[k4 + 1] = g * (0.8 + 0.1 * v); px[k4 + 2] = g * (0.56 + 0.2 * v); } }
        tex.needsUpdate = true; pos.needsUpdate = true; }, dispose() { drop(rig); geo.dispose(); tex.dispose(); } }; o.update(); return o; },

    // the penny somebody put behind the old fuse. It lies where it stopped until the night is reset
    penny(at) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0125, 0.0125, 0.0021, 28), new THREE.MeshStandardMaterial({ color: 0xe08a50, roughness: 0.42, metalness: 0.25 })); m.name = 'penny_fuse'; m.position.copy(at); add(m, { contact: true }); return { mesh: m, dispose() { drop(m); } }; },

    // soft shadow of a person on a wall: a picture made of numbers. list = [{x, top, w}]
    shadow(at, normal, w, h, list) {
      const N = 96, M = 128, data = new Uint8Array(N * M * 4); const person = (px, py, p) => { const x = (px - p.x) / p.w, y = (p.top - py) / p.w; const head = Math.hypot(x / 0.3, (y - 0.38) / 0.4), body = y > 0.62 ? Math.abs(x) / (0.34 + 0.55 * smooth((y - 0.62) / 0.6)) : 9; return smooth(clamp((1.12 - Math.min(head, body)) / 0.24)); };
      for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) { const px = (i / (N - 1) - 0.5) * w, py = (j / (M - 1)) * h; let a = 0; for (const p of list) a = Math.max(a, person(px, py, p) * (p.k ?? 1)); const e = clamp(Math.min(i, N - 1 - i) / 6) * clamp((M - 1 - j) / 6); data[(j * N + i) * 4 + 3] = Math.round(235 * a * e); }
      const tex = new THREE.DataTexture(data, N, M); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true; const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0, color: 0x000000, toneMapped: false })); mesh.name = 'fx_shadow'; mesh.position.copy(at).addScaledVector(normal, 0.012); mesh.position.y += h / 2; mesh.rotation.y = Math.atan2(normal.x, normal.z); mesh.renderOrder = 3; ctx.scene?.add?.(mesh);
      return { mesh, set(v) { mesh.material.opacity = v; mesh.visible = v > 0.003; }, dispose() { mesh.removeFromParent(); tex.dispose(); } }; },

    // two dark feet standing right behind a closed door, seen only through the gap
    gapFeet(doorId) { const d = ctx.world?.doors?.get?.(doorId); if (!d) return { move() {}, dispose() {} }; const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: 0x000000 }); const ax = d.plan.axis === 'x'; for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.BoxGeometry(ax ? 0.24 : 0.085, 0.07, ax ? 0.085 : 0.24), mat); f.position.set(ax ? 0 : s * 0.085, 0.035, ax ? s * 0.085 : 0); g.add(f); }
      g.position.set(d.cx + d.into[0] * 0.2, d.z, -(d.cy + d.into[1] * 0.2)); g.name = 'fx_gap_feet'; ctx.scene?.add?.(g); return { group: g, move(v) { if (ax) g.position.z += v; else g.position.x += v; }, dispose() { g.removeFromParent(); } }; },

    // a second figure for things that are only true in one glass
    double() { const d = ctx.body?.double?.(); if (d) return { root: d.root, set(o) { d.set?.(o); }, play(s, o) { d.play?.(s, o); }, place(v, yaw) { d.setPosition(v); d.setDirection(yaw); }, update(dt) { d.update?.(dt); }, dispose() { d.dispose?.(); d.root.removeFromParent(); } };
      const root = new THREE.Group(), mat = cotton(), prof = [[0.27, 0], [0.25, 0.12], [0.2, 0.3], [0.21, 0.42], [0.1, 0.5], [0.095, 0.56], [0.1, 0.66], [0.07, 0.74], [0.001, 0.77]].map(([x, y]) => new THREE.Vector2(x, y)); const torso = new THREE.Mesh(new THREE.LatheGeometry(prof, 28), mat), legs = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.75, 6, 18), mat); legs.rotation.x = Math.PI / 2; legs.scale.y = 1; legs.position.set(0, 0.1, 0.45); const pivot = new THREE.Group(); pivot.add(torso); root.add(pivot, legs); root.name = 'fx_double'; add(root);
      return { root, set(o) { if (o.sit != null) pivot.rotation.x = -Math.PI / 2 * (1 - o.sit); if (o.turn != null) torso.rotation.y = o.turn; }, play() {}, place(v, yaw) { root.position.copy(v); root.rotation.y = yaw; }, update() {}, dispose() { drop(root); } }; },

    // anything simple and white that must fall past a window
    slab(at) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.05, 0.42), new THREE.MeshStandardMaterial({ color: 0xdfe9ee, roughness: 0.25 })); m.position.copy(at); m.name = 'fx_slab'; add(m); return { mesh: m, dispose() { drop(m); } }; },
  };
  return fx;
}
