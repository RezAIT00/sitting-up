// Camera: exposure that adapts like a good phone, a trace of glare, tone curve, a breath of noise.
import * as THREE from 'three';
import { COMMON, DECODE } from './glsl.js';
import { fsMaterial, run } from './pass.js';
const MW = 48, MH = 27;

const AGX = /* glsl */`
vec3 agx(vec3 c){ const mat3 A=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
  const mat3 B=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
  const mat3 T=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956), U=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
  c=A*(T*c); c=clamp((log2(max(c,1e-10))+12.47393)/16.5,0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
  c=max(c,0.); c=pow(c,vec3(uLook.x)); float l=dot(c,vec3(.2126,.7152,.0722)); c=l+uLook.y*(c-l); c=B*c; return clamp(U*pow(max(c,0.),vec3(2.2)),0.,1.); }
vec3 srgb(vec3 c){ return mix(1.055*pow(max(c,1e-6),vec3(1./2.4))-.055, c*12.92, step(c,vec3(.0031308))); }`;

export class Post {
  constructor(renderer, shared) {
    this.renderer = renderer; this.shared = shared; this.exposure = 1; this.ev = 0; this.target = 0; this.fixed = null; this.curve = 'film'; this.kickEv = 0; this.kickT = 0; this.kickLen = 1; this.metered = 0; this.stable = 0; this.busy = false; this.bias = 0; this.user = 0;
    this.meterRT = new THREE.WebGLRenderTarget(MW, MH, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.buf = new Uint8Array(MW * MH * 4);
    this.mMeter = fsMaterial(`${COMMON}${DECODE} out vec4 o; in vec2 vUv; uniform sampler2D t; uniform float uE; uniform highp sampler2D tRsmN; uniform vec3 uTP,uTX,uTY,uTD,uEye,uFwd; uniform vec4 uTK; uniform float uSee;
      float ahead(){ if(uSee<.5) return 1.; float a=.12; for(int i=0;i<96;i++){ a*=1.034; vec3 d=uEye+uFwd*a-uTP; float z=dot(d,uTD); if(z<.06) continue; vec2 u=vec2(dot(d,uTX),dot(d,uTY))/(z*uTK.x)*.5+.5; if(any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.)))) continue; float w=textureLod(tRsmN,u,0.).w; if(w>0.&&w<length(d)&&w>length(d)-.25) return a/3.; } return 1.; }      // along the middle of the view until the torch's own picture says: here is something
      void main(){ float s=0.; for(int i=0;i<4;i++) for(int j=0;j<4;j++){ vec2 u=vUv+(vec2(i,j)-1.5)/4./vec2(${MW}.,${MH}.); s+=log2(max(lum(decHdr(textureLod(t,u,0.).rgb))/uE,1e-7)); } s/=16.; o=vec4(fract((s+24.)/32.*255.), floor((s+24.)/32.*255.)/255.,ahead(),1.); }`, { t: { value: null }, uE: { value: 1 }, tRsmN: shared.tRsmN, uTP: shared.uTP, uTX: shared.uTX, uTY: shared.uTY, uTD: shared.uTD, uTK: shared.uTK, uEye: { value: new THREE.Vector3() }, uFwd: { value: new THREE.Vector3() }, uSee: { value: 0 } });
    this.mDown = fsMaterial(`${COMMON}${DECODE} out vec4 o; in vec2 vUv; uniform sampler2D t; uniform vec2 uP; uniform float uFirst; vec3 g(vec2 d){ vec3 c=textureLod(t,vUv+d*uP,0.).rgb; if(uFirst>.5){ c=min(decHdr(c),vec3(200.)); c/=1.+lum(c)*.006; } return c; }
      void main(){ vec3 c=g(vec2(0.))*.125; c+=(g(vec2(-2,-2))+g(vec2(2,-2))+g(vec2(-2,2))+g(vec2(2,2)))*.03125; c+=(g(vec2(0,-2))+g(vec2(-2,0))+g(vec2(2,0))+g(vec2(0,2)))*.0625; c+=(g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)))*.125; o=vec4(c,1.); }`, { t: { value: null }, uP: { value: new THREE.Vector2() }, uFirst: { value: 0 } });
    this.mUp = fsMaterial(`out vec4 o; in vec2 vUv; uniform sampler2D t; uniform vec2 uP; void main(){ vec3 c=vec3(0.); for(int i=-1;i<2;i++) for(int j=-1;j<2;j++) c+=textureLod(t,vUv+vec2(i,j)*uP,0.).rgb*float((2-abs(i))*(2-abs(j))); o=vec4(c/16.,1.); }`, { t: { value: null }, uP: { value: new THREE.Vector2() } }, { blending: THREE.AdditiveBlending, transparent: true });
    // light scattered inside the lens: a trace of the whole picture's mean over everything, so black is never a hole
    this.veil = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.mVeil = fsMaterial(`out vec4 o; in vec2 vUv; uniform sampler2D t; void main(){ vec3 c=vec3(0.); for(int i=0;i<10;i++) for(int j=0;j<6;j++){ vec3 s=textureLod(t,(vec2(i,j)+.5)/vec2(10.,6.),0.).rgb; if(s.r+s.g+s.b<1e5) c+=min(s,vec3(4.)); } o=vec4(c/60.,1.); }`, { t: { value: null } });
    this.mUp.blending = THREE.CustomBlending; this.mUp.blendSrc = THREE.OneFactor; this.mUp.blendDst = THREE.OneFactor;
    this.mOut = fsMaterial(`${COMMON}${DECODE} uniform vec2 uLook;${AGX} out vec4 o; in vec2 vUv; uniform sampler2D t,tB,tV; uniform vec3 uUp; uniform float uBloom,uVeil,uTime,uGrain,uCurve,uVig,uFade; uniform vec2 uRes;
      vec3 big(vec2 u){ vec2 p=u*uUp.xy, q=floor(p-.5)+.5, f=p-q, a=f*(-.5+f*(1.-.5*f)), b=1.+f*f*(-2.5+1.5*f), d=f*(.5+f*(2.-1.5*f)), e=f*f*(-.5+.5*f), m=b+d, x0=(q-1.)/uUp.xy, x1=(q+d/m)/uUp.xy, x2=(q+2.)/uUp.xy;      // sharp enlargement (Catmull-Rom, five reads)
        vec4 s=vec4(textureLod(t,vec2(x1.x,x0.y),0.).rgb,1.)*(m.x*a.y)+vec4(textureLod(t,vec2(x0.x,x1.y),0.).rgb,1.)*(a.x*m.y)+vec4(textureLod(t,x1,0.).rgb,1.)*(m.x*m.y)+vec4(textureLod(t,vec2(x2.x,x1.y),0.).rgb,1.)*(e.x*m.y)+vec4(textureLod(t,vec2(x1.x,x2.y),0.).rgb,1.)*(m.x*e.y); return clamp(s.rgb/s.a,0.,.9995); }
      void main(){ vec3 c=decHdr(uUp.z>.5?big(vUv):textureLod(t,vUv,0.).rgb); if(uCurve>.5){ c=mix(c,textureLod(tB,vUv,0.).rgb/5.,uBloom); c=mix(c,texelFetch(tV,ivec2(0),0).rgb,uVeil); vec2 q=(vUv-.5)*vec2(1.,uRes.y/uRes.x); c*=mix(1.,pow(1./(1.+dot(q,q)*2.2),2.),uVig); float hl=max(c.r,max(c.g,c.b)); if(hl>1.) c*=(1.+log(hl))/hl; c=agx(c); } else c=clamp(c,0.,1.);
        c=srgb(c); float n=hash12(gl_FragCoord.xy+fract(uTime)*vec2(631.,417.))+hash12(gl_FragCoord.yx*1.3+fract(uTime*1.7)*vec2(211.,97.))-1.; float l=lum(c); c+=n*(uGrain*(1.-l)*(.4+.6*smoothstep(0.,.10,l))+.7/255.); o=vec4(c*uFade,1.); }`,
    { t: { value: null }, tB: { value: null }, tV: { value: null }, uVeil: { value: 0.03 }, uBloom: { value: 0.045 }, uTime: { value: 0 }, uGrain: { value: 0.012 }, uCurve: { value: 1 }, uVig: { value: 1 }, uFade: { value: 1 }, uUp: { value: new THREE.Vector3(1, 1, 0) }, uLook: { value: new THREE.Vector2(1.08, 1.08) }, uRes: { value: new THREE.Vector2() } });
  }
  size(w, h, samples, W = w, H = h) { this.mOut.uniforms.uUp.value.set(w, h, w === W && h === H ? 0 : 1);
    this.main?.dispose(); this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.mOut.uniforms.uRes.value.set(w, h);
    this.chain?.forEach((r) => r.dispose()); this.chain = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 6 && b > 4; i++, a >>= 1, b >>= 1) this.chain.push(new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  }
  // before the picture: exposure for this frame
  expose(dt) {
    if (this.fixed !== null) { this.ev = this.fixed; } else { const d = this.target - this.ev, up = d > 0; if (dt > 0) this.ev += d * (1 - Math.exp(-dt * (up ? 0.9 : 3.2 + 5 * Math.min(1.2, Math.max(0, -d - 0.4))))); this.stable = Math.abs(d) < 0.04 ? this.stable + 1 : 0; }
    let k = 0; if (this.kickT > 0) { const x = this.kickT / this.kickLen; k = this.kickEv * x * x; this.kickT = Math.max(0, this.kickT - dt); }
    this.exposure = 2 ** (this.ev + k + this.user); this.shared.uExposure.value = this.exposure; return this.exposure;
  }
  kick(ev, s = 0.4) { this.kickEv = ev; this.kickLen = this.kickT = Math.max(0.01, s); }
  jump() { this.snap = 6; }
  meter() {
    if (this.busy || this.fixed !== null) return; const m = this.mMeter.uniforms; m.t.value = this.main.texture; m.uE.value = this.exposure; m.uSee.value = this.torch?.k > 0 ? 1 : 0; if (this.eye) { const e = this.eye.matrixWorld.elements; m.uEye.value.set(e[12], e[13], e[14]); m.uFwd.value.set(-e[8], -e[9], -e[10]); } run(this.renderer, this.mMeter, this.meterRT); this.busy = true;
    this.renderer.readRenderTargetPixelsAsync(this.meterRT, 0, 0, MW, MH, this.buf).then(() => { this.busy = false; this.judge(); }, () => { this.busy = false; });
  }
  judge() {
    if (this.torch) this.torch.seenAt = this.buf[(13 * MW + 24) * 4 + 2] / 255 * 3 || 3;
    // sorted by brightness in steps of 1/64 stop, without making anything new (this runs in every frame)
    const W = this.hw ??= new Float32Array(2048), N = this.hn ??= new Uint16Array(2048); W.fill(0); N.fill(0); let tot = 0;
    for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { const o = (y * MW + x) * 4, i = Math.min(2047, Math.max(0, Math.floor((this.buf[o + 1] + this.buf[o] / 255) / 255 * 2048))), dx = (x + 0.5) / MW - 0.5, dy = (y + 0.5) / MH - 0.5, q = Math.exp(-(dx * dx + dy * dy) * 5); W[i] += q; N[i]++; tot += q; }
    let s = 0, w = 0, c = 0, n = 0, hi = 0, big = null; for (let i = 0; i < 2048; i++) { if (!N[i]) continue; const l = (i + 0.5) / 64 - 24; if (n <= MW * MH * 0.985) hi = l; n += N[i]; const q = Math.min(c + W[i], tot * 0.96) - Math.max(c, tot * 0.35); c += W[i]; if (big === null && c > tot * 0.9) big = l; if (q > 0) { s += l * q; w += q; } }
    const L = s / Math.max(w, 1e-6); this.metered = L; this.high = hi;
    // a dark room stays a dark room: only 75 % of the way to a normal exposure, lamps may burn out a little
    let ev = Math.log2(0.135) - L; ev = 0.75 * ev + 0.25 * 1.2 + this.bias; ev = Math.min(ev, 3 - hi, 0.8 - big);      // a tenth of the view, counted from the middle, must not burn out: paper stays readable
    this.target = Math.min(7, Math.max(-5, ev)); if (this.snap > 0) { this.ev = this.target; this.snap--; }
  }
  finish(time, target = null) {
    const r = this.renderer, d = this.mDown.uniforms, u = this.mUp.uniforms; let src = this.main;
    if (this.curve === 'film') { this.chain.forEach((c, i) => { d.t.value = src.texture; d.uP.value.set(1 / src.width, 1 / src.height); d.uFirst.value = i === 0 ? 1 : 0; run(r, this.mDown, c); src = c; }); this.mVeil.uniforms.t.value = src.texture; run(r, this.mVeil, this.veil); for (let i = this.chain.length - 1; i > 0; i--) { u.t.value = this.chain[i].texture; u.uP.value.set(1 / this.chain[i].width, 1 / this.chain[i].height); run(r, this.mUp, this.chain[i - 1]); } }
    const o = this.mOut.uniforms; o.t.value = this.main.texture; o.tB.value = this.chain[0].texture; o.tV.value = this.veil.texture; o.uTime.value = time % 64; o.uCurve.value = this.curve === 'film' ? 1 : 0; o.uGrain.value = this.curve === 'film' ? 0.012 : 0; run(r, this.mOut, target);
  }
}
