// Reflections of each room, taken from the room itself: per light layer one all-round picture, blurred for six roughness steps.
// The layers are added up live, so a lamp that dies also dies in every knob and kettle.
import * as THREE from 'three';
import { MAXL } from './house.js';
import { COMMON, REFL } from './glsl.js';
import { fsMaterial, run } from './pass.js';

export class Reflections {
  constructor(renderer, rooms, shared) {
    this.renderer = renderer; this.rooms = rooms; this.shared = shared; const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.opts = o; this.live = new THREE.WebGLArrayRenderTarget(REFL.w, REFL.h, rooms.length, o); shared.tRefl = { value: this.live.texture };
    this.cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cam = new THREE.CubeCamera(0.03, 40, this.cube); this.cam.layers.set(0); this.cam.children.forEach((c) => c.layers.set(0));
    this.blur = fsMaterial(`${COMMON} out vec4 o; in vec2 vUv; uniform samplerCube tC; uniform float uR, uS; uniform vec2 uO;
      void main(){ vec3 N=octD((gl_FragCoord.xy-uO)/uS); if(uR<.02){ o=vec4(textureLod(tC,N,0.).rgb,1.); return; }
        vec3 up=abs(N.y)<.9?vec3(0,1,0):vec3(1,0,0), T=normalize(cross(up,N)), B=cross(N,T), s=vec3(0.); float w=0., a=uR*uR; const int K=96;
        for(int i=0;i<K;i++){ float u=(float(i)+.5)/float(K), ph=float(i)*2.3999632, c=sqrt((1.-u)/(1.+(a*a-1.)*u)), n=sqrt(1.-c*c); vec3 H=T*(n*cos(ph))+B*(n*sin(ph))+N*c, L=2.*dot(N,H)*H-N; float nl=dot(N,L); if(nl<=0.) continue;
          float d=c*c*(a*a-1.)+1., pdf=a*a/(PI*d*d)*.25, lod=clamp(.5*log2(6.*65536./(4.*PI*float(K)*pdf+1e-4))+.5,0.,7.); s+=min(textureLod(tC,L,lod).rgb,vec3(200.))*nl; w+=nl; }
        o=vec4(s/max(w,1e-4),1.); }`, { tC: { value: this.cube.texture }, uR: { value: 0 }, uS: { value: 1 }, uO: { value: new THREE.Vector2() } });
    this.mix = fsMaterial(`precision highp sampler2DArray; out vec4 o; uniform sampler2DArray tS; uniform float uW[${MAXL}]; uniform int uN; void main(){ vec3 c=vec3(0.); for(int i=0;i<${MAXL};i++) if(i<uN && uW[i]>0.) c+=uW[i]*texelFetch(tS,ivec3(ivec2(gl_FragCoord.xy),i),0).rgb; o=vec4(c,1.); }`, { tS: { value: null }, uW: { value: new Float32Array(MAXL) }, uN: { value: 0 } });
    this.queue = []; this.job = null;
  }
  ask(room) { for (const r of room ? [room] : this.rooms) { this.queue = this.queue.filter((q) => q.r !== r); r.layers.forEach((l, i) => { if (!r.lm?.late?.has(i)) this.queue.push({ r, l, i }); }); } }
  // draw(cubeCamera) renders the scene with only this layer burning
  // one bite of work: one side of the cube (6 bites), then the blur steps (2 bites). A whole capture in one frame was 3700 draw calls, a visible hitch
  get busy() { return !!this.job || this.queue.length > 0; }
  step(draw) {
    const j = this.job ??= this.next(); if (!j) return false; const { r, i } = j.q, rt = r.refl, parts = j.parts ??= this.parts?.() ?? 1, sides = 6 * parts;      // while somebody plays one side of the cube is drawn in several frames
    if (rt !== j.rt || r.layers[i] !== j.q.l) { this.job = null; return true; }      // the room was changed meanwhile, it stands in the queue again
    const R = this.renderer, t = this.cube.texture; if (this.cam.coordinateSystem !== R.coordinateSystem) { this.cam.coordinateSystem = R.coordinateSystem; this.cam.updateCoordinateSystem(); }
    if (j.n < sides) { this.cam.position.copy(r.cap); this.cam.updateMatrixWorld(true); const g = t.generateMipmaps, side = Math.floor(j.n / parts); t.generateMipmaps = j.n === sides - 1; draw(j.q, this.cam.children[side], this.cube, side, j.n % parts, parts); t.generateMipmaps = g; j.n++; return true; }
    const u = this.blur.uniforms, a = j.n === sides ? 0 : 2, b = j.n === sides ? 2 : 6; rt.scissorTest = true;
    for (let k = a; k < b; k++) { const s = REFL.size[k]; u.uR.value = REFL.rough[k]; u.uS.value = s; u.uO.value.set(REFL.x[k], REFL.y[k]); rt.scissor.set(REFL.x[k] - 4, REFL.y[k] - 4, s + 8, s + 8); run(R, this.blur, rt, i); }
    rt.scissorTest = false; if (++j.n > sides + 1) { r.reflKey = ''; this.job = null; } return true;
  }
  next() {
    if (!this.queue.length) return null; let b = 0; if (this.near) for (let k = 1; k < this.queue.length; k++) if (this.near(this.queue[k].r) < this.near(this.queue[b].r)) b = k;      // the room the player stands in first
    const [q] = this.queue.splice(b, 1), { r } = q; if (!r.refl || r.refl.depth !== r.layers.length) { r.refl?.dispose(); r.refl = new THREE.WebGLArrayRenderTarget(REFL.w, REFL.h, r.layers.length, this.opts); } return { q, n: 0, rt: r.refl };
  }
  update() {
    for (const r of this.rooms) { if (!r.refl) continue; const key = r.weights.join(); if (key === r.reflKey) continue; r.reflKey = key; const u = this.mix.uniforms; u.tS.value = r.refl.texture; u.uW.value.set(r.weights); u.uN.value = r.layers.length; run(this.renderer, this.mix, this.live, r.index); }
  }
}
