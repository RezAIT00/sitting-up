import { OBJ_VERT } from './batch.js';
// Shared shader text. One surface shader for everything, see material.js for the switches.
export const REFL = { w: 400, h: 264, rough: [0, 0.18, 0.35, 0.55, 0.8, 1], size: [256, 128, 64, 32, 16, 16], x: [4, 268, 268, 340, 380, 380], y: [4, 4, 140, 140, 140, 164] };

export const COMMON = /* glsl */`
#define PI 3.14159265359
float lum(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }
float sq(float x){ return x*x; }
vec2 octE(vec3 n){ n /= abs(n.x)+abs(n.y)+abs(n.z); vec2 o = n.y>=0. ? n.xz : (1.-abs(n.zx))*vec2(n.x>=0.?1.:-1., n.z>=0.?1.:-1.); return o*.5+.5; }
vec3 octD(vec2 u){ u = u*2.-1.;
  if(u.x>1.){ u.x=2.-u.x; u.y=-u.y; } else if(u.x<-1.){ u.x=-2.-u.x; u.y=-u.y; }
  if(u.y>1.){ u.y=2.-u.y; u.x=-u.x; } else if(u.y<-1.){ u.y=-2.-u.y; u.x=-u.x; }
  vec3 n=vec3(u.x, 1.-abs(u.x)-abs(u.y), u.y); if(n.y<0.) n.xz=(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1., n.z>=0.?1.:-1.); return normalize(n); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*vnoise(p); p=p*2.03+17.1; a*=.5; } return s; }
`;

// Everything that is the same for all materials: one block on the card, sent once per pass (order and sizes must match blockOf)
export const SHARED = /* glsl */`
layout(std140) uniform Shared { vec4 uRg[NR*3]; vec4 uRb[NR*2]; vec4 uRc[NR]; vec4 uOcc[NOCC]; vec4 uLP[24]; vec4 uLC[24]; mat4 uPlM; vec4 uPlane; vec4 uTK; vec3 uTP; vec3 uTC; vec3 uTX; vec3 uTY; vec3 uTD; vec3 uSky; vec2 uPA; float uExposure; float uEnc; float uOccN; };
`;
const KEYS = ['uRg', 'uRb', 'uRc', 'uOcc', 'uLP', 'uLC', 'uPlM', 'uPlane', 'uTK', 'uTP', 'uTC', 'uTX', 'uTY', 'uTD', 'uSky', 'uPA', 'uExposure', 'uEnc', 'uOccN'];
export function blockOf(shared, UniformsGroup) { const g = new UniformsGroup(); g.setName('Shared'); for (const k of KEYS) g.add(shared[k]); return g; }
export const loose = (shared) => Object.fromEntries(Object.entries(shared).filter(([k]) => !KEYS.includes(k)));          // the rest: textures

export const ENCODE = /* glsl */`
vec3 encHdr(vec3 c){ c=max(c,0.); if(uEnc<.5) return min(c, vec3(6e4)); c*=uExposure; return c/(1.+max(c.r,max(c.g,c.b))); }
`;
export const DECODE = /* glsl */`vec3 decHdr(vec3 c){ return c/max(1.-max(c.r,max(c.g,c.b)), 1e-3); }`;

