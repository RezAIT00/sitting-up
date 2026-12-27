// What hangs in the air: dust that only shows where the torch or a lamp hits it, and snow outside the windows.
import * as THREE from 'three';
import { loose, COMMON, SHARED, ENCODE, ROOMS, TORCH } from './glsl.js';

export class Air {
  constructor(scene, shared, defs, plan) {
    this.scene = scene; const quad = (n) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); let k = 7; const rnd = () => (k = (k * 16807) % 2147483647) / 2147483647; for (let i = 0; i < s.length; i++) s[i] = rnd(); g.setAttribute('seed', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n; return g; };
    const r = Object.values(plan.rooms ?? {}).filter((q) => q.z >= 0), x0 = Math.min(...r.map((q) => q.rect[0])) - 0.3, x1 = Math.max(...r.map((q) => q.rect[2])) + 0.3, y0 = Math.min(...r.map((q) => q.rect[1])) - 0.3, y1 = Math.max(...r.map((q) => q.rect[3])) + 0.3;
    const make = (n, snow) => {
      const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { ...loose(shared), uT: { value: 0 }, uPx: { value: new THREE.Vector2() }, uHouse: { value: new THREE.Vector4(x0, -y1, x1, -y0) } }, defines: { ...defs, SHADOW_TAPS: 1, ...(snow ? { SNOW: '' } : {}) },
        vertexShader: `#define IN_VERTEX
${COMMON}${SHARED}${ROOMS}${TORCH} in vec4 seed; uniform float uT; uniform vec2 uPx; uniform vec4 uHouse; uniform sampler2D tProbeAll; out vec2 q; out vec3 c;
          void main(){ q=position.xy; vec3 B, p=seed.xyz;
          #ifdef SNOW
            B=vec3(14.,9.,14.); p*=B; p+=vec3(.55*uT+.35*sin(uT*.7+seed.w*40.), -uT*(.75+seed.w*.5), .2*uT+.3*cos(uT*.6+seed.x*50.)); float R=.0035+.004*seed.w;
          #else
            B=vec3(3.6,2.4,3.6); p*=B; p+=.05*vec3(sin(uT*.21+seed.w*90.),sin(uT*.17+seed.x*70.)-uT*.10*seed.w,cos(uT*.19+seed.y*80.))+vec3(.012,-.006,.008)*uT; float R=.00016+.00034*seed.w*seed.w;
          #endif
            p=cameraPosition+mod(p-cameraPosition,B)-B*.5; vec4 v=viewMatrix*vec4(p,1.); float z=max(-v.z,.02), px=R*projectionMatrix[1][1]/z/uPx.y, s=max(px,.75); v.xy+=position.xy*R*(s/px);
            float a=min(1.,px*px/(s*s))*smoothstep(.12,.4,z)*(1.-smoothstep(.36,.5,length((p-cameraPosition)/B)));      // smaller than a pixel: fainter, not smaller
            int ra,rb; float wb; findRooms(p,ra,rb,wb); vec3 L=ambCube(tProbeAll,ra,p,vec3(0.,1.,0.));
          #ifdef SNOW
            if(p.x>uHouse.x&&p.x<uHouse.z&&p.z>uHouse.y&&p.z<uHouse.w) a=0.; c=L*2.2*a;
          #else
            if(NIN<NR&&ra==NIN) a=0.; c=L*.25*a; if(uTC.r>0.){ vec3 u=torchUv(p); if(u.z>.08&&all(greaterThan(u.xy,vec2(0.)))&&all(lessThan(u.xy,vec2(1.)))){ float d=length(p-uTP); c+=uTC*textureLod(tCookie,u.xy,0.).r*step(d-.04, textureLod(tRsmN,u.xy,0.).w)/(d*d+.15)*.55*a; } }
          #endif
            gl_Position=a>0.?projectionMatrix*v:vec4(2.,2.,2.,1.); }`,
        uniformsGroups: [shared.block], fragmentShader: `${SHARED}${ENCODE} layout(location=0) out vec4 o; in vec2 q; in vec3 c; void main(){ float r=dot(q,q); if(r>1.) discard; vec3 e=c*(1.-r)*(1.-r)*1.6*uExposure; o=vec4(e/(1.+max(e.r,max(e.g,e.b))),0.); }` });
      const x = new THREE.Mesh(quad(n), m); x.frustumCulled = false; x.userData.engine = true; x.renderOrder = 50; x.visible = false; x.name = snow ? 'snow' : 'dust'; x.layers.set(1); scene.add(x); return x;
    };
    this.dust = make(700, false); this.snow = make(5000, true);
  }
  // only in the player's own view (layer 1), snow only when the yard is in view
  update(time, H, outside) { for (const m of [this.dust, this.snow]) { m.material.uniforms.uT.value = time % 3600; m.material.uniforms.uPx.value.set(0, 2 / H); } this.dust.visible = true; this.snow.visible = outside; }
}
