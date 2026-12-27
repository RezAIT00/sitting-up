// Things the scenes need for one moment: a light where a lamp hangs, her uncovered face in one glass, a sheet that sinks together
// on an empty chair, a sheet in his own hands with a wet hand on it, wet feet on concrete. Pure three.js, no DOM.
import * as THREE from 'three';
import { clamp, smooth, lerp, DEG } from './kit.js';
import { handShape } from './fx.js';
import { fallenSheet } from '../nana/fallen.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const hash = (i, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = smooth(x - i), g = smooth(y - j), h = (a, b) => hash(a * 57 + b, 3); return lerp(lerp(h(i, j), h(i + 1, j), f), lerp(h(i, j + 1), h(i + 1, j + 1), f), g); };

// the wet hand on the held sheet, as numbers: worked out once while the page loads, never in the frame in which the sheet falls
let HELD = null; function heldSkin(shape) { if (HELD) return HELD; const W = 0.7, H = 0.56, T = 512, px = new Uint8Array(T * T * 4), rp = new Uint8Array(T * T * 4), wet = new Float32Array(T * T);
  for (let j = 0, q = 0; j < T; j++) for (let i = 0; i < T; i++, q++) { const x = (i / T - 0.5) * W, y = (j / T - 0.6) * H, edge = 0.007 * (noise(i * 0.05, j * 0.05) - 0.5) + 0.003 * (noise(i * 0.17, j * 0.17) - 0.5), dd = shape(x * 0.92, y * 0.92) + edge; let w = smooth(clamp((0.004 - dd) / 0.007));
    for (let f = 0; f < 5; f++) { const fx = [-0.022, -0.012, 0.011, 0.02, 0.002][f], len = [0.055, 0.13, 0.07, 0.115, 0.18][f], y0 = [-0.036, -0.044, -0.045, -0.038, -0.046][f], u = clamp((y0 - y) / len), wob = 0.003 * Math.sin(y * 60 + f * 2); if (y < y0 && u < 1) w = Math.max(w, smooth(clamp((0.0042 * (1 - 0.55 * u) + 0.0026 * Math.exp(-(((y - y0 + len - 0.007) / 0.0045) ** 2)) - 0.007 * clamp((0.006 - y + y0 - len) / 0.006) ** 2 - Math.abs(x - fx - wob)) / 0.003)) * 0.9); }      // it runs down from the ball of the hand
    wet[q] = w; const halo = smooth(clamp((0.03 - dd) / 0.03)) * 0.22, yarn = 0.94 + 0.06 * hash(i * 3 + (j >> 1), 1) * hash(j * 5 + (i >> 1), 2), c = yarn * (1 - 0.13 * noise(i * 0.013, j * 0.013)) * (1 - halo * 0.35) * (1 - 0.62 * w); px[q * 4] = 236 * c; px[q * 4 + 1] = 231 * c * (1 - 0.015 * w); px[q * 4 + 2] = 220 * c * (1 - 0.05 * w); px[q * 4 + 3] = 255; }
  for (let q = 0; q < T * T; q++) { rp[q * 4 + 1] = 245 - 185 * wet[q]; rp[q * 4 + 3] = 255; } return (HELD = { px, rp }); }