export const ROOMS = /* glsl */`
void findRooms(vec3 P, out int a, out int b, out float wb){
  float da=1e9, db=1e9; a=0; b=0;
  for(int i=0;i<NIN;i++){ vec3 d=max(max(uRb[i*2].xyz-P, P-uRb[i*2+1].xyz), 0.); float e=dot(d,d); if(e<da){ db=da; b=a; da=e; a=i; } else if(e<db){ db=e; b=i; } }
  wb=.5*(1.-clamp((sqrt(db)-sqrt(da))/.12, 0., 1.));
  if(NIN<NR && da>.12){ a=b=NIN; wb=0.; }                 // further than a wall away from every room: the yard
}
vec3 ambCube(sampler2D t, int r, vec3 P, vec3 N){
  vec4 g0=uRg[r*3], g1=uRg[r*3+1], g2=uRg[r*3+2];
  vec3 g=clamp((P-g0.xyz)*g1.xyz, vec3(0.), g2.xyz-1.);
  float z0=floor(g.z), z1=min(z0+1., g2.z-1.), fz=g.z-z0;
  vec3 n2=N*N, o=vec3(0.), s=step(N, vec3(0.)); vec2 org=vec2(g0.w,g1.w)+g.xy+.5;
  vec2 u;
  u=org+vec2((0.+s.x)*g2.x,0.); o+=n2.x*mix(textureLod(t,(u+vec2(0.,z0*g2.y))*uPA,0.).rgb, textureLod(t,(u+vec2(0.,z1*g2.y))*uPA,0.).rgb, fz);
  u=org+vec2((2.+s.y)*g2.x,0.); o+=n2.y*mix(textureLod(t,(u+vec2(0.,z0*g2.y))*uPA,0.).rgb, textureLod(t,(u+vec2(0.,z1*g2.y))*uPA,0.).rgb, fz);
  u=org+vec2((4.+s.z)*g2.x,0.); o+=n2.z*mix(textureLod(t,(u+vec2(0.,z0*g2.y))*uPA,0.).rgb, textureLod(t,(u+vec2(0.,z1*g2.y))*uPA,0.).rgb, fz);
  return o;
}
`;

const T = REFL, arr = (a) => `float[6](${a.map((v) => v.toFixed(4)).join(',')})`;
export const REFLECT = /* glsl */`
uniform highp sampler2DArray tRefl;
const float RR[6]=${arr(T.rough)}; const float RS[6]=${arr(T.size)}; const float RX[6]=${arr(T.x)}; const float RY[6]=${arr(T.y)};
vec3 octTile(int i, int r, vec2 o){ return textureLod(tRefl, vec3((vec2(RX[i],RY[i])+o*RS[i])/vec2(${T.w}.,${T.h}.), float(r)), 0.).rgb; }
vec3 reflDir(int r, vec3 D, float rough){ vec2 o=octE(D); int i=0; for(int k=1;k<5;k++) if(rough>=RR[k]) i=k; float f=clamp((rough-RR[i])/(RR[i+1]-RR[i]),0.,1.); return mix(octTile(i,r,o), octTile(i+1,r,o), f); }
vec3 reflBox(int r, vec3 P, vec3 R, float rough){
  vec3 b0=uRb[r*2].xyz-.03, b1=uRb[r*2+1].xyz+.03; vec3 iR=1./(R+vec3(equal(R,vec3(0.)))*1e-5);
  vec3 t=(mix(b0,b1,step(0.,R))-P)*iR; float d=max(min(t.x,min(t.y,t.z)),0.);
  vec3 D=P+R*d-uRc[r].xyz; return reflDir(r, normalize(mix(D, R, rough*rough)), rough);
}
`;

export const TORCH = /* glsl */`
// uTP uTC uTX uTY uTD uTK: position, colour*strength, right, up, forward; tan(half), source radius, texel, far
uniform sampler2D tCookie; uniform highp sampler2D tRsmN;
vec3 torchUv(vec3 P){ vec3 d=P-uTP; float z=dot(d,uTD); return vec3(vec2(dot(d,uTX),dot(d,uTY))/(max(z,1e-3)*uTK.x)*.5+.5, z); }
float torchDepth(float z){ float n=.06, f=uTK.w; return (f+n)/(f-n)*.5+.5 - (f*n)/((f-n)*z); }
#ifndef IN_VERTEX
uniform highp sampler2DShadow tTS;                                     // Direct3D compares shadows only in pixel shaders
float torchShadow(vec3 u, vec2 px){
  float rad=length(u.xy*2.-1.)*uTK.x, dist=u.z*sqrt(1.+rad*rad), b=0., nb=0.;
  float s=.012/uTK.x/max(u.z,.3)*1.2;
  for(int i=0;i<5;i++){ vec2 o=i==0?vec2(0.):vec2(cos(float(i)*1.571+.4),sin(float(i)*1.571+.4))*s; float d=textureLod(tRsmN,u.xy+o,0.).w; if(d<dist-.06){ b+=d; nb+=1.; } }
  float pen = nb>0. ? uTK.y*max(dist-b/nb,0.)/max(b/nb,.05) : uTK.y*.25;
  float r=clamp(pen/(2.*uTK.x*u.z), uTK.z*1.1, uTK.z*16.), a=ign(px)*6.2832, z=torchDepth(u.z*.9985-.004), sum=0.;
  int n=uPlane.w>.5?min(4,SHADOW_TAPS):SHADOW_TAPS; for(int i=0;i<SHADOW_TAPS;i++){ if(i>=n) break; float q=sqrt((float(i)+.5)/float(n)), t=float(i)*2.39996+a; sum+=textureLod(tTS, vec3(u.xy+vec2(cos(t),sin(t))*q*r, z), 0.); }
  return sum/float(n);
}
#endif
`;

