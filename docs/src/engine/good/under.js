// Cloth, feet and small things that move but lie on something: they take their light from the baked light of the surface right under them
// (the probes stand almost half a metre apart, far too coarse for a sheet on a bed). For every room one look from above: which place of the
// light map lies on top, and how high. Each frame the light layers are added up in it. The other way round, whatever lies there darkens the bed along its edge.
import * as THREE from 'three';
import { OBJ_VERT } from './batch.js';
import { COMMON } from './glsl.js';
import { MAXL } from './house.js';
import { fsMaterial, run } from './pass.js';
const S = 384, TOP = 1.35, C = 256, HI = 3;

export class Under {
  constructor(renderer, rooms, shared, batches) {
    Object.assign(this, { renderer, rooms, shared, batches }); this.got = rooms.map(() => ({ set: null, rt: null, sum: -1, t: 0 })); this.turn = 0;
    this.rt = new THREE.WebGLArrayRenderTarget(S, S, rooms.length, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); renderer.initRenderTarget(this.rt); shared.tUnd = { value: this.rt.texture };
    this.dep = new THREE.WebGLRenderTarget(C, C, { format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); const d = this.dep.depthTexture = new THREE.DepthTexture(C, C, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter;
    this.cov = new THREE.WebGLRenderTarget(C, C, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); renderer.initRenderTarget(this.cov); shared.tCov = { value: this.cov.texture }; shared.uCv = { value: new THREE.Vector4() };
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, HI); this.cam.layers.set(0); this.v = new THREE.Vector3(); this.bytes = S * S * 8 * rooms.length + C * C * 13;
    this.look = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { tObj: shared.tObj, uB: { value: new THREE.Vector4() }, uY: { value: new THREE.Vector2() } }, vertexShader: `${OBJ_VERT} in vec2 uv1; out vec3 vL; out float vU; uniform vec4 uB; uniform vec2 uY;
      void main(){ float mv=0.; mat4 M=MODEL(mv); vec4 w=M*vec4(position,1.); vL=vec3(uv1,w.y); vU=(mat3(M)*normal).y; gl_Position=mv>0.?vec4(2.,2.,2.,1.):vec4((w.xz-uB.xy)*uB.zw*2.-1., 1.-2.*(w.y-uY.x)/(uY.y-uY.x), 1.); }`,
      fragmentShader: 'in vec3 vL; in float vU; out vec4 o; void main(){ if(vU<.2) discard; o=vec4(vL,1.); }' });
    this.add = fsMaterial(`out vec4 o; in vec2 vUv; uniform highp sampler2D tG; uniform highp sampler2DArray tLmE; uniform float uLw[${MAXL}]; uniform int uLN; void main(){ vec4 g=textureLod(tG,vUv,0.); if(g.w<.5){ o=vec4(0.,0.,0.,-50.); return; } vec3 E=vec3(0.); for(int i=0;i<${MAXL};i++){ if(i>=uLN) break; if(uLw[i]>0.) E+=textureLod(tLmE,vec3(g.xy,float(i)),0.).rgb*uLw[i]; } o=vec4(E,g.z); }`, { tG: { value: null }, tLmE: { value: null }, uLw: { value: new Float32Array(MAXL) }, uLN: { value: 0 } });
    // how much of the surroundings within a hand's width is covered by the thing lying there
    this.soft = fsMaterial(`${COMMON} out vec4 o; in vec2 vUv; uniform highp sampler2D tD; uniform highp sampler2DArray tUnd; uniform vec4 uCv, uBox; uniform vec3 uH; void main(){ vec2 X=uCv.xy+vUv/uCv.z, b=(X-uBox.xy)*uBox.zw; float h=uH.z<0.||any(lessThan(b,vec2(0.)))||any(greaterThan(b,vec2(1.)))?uH.y:textureLod(tUnd,vec3(b,uH.z),0.).a, s=0., n=0.; if(h<-40.) h=uH.y;
      for(int i=0;i<28;i++){ float q=(float(i)+.5)/28., a=float(i)*2.39996, w=1.-q*.8; float d=textureLod(tD,vUv+vec2(cos(a),sin(a))*sqrt(q)*.075*uCv.z,0.).r, g=uH.x+d*${HI}.-h; n+=w; if(d<1.&&g<.22&&g>-.12) s+=w*(1.-max(g,0.)/.22); } o=vec4(s/n,h,0.,1.); }`, { tD: { value: d }, tUnd: shared.tUnd, uCv: shared.uCv, uBox: { value: new THREE.Vector4() }, uH: { value: new THREE.Vector3() } });
  }
  // one room from above. Only what is still and lies in the room's light map
  shoot(r, set) {
    const g = this.got[r.index], R = this.renderer; g.set = set; g.lm = r.lm; g.sum = -1; g.any = false; const list = set.meshes.filter((q) => q.x.geometry.attributes.uv1 && !q.cut); if (!list.length) return;
    g.rt ??= new THREE.WebGLRenderTarget(S, S, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); const u = this.look.uniforms; u.uB.value.set(r.min.x, r.min.z, 1 / (r.max.x - r.min.x), 1 / (r.max.z - r.min.z)); u.uY.value.set(r.min.y - 0.3, r.min.y + TOP);
    const col = R.getClearColor(new THREE.Color()), al = R.getClearAlpha(), ac = R.autoClear; R.setClearColor(0, 0); R.autoClear = false; R.setRenderTarget(g.rt); R.clear();
    for (const q of list) { const x = q.x, was = x.material; let n = 0; for (const p of q.list) { if (p.dead || (p.moves && (p.rad < 0.12 || p.door || !this.batches.shown(p)))) continue; for (let i = p.i0; i < p.i0 + p.nc; i++) { x._multiDrawStarts[n] = set.at[i]; x._multiDrawCounts[n++] = set.count[i]; } } if (!n) continue; x._multiDrawCount = n; x.visible = true; x.material = this.look; const mask = x.layers.mask; x.layers.mask = 1; R.render(x, this.cam); x.layers.mask = mask; x.material = was; x.visible = false; g.any = true; }
    R.setClearColor(col, al); R.autoClear = ac; R.setRenderTarget(null);
  }
  update(seen, lite) {
    this.turn++; let shot = false; const R = this.renderer;
    for (const r of this.rooms) {
      const g = this.got[r.index], set = this.batches.sets.get(r.id), w = this.shared.uRb.value[r.index * 2]; if (!r.lm || !set || r.outside) { w.w = 0; g.set = null; continue; }
      if (!shot && (g.set !== set || g.lm !== r.lm)) { this.shoot(r, set); shot = true; } if (g.set !== set || !g.any) { w.w = 0; continue; }
      if (seen && !seen.has(r.id) && g.sum >= 0) continue; if (lite && g.sum >= 0 && (this.turn + r.index) % 3) continue; let sum = r.lm.tLmE.value.id; const W = r.lm.uLw.value; for (let i = 0; i < r.lm.count; i++) sum = sum * 1.37 + W[i]; if (sum === g.sum) continue; g.sum = sum; w.w = 1;
      const u = this.add.uniforms; u.tG.value = g.rt.texture; u.tLmE.value = r.lm.tLmE.value; u.uLw.value.fill(0); for (let i = 0; i < r.lm.count; i++) u.uLw.value[i] = W[i]; u.uLN.value = r.lm.count; run(R, this.add, this.rt, r.index);
    }
    for (const r of this.rooms) { const g = this.got[r.index]; if (g.any && g.sum >= 0 && r.lm && g.set) this.shared.uRb.value[r.index * 2].w = 1; }
  }
  // what lies there, from below: root (a figure with its cloth) and a few points on it
  cover(root, points, room, swap) {
    const c = this.shared.uCv.value; if (!root || !points?.length) { c.w = 0; return; } let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y = 1e9; for (const p of points) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); y = Math.min(y, p.y); }
    const w = Math.min(3.4, Math.max(x1 - x0, z1 - z0) + 1.5), k = this.cam, R = this.renderer, y0 = y - 0.6; c.set((x0 + x1 - w) / 2, (z0 + z1 - w) / 2, 1 / w, 1);
    k.left = -w / 2; k.right = w / 2; k.top = w / 2; k.bottom = -w / 2; k.position.set((x0 + x1) / 2, y0, (z0 + z1) / 2); k.up.set(0, 0, 1); k.lookAt(k.position.x, y0 + 1, k.position.z); k.updateMatrixWorld(); k.updateProjectionMatrix();
    const ac = R.autoClear; swap('depth'); R.autoClear = false; R.setRenderTarget(this.dep); R.clear(); R.render(root, k); swap('main'); R.autoClear = ac;
    const u = this.soft.uniforms, g = room && this.got[room.index]; u.uH.value.set(y0, room?.min.y ?? 0, g?.any && g.sum >= 0 ? room.index : -1); if (room) u.uBox.value.set(room.min.x, room.min.z, 1 / (room.max.x - room.min.x), 1 / (room.max.z - room.min.z)); run(R, this.soft, this.cov); R.setRenderTarget(null);
  }
}
