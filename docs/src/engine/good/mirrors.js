// True mirrors. The house is drawn once more from behind each visible glass, only inside the glass's outline on the screen, at full screen
// sharpness, all into one picture. In a mirror you see camera layers 0 and 2 (your own body), never layer 1 (your hands close up).
import * as THREE from 'three';
import { loose, COMMON, SHARED, ENCODE, ROOMS, REFLECT } from './glsl.js';

const V = () => new THREE.Vector3(), _a = V(), _b = V(), _n = V(), _p = V();
const vert = 'out vec3 vP; out vec3 vN; out vec2 vU; out vec4 vM; uniform mat4 uTex; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=mat3(modelMatrix)*normal; vU=uv; vM=uTex*w; gl_Position=projectionMatrix*viewMatrix*w; }';
const frag = (head) => `${head}\n${COMMON}${SHARED}${ENCODE}${ROOMS}${REFLECT}
  layout(location=0) out vec4 o; in vec3 vP; in vec3 vN; in vec2 vU; in vec4 vM; uniform sampler2D tMirror; uniform float uLive, uOld, uSeed; uniform vec2 uSize; uniform vec2 uGlass;
  void main(){ vec2 m=vU*uGlass, e2=min(vU,1.-vU)*uGlass; float e=min(e2.x,e2.y);
    float n=fbm(m*5.+uSeed), n2=fbm(m*38.+uSeed*3.);                                               // silver that has gone at the rim and in spots
    float rim=smoothstep(.10*n+.004,0.,e-.02*n2), spot=smoothstep(.69,.80,n2)*smoothstep(.40,.62,n), dirt=.5+.5*fbm(m*vec2(3.,9.)+7.);
    float fox=clamp((rim*.85+spot*.7)*uOld,0.,.94);
    vec2 wob=(vec2(vnoise(m*2.3+uSeed),vnoise(m*2.3+31.+uSeed))-.5)*.0011*uOld;                      // old glass is never quite flat
    vec3 N=normalize(vN), Vw=normalize(cameraPosition-vP), c; if(dot(N,Vw)<0.) N=-N;
    if(uLive>.5){ vec2 s=vM.xy/vM.w+wob; vec3 q=textureLod(tMirror,s,0.).rgb; c=q/max(1.-max(q.r,max(q.g,q.b)),1e-3)/uExposure; }
    else { int a,b; float w; findRooms(vP+N*.1,a,b,w); c=reflBox(a,vP,reflect(-Vw,N),.03); }
    vec3 veil=vec3(.030,.027,.021)*lum(c)*dirt;
    c=c*vec3(.90,.925,.885)*(1.-fox)+fox*vec3(.075,.055,.036)*(lum(c)*.7)+veil*uOld;
    float bev=smoothstep(.0035,.0,abs(e-.022))*.35; c*=1.-bev*.5; o=vec4(encHdr(c),1.); }`;

