// The sky, exactly the one LIGHT bakes with, so what you see through a window and the light that comes in through it belong together.
import * as THREE from 'three';
import { COMMON, SHARED, ENCODE } from './glsl.js';

export class Sky {
  constructor(shared, defs) {
    const none = new THREE.DataTexture(new Uint8Array(4), 1, 1); none.needsUpdate = true; this.far = null;
    this.u = { uI: { value: new THREE.Vector3(1, 0, 0) }, uDrift: { value: 0 }, uFar: { value: new THREE.Vector4() }, uFc: { value: new THREE.Vector4(5.4, 3, -6, 45) }, uFe: { value: new THREE.Vector4(-22.5, 45, -0.35, 22.756) }, tNight: { value: none }, tDawn: { value: none }, tArc: { value: none }, tGold: { value: none }, uOne: { value: 0 } };
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthWrite: false, defines: { ...defs }, uniforms: this.u, uniformsGroups: [shared.block],
      vertexShader: 'out vec3 vD; void main(){ mat4 I=inverse(projectionMatrix*viewMatrix); vec4 a=I*vec4(position.xy,.5,1.); vD=(a.xyz/a.w-cameraPosition)*sign(a.w); gl_Position=vec4(position.xy,1.,1.); }',
      fragmentShader: `${COMMON}${SHARED}${ENCODE} layout(location=0) out vec4 o; in vec3 vD; uniform vec3 uI; uniform float uDrift; uniform vec4 uFar, uFc, uFe; uniform float uOne; uniform sampler2D tNight, tDawn, tArc, tGold;
        vec4 far(sampler2D t, float k, vec2 u, float l){ if(k<=0.) return vec4(0.); vec4 c=textureLod(t,u,l); return vec4(k*pow(c.rgb,vec3(2.2)),c.a); }
        vec3 ramp(float t, vec3 a, vec3 b, vec3 c, vec3 d, float p, float q){ return t<p?mix(a,b,t/p):t<q?mix(b,c,(t-p)/(q-p)):mix(c,d,(t-q)/(1.-q)); }
        void main(){ vec3 d=normalize(vD); float t=clamp((d.y+.2)/1.2,0.,1.);
          vec2 p=d.xz/(max(d.y,0.)+.16); float c=smoothstep(.42,.78,fbm(p*vec2(.55,.9)+uDrift+3.7))*smoothstep(-.02,.10,d.y)*(1.-smoothstep(.55,.95,d.y));      // a few flat clouds, they take the colour of the horizon
          vec3 n=ramp(t,vec3(.030,.042,.066),vec3(.060,.085,.130),vec3(.034,.050,.085),vec3(.016,.026,.052),.2,.5), w=ramp(t,vec3(.30,.33,.42),vec3(.62,.52,.50),vec3(.42,.46,.58),vec3(.13,.21,.40),.17,.3), a=t<.3?mix(vec3(.05,.10,.11),vec3(.10,.21,.22),t/.3):mix(vec3(.10,.21,.22),vec3(.03,.07,.08),(t-.3)/.7);
          n=mix(n,vec3(.050,.066,.095),c*.55); w=mix(w,vec3(.66,.54,.51),c*.6); a=mix(a,vec3(.12,.24,.25),c*.8);
          vec3 S=.13*uI.x*n+3.*uI.y*w+2.*uI.z*a;
          // HOUSE's far wall: trees, hills and houses from 12 m out, one picture per light, seen from the middle of the house. Moved to where this ray meets them (a cylinder, or the snow), so they shift when he walks from window to window
          if(uFar.x+uFar.y+uFar.z+uFar.w>0.){ vec3 P=cameraPosition-uFc.xyz; float A=dot(d.xz,d.xz), B=dot(P.xz,d.xz), C=dot(P.xz,P.xz)-uFc.w*uFc.w, s=(-B+sqrt(max(B*B-A*C,0.)))/max(A,1e-5); if(d.y<0.) s=min(s,(uFe.z-cameraPosition.y)/min(d.y,-1e-4)); s=min(max(s,1.),4000.); vec3 q=normalize(P+d*s);
            vec2 u=vec2(atan(q.x,-q.z)/(2.*PI)+.5,(uFe.y-degrees(asin(clamp(q.y,-1.,1.))))/(uFe.y-uFe.x)); float l=max(log2(length(fwidth(d))*.7*57.2958*uFe.w),0.);
            if(u.y<1.){ u.y=max(u.y,.0005); vec4 f=far(tNight,uFar.x,u,l), g=far(tDawn,uFar.y,u,l), h=far(tArc,uFar.z,u,l), k=far(tGold,uFar.w,u,l); S=S*(1.-(uOne>.5?textureLod(tNight,u,l).a:max(max(f.a,g.a),max(h.a,k.a))))+f.rgb+g.rgb+h.rgb+k.rgb; } }
          o=vec4(encHdr(S),1.); }` });
    this.mesh = new THREE.Mesh(g, m); Object.assign(this.mesh, { frustumCulled: false, visible: false, renderOrder: 40, name: 'sky', matrixAutoUpdate: false }); this.mesh.userData.engine = true;
  }
  set(night, dawn, arc, gold = 0) { this.u.uI.value.set(night, dawn, arc); this.gold = gold; this.weigh(); }
  weigh() { const f = this.far, i = this.u.uI.value; if (!f) return; const k = (n, w) => (f.got[n] ? w * f.scale[n] : 0); this.u.uFar.value.set(k('night', i.x), k('dawn', i.y), k('arc', i.z), k('gold', this.gold ?? 0)); }
  // far.json "alpha": "night" = only the night picture knows where the open sky is, the other three are plain colour (same outline, 3 MB less to download)
  // base: folder with far.json and the pictures. up(texture): brings it to the card without holding up the game
  async load(base, up, max = 8192) {
    const r = await fetch(new URL('far.json', base), { cache: 'no-cache' }).catch(() => null); if (!r?.ok) return; const j = await r.json(), f = this.far = { scale: j.scale ?? {}, got: {} }, c = j.centre ?? [5.4, 6, 3]; this.u.uFc.value.set(c[0], c[2], -c[1], j.radius ?? 45); this.u.uFe.value.set(j.low ?? -22.5, j.high ?? 45, j.ground ?? -0.35, 0);
    for (const [n, slot] of [['night', 'tNight'], ['arc', 'tArc'], ['dawn', 'tDawn'], ['gold', 'tGold']]) { if (!f.scale[n] || (n !== 'night' && j.alpha === 'night' && !f.got.night)) continue; try { const b = await (await fetch(new URL(`far_${n}.webp`, base))).blob(), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let im = await createImageBitmap(b, o); if (im.width > max) { const s = im; im = await createImageBitmap(b, { ...o, resizeWidth: max, resizeHeight: Math.round(im.height * max / im.width), resizeQuality: 'high' }); s.close(); }
      const t = new THREE.Texture(im); Object.assign(t, { flipY: false, wrapS: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, premultiplyAlpha: false }); t.needsUpdate = true; this.u.uFe.value.w = im.width / 360; await up(t); this.u[slot].value = t; f.got[n] = t; if (n === 'night' && j.alpha === 'night') this.u.uOne.value = 1; this.bytes = (this.bytes ?? 0) + im.width * im.height * 5.33; this.weigh(); } catch (e) { console.warn(`far wall ${n}: ${e.message}`); } }
  }
}
