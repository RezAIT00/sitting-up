// The flashlight: one shadow picture (sharp), one small picture of what it lights (for the bounce), a real torch pattern.
// It shines along its pose's own -Z, like a camera.
import * as THREE from 'three';
const N = 2048, M = 128, HALF = Math.tan(THREE.MathUtils.degToRad(45)), NEAR = 0.06, FAR = 14;

// brightness over the angle (t = tangent): hot spot, corona, and a weak wide spill that runs out at 45 degrees. It only ever falls: every place where it rose again showed as a drawn ring
const G = (x, m, s) => Math.exp(-(((x - m) / s) ** 2)), beam = (t) => (0.86 * G(t, 0, 0.0974) + 0.30 * G(t, 0, 0.234) + 0.10 * G(t, 0, 0.377) + 0.016 * G(t, 0, 0.75) + 0.012 * G(t, 0.185, 0.04)) * (1 - THREE.MathUtils.smoothstep(t, 0.7, 0.99));
function cookie() {
  const S = 512, d = new Uint16Array(S * S), h = THREE.DataUtils.toHalfFloat; let k = 91; const rnd = () => (k = (k * 16807) % 2147483647) / 2147483647, spots = Array.from({ length: 26 }, () => { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * 0.42, s = 0.03 + 0.10 * rnd() ** 2; return [Math.cos(a) * r, Math.sin(a) * r, 1 / (s * s), (0.02 + 0.09 * rnd()) * (rnd() < 0.8 ? 1 : -0.5)]; });      // old dirt on the lens: far out of focus, only soft patches
  const dirt = (u, v) => { let t = 1; for (const [x, y, q, a] of spots) t *= 1 - a * Math.exp(-((u - x) ** 2 + (v - y) ** 2) * q); return t; };
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const u = (x + 0.5) / S * 2 - 1, v = (y + 0.5) / S * 2 - 1, a = Math.atan2(v, u), q = Math.hypot(u, v), wob = 1 + (0.012 * Math.sin(a * 3 + 1) + 0.008 * Math.sin(a * 7 + 2)) * G(q, 0, 0.5), r = Math.hypot(u * 1.012 + 0.004, v) * wob;      // a little out of round, like a real reflector
    d[y * S + x] = h(Math.max(0, beam(r * HALF) * (1 + 0.05 * Math.sin(a * 2 + 0.6) * G(r, 0.2, 0.13)) * dirt(u, v)));
  }
  const t = new THREE.DataTexture(d, S, S, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

export class Torch {
  constructor(renderer, shared) {
    this.renderer = renderer; this.on = false; this.intensity = 1; this.pose = null; this.power = 11; this.color = new THREE.Color(1, 0.93, 0.80); this.cam = new THREE.PerspectiveCamera(90, 1, NEAR, FAR); this.cam.layers.set(0);
    this.shadow = new THREE.WebGLRenderTarget(N, N, { format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    const dt = this.shadow.depthTexture = new THREE.DepthTexture(N, N, THREE.UnsignedIntType); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter;
    this.rsm = new THREE.WebGLRenderTarget(M, M, { count: 2, type: THREE.HalfFloatType }); const [a, b] = this.rsm.textures; a.generateMipmaps = true; a.minFilter = THREE.LinearMipmapLinearFilter; a.magFilter = THREE.LinearFilter; b.minFilter = b.magFilter = THREE.NearestFilter; b.generateMipmaps = false;
    Object.assign(shared, { uTP: { value: new THREE.Vector3() }, uTC: { value: new THREE.Vector3() }, uTX: { value: new THREE.Vector3(1, 0, 0) }, uTY: { value: new THREE.Vector3(0, 1, 0) }, uTD: { value: new THREE.Vector3(0, 0, -1) }, uTK: { value: new THREE.Vector4(NEAR, NEAR, 1, FAR) }, tTS: { value: dt }, tCookie: { value: cookie() }, tRsmA: { value: a }, tRsmN: { value: b } });
    this.u = shared; this.k = 0; this.seenAt = 9; this.near = 9; this.far = 2.5; this.f = 0; this.dim = 1; this.open = 1; this.begin = NEAR; this.close = NEAR; this.free = false; this.t = { lens: new THREE.Vector3(), goal: new THREE.Vector3(), eye: new THREE.Vector3(), dir: new THREE.Vector3(), m: new THREE.Matrix4(), q: new THREE.Quaternion(), up: new THREE.Vector3() }; for (const t of [this.shadow, this.rsm]) { renderer.initRenderTarget(t); renderer.setRenderTarget(t); renderer.clear(); } renderer.setRenderTarget(null);
  }
  // strength right now, smoothed over about 40 ms like a real switch
  update(dt, camera) {
    const want = this.on ? this.intensity : 0; this.k = dt > 0 ? this.k + (want - this.k) * (1 - Math.exp(-dt * 45)) : want; if (this.k < 0.002 && !want) this.k = 0;
    const c = this.cam; c.position.setFromMatrixPosition((this.pose ?? camera).matrixWorld); c.quaternion.setFromRotationMatrix(this.t.m.extractRotation((this.pose ?? camera).matrixWorld));
    if (!this.pose) { c.translateX(0.16); c.translateY(-0.2); c.translateZ(-0.1); c.rotateY(0.05); c.rotateX(0.055); }
    this.aim(dt, camera); c.updateMatrixWorld(); const e = c.matrixWorld.elements, u = this.u; u.uTP.value.copy(c.position); u.uTX.value.set(e[0], e[1], e[2]); u.uTY.value.set(e[4], e[5], e[6]); u.uTD.value.set(-e[8], -e[9], -e[10]);
    if (c.near !== this.close) { c.near = this.close; c.updateProjectionMatrix(); } u.uTK.value.x = c.near; u.uTK.value.y = this.free ? -this.begin : this.begin; u.uTK.value.z = this.open; const s = this.k * this.power * this.dim; u.uTC.value.set(this.color.r * s, this.color.g * s, this.color.b * s); return this.k > 0;
  }
  // Something near in the middle of the view: he turns the lamp onto it (fully from 1.5 m inwards), as everybody does without thinking, and so close the beam is wider and
  // no longer blinding. seenAt: how far away the middle of the view is (post.js reads it back from the card)
  aim(dt, camera) {
    const { eye, dir, m, q, up } = this.t, c = this.cam, D = this.k > 0 ? this.seenAt : 9, a = dt > 0 ? 1 - Math.exp(-dt * 9) : 1; this.near += (Math.min(D, 3) - this.near) * a; if (this.near > 3) this.near = 3;
    eye.setFromMatrixPosition(camera.matrixWorld); const n = Math.max(this.near, 0.16), hand = !this.free && c.position.distanceTo(eye) < 0.75, f = this.f = hand && this.pose?.name !== 'fx_lamp' ? 1 - THREE.MathUtils.smoothstep(n, 1.5, 2.8) : 0; this.open = 1 + (hand ? 1.3 * (1 - THREE.MathUtils.smoothstep(n, 0.5, 1.6)) : 0);
    // light grows with 1/d2, a pupil and a camera take most of that back: from 2.5 m inwards the lamp gets weaker, cloth and paper keep their folds and their writing
    this.far += (Math.min(Math.max(this.near, 0.2), 2.5) - this.far) * (dt > 0 ? 1 - Math.exp(-dt * 5) : 1); this.dim = hand ? (this.far / 2.5) ** 1.25 : 1; this.begin = this.close = NEAR; if (f <= 0) return;      // fx_lamp: SCARES has hung the light somewhere and aims it
    const e = camera.matrixWorld.elements; dir.set(-e[8], -e[9], -e[10]);
    // The stretched out hand holds the lamp half a metre before his eyes, that would be a hand's breadth from her chest: only a grazing patch with hard edges. Everybody pulls the lamp back then.
    // The light does that alone: it starts further back (never behind his eyes) but only shines from the glass on, so hand and lamp stay dark
    const lens = this.t.lens.copy(c.position), zl = Math.max(lens.sub(eye).dot(dir), 0), b = Math.min(Math.max(0.8 - (n - zl), 0), zl); lens.copy(c.position); c.position.addScaledVector(dir, -b); dir.multiplyScalar(n).add(eye); this.t.goal.copy(dir); up.set(0, 1, 0).applyQuaternion(c.quaternion); m.lookAt(c.position, dir, up); q.setFromRotationMatrix(m); const w = c.quaternion.angleTo(q); if (w > 1e-4) c.quaternion.slerp(q, 0.95 * f * Math.min(1, 1 / w));      // the last 5 % stay with the hand: it is never quite still
    dir.set(0, 0, -1).applyQuaternion(c.quaternion); this.begin = Math.max(NEAR, lens.sub(c.position).dot(dir) + 0.04);
    this.close = Math.max(NEAR, Math.min(this.begin, 0.55 * up.copy(this.t.goal).distanceTo(c.position)));      // what throws shadows starts nearer than her nose, but further than a door frame beside him
  }
  render(scene, swap, solo) {
    const r = this.renderer, col = new THREE.Color(); r.getClearColor(col); const al = r.getClearAlpha(); r.setClearColor(0x000000, 0);
    swap('depth'); r.setRenderTarget(this.shadow); r.clear(); r.render(scene, this.cam);
    swap('rsm'); solo(true); r.setRenderTarget(this.rsm); r.clear(); r.render(scene, this.cam); solo(false); r.setClearColor(col, al);
  }
  // torch light on a point (irradiance / pi, facing the lamp), for isSeen
  at(p) {
    if (this.k <= 0) return 0; const u = this.u, d = p.clone().sub(u.uTP.value), z = d.dot(u.uTD.value); if (z < this.cam.near) return 0;
    const t = Math.hypot(d.dot(u.uTX.value), d.dot(u.uTY.value)) / z; if (t > 0.97) return 0; const c = beam(t / this.open);
    return this.k * this.power * this.dim * c / (d.lengthSq() + 0.02) / Math.PI;
  }
}
