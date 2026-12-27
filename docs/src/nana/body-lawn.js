// The portrait in the last glass wears the same cotton and wedding band as
// the woman under the percale. Coordinates below are relative to her eyes.
import * as T from 'three';
import {bareFeet,footData,footNormal} from './body-feet.js';
const {sin,cos,exp,PI,max,min,abs}=Math;
const bell=(x,c,w)=>exp(-(((x-c)/w)**2));
const smooth=x=>(x=min(1,max(0,x)),x*x*(3-2*x));
const asset=file=>new URL('../../assets/nana/'+file,import.meta.url).href;
let fabric,cache;
export function lawn(){
  return fabric??=new T.TextureLoader().loadAsync(asset('lawn.webp')).then(map=>{
    map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
    return map;
  });
}
async function hands(){
  const [res,map]=await Promise.all([fetch(asset('fingers.bin')),lawn()]);
  if(!res.ok)throw Error('fingers.bin '+res.status);
  const data=await res.arrayBuffer(),[n,k]=new Uint32Array(data,0,2);
  let p=8;
  const attr=(size)=>{const a=new Float32Array(data.slice(p,p+4*size*n));p+=a.byteLength;return new T.BufferAttribute(a,size)};
  const index=new T.BufferAttribute(new Uint16Array(data,p,k),1);p+=2*k;
  const uv=attr(2),color=attr(3);
  const poses=[];
  for(let j=0;j<2;j++){
    const ring=new Float32Array(data.slice(p,p+24));p+=24;
    const geo=new T.BufferGeometry();geo.setIndex(index);
    geo.setAttribute('uv',uv);geo.setAttribute('color',color);geo.setAttribute('position',attr(3));
    geo.computeVertexNormals();poses.push({geo,ring});
  }
  return {poses,map};
}
export async function herHand(parent,build,standing=false,right=true){
  const {poses,map}=await(cache??=hands()),{geo,ring}=poses[+standing];
  const skin=new T.MeshStandardMaterial({map,color:0xdeeaf6,vertexColors:true,roughness:.671,side:T.DoubleSide});
  skin.userData.kind='skin';skin.userData.translucency=.22;skin.userData.specular=.16;
  const hand=build(parent,right?'hand_R':'hand_L',geo,skin);
  if(right){
    const gold=new T.MeshStandardMaterial({color:0xd2a147,metalness:.716,roughness:.267});
    const band=build(hand,'wedding_band_R',new T.TorusGeometry(.00823,.00132,10,54),gold);
    band.position.fromArray(ring);
    band.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),new T.Vector3().fromArray(ring,3).normalize());
  }
  if(!standing)hand.position.y=.027;
  return hand;
}
function profile(x,rows){
  let i=1;
  while(i<rows.length-1&&x>rows[i][0])i++;
  const [a,...p]=rows[i-1],[b,...q]=rows[i],t=min(1,max(0,(x-a)/(b-a)));
  return p.map((v,k)=>v+(q[k]-v)*t);
}
const bodyRows=[
 // Vertical drop, half span, depth, forward bias, scanline, width of the fabric panel.
 [0,57,61,-12,42,37],[18,91,75,-15,49,67],[37,138,87,-18,56,91],
 [59,162,97,-18,69,94],[80,169,103,-16,81,94],[118,162,113,-12,106,87],
 [177,143,119,-8,154,82],[230,142,126,-6,192,83],[302,149,121,-11,244,96],
 [394,167,124,-14,306,106],[512,184,134,-16,398,121],[645,188,136,-19,486,127],
 [800,193,143,-19,590,126],[1035,199,149,-14,755,127],[1168,209,160,-13,847,130],
 [1238,219,168,-10,900,131],[1258,220,166,-10,912,130]
];
const sleeves=[
 // Sleeve centre, radius of arm, sleeve column and half width of chart.
 [0,136,7,-21,61,318,9],[21,151,34,-23,79,314,16],
 [48,164,49,-24,98,306,21],[87,172,53,-25,127,301,24],
 [165,184,48,-28,182,284,28],[227,195,42,-22,226,274,28],
 [271,203,43,-13,251,265,29],[334,210,48,5,292,244,35],
 [393,219,49,17,339,225,32],[429,221,43,26,372,207,22],
 [454,223,31,30,390,199,16],[471,223,31,32,401,194,14]
];
export async function portraitDress(parent,grid,build){
  const map=await lawn();
  const fabric=new T.MeshStandardMaterial({map,color:0xe7e8e7,vertexColors:true,roughness:.94,side:T.DoubleSide});
  fabric.userData.translucency=.22;fabric.userData.specular=0;
  const gown=new T.Group();gown.name='opal_gown';parent.add(gown);
  // Pitch of the sitting head relative to the mirror portrait.
  gown.rotation.x=.0808;
  const span=1258;
  grid(gown,'cotton_lawn',fabric,196,142,(u,v)=>{
    const d=span*(.54*v+.46*v*v),a=2*PI*(u-.5),c=cos(a),s=sin(a);
    const [width,depth,offset,row,dx]=profile(d,bodyRows);
    const gathered=smooth((d-66)/110),hang=smooth((d-354)/570);
    const bias=.046*sin(4*a+2*v)+.018*sin(6*v-7*a)+.01*cos(11*v+6*a);
    const p=a+bias+.01*sin(7*a+6*v);
    const tight=sin(31*p+1.6*sin(8*a+4*v))+.47*cos(52*p+21*v);
    const loose=sin(14*p+.94*sin(5*a+v*3))+.6*sin(23*p-3*v)+.26*cos(35*p+6*v);
    const lift=(2.8+11*hang)*loose+(1.2+gathered*3.15)*tight;
    const dart=bell(d,97+13*abs(s),11);
    const front=bell(a,0,.27);
    const radius=lift*(.62+.38*gathered)-3.6*dart+1.3*bell(d,115,5);
    const x=s*(width+radius)+3*sin(3*v);
    const y=-104-d-17*max(0,c)**2*(1-smooth(d/146))-5*cos(5*a+4*v)-2.4*sin(3*a-2*v)
      +8*hang*sin(4*a-2*v)+2.25*hang*cos(13*a);
    const z=offset+(depth+radius)*c+2.1*front*(1-smooth(d/86))+8*sin(5*v);
    const gain=.94-.128*dart-.16*bell(d,4,7)+.0083*radius-.18*hang*hang;
    const tx=430-13*hang+dx*(.48*s+.52*Math.asin(s)*2/PI)+.84*hang*loose;
    return [x,y,z,tx/1536,1-min(896,row+2*cos(5*a+v))/1024,gain,gain*.988,gain*.973];
  });
  // Folded neckline with small eyelets and a narrow seam above the pintucks.
  grid(gown,'neck_lace',fabric,228,13,(u,v)=>{
    const a=(u-.5)*2*PI,c=cos(a),s=sin(a),scallop=cos(37*a+.9*sin(4*a));
    const r=59+21*v+1.59*sin(17*a+2.1*v)+.84*scallop;
    const y=-100-v*12-16*max(0,c)**2-4.7*cos(5*a)+1.82*scallop*(1-v);
    const tint=.877+.047*scallop-.15*bell(v,.88,.066);
    return [s*r,y,c*(r+5)-11,(429+46*s)/1536,1-(52-13*s*s+8*v)/1024,tint];
  });
  grid(gown,'folded_hem',fabric,196,9,(u,v)=>{
    const a=(u-.5)*2*PI,s=sin(a),c=cos(a),bias=.046*sin(4*a+2)+.018*sin(6-7*a)+.01*cos(11+6*a);
    const p=a+bias+.01*sin(7*a+6),r=14*(sin(14*p+.94*sin(5*a+3))+.6*sin(23*p-3)+.26*cos(35*p+6))
      +4.95*(sin(31*p+1.6*sin(8*a+4))+.47*cos(52*p+21));
    const turn=v*PI*.96,tone=.78-.12*v;
    return [s*(220+r+1.8*cos(turn))+.42,-1361.5-2*sin(turn)-5*cos(5*a+4)-2.4*sin(3*a-2)+8*sin(4*a-2)+2.25*cos(13*a),
      -17.67+c*(166+r+1.8*cos(turn)),(417+116*s)/1536,1-(889+7*v)/1024,tone];
  });
  const pearl=new T.MeshStandardMaterial({color:0xc7b99e,roughness:.456});
  for(const [i,d] of [14,62,108].entries()){
    const button=build(gown,'pearl',new T.SphereGeometry(.0048,15,8),pearl);
    button.scale.z=.427;button.position.set(.0014,-.126-d*.001,[.060,.084,.099][i]);
  }
  for(const side of [-1,1]){
    grid(gown,'sleeve',fabric,78,74,(u,v)=>{
      const d=471*v,a=(u-.5)*PI*2,c=cos(a),s=sin(a);
      const [cx,rad,z0,row,col,w]=profile(d,sleeves);
      const elbow=bell(v,.583,.165),gather=bell(v,.922,.126);
      const bias=a+.113*sin(a*4+3*v)+.04*cos(11*v);
      const creases=1.8*sin(7*bias-2*v)+1.12*sin(11*bias+3*v)+.94*cos(16*a+8*v)
       +elbow*(3*sin(56*v+4*s+side)+2.2*cos(97*v+4.7*c))
       +gather*(2.9*sin(13*bias+1.5*v)+1.52*cos(16*a+1.4*v));
      const r=rad+creases*smooth(v*11)*(1-.75*smooth((d-430)/33));
      const x=side*cx+r*s,y=-143-d-.011*d*side-3.2*cos(5*a+v)*gather-2.5*sin(3*v+side);
      const z=z0+c*r*1.07+side*(7+6*sin(v*3));
      const gain=.946+.021*creases-.13*bell(v,.956,.016)-.16*bell(v,.135,.11)*smooth(-side*s);
      return [x,y,z,(col+w*(.27*s+.73*Math.asin(s)*2/PI)*(.87-.21*bell(v,.231,.19)))/1536,1-row/1024,gain];
    });
    // Both wrists sit inside their gathered sleeve, one a little lower.
    const frame=new T.Group();gown.add(frame);frame.scale.x=-side;
    const hand=await herHand(frame,build,true,side<0);
    hand.position.set(-.224,-.614-.005*side,.033+.008*side);
    hand.rotation.set(.077,-1.32,PI-.071,'YXZ');
  }
  for(const [i,foot] of bareFeet(await footData(),map,await footNormal()).entries()){
    const side=2*i-1;
    gown.add(foot);foot.position.set(side*.061,-1.429,-.046+side*.022);foot.rotation.y=.137*side;
  }
  return gown;
}