export function makeProps(ctx, k) {
  const sim = !!ctx.flags.sim, add = (o, opt = {}) => { ctx.scene?.add?.(o); if (!sim) ctx.engine?.addDynamic?.(o, { shadow: opt.shadow ?? true, probe: true, contact: opt.contact ?? false }); return o; };
  const drop = (o) => { ctx.engine?.removeDynamic?.(o); o.removeFromParent(); o.traverse?.((m) => { m.geometry?.dispose?.(); }); };
  if (!sim) heldSkin(handShape);
  let linen = null; const cotton = () => { if (linen) return linen; linen = new THREE.MeshStandardMaterial({ color: 0xe9e4da, roughness: 0.95, side: THREE.DoubleSide }); linen.userData.translucency = 0.22; linen.name = 'fx_linen';
    if (!sim) for (const [f, slot, srgb] of [['cotton.webp', 'map', true], ['cotton-n.webp', 'normalMap', false]]) ctx.engine?.texture?.('assets/nana/' + f, { srgb }).then((t) => { const q = t.clone(); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(1, 1); q.needsUpdate = true; linen[slot] = q; linen.needsUpdate = true; }).catch(() => {});
    return linen; };

  const props = {
    // The renderer has one hard light with shadows: his flashlight. For a few seconds it hangs somewhere else: in the lamp behind her
    // (rim on the sheet, her shadow on his wall), or low beside the mirror. level 1 = the flashlight's full strength.
    lamp(at, to, level = 0.3) {
      const hands = ctx.hands, was = hands?.torchPose ?? null, pl = ctx.player, node = new THREE.Object3D(), m = new THREE.Matrix4(), up = V(0, 1, 0), h = { at: at.clone(), to: to.clone(), level, sway: 0, t: 0 }; node.name = 'fx_lamp'; ctx.scene?.add?.(node); let on = true;
      const f = (dt) => { h.t += dt; const s = h.sway; node.position.copy(h.at).add(V(0.16 * s * Math.sin(h.t * 3.1), 0, 0.11 * s * Math.sin(h.t * 2.7 + 1))); m.lookAt(node.position, h.to, up); node.quaternion.setFromRotationMatrix(m); node.updateMatrixWorld(true); pl.torchLevel = Math.max(0, h.level); if (hands) hands.torchPose = node; };
      const stop = k.every(f); f(0); h.off = () => { if (!on) return; on = false; stop(); if (hands && hands.torchPose === node) hands.torchPose = was; pl.torchLevel = 0; node.removeFromParent(); if (k.lampNow === h) k.lampNow = null; }; k.lampNow = h; return h; },

    // Her face without the sheet, seen in ONE glass only. NANA's own head, a second time. wrong = the mole on the wrong side.
    portrait() {
      const cage = new THREE.Group(), h = { cage, head: null, ready: null, set: { reveal: 1, sit: 1, turn: 0 }, look: { lidL: 0.82, lidR: 0.76, jaw: 0, gaze: 1, gazeX: 0, gazeY: 0, smile: 0, coin1: false, coin2: false }, wrong: true, roll: 0, pitch: 0, yaw: 0, pos: V(),
        // the middle of her face goes to `at`, she looks along +Z turned by yaw
        place(at) { h.pos.copy(at); return h; },
        update() { const s = h.wrong ? -1 : 1; cage.scale.set(s, 1, 1); if (h.tiny) cage.scale.multiplyScalar(0.004); cage.rotation.set(h.pitch, h.yaw, h.roll, 'YXZ'); cage.position.copy(V(0, -0.772, 0.02).multiply(cage.scale).applyEuler(cage.rotation).add(h.pos)); cage.updateMatrixWorld(true); h.head?.sample?.(true, { ...h.set, phase: 0, walk: 0, stair: 0, chair: 0, reach: 0, breath: 0, lean: 0 }, h.look); },
        dispose() { ctx.engine?.removeDynamic?.(cage); cage.removeFromParent(); } };
      // NANA's bust ends under the collar bones. From its last ring the nightdress falls on to the floor, in folds, and into the dark
      const gown = (model) => { const bust = model.getObjectByName('opal_nightdress'); if (!bust) return; const p = bust.geometry.attributes.position; bust.geometry.computeBoundingBox(); const w = 123, rows = Math.round(p.count / w); if (w * rows !== p.count) return; const R = 26, pos = [], col = [], idx = [], start = (rows - 1) * w, low = V();
        for (let r = 0; r <= R; r++) for (let i = 0; i < w; i++) { low.fromBufferAttribute(p, start + i); const t = r / R, a = (i / (w - 1) - 0.5) * 2 * Math.PI, f = 1 + 0.16 * smooth(t) + t * (0.05 * Math.cos(a * 11 + 2 * t) + 0.03 * Math.cos(a * 19 - 3 * t)); pos.push(low.x * f, low.y - t * 1.12, (low.z + 0.035) * f - 0.035); const c = lerp(0.8, 0.35, t) + 0.07 * Math.cos(a * 11 + 2 * t); col.push(c, c, c); if (r < R && i < w - 1) { const k0 = r * w + i; idx.push(k0, k0 + w, k0 + 1, k0 + 1, k0 + w, k0 + w + 1); } }
        const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); geo.setIndex(idx); geo.computeVertexNormals(); bust.material.color.multiplyScalar(0.42); const m = new THREE.Mesh(geo, bust.material); m.name = 'fx_gown'; bust.parent.add(m); };
      cage.name = 'fx_portrait'; cage.visible = false; ctx.scene?.add?.(cage); if (sim) { h.ready = Promise.resolve(); return h; }
      h.ready = import('../nana/body-head.js').then((m) => m.makeHead(ctx)).then(async (q) => { cage.add(q.group); if (q.dress) await q.dress(); else gown(q.model ?? q.group); h.head = q; ctx.engine?.addDynamic?.(cage, { probe: true, shadow: false, contact: false }); h.update(); }).catch((e) => console.warn('[scares] portrait', e.message)); return h; },

    // A sheet that lay over somebody on a chair, and nobody is under it any more. A real small cloth: first it hangs over chair and body,
    // then the body is gone and it sinks, slowly, there is air under it. obj = position, yaw (rotation.y) of the chair.
    sinking(at, yaw) {
      const N = 48, S = 1.86, d = S / (N - 1), n = N * N, x = new Float32Array(n * 3), o = new Float32Array(n * 3), geo = new THREE.PlaneGeometry(S, S, N - 1, N - 1), attr = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 4, uv.getY(i) * 4);
      const mesh = new THREE.Mesh(geo, cotton()); mesh.name = 'fx_sinking'; mesh.position.copy(at); mesh.rotation.y = yaw; mesh.frustumCulled = false; mesh.visible = false;
      for (let j = 0, q = 0; j < N; j++) for (let i = 0; i < N; i++, q++) { x[q * 3] = o[q * 3] = (i / (N - 1) - 0.5) * S; x[q * 3 + 2] = o[q * 3 + 2] = (j / (N - 1) - 0.5) * S - 0.02; x[q * 3 + 1] = o[q * 3 + 1] = 1.36 + 0.004 * hash(q); }
      // chair looks along +z: seat, back; the body: head, shoulders, chest, thighs, knees, shins   [centre, half size]
      const box = [[[0, 0.44, 0], [0.236, 0.03, 0.23]], [[0, 0.62, -0.212], [0.226, 0.17, 0.03]], [[-0.02, 0.855, -0.22], [0.222, 0.07, 0.05]]], egg = [[[0, 1.2, 0.0], [0.095, 0.125, 0.11]], [[0, 0.99, -0.03], [0.215, 0.1, 0.12]], [[0, 0.76, -0.04], [0.17, 0.27, 0.13]], [[0, 0.55, 0.16], [0.2, 0.09, 0.27]], [[0, 0.3, 0.38], [0.15, 0.32, 0.08]]];
      let body = 1, steps = 0; const link = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const q = j * N + i; if (i + 1 < N) link.push(q, q + 1, d); if (j + 1 < N) link.push(q, q + N, d); if (i + 1 < N && j + 1 < N) { link.push(q, q + N + 1, d * Math.SQRT2); link.push(q + 1, q + N, d * Math.SQRT2); } if (i + 2 < N) link.push(q, q + 2, -d * 2); if (j + 2 < N) link.push(q, q + 2 * N, -d * 2); } const L = Float32Array.from(link);
      function step(dt, air) { steps++; const g = -9.8 * dt * dt, keep = Math.exp(-dt * air);
        for (let q = 0; q < n * 3; q++) { const v = (x[q] - o[q]) * keep; o[q] = x[q]; x[q] += v + (q % 3 === 1 ? g : 0); }
        for (let r = 0; r < 4; r++) { for (let e = 0; e < L.length; e += 3) { const a = L[e] * 3, b = L[e + 1] * 3, soft = L[e + 2] < 0, rest = Math.abs(L[e + 2]), dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2], len = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6; if (soft && len >= rest) continue; const c = ((len - rest) / len) * (soft ? 0.06 : 0.5); x[a] += dx * c; x[a + 1] += dy * c; x[a + 2] += dz * c; x[b] -= dx * c; x[b + 1] -= dy * c; x[b + 2] -= dz * c; } solid(r === 3); } }
      // Everything under the sheet stands on the floor as a column: up over its top (always, if it came from above) or out at its side. So nothing can be pulled through it
      function solid(last) { const stick = (q, f) => { if (last) for (let c = 0; c < 3; c++) o[q + c] = lerp(o[q + c], x[q + c], f); };
        for (let q = 0; q < n * 3; q += 3) { const X = x[q], Z = x[q + 2]; if (Math.abs(X) < 0.28 && Z > -0.3 && Z < 0.5) {
            for (const [c, h] of box) { const dx = x[q] - c[0], dz = x[q + 2] - c[2], hx = h[0] + 0.012, hz = h[2] + 0.012, up = c[1] + h[1] + 0.012 - x[q + 1]; if (up <= 0 || Math.abs(dx) >= hx || Math.abs(dz) >= hz) continue; const px = hx - Math.abs(dx), pz = hz - Math.abs(dz); if ((up <= px && up <= pz) || o[q + 1] > x[q + 1] + up - 0.03) x[q + 1] += up; else if (px <= pz) x[q] += (dx < 0 ? -1 : 1) * px; else x[q + 2] += (dz < 0 ? -1 : 1) * pz; stick(q, 0.6); }
            if (body > 0.03) for (const [c, h] of egg) { const dx = (x[q] - c[0]) / h[0], dz = (x[q + 2] - c[2]) / h[2], r2 = dx * dx + dz * dz; if (r2 >= 1) continue; const up = c[1] * lerp(0.62, 1, body) + h[1] * Math.sqrt(1 - r2) * body - x[q + 1]; if (up <= 0) continue; const r = Math.sqrt(r2) || 1e-3, out = (1 - r) * Math.min(h[0], h[2]); if (up <= out * 1.6 || o[q + 1] > x[q + 1] + up - 0.05) x[q + 1] += up; else { const u = 1 / r; x[q] = c[0] + dx * u * h[0]; x[q + 2] = c[2] + dz * u * h[2]; } stick(q, 0.45); } }
          if (x[q + 1] < 0.008) { x[q + 1] = 0.008; stick(q, 0.8); } } }
      const show = () => { for (let q = 0; q < n; q++) attr.setXYZ(q, x[q * 3], x[q * 3 + 1], x[q * 3 + 2]); attr.needsUpdate = true; geo.computeVertexNormals(); };
      if (!sim) add(mesh, { contact: true });
      return { mesh, get steps() { return steps; }, x, N,
        *settle(count = 130) { for (let i = 0; i < count; i++) { if (!sim) step(1 / 60, 2.2); yield 'frame'; } if (!sim) show(); },      // hidden, before anybody needs it
        *sink(seconds = 1.7) { mesh.visible = true; let t = 0, rest = 0; while (t < seconds) { const dt = ctx.time.dt; t += dt; rest += dt; body = clamp(1 - t / 0.75); if (!sim) { while (rest > 1 / 90) { rest -= 1 / 90; step(1 / 90, lerp(17, 6, clamp(t / seconds))); } show(); } yield 'frame'; } },
        dispose() { drop(mesh); } }; },

    // The same moment as a real simulation, made by DOWN (game/src/down/chair.js): a sitting shape without anybody in it, then it falls together.
    // Its mesh lives in the space of the chair object, so it simply takes over the chair's place in the world
    chairSheet() { const h = { mesh: null, q: null, dead: false, placed: false, ready: null, get ok() { return !!h.mesh; } };
      h.ready = sim ? Promise.resolve(h) : import('../down/chair.js').then((m) => m.load(ctx)).then((q) => { if (h.dead) return h; q.mesh.visible = false; q.sample(0); add(q.mesh, { contact: true }); h.q = q; h.mesh = q.mesh; return h; }).catch((e) => { console.warn('chair sheet:', e?.message ?? e); return h; });
      h.on = (o) => { h.placed = true; h.mesh.visible = false; h.mesh.scale.setScalar(1); o.updateWorldMatrix(true, false); o.getWorldPosition(h.mesh.position); o.getWorldQuaternion(h.mesh.quaternion); };
      h.warm = function* () { yield [() => h.ok || h.dead, 10]; if (!h.ok || h.mesh.visible) return; h.mesh.scale.setScalar(0.004); h.mesh.visible = true; for (let i = 0; i < 4; i++) yield 'frame'; if (!h.ok || h.placed) return; h.mesh.visible = false; h.mesh.scale.setScalar(1); };
      h.fall = function* (still, seconds) { h.mesh.visible = true; h.q.sample(0); yield still; let t = 0; while (t < seconds) { t += ctx.time.dt; h.q.sample(clamp(t / seconds)); yield 'frame'; } h.q.sample(1); };
      h.hide = () => { h.placed = false; if (h.mesh) { h.mesh.visible = false; h.mesh.scale.setScalar(1); h.q.sample(0); } }; return h; },

    // A sheet lets go of its line and falls into a long heap. src = the hanging mesh, it stays as it is and must be hidden
    fall(src) { const real = fallenSheet(ctx, src, add, drop); if (real) return real;      // UP's solved cloth; what follows only stands in for it
      src.updateWorldMatrix(true, false); const geo = src.geometry.clone(), mesh = new THREE.Mesh(geo, src.material); geo.applyMatrix4(src.matrixWorld); mesh.name = 'fx_fallen'; mesh.frustumCulled = false; const p = geo.attributes.position, n = p.count, a = Float32Array.from(p.array), pile = new Float32Array(n), dx = new Float32Array(n), dz = new Float32Array(n), late = new Float32Array(n); let mid = 0, zm = 0, top = -99, low = 99; for (let i = 0; i < n; i++) { mid += a[i * 3] / n; zm += a[i * 3 + 2] / n; top = Math.max(top, a[i * 3 + 1]); low = Math.min(low, a[i * 3 + 1]); } const floor = ctx.world?.floorY?.(V(mid, low + 0.1, a[2])) ?? low - 0.25;
      for (let i = 0; i < n; i++) { const z = a[i * 3 + 2], u = (a[i * 3 + 1] - low) / (top - low), w = noise(z * 1.7 + 9, 2), ph = u * 15 + 5 * noise(z * 0.9, 1) + 1.6 * noise(z * 2.1, u * 2), wide = 0.13 + 0.13 * noise(z * 1.4, 7 + u * 1.5), slack = noise(z * 3.1, u * 3 + 4); dx[i] = Math.sin(ph) * wide + (w - 0.5) * 0.3 + (noise(z * 5, u * 4) - 0.5) * 0.06; dz[i] = (noise(z * 1.6 + 5, u * 2.2) - 0.5) * 0.26 - (z - zm) * 0.16; pile[i] = floor + 0.01 + (0.1 * u + 0.035 * (1 + Math.cos(ph * 2)) * (0.3 + u)) * (0.55 + 0.7 * slack) + 0.03 * noise(z * 6 + 3, u * 4); late[i] = 0.09 * noise(z * 1.3, 8) * u; }     // long soft loops one on the other, no small noise: that made paper points of it
      add(mesh, { contact: true });
      return { mesh, *run() { let t = 0; while (t < 1.1) { t += ctx.time.dt; if (!sim) { for (let i = 0; i < n; i++) { const s = Math.max(0, t - late[i]), y = a[i * 3 + 1] - 3.7 * s * s, down = clamp((pile[i] - y) / 0.55), q = smooth(down); p.setXYZ(i, a[i * 3] + dx[i] * q + 0.03 * Math.sin(y * 9 + t * 7) * (1 - q) * Math.min(1, t * 4), Math.max(y, lerp(floor + 0.012, pile[i], q)), a[i * 3 + 2] + dz[i] * q); } p.needsUpdate = true; geo.computeVertexNormals(); } yield 'frame'; } }, dispose() { drop(mesh); } }; },

    // The sheet he tore off his head, in his own two hands. In the middle of it: a wet hand, not his.
    held(shape) {
      const W = 0.7, H = 0.56, NX = 84, NY = 66, geo = new THREE.PlaneGeometry(W, H, NX, NY), rig = new THREE.Group(), T = 512, { px, rp } = sim ? { px: new Uint8Array(T * T * 4), rp: new Uint8Array(T * T * 4) } : heldSkin(shape);
      const map = new THREE.DataTexture(px, T, T); map.colorSpace = THREE.SRGBColorSpace; map.magFilter = THREE.LinearFilter; map.minFilter = THREE.LinearMipmapLinearFilter; map.generateMipmaps = true; map.anisotropy = 8; map.needsUpdate = true; const rough = new THREE.DataTexture(rp, T, T); rough.magFilter = THREE.LinearFilter; rough.minFilter = THREE.LinearMipmapLinearFilter; rough.generateMipmaps = true; rough.needsUpdate = true;
      const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, map, roughnessMap: rough, roughness: 1, metalness: 0, side: THREE.DoubleSide }); mat.userData.translucency = 0.3; mat.name = 'fx_held'; const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; rig.name = 'fx_held'; rig.visible = false; rig.add(mesh); if (!sim) add(rig, { shadow: false });
      const pos = geo.attributes.position, base = Float32Array.from(pos.array), v = V(), q0 = new THREE.Quaternion(), e = new THREE.Euler();
      const h = { rig, up: 0, t: 0, drop: 0, update(dt) { h.t += dt; const c = ctx.camera; if (!q0.lengthSq() || h.t <= dt) q0.copy(c.quaternion); q0.slerp(c.quaternion, 1 - Math.exp(-dt * 9)); const a = smooth(h.up);
          // gathered in two fists, everything between them hangs in folds that run to the fists
          for (let i = 0; i < pos.count; i++) { const x = base[i * 3], y = base[i * 3 + 1], t = clamp((H / 2 - y) / H), l = Math.hypot(x + 0.2, H / 2 - y), r = Math.hypot(x - 0.2, H / 2 - y), fold = 0.016 * Math.sin(Math.atan2(x + 0.2, H / 2 - y + 0.03) * 13) * Math.exp(-l / 0.17) + 0.016 * Math.sin(Math.atan2(x - 0.2, H / 2 - y + 0.03) * 13 + 1) * Math.exp(-r / 0.17), wave = 0.012 * Math.sin(x * 31 + 1.4 * Math.sin(y * 9) + h.t * 0.8) * t + 0.005 * Math.sin(x * 73 - y * 12 + 2); const sag = -0.055 * (1 - (x / 0.2) ** 2) * Math.exp(-t * 3.2) * (Math.abs(x) < 0.2 ? 1 : 0) - (Math.abs(x) > 0.2 ? 0.5 * (Math.abs(x) - 0.2) : 0); pos.setXYZ(i, x * (1 - 0.1 * (1 - t)), y + sag, fold + wave + 0.05 * t * t + 0.004 * Math.sin(h.t * 2.1 + x * 8)); }
          pos.needsUpdate = true; geo.computeVertexNormals(); v.set(0.01, lerp(-0.62, -0.205, a) - 0.7 * h.drop * h.drop, -0.43 - 0.08 * h.drop).applyQuaternion(q0); rig.position.copy(c.position).add(v); e.set(-0.42 * a - 0.5 * h.drop, 0.05, 0.03 * Math.sin(h.t * 1.3)); rig.quaternion.copy(q0).multiply(new THREE.Quaternion().setFromEuler(e)); }, dispose() { drop(rig); map.dispose(); rough.dispose(); } };
      return h; },

    // wet bare feet, a pair, on the floor. They dry within a minute
    wetFeet(list) {
      const S = 128, d = new Uint8Array(S * S * 4), blob = (x, y, a, b, r1, r2, t = 0) => { const c = Math.cos(t), s = Math.sin(t), u = (x - a) * c + (y - b) * s, w = (y - b) * c - (x - a) * s; return 1 - Math.hypot(u / r1, w / r2); };
      if (!sim) for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { const x = (i / S - 0.5) * 0.14, y = (j / S - 0.5) * 0.28; let sum = 0; const add2 = (m, k2 = 7) => { sum += Math.exp(k2 * m); }; add2(blob(x, y, 0.004, -0.082, 0.032, 0.04)); add2(blob(x, y, -0.002, 0.048, 0.044, 0.042, 0.2)); add2(blob(x, y, 0.012, -0.018, 0.03, 0.075)); for (let q = 0; q < 5; q++) add2(blob(x, y, -0.029 + q * 0.016, 0.094 - q * q * 0.0021 - q * 0.002, 0.0115 - q * 0.0009, 0.0155 - q * 0.001) - 0.1); const m = Math.log(sum) / 7; d[(j * S + i) * 4 + 3] = 190 * smooth(clamp((m + 0.1 + 0.3 * (noise(i * 0.12, j * 0.12) - 0.5) + 0.1 * (noise(i * 0.4, j * 0.4) - 0.5)) / 0.42)); }
      const tex = new THREE.DataTexture(d, S, S); tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true; tex.needsUpdate = true; const g = new THREE.Group(), mat = new THREE.MeshStandardMaterial({ color: 0x16110c, map: null, transparent: true, depthWrite: false, roughness: 0.12, opacity: 1 }); mat.map = tex; mat.name = 'fx_wetfoot'; g.name = 'fx_wetfeet'; g.visible = false;
      for (const f of list) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.28), mat); m.rotation.set(-Math.PI / 2, 0, f.yaw - Math.PI, 'YXZ'); m.scale.x = f.side; m.position.copy(f.at).y += 0.0035; m.renderOrder = 2; g.add(m); } if (!sim) add(g, { shadow: false }); return { group: g, mat, dispose() { drop(g); tex.dispose(); } }; },
  };
  return props;
}
