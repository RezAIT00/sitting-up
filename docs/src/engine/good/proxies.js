// For the torch's own two pictures every room is melted into ONE mesh (position, normal, number of its material), see batch.js. A palette holds the mean
// colour of each material. That makes the shadow and the bounce cost one draw call per room instead of a hundred.
import * as THREE from 'three';
import { loose, COMMON, SHARED, ROOMS, TORCH } from './glsl.js';
import { fsMaterial, run } from './pass.js';
import { OBJ_VERT } from './batch.js';
const PW = 1024;

export class Proxies {
  constructor(renderer, shared, NR, NIN, NOCC) {
    this.renderer = renderer; this.next = 0;
    this.pal = new THREE.WebGLRenderTarget(PW, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); renderer.initRenderTarget(this.pal);
    this.pick = fsMaterial('out vec4 o; uniform sampler2D t; uniform vec3 uC; uniform float uHas; void main(){ vec3 c=uC; if(uHas>.5) c*=textureLod(t,vec2(.5),20.).rgb; o=vec4(c,1.); }', { t: { value: null }, uC: { value: new THREE.Color() }, uHas: { value: 0 } });
    this.depth = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { tObj: shared.tObj }, vertexShader: `${OBJ_VERT} void main(){ float m; gl_Position=projectionMatrix*viewMatrix*(MODEL(m)*vec4(position,1.)); }`, fragmentShader: 'layout(location=0) out vec4 o; void main(){ o=vec4(1.); }' });
    this.pre = this.depth.clone(); this.pre.uniforms = this.depth.uniforms; Object.assign(this.pre, { side: THREE.FrontSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 4 });   // depth first: hidden walls cost no light sums
    this.rsm = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...loose(shared), tPal: { value: this.pal.texture } }, uniformsGroups: [shared.block], defines: { NR, NIN, NOCC, SHADOW_TAPS: 1 },
      vertexShader: `${OBJ_VERT} in float mat; uniform sampler2D tPal; out vec3 vP, vN; flat out vec3 vC; void main(){ float m; mat4 MM=MODEL(m); vec4 w=MM*vec4(position,1.); vP=w.xyz; vN=mat3(MM)*normal; vC=texelFetch(tPal,ivec2(int(mat+.5),0),0).rgb; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; in vec3 vP, vN; flat in vec3 vC; ${COMMON}${SHARED}${ROOMS}${TORCH}
        void main(){ vec3 u=torchUv(vP), N=normalize(vN)*(gl_FrontFacing?1.:-1.); int a,b; float w; findRooms(vP+N*.1,a,b,w); o0=vec4(vC*textureLod(tCookie,u.xy,0.).r,float(a)); o1=vec4(N,length(vP-uTP)); }` });
  }
  colour(e) {
    if (e.pal !== undefined) return e.pal; const i = e.pal = this.next++ % PW, u = this.pick.uniforms, p = this.pal; u.t.value = e.own.tMap.value; u.uHas.value = e.own.tMap.value ? 1 : 0; u.uC.value.copy(e.own.uColor.value).multiplyScalar(1 - e.own.uMetal.value * 0.5 * (e.own.tOrm.value ? 0.3 : 1));
    p.scissorTest = true; p.scissor.set(i, 0, 1, 1); run(this.renderer, this.pick, p); return i;
  }
}