export const VERT = /* glsl */`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
${OBJ_VERT}
out vec3 vP; out vec3 vN; out vec2 vUv0;
#ifdef HAS_UV1
in vec2 uv1; out vec2 vUv1;
#endif
#ifdef LM
flat out float vMv;
#endif
#ifdef HAS_UV2
in vec2 uv2; out vec2 vUv2;
#endif
#ifdef USE_COLOR
out vec3 vCol;
#endif
void main(){
  vUv0=uv;
  #ifdef HAS_UV1
  vUv1=uv1;
  #endif
  #ifdef HAS_UV2
  vUv2=uv2;
  #endif
  #ifdef USE_COLOR
  vCol=color.rgb;
  #endif
  #include <beginnormal_vertex>
  #include <morphinstance_vertex>
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  float mv=0.; vec4 wp=vec4(transformed,1.); mat4 MM=MODEL(mv);
  #ifdef LM
  vMv=mv;
  #endif
  mat3 nm=mat3(MM);
  #ifdef USE_INSTANCING
  wp=instanceMatrix*wp; nm=nm*mat3(instanceMatrix);
  #endif
  wp=MM*wp; vP=wp.xyz; vN=transpose(inverse(nm))*objectNormal;
  gl_Position=projectionMatrix*viewMatrix*wp;
}
`;

