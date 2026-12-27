// What hangs in the air: dust that only shows where the torch or a lamp hits it, and snow outside the windows.
import * as THREE from 'three';
import { loose, COMMON, SHARED, ENCODE, ROOMS, TORCH } from './glsl.js';

export class Air {
  constructor(scene, shared, defs, plan, torch) { this.torch = torch;
    this.scene = scene; const quad = (n) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); let k = 7; const rnd = () => (k = (k * 16807) % 2147483647) / 2147483647; for (let i = 0; i < s.length; i++) s[i] = rnd(); g.setAttribute('seed', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n; return g; };
    const r = Object.values(plan.rooms ?? {}).filter((q) => q.z >= 0), x0 = Math.min(...r.map((q) => q.rect[0])) - 0.3, x1 = Math.max(...r.map((q) => q.rect[2])) + 0.3, y0 = Math.min(...r.map((q) => q.rect[1])) - 0.3, y1 = Math.max(...r.map((q) => q.rect[3])) + 0.3;
    const make = (n, snow) => {
      const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: snow ? THREE.OneMinusSrcAlphaFactor : THREE.OneFactor, uniforms: { ...loose(shared), uT: { value: 0 }, uPx: { value: new THREE.Vector2() }, uHouse: { value: new THREE.Vector4(x0, -y1, x1, -y0) } }, defines: { ...defs, SHADOW_TAPS: 1, ...(snow ? { SNOW: '' } : {}) },
        vertexShader: `#define IN_VERTEX
${COMMON}${SHARED}${ROOMS}${TORCH} in vec4 seed; uniform float uT; uniform vec2 uPx; uniform vec4 uHouse; uniform sampler2D tProbeAll; out vec2 q; out vec3 c; out float k;
          void main(){ q=position.xy; vec3 B, p=seed.xyz;
          #ifdef SNOW
            B=vec3(14.,9.,14.); p*=B; p+=vec3(.16*uT+.28*sin(uT*.55+seed.w*40.), -uT*(.52+seed.w*.38), .07*uT+.24*cos(uT*.47+seed.x*50.)); float R=.0035+.0065*seed.w*seed.w;      // big flakes, nearly no wind: they sink and sway
          #else
            B=vec3(2.6,1.9,2.6); p*=B; p+=.06*vec3(sin(uT*.21+seed.w*90.),sin(uT*.17+seed.x*70.),cos(uT*.19+seed.y*80.))+vec3(.010,-.004-.008*seed.w,.007)*uT; float R=.00020;
          #endif
            p=cameraPosition+mod(p-cameraPosition,B)-B*.5; vec4 v=viewMatrix*vec4(p,1.); float z=max(-v.z,.02), px=R*projectionMatrix[1][1]/z/uPx.y, s=max(px,1.4); v.xy+=position.xy*R*(s/px);
            float a=min(1.,px*px/(s*s))*smoothstep(.12,.4,z)*(1.-smoothstep(.36,.5,length((p-cameraPosition)/B)));      // smaller than a pixel: fainter, not smaller
          #ifndef SNOW
            { float blur=(.0011+.0022*seed.w)*abs(1./z-.45)*.5*projectionMatrix[1][1]/uPx.y; s=max(sqrt(px*px+blur*blur),2.2); v.xy=(viewMatrix*vec4(p,1.)).xy+position.xy*s*z*uPx.y/projectionMatrix[1][1]; a=smoothstep(.10,.3,z)*(1.-smoothstep(.3,.46,length((p-cameraPosition)/B)))*(.25+.75*seed.w)/(s*s); }      // out of focus: the closer, the larger and fainter
          #endif
            int ra,rb; float wb; findRooms(p,ra,rb,wb); vec3 L=ambCube(tProbeAll,ra,p,vec3(0.,1.,0.));
          #ifdef SNOW
            if(p.x>uHouse.x&&p.x<uHouse.z&&p.z>uHouse.y&&p.z<uHouse.w) a=0.; vec3 sk=mix(vec3(lum(uSky)),uSky,.5); c=max(.5*L+.5*ambCube(tProbeAll,ra,p,vec3(0.,-1.,0.)),min(sk*2.6,sk*1.25+.006))*.85*a; k=a;      // it covers what is behind it and is as bright as the light that falls on it: pale before the trees, grey before the morning sky
          #else
            k=0.; c=vec3(0.); if(NIN<NR&&ra==NIN) a=0.; else if(uTC.r>0.){ vec3 u=torchUv(p); if(u.z>abs(uTK.y)+.02&&all(greaterThan(u.xy,vec2(0.)))&&all(lessThan(u.xy,vec2(1.)))){ float d=length(p-uTP); c=uTC*cook(u.xy,0.)*step(d-.04, textureLod(tRsmN,u.xy,0.).w)/(d*d+.4)*.11*a; c*=min(1.,.045/max(lum(c)*uExposure,1e-6)); } } if(c.r<=0.) a=0.;      // only in the beam, and never bright enough to be a dot
          #endif
            gl_Position=a>0.?projectionMatrix*v:vec4(2.,2.,2.,1.); }`,
        uniformsGroups: [shared.block], fragmentShader: `${SHARED}${ENCODE} layout(location=0) out vec4 o; in vec2 q; in vec3 c; in float k; void main(){ float r=dot(q,q); if(r>1.) discard; float s=k>0.?(1.-r)*(1.-r)*(1.+.6*r):(1.-r)*(1.-r)*1.6; vec3 e=c*uExposure; e/=1.+max(e.r,max(e.g,e.b)); o=vec4(e*s,k*s*.85); }` });
      // snow falls behind the panes: it is drawn before them (like the icicles, index.js register), else a flake wipes the mirror image off the glass and turns into a dark dot
      const x = new THREE.Mesh(quad(n), m); x.frustumCulled = false; x.userData.engine = true; x.renderOrder = snow ? -1 : 50; x.visible = false; x.name = snow ? 'snow' : 'dust'; x.layers.set(1); scene.add(x); return x;
    };
    this.dust = make(2200, false); this.snow = make(5000, true);
  }
  // only in the player's own view (layer 1), snow only when the yard is in view
  update(time, H, outside) { for (const m of [this.dust, this.snow]) { m.material.uniforms.uT.value = time % 3600; m.material.uniforms.uPx.value.set(0, 2 / H); } this.dust.visible = this.torch.k > 0; this.snow.visible = outside; }
}
