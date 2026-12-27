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
layout(std140) uniform Shared { vec4 uRg[NR*3]; vec4 uRb[NR*2]; vec4 uRc[NR]; vec4 uOcc[NOCC]; vec4 uLP[24]; vec4 uLC[24]; mat4 uPlM; vec4 uPlane; vec4 uTK; vec4 uQ; vec3 uTP; vec3 uTC; vec3 uTX; vec3 uTY; vec3 uTD; vec3 uSky; vec4 uCv; vec2 uPA; float uExposure; float uEnc; float uOccN; };
`;
const KEYS = ['uRg', 'uRb', 'uRc', 'uOcc', 'uLP', 'uLC', 'uPlM', 'uPlane', 'uTK', 'uQ', 'uTP', 'uTC', 'uTX', 'uTY', 'uTD', 'uSky', 'uCv', 'uPA', 'uExposure', 'uEnc', 'uOccN'];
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

// for things that move: all six sides of the light cube, and what a surface facing N gets from them. Soft in angle and from place to place: the only hard light on a body is the
// torch. (Tried and thrown out: taking one lamp direction out of the cube. On her sheet under the hall lamp it made hard flecks like chrome)
export const SHAPE = /* glsl */`
void faces(sampler2D t, int r, vec3 P, out vec3 f[6]){
  vec4 g0=uRg[r*3], g1=uRg[r*3+1], g2=uRg[r*3+2]; vec3 g=clamp((P-g0.xyz)*g1.xyz, vec3(0.), g2.xyz-1.); float z0=floor(g.z), z1=min(z0+1., g2.z-1.), fz=g.z-z0; vec2 org=vec2(g0.w,g1.w)+g.xy+.5;
  for(int i=0;i<6;i++){ vec2 u=org+vec2(float(i)*g2.x,0.); f[i]=mix(textureLod(t,(u+vec2(0.,z0*g2.y))*uPA,0.).rgb, textureLod(t,(u+vec2(0.,z1*g2.y))*uPA,0.).rgb, fz); }
}
vec3 cube(vec3 f[6], vec3 N){ vec3 q=N*N; return q.x*(N.x>0.?f[0]:f[1])+q.y*(N.y>0.?f[2]:f[3])+q.z*(N.z>0.?f[4]:f[5]); }
uniform highp sampler2DArray tUnd;
// baked light of the surface right below (under.js): rgb, and how far below it is
vec4 under(int r, vec3 P){
  if(uRb[r*2].w<=0.) return vec4(0.,0.,0.,9.); vec2 q=uRb[r*2+1].xz-uRb[r*2].xz, u=(P.xz-uRb[r*2].xz)/q; vec4 s=vec4(0.); float n=0.;
  for(int i=0;i<5;i++){ vec2 o=i==0?vec2(0.):vec2(i<3?1.:-1.,i==1||i==3?1.:-1.)*.018; vec4 e=textureLod(tUnd,vec3(clamp(u+o/q,0.,1.),float(r)),0.); float w=e.a<-40.?0.:e.a>P.y+.07?.02:1.; s+=e*w; n+=w; }
  return n<.01?vec4(0.,0.,0.,9.):vec4(s.rgb/n, P.y-s.a/n);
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
// uTP uTC uTX uTY uTD uTK: position, colour*strength, right, up, forward; near end of the shadow picture, where the light begins for his own hand (the glass of the lamp; negative: somebody else's lamp, left exactly as it is), how far the beam is opened, far
#define TPX (1./2048.)
uniform sampler2D tCookie; uniform highp sampler2D tRsmN;
float cook(vec2 u, float lod){ vec2 s=u*2.-1.; return textureLod(tCookie,s/uTK.z*.5+.5,lod).r*(1.-smoothstep(.72,.99,length(s))); }
// close up the lamp is hundreds of times brighter than the room, and no eye or camera shows both. The light is held back, not what the cloth makes of it: so folds stay folds in the middle of the beam.
// w: how light the surface is. From 3.5 m on nearly nothing is held back
float held(vec3 I, float w, float d){ if(uTK.y<0.) return 1.; float x=lum(I)*w*uExposure/PI, k=mix(.22,1.2,smoothstep(1.4,4.,d)); return x>k?k*(1.+log(x/k))/x:1.; }
vec3 torchUv(vec3 P){ vec3 d=P-uTP; float z=dot(d,uTD); return vec3(vec2(dot(d,uTX),dot(d,uTY))/(max(z,1e-3)*1.)*.5+.5, z); }
float torchDepth(float z){ float n=uTK.x, f=uTK.w; return (f+n)/(f-n)*.5+.5 - (f*n)/((f-n)*z); }
#ifndef IN_VERTEX
uniform highp sampler2DShadow tTS;                                     // Direct3D compares shadows only in pixel shaders
float torchShadow(vec3 u, vec2 px, float fw, float B){                 // fw: one picture point in the shadow picture, the edge is never sharper than that. B: how bright the spot is without shadow
  float rad=length(u.xy*2.-1.)*1., dist=u.z*sqrt(1.+rad*rad), b=0., nb=0.;
  float s=.012/1./max(u.z,.3)*1.2;
  for(int i=0;i<5;i++){ vec2 o=i==0?vec2(0.):vec2(cos(float(i)*1.571+.4),sin(float(i)*1.571+.4))*s; float d=textureLod(tRsmN,u.xy+o,0.).w; if(d<dist-.06){ b+=d; nb+=1.; } }
  float pen = nb>0. ? .022*max(dist-b/nb,0.)/max(b/nb,.05) : .022*.25;
  float r=1.2*clamp(max(pen/(2.*1.*u.z), fw), TPX*1.1, TPX*16.), a=ign(px)*6.2832, z=torchDepth(u.z*.9985-.004), sum=0., ws=0.;
  int n=min(SHADOW_TAPS, uPlane.w>.5?4:int(uQ.x)); for(int i=0;i<SHADOW_TAPS;i++){ if(i>=n) break; float q=(float(i)+.5)/float(n), t=float(i)*2.39996+a, w=1.-.85*q; q=sqrt(q); sum+=w*textureLod(tTS, vec3(u.xy+vec2(cos(t),sin(t))*q*r, z), 0.); ws+=w; }      // the rim counts little: it must fade out, not end in steps
  sum/=ws; float hard=1.-smoothstep(2.,7.,r/max(fw,1e-6));
  return mix(sum, sum/(1.+B*(1.-sum)), hard);                          // close by the light is many times whiter than white: a tenth of it is still white, so a one-point edge has to be smooth in the finished picture, not in the light
}
// how much torch light comes through a thin part (ear, nostril, eyelid, finger edge): the way inside is measured in four steps, red gets furthest
vec3 torchThrough(vec3 u){ vec3 s=vec3(0.); float t=.0015; for(int i=0;i<4;i++){ float l=textureLod(tTS,vec3(u.xy,torchDepth(max(u.z-t,uTK.x+.01))),0.); s+=l*(exp(-t/vec3(.0070,.0021,.0012))-(i<3?exp(-t*2.2/vec3(.0070,.0021,.0012)):vec3(0.))); t*=2.2; } return s; }
// what the air itself shows of the beam: six places along the line of sight, spread by the angle seen from the lamp (that takes the 1/d2 out of the sum)
vec3 beamAir(vec3 P, vec2 px){
  if(uTC.r<=0.||uQ.y<=0.) return vec3(0.);
  vec3 D=P-cameraPosition; float T=length(D); D/=T; T=min(T,9.); float tc=dot(uTP-cameraPosition,D), h=max(length(cameraPosition+D*tc-uTP),.22), a0=atan(-tc/h), a1=atan((T-tc)/h), j=fract(ign(px)+uQ.w), s=0.;
  for(int i=0;i<8;i++){ vec3 X=cameraPosition+D*(tc+h*tan(mix(a0,a1,(float(i)+j)/8.))), u=torchUv(X); if(u.z<abs(uTK.y)-.03||any(lessThan(u.xy,vec2(0.)))||any(greaterThan(u.xy,vec2(1.)))) continue; float far=textureLod(tRsmN,u.xy,0.).w; if(far>0.&&far<length(X-uTP)-.02) continue; s+=cook(u.xy,1.); }
  return uTC*s/8.*(a1-a0)/h*uQ.y*.00016;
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
in vec2 uv1; centroid out vec2 vUv1;                                      // centroid: on a face narrower than a picture point the middle lies beside it, and beside it in the light map lies something else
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
#ifdef HAS_COTTON
in float cottonTransmission; out float vCt;
#endif
#ifdef HAS_HOLLOW
in float hollow; out float vHo;
#endif
void main(){
  vUv0=uv;
  #ifdef HAS_COTTON
  vCt=cottonTransmission;
  #endif
  #ifdef HAS_HOLLOW
  vHo=hollow;
  #endif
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
centroid in vec2 vUv1;
#endif
#ifdef HAS_UV2
in vec2 vUv2;
#endif
#ifdef USE_COLOR
in vec3 vCol;
#endif
#ifdef HAS_COTTON
in float vCt;                                                            // 0: a body stands right behind the cloth, nothing comes through. 1: it hangs free
#define TRANS (uTrans*clamp(vCt,0.,1.))
#else
#define TRANS uTrans
#endif
#ifdef HAS_HOLLOW
in float vHo;                                                            // how much of the room a hollow (eye socket under the cloth) still sees: 1 all, 0 nothing. Only soft light, not the torch
#endif
uniform vec3 uColor, uEmissive; uniform float uOpacity, uRough, uMetal, uCut, uEmW, uTrans, uSpec; uniform vec2 uNrmS; uniform mat3 uMapM;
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
  #ifndef LM
    c.a*=texture(tAlpha,uv).g;                                               // room files have none, and a shader may only read 16 pictures
  #endif
  #ifdef USE_COLOR
  c.rgb*=vCol;
  #endif
  #ifdef HAS_MACRO
  vec4 m=texture(tMacro,vUv2); c.rgb=min(c.rgb*m.rgb/.2140, vec3(.95)); dR=m.a-.5;
  #endif
  return c;
}
// 0 close up, 1 where a point of the picture is smaller than a point on the screen: lace then turns into a thin veil instead of falling apart
float far1(vec2 uv){ vec2 s=vec2(textureSize(tMap,0)), a=dFdx(uv)*s, b=dFdy(uv)*s; return smoothstep(-1.,1.,.5*log2(max(max(dot(a,a),dot(b,b)),1e-8))); }
#if PASS==1
void main(){
  #ifdef CUT
  float dR; vec2 uv=(uMapM*vec3(vUv0,1.)).xy; float a=baseCol(uv,dR).a; if(a<mix(uCut,.5*ign(gl_FragCoord.xy)+.1,far1(uv))) discard;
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
  if(b.a<mix(uCut,.5*ign(gl_FragCoord.xy)+.1,far1((uMapM*vec3(vUv0,1.)).xy))) discard;
  #endif
  vec3 u=torchUv(vP); int ra,rb; float wb; vec3 N=normalize(vN)*(gl_FrontFacing?1.:-1.); findRooms(vP+N*.1,ra,rb,wb);
  o0=vec4(b.rgb*(1.-uMetal*.5)*cook(u.xy,0.), float(ra)); o1=vec4(N, length(vP-uTP));
}
#else
${REFLECT}
uniform sampler2D tProbeAll, tProbeB;
#ifdef LM
flat in float vMv; uniform sampler2D tCov;
#else
${SHAPE}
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
  base.a=mix(clamp((base.a-uCut)/max(fwidth(base.a),1e-4)+.5,0.,1.),base.a,far1(uv)); base.a=clamp(base.a+(ign(gl_FragCoord.xy)-.5)*.25*step(.02,base.a),0.,1.); if(base.a<=.02) discard;
  #endif
  float side=gl_FrontFacing?1.:-1.; vec3 Ng=normalize(vN)*side, N=Ng, V=normalize(cameraPosition-vP);
  float rough=uRough, metal=uMetal;
    vec3 orm=texture(tOrm,uv).rgb; rough*=orm.g; metal*=orm.b;
  rough=clamp(rough+dR,.03,1.);
    vec3 nt=texture(tNrm,uv).xyz*2.-1.; nt.xy*=uNrmS*side; N=bump(vP,Ng,uv,normalize(nt));
  vec3 dx=dFdx(N), dy=dFdy(N); float a2=sq(rough*rough)+min(.5*(dot(dx,dx)+dot(dy,dy)),.18); rough=sqrt(sqrt(min(a2,1.)));   // no sparkle from small bumps
  #ifdef GLASS
  metal=0.;                                                                   // smears on a pane came in as half metal: the photos on the stairs lay behind grey clouds
  #endif
  #if defined(GLASS) && !defined(PLASTIC)
  N=normalize(mix(Ng,N,.2)); rough=clamp(rough,.2,.34);                            // the ripples of an old pane only bend a lamp's mirror image, they do not tear it: a soft round glow
  #endif
  #ifdef SKIN
  float pore=1.; { rough=max(rough,.46); vec2 pu=uv*760.; float fd=1.-smoothstep(.25,.7,max(length(dFdx(pu)),length(dFdy(pu)))); if(fd>0.) pore=mix(1.,smoothstep(.12,.75,vnoise(pu)*.6+vnoise(pu*2.3+7.)*.4)*1.7,fd); }
  #endif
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
  for(int i=0;i<MAXL;i++){ if(i>=uLN) break; if(uLw[i]<=0.) continue; vec3 e=textureLod(tLmE,vec3(vUv1,float(i)),ld).rgb*uLw[i]; if(uHasW>0. && uPlane.w<.5 && uQ.z<.5){ vec3 w=(textureLod(tLmW,vec3(vUv1,float(i)),max(ld-1.,0.)).rgb*2.-1.)*uHasW; e*=clamp(1.+dot(w,N-Ng),0.,3.); } E+=e; }
  E+=ambCube(tProbeB,ra,Pp,N);
  if(uCv.w>0.&&Ng.y>.3&&uPlane.w<.5){ vec2 cu=(vP.xz-uCv.xy)*uCv.z; if(cu.x>0.&&cu.y>0.&&cu.x<1.&&cu.y<1.){ vec2 k=textureLod(tCov,cu,0.).rg; E*=1.-.72*k.r*(1.-smoothstep(.04,.10,abs(k.g-vP.y))); } }     // the edge of her sheet, her heels: a soft shade where they touch
  if(vMv>0.){ int pa,pb; float pw; findRooms(vP+Ng*.15,pa,pb,pw); vec3 Em=ambCube(tProbeAll,pa,Pp,N); if(pw>0.) Em=mix(Em, ambCube(tProbeAll,pb,Pp,N), pw); E=mix(E,Em,vMv); if(vMv>.5){ ra=pa; rb=pb; wb=pw; } }     // moved away from where it was baked
  #else
  vec3 fc[6]; faces(tProbeAll,ra,Pp,fc); if(wb>0.){ vec3 fb[6]; faces(tProbeAll,rb,Pp,fb); for(int i=0;i<6;i++) fc[i]=mix(fc[i],fb[i],wb); }
  vec4 un=under(ra,vP); float lie=(1.-smoothstep(.02,.25,un.a))*smoothstep(-.14,-.07,un.a);
  #ifndef SKIN
  if(uTrans>0.){ vec3 av=(fc[0]+fc[1]+fc[2]+fc[3]+fc[4]+fc[5])/6.; for(int i=0;i<6;i++) fc[i]=mix(fc[i],av,.5*(1.-lie)); }      // thin cloth on somebody who moves: light also travels inside it, so a lamp above does not draw brow, cheeks and lip as white patches
  #endif
  E=cube(fc,N); vec3 upE=cube(fc,vec3(0.,1.,0.)), dn=un.rgb*.7*(1.-smoothstep(.05,.8,un.a))*smoothstep(-.14,-.07,un.a);
  #define LAID(e,n) mix(max(e,dn*(.5-.5*(n).y)), un.rgb*mix(vec3(clamp((lum(e)+lum(upE)*.15+1e-6)/(lum(upE)*1.15+1e-6),0.,2.5)),clamp(((e)+lum(upE)*.3+1e-6)/(upE+lum(upE)*.3+1e-6),vec3(0.),vec3(2.5)),.25), lie)      // lying on something: its baked light, turned to where this surface looks; above it: what it throws back up
  E=LAID(E,N); if(lie>0.) E+=ambCube(tProbeB,ra,Pp,N)*lie;
  if(uTrans>0.) E+=cube(fc,-N)*TRANS*.6*(1.-lie);
  #ifdef HAS_HOLLOW
  E*=clamp(vHo,0.,1.);
  #endif
  #endif

  #ifdef FROST
  { vec3 Q=vP-Ng*.35; int fa,fb; float fw; findRooms(Q,fa,fb,fw); vec3 o=max(max(uRb[fa*2].xyz-Q,Q-uRb[fa*2+1].xyz),0.); vec3 Et=dot(o,o)>.02?uSky:ambCube(tProbeAll,fa,Q,-N); E=E*.10+Et*.75; }   // frosted glass: light from behind comes through, light from here hardly comes back
  #endif
  #if defined(SKIN) && !defined(LM)
  { vec3 Es=cube(fc,Ng); Es=LAID(Es,Ng); E=vec3(mix(E.r,Es.r,.55),mix(E.g,Es.g,.2),mix(E.b,Es.b,.1)); }      // small bumps and wrinkles are washed out in red first
  #endif
  if(uOccN>0.) E*=contact(vP,Ng);
  vec3 R=reflect(-V,N); float hz=clamp(1.+dot(R,Ng),0.,1.); hz*=hz;
  bool lite=uPlane.w>.5;                                                      // the floor's mirror picture gets blurred anyway: no fine bumps of light, no sharp reflections in it
  vec3 Lw=octTile(5,ra,octE(N)), Li=Lw; if(!lite){ Li=reflBox(ra,vP,R,rough); if(wb>0.) Li=mix(Li, reflBox(rb,vP,R,rough), wb); }
  float Lr=lum(Lw), occ=clamp(lum(E)/max(Lr,1e-5),0.,1.6); Li*=hz*mix(1.,occ,mix(1.,.35+.65*smoothstep(.05,.45,rough),smoothstep(.04,.30,occ))); float own=1.;      // hardly any light gets here (inside a cupboard, under a shelf): then nothing bright is to be mirrored either, however smooth it is
  if(uPlane.y>0. && abs(vP.y-uPlane.x)<.02 && Ng.y>.9 && rough<.8){
    vec4 q=uPlM*vec4(vP,1.); vec2 su=q.xy/q.w+(N.xz-Ng.xz)*vec2(1.,-1.)*.05; float lo=clamp(rough*rough*11.,0.,5.), st=rough*rough*.10; vec3 pc=vec3(0.);
    for(int i=-2;i<=2;i++){ vec3 e=textureLod(tPlanar,su+vec2(0.,float(i)*st),lo).rgb; pc+=e*(i==0?.32:abs(i)==1?.22:.12); } pc=pc/max(1.-max(pc.r,max(pc.g,pc.b)),1e-3)/uExposure;
    own=smoothstep(.5,.8,rough); Li=mix(pc*hz,Li,own);
  }
  vec4 rr=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a4=min(rr.x*rr.x,exp2(-9.28*NV))*rr.x+rr.y; vec2 AB=vec2(-1.04,1.04)*a4+rr.zw;
  vec3 spec=Li*(F0*AB.x+AB.y)*uSpec, dif=alb*E; 
  #ifdef GLASS
  if(!lite) spec+=min(lamps(ra,vP,N,Ng,V,NV,.14,F0,lum(E)),vec3(4./uExposure));      // a pane shows the flame small, not as a glare over the whole picture
  #else
  if(own>0. && !lite && uSpec>.3) spec+=own*uSpec*lamps(ra,vP,N,Ng,V,NV,rough,F0,lum(E));
  #endif
      // the floor sees the lamps in its own mirror picture

  if(uTC.r>0.){
    vec3 u=torchUv(vP+Ng*(.0025+.012*(1.-abs(dot(Ng,normalize(uTP-vP)))))*clamp(length(uTP-vP)*.4,.4,2.));   // a step off the surface: no stripes at flat angles
    vec2 du=fwidth(u.xy); float fw=.8*max(du.x,du.y);
    #ifdef OWN
    float z0=abs(uTK.y);                                        // his own hand and the lamp stay behind the glass. Everything else is lit from the start: her nose may be nearer than the lamp
    #else
    float z0=.06;
    #endif
    if(u.z>z0 && all(greaterThan(u.xy,vec2(0.))) && all(lessThan(u.xy,vec2(1.)))){
      float ck=cook(u.xy,0.)-.0005;                               // runs out to nothing: a cut would show as a line close by
      if(ck>0.){
        vec3 L=uTP-vP; float d2=dot(L,L); L*=inversesqrt(d2); float NL=dot(N,L), NgL=dot(Ng,L), back=max(-NgL,0.);
        if(NgL>0.||uTrans>0.){                                        // cloth, skin: also lit from behind
          float nl=max(NL,0.)*smoothstep(0.,.08,NgL); vec3 I=uTC*ck/(d2+.02); float hb=held(I,lum(alb),sqrt(d2));
          #ifdef HAS_HOLLOW
          if(uTK.y>0.) hb*=mix(1.,clamp(vHo,0.,1.),.8);               // under a brow a lamp held at the hip does not reach either
          #endif
          I*=hb; I*=torchShadow(u,gl_FragCoord.xy,fw,I.g*max(nl,.1)*.2*uExposure);
          #ifdef SKIN
          vec3 wr=vec3(.32,.13,.07); dif+=alb*I*max((vec3(NL)+wr)/((1.+wr)*(1.+wr)),0.)*smoothstep(-.35,.1,NgL)/PI;      // blood under the surface: the edge of the light runs out reddish
          { vec3 Q=vP-Ng*.001; vec3 uq=torchUv(Q); dif+=vec3(.62,.30,.22)*uTC*hb*ck/(d2+.02)*torchThrough(uq)*(.25+.75*clamp(-NL+.3,0.,1.))*uTrans*1.6/PI; }
          #else
          dif+=alb*I*(nl+TRANS*.45*back)/PI;
          #endif
          vec3 H=normalize(L+V); float NH=max(dot(N,H),0.), VH=max(dot(V,H),0.), a=max(rough*rough,.0025), aa=a*a;
          float D=aa/(PI*sq(NH*NH*(aa-1.)+1.)), G=.5/(nl*sqrt(NV*NV*(1.-aa)+aa)+NV*sqrt(nl*nl*(1.-aa)+aa)+1e-4);
          vec3 F=F0+(1.-F0)*pow(1.-VH,5.); vec3 s1=min(D*G,2e3)*F*I*nl;
          #ifdef SKIN
          a=max(a*.55,.0025); aa=a*a; D=aa/(PI*sq(NH*NH*(aa-1.)+1.)); G=.5/(nl*sqrt(NV*NV*(1.-aa)+aa)+NV*sqrt(nl*nl*(1.-aa)+aa)+1e-4); s1=(s1*.85+min(D*G,2e3)*F*I*nl*.15)*pore;      // old, dry skin: a dull sheen, a trace of oil on top, broken up by pores
          #endif
          spec+=s1*uSpec;
        }
      }
    }
  }
  vec3 em=uEmissive*uEmW;
  #ifdef FROST
  if(distance(vP,vec3(11.,5.48,-2.75))<.45) em+=vec3(.72,.96,1.)*.35*(.7-.3*Ng.y);      // the bowl of the street lamp, in the colour LIGHT bakes it with
  #endif
    em*=texture(tEmap,uv).rgb;
  float al=base.a; vec3 c;
  #ifdef GLASS
  float Fg=.04+.96*pow(1.-NV,5.);
  #ifdef PLASTIC
  al=.07; spec*=1.7; Fg=.08+.92*pow(1.-NV,4.);                                // clear film: two faces mirror, and old film is a little milky, so it also shows on the dark side
  #endif
  c=dif*al+spec+em; al=clamp(al*.25+Fg,0.,1.);     // premultiplied: the pane adds its reflection to what is behind it
  o0=vec4(encHdr(c), al);
  #else
  c=dif+spec+em; if(uPlane.w<.5) c+=beamAir(vP,gl_FragCoord.xy); o0=vec4(encHdr(c), al);
  #endif
}
#endif
#endif
`;
