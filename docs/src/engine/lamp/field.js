// The light field: probes of all rooms in one small atlas. Each frame one pass adds up the light layers and the torch's bounce.
// The bounce only reaches a probe if the probe can see the lit spot (distance maps, made once from the house's walls), so it cannot leak.
import * as THREE from 'three';
import { MAXL, VIS, gridStep, shelf } from './house.js';
import { COMMON } from './glsl.js';

const W = 256, VW = 2048, CELLS = 16;
const QV = /* glsl */`in vec4 aq; in float ar; out vec2 vL; flat out int vR; uniform vec2 uSize; void main(){ vL=uv*aq.zw; vR=int(ar); gl_Position=vec4((aq.xy+uv*aq.zw)/uSize*2.-1.,0.,1.); }`;

export class LightField {
  constructor(renderer, rooms, shared) {
    this.renderer = renderer; this.rooms = rooms; this.shared = shared; this.NR = rooms.length; this.dirty = true; this.visReady = false; this.warm = 0;
    const NR = this.NR, v4 = (n) => Array.from({ length: n }, () => new THREE.Vector4());
    shared.uRg = { value: v4(NR * 3) }; shared.uRb = { value: v4(NR * 2) }; shared.uRc = { value: v4(NR) }; shared.uPA = { value: new THREE.Vector2(1, 1) };
    shared.tProbeAll = { value: null }; shared.tProbeB = { value: null };
    this.uW = { value: new Float32Array(NR * MAXL) }; this.uConn = { value: new Float32Array(NR * NR) };
    this.rebuild();
  }
  // layout + upload. Called when a room brings its own probes.
  rebuild() {
    const { rooms, shared } = this, items = rooms.map((r) => ({ r, w: r.n[0] * 6, h: r.n[1] * r.n[2] })), H = shelf(items, W);
    const vis = rooms.map((r) => ({ r, w: r.n[0] * VIS, h: r.n[1] * r.n[2] * VIS })), VH = shelf(vis, VW);
    for (const i of items) { const r = i.r, k = r.index, s = gridStep(r); r.at = i;
      shared.uRg.value[k * 3].set(r.gmin.x, r.gmin.y, r.gmin.z, i.x); shared.uRg.value[k * 3 + 1].set(1 / s.x, 1 / s.y, 1 / s.z, i.y); shared.uRg.value[k * 3 + 2].set(...r.n, 0);
      shared.uRb.value[k * 2].set(r.min.x, r.min.y, r.min.z, 0); shared.uRb.value[k * 2 + 1].set(r.max.x, r.max.y, r.max.z, 0); shared.uRc.value[k].set(r.cap.x, r.cap.y, r.cap.z, r.lampRef ?? 0);
    }
    shared.uPA.value.set(1 / W, 1 / H);
    const data = this.data = new Float32Array(W * H * MAXL * 4); for (const r of rooms) this.write(r, H);
    this.baked?.dispose(); const t = this.baked = new THREE.DataArrayTexture(data, W, H, MAXL); t.format = THREE.RGBAFormat; t.type = THREE.FloatType; t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true;
    const quads = (list) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(12), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), 2)); g.setIndex([0, 1, 2, 2, 1, 3]);
      g.setAttribute('aq', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap((i) => [i.x, i.y, i.w, i.h])), 4)); g.setAttribute('ar', new THREE.InstancedBufferAttribute(new Float32Array(list.map((i) => i.r.index)), 1)); g.instanceCount = list.length; return g; };
    this.visItems = vis; this.visAt = v2(this.NR, vis);
    this.rt?.forEach((r) => r.dispose());
    this.rt = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, { count: 2, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }));
    this.visRT?.dispose(); this.visRT = new THREE.WebGLRenderTarget(VW, VH, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false });
    const head = `#define NR ${this.NR}\n#define MAXL ${MAXL}\n#define CELLS ${CELLS}\n${COMMON}`;
    this.mat ??= new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: QV, depthTest: false, depthWrite: false, side: THREE.DoubleSide, uniforms: {}, fragmentShader: `${head}
      layout(location=0) out vec4 oB; layout(location=1) out vec4 oA; in vec2 vL; flat in int vR;
      uniform vec4 uRg[NR*3]; uniform float uW[NR*MAXL], uConn[NR*NR]; uniform vec2 uVA[NR]; uniform float uBlend, uOn;
      uniform highp sampler2DArray tBaked; uniform sampler2D tPrev, tVis, tR0; uniform highp sampler2D tR1;
      uniform vec3 uTP,uTC,uTX,uTY,uTD; uniform vec4 uTK;
      void main(){
        ivec2 q=ivec2(vL); ivec3 n=ivec3(uRg[vR*3+2].xyz); int f=q.x/n.x, x=q.x%n.x, z=q.y/n.y, y=q.y%n.y;
        vec3 P=uRg[vR*3].xyz+vec3(x,y,z)/uRg[vR*3+1].xyz, d=vec3(0.); d[f/2]=(f%2)==0?1.:-1.;
        vec3 E=vec3(0.); for(int l=0;l<MAXL;l++){ float w=uW[vR*MAXL+l]; if(w>0.) E+=w*texelFetch(tBaked,ivec3(ivec2(gl_FragCoord.xy),l),0).rgb; }
        vec3 B=vec3(0.), room=vec3(0.);
        if(uOn>0.) for(int i=0;i<CELLS;i++) for(int j=0;j<CELLS;j++){
          vec2 u=(vec2(i,j)+.5)/float(CELLS), s=(u*2.-1.)*uTK.x; float m=dot(s,s); if(m>uTK.x*uTK.x) continue;
          vec4 a=textureLod(tR0,u,3.); if(a.r+a.g+a.b<=1e-5) continue;
          vec4 g=texelFetch(tR1,ivec2(u*128.),0); if(g.w<=0.) continue; int sr=int(texelFetch(tR0,ivec2(u*128.),0).a+.5);
          float c=uConn[vR*NR+sr]; if(c<=0.) continue;
          float iv=inversesqrt(1.+m); room+=a.rgb*iv*iv*iv*(sr==vR?1.:c*.15); vec3 ray=(uTD+uTX*s.x+uTY*s.y)*iv, X=uTP+ray*g.w, v=X+g.xyz*.03-P; float r2=dot(v,v), r=sqrt(r2); v/=r;
          float co=max(dot(-v,g.xyz),0.), ci=max(dot(v,d),0.); if(co*ci<=0.) continue;
          float dw=4.*uTK.x*uTK.x/float(CELLS*CELLS)*iv*iv*iv, A=dw*g.w*g.w/max(dot(-ray,g.xyz),.15);
          float dv=texelFetch(tVis, ivec2(uVA[vR])+ivec2(x,z*n.y+y)*${VIS}+ivec2(min(octE(v)*${VIS}.,vec2(${VIS - 0.01}))),0).r; float vis=smoothstep(dv*1.2+.35,dv*1.1+.12,r);
          B+=a.rgb*dw*co*ci/(r2+A/PI+.04)*vis*c;
        }
        B*=uTC*1.3/(PI*PI);
        vec3 sz=(uRg[vR*3+2].xyz-1.)/uRg[vR*3+1].xyz+.28; float area=2.*(sz.x*sz.y+sz.y*sz.z+sz.z*sz.x);      // second and later bounces: spread evenly over the room, walls give back about half
        B+=uTC*room*(4.*uTK.x*uTK.x/float(CELLS*CELLS))/(PI*area)*1.1;
        B=mix(texelFetch(tPrev,ivec2(gl_FragCoord.xy),0).rgb,B,uBlend);
        oB=vec4(B,1.); oA=vec4(E+B,1.);
      }` });
    const u = this.mat.uniforms; Object.assign(u, { uRg: shared.uRg, uW: this.uW, uConn: this.uConn, uVA: { value: this.visAt }, uBlend: { value: 1 }, uOn: { value: 0 }, uSize: { value: new THREE.Vector2(W, H) }, tBaked: { value: this.baked }, tPrev: { value: null }, tVis: { value: this.visRT.texture }, tR0: shared.tRsmA, tR1: shared.tRsmN, uTP: shared.uTP, uTC: shared.uTC, uTX: shared.uTX, uTY: shared.uTY, uTD: shared.uTD, uTK: shared.uTK });
    this.geo?.dispose(); this.geo = quads(items); this.visGeo?.dispose(); this.visGeo = quads(vis);
    this.scene ??= new THREE.Scene(); this.mesh ??= (() => { const m = new THREE.Mesh(this.geo, this.mat); m.frustumCulled = false; this.scene.add(m); return m; })(); this.mesh.geometry = this.geo;
    this.visReady = false; this.H = H; this.VH = VH; this.warm = 0;
  }
  // Probes inside a mattress or a cupboard are black and darken everything that lies on it: they get the light of their neighbours in the open. solid: boxes of the furniture
  heal(r, solid) {
    if (!r.data || !solid?.length || r.healed === r.data) return 0; r.healed = r.data; const [nx, ny, nz] = r.n, N = nx * ny * nz, d = r.data, L = Math.min(r.layers.length, Math.floor(d.length / (N * 18))), s = gridStep(r), bad = new Uint8Array(N), at = (l, i) => (l * N + i) * 18, sum = (l, i) => { let t = 0; for (let k = 0, o = at(l, i); k < 18; k++) t += d[o + k]; return t; }; let n = 0;
    for (let z = 0; z < nz; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx; x++) { const X = r.gmin.x + x * s.x, Y = r.gmin.y + y * s.y, Z = r.gmin.z + z * s.z, i = (z * ny + y) * nx + x; if (!solid.some((b) => X > b.min.x && X < b.max.x && Z > b.min.z && Z < b.max.z && Y < b.max.y + 0.02 && Y > b.max.y - 0.45 && b.max.x - b.min.x > 0.5 && b.max.z - b.min.z > 0.5)) continue; let q = 0, m = 0; for (let l = 0; l < L; l++) { const a = sum(l, i + nx); if (a > 1e-7) { q += Math.min(1, sum(l, i) / a); m++; } } if (m && q / m < 0.5) { bad[i] = 1; n++; } }
    for (let left = n, go = 0; left && go < 6; go++) { const now = []; for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = (z * ny + y) * nx + x; if (bad[i] !== 1) continue; const from = []; if (x > 0 && !bad[i - 1]) from.push([i - 1, 1]); if (x < nx - 1 && !bad[i + 1]) from.push([i + 1, 1]); if (y < ny - 1 && !bad[i + nx]) from.push([i + nx, 3]); if (z > 0 && !bad[i - nx * ny]) from.push([i - nx * ny, 1]); if (z < nz - 1 && !bad[i + nx * ny]) from.push([i + nx * ny, 1]); if (!from.length) continue; const W = from.reduce((a, b) => a + b[1], 0); for (let l = 0; l < L; l++) for (let k = 0; k < 18; k++) d[at(l, i) + k] = from.reduce((a, [j, w]) => a + d[at(l, j) + k] * w, 0) / W; now.push(i); } for (const i of now) bad[i] = 0; left -= now.length; if (!now.length) break; }
    return n;
  }
  // one room's light into the atlas
  write(r, H) {
    const data = this.data, [nx, ny, nz] = r.n; r.laid = [...r.n, ...r.gmin.toArray(), ...r.gmax.toArray()].join(); if (!r.data) return; let s = 0;
    for (let l = 0; l < MAXL; l++) for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) for (let f = 0; f < 6; f++, s += 3) {
      const o = ((l * H + r.at.y + z * ny + y) * W + r.at.x + f * nx + x) * 4; if (l < r.layers.length) { data[o] = r.data[s] || 0; data[o + 1] = r.data[s + 1] || 0; data[o + 2] = r.data[s + 2] || 0; } else data[o] = data[o + 1] = data[o + 2] = 0; data[o + 3] = 1; }
  }
  // a room has brought its own light. If its grid is the one the layout was made for, nothing else has to change (true when index.json was read at the start)
  refresh(r) { if (r.laid !== [...r.n, ...r.gmin.toArray(), ...r.gmax.toArray()].join()) return false; this.write(r, this.H); this.baked.needsUpdate = true; this.shared.uRc.value[r.index].w = r.lampRef ?? 0; return true; }
  // distance from every probe to the nearest wall in every direction. boxes: plan space {x0,y0,z0,x1,y1,z1}
  buildVisibility(boxes) {
    const n = boxes.length, d = new Float32Array(Math.max(1, n) * 8);
    boxes.forEach((b, i) => d.set([b.x0, b.z0, -b.y1, 0, b.x1, b.z1, -b.y0, 0], i * 8));
    const t = new THREE.DataTexture(d, 2, Math.max(1, n), THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true;
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: QV, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { uRg: this.shared.uRg, tBox: { value: t }, uSize: { value: new THREE.Vector2(VW, this.VH) } }, fragmentShader: `#define NR ${this.NR}\n${COMMON}
      out vec4 o; in vec2 vL; flat in int vR; uniform vec4 uRg[NR*3]; uniform highp sampler2D tBox;
      void main(){ vec3 n=uRg[vR*3+2].xyz; vec2 c=floor(vL/${VIS}.), f=fract(vL/${VIS}.); float z=floor(c.y/n.y); vec3 P=uRg[vR*3].xyz+vec3(c.x,c.y-z*n.y,z)/uRg[vR*3+1].xyz, D=octD(f), iD=1./(D+vec3(equal(D,vec3(0.)))*1e-6);
        float best=30.; for(int i=0;i<${n};i++){ vec3 a=(texelFetch(tBox,ivec2(0,i),0).xyz-P)*iD, b=(texelFetch(tBox,ivec2(1,i),0).xyz-P)*iD; vec3 lo=min(a,b), hi=max(a,b); float t0=max(lo.x,max(lo.y,lo.z)), t1=min(hi.x,min(hi.y,hi.z)); if(t1>max(t0,0.) && t0>0.) best=min(best,t0); }
        o=vec4(best); }` });
    const old = this.mesh.geometry; this.mesh.geometry = this.visGeo; this.mesh.material = m; draw(this.renderer, this.scene, this.visRT); this.mesh.geometry = old; this.mesh.material = this.mat; m.dispose(); t.dispose(); this.visReady = true;
  }
  setWeights() { for (const r of this.rooms) for (let l = 0; l < MAXL; l++) this.uW.value[r.index * MAXL + l] = l < r.layers.length ? r.weights[l] : 0; }
  // how far light gets from room to room: product of door openings along the best way
  setConnections(plan, open) {
    const NR = this.NR, c = this.uConn.value; c.fill(0); for (let i = 0; i < NR; i++) c[i * NR + i] = 1;
    const link = (a, b, v) => { const i = this.rooms.byId[a]?.index, j = this.rooms.byId[b]?.index; if (i === undefined || j === undefined) return; c[i * NR + j] = Math.max(c[i * NR + j], v); c[j * NR + i] = c[i * NR + j]; };
    link('hall', 'landing', 1); for (const d of plan.doors) if (d.b !== 'outside') link(d.a, d.b, open(d));
    for (let k = 0; k < NR; k++) for (let i = 0; i < NR; i++) for (let j = 0; j < NR; j++) c[i * NR + j] = Math.max(c[i * NR + j], c[i * NR + k] * c[k * NR + j]);
  }
  update(dt, torchOn) {
    if (torchOn) this.warm = 0.6; else this.warm = Math.max(0, this.warm - (dt || 1));
    const u = this.mat.uniforms, [a, b] = this.rt; u.uOn.value = torchOn && this.visReady ? 1 : 0; u.uBlend.value = dt > 0 && this.started ? 1 - Math.exp(-dt * 22) : 1; u.tPrev.value = a.textures[0]; u.tBaked.value = this.baked; u.tVis.value = this.visRT.texture;
    draw(this.renderer, this.scene, b); this.rt = [b, a]; this.started = true;
    this.shared.tProbeB.value = b.textures[0]; this.shared.tProbeAll.value = b.textures[1];
  }
}
const v2 = (n, vis) => { const a = Array.from({ length: n }, () => new THREE.Vector2()); for (const i of vis) a[i.r.index].set(i.x, i.y); return a; };
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
function draw(r, s, t) { const o = r.autoClear; r.autoClear = false; r.setRenderTarget(t); r.render(s, cam); r.autoClear = o; }