// PASS 0 picture, 1 depth only, 2 what the torch sees (for its bounce)
export const FRAG = /* glsl */`
layout(location=0) out vec4 o0;
#if PASS==2
layout(location=1) out vec4 o1;
#endif
in vec3 vP; in vec3 vN; in vec2 vUv0;
#ifdef HAS_UV1
in vec2 vUv1;
#endif
#ifdef HAS_UV2
in vec2 vUv2;
#endif
#ifdef USE_COLOR
in vec3 vCol;
#endif
uniform vec3 uColor, uEmissive; uniform float uOpacity, uRough, uMetal, uCut, uEmW, uTrans; uniform vec2 uNrmS; uniform mat3 uMapM;
uniform sampler2D tMap;
uniform sampler2D tAlpha;
uniform sampler2D tNrm;
uniform sampler2D tOrm;
#ifdef HAS_MACRO
uniform sampler2D tMacro;
#endif
uniform sampler2D tEmap;
${COMMON}
vec4 baseCol(vec2 uv, out float dR){
  vec4 c=vec4(uColor,uOpacity); dR=0.;
    c*=texture(tMap,uv);
    c.a*=texture(tAlpha,uv).g;
  #ifdef USE_COLOR
  c.rgb*=vCol;
  #endif
  #ifdef HAS_MACRO
  vec4 m=texture(tMacro,vUv2); c.rgb=min(c.rgb*m.rgb/.2140, vec3(.95)); dR=m.a-.5;
  #endif
  return c;
}
#if PASS==1
void main(){
  #ifdef CUT
  float dR; if(baseCol((uMapM*vec3(vUv0,1.)).xy,dR).a<uCut) discard;
  #endif
  o0=vec4(1.);
}
#else
${SHARED}
${ENCODE}
${ROOMS}
${TORCH}
#if PASS==2
void main(){
  float dR; vec4 b=baseCol((uMapM*vec3(vUv0,1.)).xy,dR);
  #ifdef CUT
  if(b.a<uCut) discard;
  #endif
  vec3 u=torchUv(vP); int ra,rb; float wb; vec3 N=normalize(vN)*(gl_FrontFacing?1.:-1.); findRooms(vP+N*.1,ra,rb,wb);
  o0=vec4(b.rgb*(1.-uMetal*.5)*textureLod(tCookie,u.xy,0.).r, float(ra)); o1=vec4(N, length(vP-uTP));
}
#else
${REFLECT}
uniform sampler2D tProbeAll, tProbeB;
#ifdef LM
flat in float vMv;
#endif
#ifdef LM
uniform highp sampler2DArray tLmE; uniform highp sampler2DArray tLmW; uniform float uLw[MAXL]; uniform int uLN; uniform float uHasW; uniform int uRoom;
#endif
uniform sampler2D tPlanar;
float contact(vec3 P, vec3 N){ float o=1.; for(int i=0;i<NOCC;i++){ if(float(i)>=uOccN) break; vec3 d=uOcc[i].xyz-P; float l2=dot(d,d), r=uOcc[i].w; if(l2>r*r*36.) continue; float l=sqrt(l2), h=max(l/r,1.); o*=1.-clamp((dot(N,d)/l*.75+.25)/(h*h),0.,1.)*.85*smoothstep(.55,.95,l/r); } return o; }
// the small sharp highlight of real lamps. Whether a lamp reaches this spot is read from the baked light: as bright as the lamp alone would make it = it does
vec3 lamps(int r, vec3 P, vec3 N, vec3 Ng, vec3 V, float NV, float rough, vec3 F0, float e){
  int s=int(uRc[r].w+.5), n=s&7; s>>=3; vec3 o=vec3(0.);
  for(int i=0;i<4;i++){ if(i>=n) break; vec3 I=uLC[s+i].rgb; float Il=lum(I); if(Il<=1e-5) continue;
    vec3 L=uLP[s+i].xyz-P; float d2=dot(L,L), d=sqrt(d2), r0=uLP[s+i].w; L/=d; float nl=dot(N,L), g=dot(Ng,L); if(nl<=0.||g<=0.) continue;
    float irr=1./(d2+r0*r0), vis=smoothstep(.55,1.,e*PI/max(Il*irr*nl,1e-6))*smoothstep(0.,.05,g); if(vis<=0.) continue;
    vec3 H=normalize(L+V); float NH=max(dot(N,H),0.), VH=max(dot(V,H),0.), a=max(rough*rough,.0015), w=min(a+r0/(2.*d),1.), aa=w*w, k=sq(a/w);
    float D=k*aa/(PI*sq(NH*NH*(aa-1.)+1.)), G=.5/(nl*sqrt(NV*NV*(1.-aa)+aa)+NV*sqrt(nl*nl*(1.-aa)+aa)+1e-4);
    o+=I*irr*vis*nl*min(D*G,1./(PI*r0*r0*irr*nl))*(F0+(1.-F0)*pow(1.-VH,5.)); }
  return o; }
vec3 bump(vec3 P, vec3 N, vec2 uv, vec3 n){
  vec3 q0=dFdx(P), q1=dFdy(P); vec2 s0=dFdx(uv), s1=dFdy(uv); vec3 a=cross(q1,N), b=cross(N,q0);
  vec3 T=a*s0.x+b*s1.x, B=a*s0.y+b*s1.y; float d=max(dot(T,T),dot(B,B)), s=d==0.?0.:inversesqrt(d); return normalize(T*(n.x*s)+B*(n.y*s)+N*n.z);
}
void main(){
  vec2 uv=(uMapM*vec3(vUv0,1.)).xy; float dR; vec4 base=baseCol(uv,dR);
  #ifdef CUT
  base.a=clamp((base.a-uCut)/max(fwidth(base.a),1e-4)+.5,0.,1.); if(base.a<=0.) discard;
  #endif
  float side=gl_FrontFacing?1.:-1.; vec3 Ng=normalize(vN)*side, N=Ng, V=normalize(cameraPosition-vP);
  float rough=uRough, metal=uMetal;
    vec3 orm=texture(tOrm,uv).rgb; rough*=orm.g; metal*=orm.b;
  rough=clamp(rough+dR,.03,1.);
    vec3 nt=texture(tNrm,uv).xyz*2.-1.; nt.xy*=uNrmS*side; N=bump(vP,Ng,uv,normalize(nt));
  vec3 dx=dFdx(N), dy=dFdy(N); float a2=sq(rough*rough)+min(.5*(dot(dx,dx)+dot(dy,dy)),.18); rough=sqrt(sqrt(min(a2,1.)));   // no sparkle from small bumps
  float NV=clamp(dot(N,V),1e-3,1.);
  vec3 alb=base.rgb*(1.-metal), F0=mix(vec3(.04),base.rgb,metal);

  int ra,rb; float wb;
  #ifdef LM
  ra=rb=uRoom; wb=0.;
  #else
  findRooms(vP+Ng*.15,ra,rb,wb);
  #endif
  vec3 Pp=vP+Ng*.12, E=vec3(0.), Eb=vec3(0.);
  #ifdef LM
  vec2 lt=vUv1*vec2(textureSize(tLmE,0).xy), lx=dFdx(lt), ly=dFdy(lt); float ld=max(.5*log2(max(max(dot(lx,lx),dot(ly,ly)),1e-8)),0.);   // own mip choice: dark layers are really skipped and the compiler need not unroll
  for(int i=0;i<MAXL;i++){ if(i>=uLN) break; if(uLw[i]<=0.) continue; vec3 e=textureLod(tLmE,vec3(vUv1,float(i)),ld).rgb*uLw[i]; if(uHasW>0. && uPlane.w<.5){ vec3 w=(textureLod(tLmW,vec3(vUv1,float(i)),max(ld-1.,0.)).rgb*2.-1.)*uHasW; e*=clamp(1.+dot(w,N-Ng),0.,3.); } E+=e; }
  E+=ambCube(tProbeB,ra,Pp,N);
  if(vMv>0.){ int pa,pb; float pw; findRooms(vP+Ng*.15,pa,pb,pw); vec3 Em=ambCube(tProbeAll,pa,Pp,N); if(pw>0.) Em=mix(Em, ambCube(tProbeAll,pb,Pp,N), pw); E=mix(E,Em,vMv); if(vMv>.5){ ra=pa; rb=pb; wb=pw; } }     // moved away from where it was baked
  #else
  E=ambCube(tProbeAll,ra,Pp,N); if(wb>0.) E=mix(E, ambCube(tProbeAll,rb,Pp,N), wb);
  if(uTrans>0.){ vec3 Et=ambCube(tProbeAll,ra,vP-Ng*.12,-N); if(wb>0.) Et=mix(Et, ambCube(tProbeAll,rb,vP-Ng*.12,-N), wb); E+=Et*uTrans*.6; }
  #endif

  #ifdef FROST
  { vec3 Q=vP-Ng*.35; int fa,fb; float fw; findRooms(Q,fa,fb,fw); vec3 o=max(max(uRb[fa*2].xyz-Q,Q-uRb[fa*2+1].xyz),0.); vec3 Et=dot(o,o)>.02?uSky:ambCube(tProbeAll,fa,Q,-N); E=E*.10+Et*.75; }   // frosted glass: light from behind comes through, light from here hardly comes back
  #endif
  if(uOccN>0.) E*=contact(vP,Ng);
  vec3 R=reflect(-V,N); float hz=clamp(1.+dot(R,Ng),0.,1.); hz*=hz;
  bool lite=uPlane.w>.5;                                                      // the floor's mirror picture gets blurred anyway: no fine bumps of light, no sharp reflections in it
  vec3 Lw=octTile(5,ra,octE(N)), Li=Lw; if(!lite){ Li=reflBox(ra,vP,R,rough); if(wb>0.) Li=mix(Li, reflBox(rb,vP,R,rough), wb); }
  float Lr=lum(Lw), occ=clamp(lum(E)/max(Lr,1e-5),0.,1.6); Li*=hz*mix(1.,occ,.35+.65*smoothstep(.05,.45,rough)); float own=1.;
  if(uPlane.y>0. && abs(vP.y-uPlane.x)<.02 && Ng.y>.9 && rough<.8){
    vec4 q=uPlM*vec4(vP,1.); vec2 su=q.xy/q.w+(N.xz-Ng.xz)*vec2(1.,-1.)*.05; float lo=clamp(rough*rough*11.,0.,5.), st=rough*rough*.10; vec3 pc=vec3(0.);
    for(int i=-2;i<=2;i++){ vec3 e=textureLod(tPlanar,su+vec2(0.,float(i)*st),lo).rgb; pc+=e*(i==0?.32:abs(i)==1?.22:.12); } pc=pc/max(1.-max(pc.r,max(pc.g,pc.b)),1e-3)/uExposure;
    own=smoothstep(.5,.8,rough); Li=mix(pc*hz,Li,own);
  }
  vec4 rr=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a4=min(rr.x*rr.x,exp2(-9.28*NV))*rr.x+rr.y; vec2 AB=vec2(-1.04,1.04)*a4+rr.zw;
  vec3 spec=Li*(F0*AB.x+AB.y), dif=alb*E; if(own>0. && !lite) spec+=own*lamps(ra,vP,N,Ng,V,NV,rough,F0,lum(E));     // the floor sees the lamps in its own mirror picture

  if(uTC.r>0.){
    vec3 u=torchUv(vP+Ng*(.0025+.012*(1.-abs(dot(Ng,normalize(uTP-vP)))))*clamp(length(uTP-vP)*.4,.4,2.));   // a step off the surface: no stripes at flat angles
    if(u.z>.06 && all(greaterThan(u.xy,vec2(0.))) && all(lessThan(u.xy,vec2(1.)))){
      float ck=texture(tCookie,u.xy).r-.0005;                               // runs out to nothing: a cut would show as a line close by
      if(ck>0.){
        vec3 L=uTP-vP; float d2=dot(L,L); L*=inversesqrt(d2); float NL=dot(N,L), NgL=dot(Ng,L), back=max(-NgL,0.);
        if(NgL>0.||uTrans>0.){
          float sh=torchShadow(u,gl_FragCoord.xy); vec3 I=uTC*ck*sh/(d2+.02);
          float nl=max(NL,0.)*smoothstep(0.,.08,NgL);
          dif+=alb*I*(nl+uTrans*.45*back)/PI;
          vec3 H=normalize(L+V); float NH=max(dot(N,H),0.), VH=max(dot(V,H),0.), a=max(rough*rough,.0025), aa=a*a;
          float D=aa/(PI*sq(NH*NH*(aa-1.)+1.)), G=.5/(nl*sqrt(NV*NV*(1.-aa)+aa)+NV*sqrt(nl*nl*(1.-aa)+aa)+1e-4);
          vec3 F=F0+(1.-F0)*pow(1.-VH,5.); spec+=min(D*G,2e3)*F*I*nl;
        }
      }
    }
  }
  vec3 em=uEmissive*uEmW;
    em*=texture(tEmap,uv).rgb;
  float al=base.a; vec3 c;
  #ifdef GLASS
  float Fg=.04+.96*pow(1.-NV,5.);
  #ifdef PLASTIC
  dif=vec3(0.); al=0.; spec*=.8;                                              // clear film: only its folds and highlights
  #endif
  c=dif*al+spec+em; al=clamp(al*.25+Fg,0.,1.);     // premultiplied: the pane adds its reflection to what is behind it
  o0=vec4(encHdr(c), al);
  #else
  c=dif+spec+em; o0=vec4(encHdr(c), al);
  #endif
}
#endif
#endif
`;