export class Mirrors {
  constructor(renderer, plan, shared, NR) {
    this.renderer = renderer; this.shared = shared; this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = false; this.head = `#define NR ${NR}`; this.map = new Map(); this.want = {}; for (const m of plan.mirrors) this.want[m.id] = { n: new THREE.Vector3(m.normal[0], m.normal[2], -m.normal[1]).normalize(), room: m.room };
    this.far = 99; this.group = new THREE.Group(); this.group.name = 'mirrors'; this.alone = new Map();
    const stop = (vertexShader, order, colorWrite) => { const x = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader: 'layout(location=0) out vec4 o; void main(){ o=vec4(0.,0.,0.,1.); }', uniforms: { uC: { value: V() }, uN: { value: V() }, uE: { value: 0 } }, depthFunc: THREE.AlwaysDepth, side: THREE.DoubleSide, colorWrite })); x.frustumCulled = false; x.matrixAutoUpdate = false; x.renderOrder = order; x.visible = false; x.userData.engine = true; x.name = 'mask'; this.group.add(x); return x; };
    this.shut = stop('void main(){ gl_Position=vec4(position.xy,-1.,1.); }', -1e6, false);
    this.open = stop('uniform vec3 uC,uN; uniform float uE; void main(){ vec4 w=modelMatrix*vec4(position,1.); vec3 d=w.xyz-uC; d-=uN*dot(d,uN); w.xyz+=d*(uE/max(length(d),1e-4)); gl_Position=projectionMatrix*viewMatrix*w; gl_Position.z=gl_Position.w; }', -1e6 + 1, true);
    for (const m of plan.mirrors) {
      const n = new THREE.Vector3(m.normal[0], m.normal[2], -m.normal[1]).normalize(), pos = new THREE.Vector3(m.pos[0], m.pos[2] + (m.room === 'basement' || plan.rooms[m.room].z !== 0 ? plan.rooms[m.room].z : 0), -m.pos[1]);
      if (m.panels === 3) { const w = m.size[0] / 3; ['l', 'c', 'r'].forEach((s, i) => { const k = i - 1, ang = -k * 0.42, right = new THREE.Vector3(0, 1, 0).cross(n), q = n.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), ang); this.plane(`${m.id}_${s}`, m.id, pos.clone().addScaledVector(right, k * w).addScaledVector(n, Math.abs(k) * 0.07), q, [w * 0.97, m.size[1]], m.room); }); }
      else this.plane(m.id, m.id, pos, n, m.size, m.room);
    }
  }
  plane(id, set, pos, n, size, room) {
    const g = new THREE.PlaneGeometry(...size), mesh = new THREE.Mesh(g, this.material(size, id)); mesh.position.copy(pos).addScaledVector(n, 0.012); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n); if (Math.abs(n.y) < 0.01) mesh.rotation.set(0, Math.atan2(n.x, n.z), 0);
    mesh.name = `mi_${id}`; mesh.userData.engine = true; this.group.add(mesh); mesh.updateMatrixWorld(); this.map.set(id, { id, set, mesh, room, on: true, covered: 0, hide: new Set(), show: new Set(), only: null, size, standIn: true });
  }
  material(size, id) {
    let s = 0; for (const c of id) s = (s * 31 + c.charCodeAt(0)) % 97;
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: vert, fragmentShader: frag(this.head), uniforms: { ...loose(this.shared), tMirror: { value: null }, uLive: { value: 0 }, uOld: { value: 1 }, uSeed: { value: s }, uGlass: { value: new THREE.Vector2(...size) }, uTex: { value: new THREE.Matrix4() } }, side: THREE.DoubleSide }); m.userData.engine = true; m.uniformsGroups = [this.shared.block]; return m;
  }
  // the dark glass of the phone (SCARES, fx.js, blackPhone) is this shader with one line changed: built once behind the loading screen, not while she stands behind you
  phone() { const m = this.material([0.0695, 0.1475], 'hand'); m.fragmentShader = m.fragmentShader.replace('o=vec4(encHdr(c),1.);', 'c=c*vec3(.42,.445,.49)+vec3(.0006,.0007,.0009)/max(uExposure,1e-3); o=vec4(encHdr(c),1.);'); return m; }
  // a delivered room brings the real glass: the stand-in goes
  adopt(mesh) {
    const id = mesh.name.replace(/^mi_/, ''), old = this.map.get(id), g = mesh.geometry; let grey = false; for (let o = mesh; o; o = o.parent) if (/^grey_/.test(o.name)) grey = true;
    if (grey && old && !old.standIn && !old.grey) { mesh.visible = false; mesh.userData.engine = true; return; } if (old?.grey && !grey) old.mesh.visible = false; g.computeBoundingBox(); const s = g.boundingBox.getSize(V()), d = [s.x, s.y, s.z].sort((a, b) => b - a);
    if (!g.attributes.normal) g.computeVertexNormals(); mesh.material = this.material([Math.min(d[0], d[1]), d[0]], id); mesh.userData.engine = true;
    if (old?.standIn) this.group.remove(old.mesh); this.map.set(id, { id, grey, set: id.replace(/_[lcr]$/, ''), room: old?.room ?? this.want[id.replace(/_[lcr]$/, '')]?.room, on: old?.on ?? true, covered: old?.covered ?? 0, hide: old?.hide ?? new Set(), show: old?.show ?? new Set(), only: old?.only ?? null, size: d, mesh });
  }
  handle(id) {
    const all = () => [...this.map.values()].filter((m) => m.id === id || m.set === id);
    return { on: (v) => all().forEach((m) => { m.on = v; }), get covered() { return all()[0]?.covered ?? 0; }, set covered(v) { all().forEach((m) => { m.covered = v; }); }, show: (o) => all().forEach((m) => { m.show.add(o); m.hide.delete(o); }), hide: (o) => all().forEach((m) => { m.hide.add(o); m.show.delete(o); }), free: (o) => all().forEach((m) => { m.hide.delete(o); m.show.delete(o); }) /* as in the room again: show() forces a hidden thing into the glass */, only: (o) => all().forEach((m) => { m.only = o; }), get planes() { return all().map((m) => m.mesh); } };
  }
  size(w, h, samples) { this.w = w; this.h = h; this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); }
  // centre, normal and corners in world space
  frame(m) {
    const g = m.mesh.geometry; if (!m.local) { const p = g.attributes.position, n = g.attributes.normal; g.computeBoundingBox(); m.local = Array.from({ length: Math.min(p.count, 24) }, (_, i) => new THREE.Vector3().fromBufferAttribute(p, i)); m.ln = new THREE.Vector3().fromBufferAttribute(n, 0); m.lc = g.boundingBox.getCenter(V()); m.corners = m.local.map(() => V()); m.n = V(); m.c = V(); }
    m.mesh.updateWorldMatrix(true, false); const w = m.mesh.matrixWorld; m.local.forEach((v, i) => m.corners[i].copy(v).applyMatrix4(w)); m.n.copy(m.ln).transformDirection(w); m.c.copy(m.lc).applyMatrix4(w); if (m.flip === undefined) m.flip = (this.want[m.set]?.n.dot(m.n) ?? 1) < 0; if (m.flip) m.n.negate(); return m;
  }
  visible(cam, frustum) {
    const out = []; for (const m of this.map.values()) {
      m.live = false; if (!m.on || m.covered >= 0.995 || !shown(m.mesh)) continue; this.frame(m); _a.setFromMatrixPosition(cam.matrixWorld);
      if (_b.copy(_a).sub(m.c).dot(m.n) <= 0.01) continue; if (!m.corners.length) continue;
      _p.copy(m.c); const rad = Math.hypot(...m.size.slice(0, 2)) / 2; if (!frustum.intersectsSphere(ball.set(_p, rad)) || (_b.length() - rad > this.far && !m.only && !m.show.size)) continue; out.push(m);
    } return out;
  }
  render(scene, camera, list, before) {
    const r = this.renderer, c = this.cam, view = new THREE.Matrix4().copy(camera.matrixWorldInverse), pv = new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, view);
    for (const m of list) {
      // outline on the screen
      let x0 = 1, y0 = 1, x1 = -1, y1 = -1, near = false; const q = new THREE.Vector4();
      for (const p of m.corners) { q.set(p.x, p.y, p.z, 1).applyMatrix4(pv); if (q.w < 0.05) { near = true; break; } x0 = Math.min(x0, q.x / q.w); x1 = Math.max(x1, q.x / q.w); y0 = Math.min(y0, q.y / q.w); y1 = Math.max(y1, q.y / q.w); }
      if (near) { x0 = y0 = -1; x1 = y1 = 1; } x0 = Math.max(-1, x0); y0 = Math.max(-1, y0); x1 = Math.min(1, x1); y1 = Math.min(1, y1); if (x1 <= x0 || y1 <= y0) continue;
      const px0 = Math.max(0, Math.floor((-x1 * 0.5 + 0.5) * this.w) - 2), px1 = Math.min(this.w, Math.ceil((-x0 * 0.5 + 0.5) * this.w) + 2), py0 = Math.max(0, Math.floor((y0 * 0.5 + 0.5) * this.h) - 2), py1 = Math.min(this.h, Math.ceil((y1 * 0.5 + 0.5) * this.h) + 2), w = px1 - px0, h = py1 - py0; if (w < 1 || h < 1) continue;
      const tex = this.aim(camera, m.c, m.n, -0.0008, [px0, py0, w, h])   /* cut just in front of the glass: its back board can be 1 mm behind it */;
      const undo = []; const vis = (o, v) => { undo.push([o, o.visible]); o.visible = v; }; m.hide.forEach((o) => vis(o, false)); m.show.forEach((o) => vis(o, true)); vis(m.mesh, false);
      for (const [o, v] of this.alone) if (m.only === o) vis(o, v);
      const done = before?.(m, c); this.rt.viewport.set(px0, py0, w, h); this.rt.scissor.set(px0, py0, w, h); this.rt.scissorTest = true; r.setRenderTarget(this.rt);
      const k = this.open, u = k.material.uniforms, ac = r.autoClear; k.geometry = m.mesh.geometry; k.matrix.copy(m.mesh.matrixWorld); k.matrixWorld.copy(m.mesh.matrixWorld); u.uC.value.copy(m.c); u.uN.value.copy(m.n); u.uE.value = 8 * 2 * _a.setFromMatrixPosition(camera.matrixWorld).distanceTo(m.c) / camera.projectionMatrix.elements[5] / this.h;
      this.shut.visible = k.visible = true; r.autoClear = false; r.render(scene, c); r.autoClear = ac; this.shut.visible = k.visible = false; done?.();
      for (const [o, v] of undo.reverse()) o.visible = v;
      m.live = true; m.mesh.material.uniforms.uTex.value.copy(tex);
    }
    this.rt.viewport.set(0, 0, this.w, this.h); this.rt.scissorTest = false;
  }
  // Mirrored camera for the plane (centre c, normal n). The picture is flipped left-right, so a normal winding stays normal. rect = part of
  // the picture in pixels (sharp crop, tight culling). Returns the matrix world -> picture coordinate.
  aim(camera, centre, normal, slack, rect) {
    const c = this.cam, n = normal.clone(), refl = (v) => v.addScaledVector(n, -2 * v.dot(n)), el = camera.matrixWorld.elements, eye = refl(new THREE.Vector3(el[12], el[13], el[14]).sub(centre)).add(centre);
    const X = refl(new THREE.Vector3(el[0], el[1], el[2])).negate(), Y = refl(new THREE.Vector3(el[4], el[5], el[6])), Z = refl(new THREE.Vector3(el[8], el[9], el[10]));
    c.matrixWorld.makeBasis(X, Y, Z).setPosition(eye); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.position.copy(eye); c.quaternion.setFromRotationMatrix(c.matrixWorld);
    const full = camera.projectionMatrix.clone(); if (rect) { const [x, y, w, h] = rect; c.projectionMatrix.multiplyMatrices(new THREE.Matrix4().set(this.w / w, 0, 0, (this.w - 2 * x - w) / w, 0, this.h / h, 0, (this.h - 2 * y - h) / h, 0, 0, 1, 0, 0, 0, 0, 1), full); } else c.projectionMatrix.copy(full);
    // near plane = the plane itself (Lengyel)
    const cn = n.clone().transformDirection(c.matrixWorldInverse), cp = centre.clone().applyMatrix4(c.matrixWorldInverse), pl = new THREE.Vector4(cn.x, cn.y, cn.z, -cp.dot(cn) + slack), P = c.projectionMatrix.elements;
    const qv = new THREE.Vector4(Math.sign(pl.x), Math.sign(pl.y), 1, 1).applyMatrix4(c.projectionMatrix.clone().invert()), k = 2 / pl.dot(qv); P[2] = pl.x * k - P[3]; P[6] = pl.y * k - P[7]; P[10] = pl.z * k - P[11]; P[14] = pl.w * k - P[15];
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.matrixWorldAutoUpdate = false; c.layers.mask = 1 | 4;
    return new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(full).multiply(c.matrixWorldInverse);
  }
  // varnished floors: the whole view once more from under the floor, half size, with mips for the blur
  floor(scene, camera, y, S, before) {
    const w = Math.max(8, this.w >> 1), h = Math.max(8, this.h >> 1); if (!this.fl || this.fl.width !== w || this.fl.height !== h) { this.fl?.dispose(); this.fl = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); }
    const up = new THREE.Vector3(0, 1, 0), e = camera.matrixWorld.elements; S.uPlane.value.set(y, 0, 0, 0); S.tPlanar.value = null; if (e[13] < y + 0.05) return false;
    const tex = this.aim(camera, new THREE.Vector3(e[12], y, e[14]), up, -0.004, null); this.cam.layers.mask = 1; S.uPlane.value.w = 1; const done = before?.(this.cam); this.renderer.setRenderTarget(this.fl); this.renderer.clear(); this.renderer.render(scene, this.cam); done?.(); S.uPlM.value.copy(tex); S.tPlanar.value = this.fl.texture; S.uPlane.value.set(y, 1, 0, 0); return true;
  }
  // only(thing): it exists in that mirror and nowhere else, neither in the room nor in another mirror. Called once per picture, returns the undo
  exclusive() { this.alone.clear(); for (const m of this.map.values()) if (m.only && !this.alone.has(m.only)) this.alone.set(m.only, m.only.visible); for (const o of this.alone.keys()) o.visible = false; return () => { for (const [o, v] of this.alone) o.visible = v; this.alone.clear(); }; }
  // during any picture that is not the player's own view the glass shows the room probe (no mirror inside a mirror)
  hideAll(h) { for (const m of this.map.values()) { if (h && !m.hid) { m.hid = true; m.was = m.mesh.visible; m.mesh.visible = false; } else if (!h && m.hid) { m.hid = false; m.mesh.visible = m.was; } } }      // twice in a row does no harm
  live(on) { for (const m of this.map.values()) { const u = m.mesh.material.uniforms; u.uLive.value = on && m.live ? 1 : 0; u.tMirror.value = on && m.live ? this.rt.texture : null; } }
  reflectPoint(m, p, out) { return out.copy(p).addScaledVector(m.n, -2 * _b.copy(p).sub(m.c).dot(m.n)); }
}
const ball = new THREE.Sphere(), shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
