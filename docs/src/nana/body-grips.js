// MHR skin, photographed palm and nail charts, sleeves and hand-held props.
// Object space is in metres. All seven contacts are fitted in blender/nana/grips.py.
import * as T from 'three';
const {sin,cos,PI,abs,exp}=Math;
const asset=file=>new URL('../../assets/nana/'+file,import.meta.url).href;
const group=(parent,name)=>{const o=new T.Group();parent.add(o);o.name=name;return o};
export const mesh=(parent,name,geo,mat)=>{
  const o=new T.Mesh(geo,mat);parent.add(o);o.name=name;o.layers.set(1);o.frustumCulled=false;return o
};
const mat=(color,roughness=.8,metalness=0,params={})=>new T.MeshStandardMaterial({color,roughness,metalness,...params});
function geo(pos,uv,index,col){
  const g=new T.BufferGeometry();
  g.setIndex(index);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  if(col)g.setAttribute('color',new T.Float32BufferAttribute(col,3));
  g.computeVertexNormals();return g;
}
async function decode(){
  const res=await fetch(asset('grips.bin'));if(!res.ok)throw Error('grips.bin '+res.status);
  let b=await res.arrayBuffer();
  if(new Uint8Array(b)[0]===31)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [n,k,count,version]=new Uint32Array(b,0,4);
  if(version!==1)throw Error('hand version');
  const index=new Uint16Array(b,16,k),reverse=index.slice();
  for(let j=0;j<k;j+=3){reverse[j]=index[j+2];reverse[j+2]=index[j]}
  const poses={};let p=16+k*2;
  for(let j=0;j<count;j++){
    const name=new TextDecoder().decode(new Uint8Array(b,p,12)).split('\0')[0];
    const side=new DataView(b).getInt32(p+12,true),base=new Float32Array(b.slice(p+16,p+64));p+=64;
    const a=new Int16Array(b,p,n*11);p+=n*22;
    const g=new T.BufferGeometry();
    g.setIndex(new T.BufferAttribute(side>0?index:reverse,1));
    let offset=0;
    for(const [field,size,scale] of [['position',3,1e5],['normal',3,3e4],['uv',2,29e3],['color',3,24e3]]){
      const data=new Float32Array(n*size);
      for(let i=0;i<n;i++)for(let h=0;h<size;h++)data[i*size+h]=a[i*11+h+offset]/scale;
      g.setAttribute(field,new T.BufferAttribute(data,size));offset+=size;
    }
    const wrist=new T.Vector3().fromArray(base).multiplyScalar(.001);
    const axis=new T.Vector3().fromArray(base,6).negate();
    poses[name]={g,wrist,axis};
  }
  const twist=new Uint8Array(b,p);
  for(const pose of Object.values(poses))pose.twist=twist;
  return poses;
}
// Rib knit at the wrist, dark rolled coat cuff, bunched folds at the elbow.
function wool(){
  const n=256,a=new Uint8Array(n*n*4);
  let seed=712;
  for(let i=0;i<n*n;i++){
    const x=i%n,y=i/n|0;seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const t=177+31*sin((x+y*.5)*PI/2)+13*cos((x-y)*PI/2)+(seed/4294967296-.5)*83;
    a.set([t,t,t,255],4*i);
  }
  const tex=new T.DataTexture(a,n,n);tex.needsUpdate=true;tex.wrapS=tex.wrapT=T.RepeatWrapping;
  tex.magFilter=T.LinearFilter;tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;
  return tex;
}
// A separate fabric chart holds the warp and weft at the same scale
// around both arms. The photographed jacket supplies the large folds,
// wear and dye. The fine chart supplies threads, slubs and stitch holes.
function workCanvas(){
  const n=512,data=new Uint8Array(n*n*4);
  let state=91;
  const rand=()=>(state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296;
  const ends=Array.from({length:100},()=>rand()-.5),picks=Array.from({length:88},()=>rand()-.5);
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
    const x=i/n,y=j/n,a=2*PI*x,b=2*PI*y;
    const u=x*100+.105*sin(b*3+sin(a))+.081*cos(b*6+a*2);
    const v=y*88+.14*cos(a*3+sin(b*7))+.061*sin(a*8+b*8);
    const w=cos(2*PI*u),p=cos(2*PI*v),over=.5+.5*sin(PI*u)*sin(PI*v);
    const thread=ends[Math.floor(u+100)%100]*17+picks[Math.floor(v+88)%88]*16;
    const scuff=7*cos(4*a-2*b)+5*sin(13*b+cos(a*3))+4*cos(9*a+17*b);
    const linen=126+thread+scuff+24*(over*w+(1-over)*p)+13*w*p+31*(rand()-.5);
    const rough=139+rand()*18+8*w;
    data.set([linen-2,linen,linen+3,rough],4*(j*n+i));
  }
  const t=new T.DataTexture(data,n,n);
  t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;
  t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;
  t.magFilter=T.LinearFilter;t.anisotropy=8;t.needsUpdate=true;
  return t;
}
// Shared colour response for the photographed workwear in both cameras.
export function workJacket(map,side=T.FrontSide){
  const m=new T.MeshPhysicalMaterial({map,side,vertexColors:true,roughness:1,specularIntensity:0});
  m.color.setRGB(1.41,1.46,1.49);
  m.userData.specular=0;
  return m;
}
// Rolled canvas, raised seam and a slightly dished brass press stud.
function fastener(coat,material,azimuth){
  const rows=[[.001,.00215],[.0036,.00238],[.00496,.00287],[.00548,.00267],[.00582,.00222],[.00587,.00078],[.0055,0],[.0041,-.0003]];
  const points=[],uv=[],index=[],color=[];
  const sides=36;
  for(let j=0;j<rows.length;j++)for(let i=0;i<=sides;i++){
    const [r,z]=rows[j],u=i/sides,a=2*PI*u,k=(j>4?.53:.87)+.057*sin(9*a+3*j);
    points.push(r*cos(a),r*sin(a),z);uv.push(u,j/rows.length);color.push(k,k*.94,k*.86);
    if(j&&i){const b=j*(sides+1)+i;index.push(b-sides-2,b-1,b,b-sides-2,b,b-sides-1)}
  }
  for(let i=1;i<sides-1;i++)index.push(0,i,i+1);
  const button=mesh(coat,'brass_stud',geo(points,uv,index,color),material);
  const pos=coat.geometry.attributes.position,normal=coat.geometry.attributes.normal;
  const az=Math.round(azimuth*84/(PI*2));
  let i=az;
  for(let j=az;j<pos.count;j+=85)if(abs(pos.getY(j)-.049)<abs(pos.getY(i)-.049))i=j;
  const outward=new T.Vector3().fromBufferAttribute(normal,i).normalize();
  button.position.fromBufferAttribute(pos,i).addScaledVector(outward,-.00028);
  button.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),outward);
}
function sleeve(parent,pose,materials,skinMesh){
  const arm=group(parent,'wool_cuff');arm.position.copy(pose.wrist);
  const {axis}=pose;
  // +Y down the forearm, plane normal turned outwards.
  const axisY=new T.Vector3(0,1,0);
  const fit=arm.quaternion.setFromUnitVectors(axisY,axis).clone();
  function band(type,m,n,h,lo,hi){
    const p=[],uv=[],idx=[],col=[],threads=[];
    for(let j=0;j<=h;j++){
      const t=j/h,y=lo+(hi-lo)*(type?.24*t+.76*t*t:t);
      for(let i=0;i<=n;i++){
        const q=i/n,a=q*2*PI;
        let stretch=.0017*sin(3*a-.28)+.00128*sin(5*a+.32)+.002*cos(a);
        const raised=sin(a*54+t*.7)*Math.min(1,Math.max(0,(t-.09)*7));
        let radius,shade;
        if(type===0){
          radius=.0409+.001*t+.00023*raised+.0023*exp(-((t-.09)**2)/.0026);
          if(j===0)radius=.017;
          if(j===1)radius=.039;
          shade=.86+.057*raised-.24*exp(-((t-.01)**2)/.001)+.046*cos(t*317);
        }else{
          const flare=Math.min(1,Math.max(0,(y-.064)/.036));
          stretch+=.003*sin(2*a+.61)+flare*(.006*sin(a*4-2*t)+.004*cos(a*3+.3));
          const d=y+stretch,crush=.011*sin(62*d+1.16*sin(3*a))+.005*cos(119*d+2*sin(2*a))+.003*sin(10*a+22*d);
          const piping=exp(-(((y-.070)/.0039)**2))+.37*exp(-(((y-.034)/.0018)**2));
          const edge=exp(-(((y-.075)/.00155)**2)),seam=exp(-(((a-2.48)/.082)**2));
          radius=.050+.024*Math.min(1,y/.41)+.62*crush*flare+.0024*sin(5*a+7*d)+.00185*piping-.0017*edge+.0016*seam;
          shade=.99+8*crush*flare+.128*piping-.28*edge-.23*seam;
          if(j===0){radius=.029;shade=.31}
          if(j===1)radius-=.0024;
        }
        p.push(radius*cos(a),y+stretch,radius*sin(a)*(type?.88:.854));
        if(type){
          // Lay the same jacket's cuff and sleeve down the arm. Front and
          // inside panels meet on the side seam, clear of the backdrop.
          const t=Math.max(0,Math.min(1,(y-.073)/.345)),v=y<=.073?804-36*(y-lo)/(.073-lo):758-282*t;
          const x=746-(42*t+5*Math.sin(PI*t))+(28+5*t)*Math.sin(2*a+.13);
          uv.push(x/1024,1-v/1536);
          threads.push(3*q,(y+.27*stretch)*10);
        }else uv.push(q*4,(y+stretch)*12);
        col.push(shade,shade,shade);
        if(j<h&&i<n){const k=j*(n+1)+i;idx.push(k,k+n+1,k+1,k+1,k+n+1,k+n+2)}
      }
    }
    const o=mesh(arm,type?'storm_cuff':'ribbing',geo(p,uv,idx,col),m);
    if(type)o.geometry.setAttribute('uv2',new T.Float32BufferAttribute(threads,2));
    return o;
  }
  band(0,materials[0],196,40,.009,.083);
  const coat=band(1,materials[1],84,98,.029,.61);
  for(const a of [.78,3.92])fastener(coat,materials[2],a);
  const local=new T.Vector3(),q=new T.Quaternion();
  const {twist,wrist}=pose,indices=[],turn=new T.Quaternion(),v=new T.Vector3();
  const src=pose.g.attributes;
  for(let i=0;i<twist.length;i++)if(twist[i])indices.push(i);
  return (elbow)=>{
    // Preserve the wrist cross-section while the elbow follows the camera.
    local.copy(elbow).sub(arm.position);
    const len=local.length();
    if(len<.04)return;
    local.normalize();
    // Leave a straight section from the heel of the palm through the welt.
    // The heavier coat takes the rest of the bend further down the arm.
    local.lerp(axis,.32).normalize();
    q.setFromUnitVectors(axis,local);
    arm.quaternion.copy(fit).premultiply(q);
    const {position,normal}=skinMesh.geometry.attributes;
    for(let i of indices){
      turn.identity().slerp(q,twist[i]/255);
      // Tuck the cropped end of the forearm inside the ribbing. The wrist
      // cross-section at the hand stays full size even in deep flexion.
      const tuck=Math.max(0,(twist[i]-15)/240);
      v.fromBufferAttribute(src.position,i).sub(wrist).applyQuaternion(turn);
      // Pull the cut end under the circular welt, even at full wrist flexion.
      const axial=v.dot(local);
      v.addScaledVector(local,-axial).multiplyScalar(1-.65*tuck*tuck);
      v.addScaledVector(local,axial+.012*tuck).add(wrist);
      position.setXYZ(i,v.x,v.y,v.z);
      v.fromBufferAttribute(src.normal,i).applyQuaternion(turn);
      normal.setXYZ(i,v.x,v.y,v.z);
    }
    position.needsUpdate=normal.needsUpdate=true;
    coat.scale.y=Math.max(.85,Math.min(3,(len+.12)/.61));
  };
}
export async function handsModel(){
  const [poses,map,cotton,normalMap,canvas]=await Promise.all([decode(),...['cold.webp','cotton.webp','dermis.webp','mourner.webp'].map(name=>new T.TextureLoader().loadAsync(asset(name)))]);
  map.colorSpace=cotton.colorSpace=T.SRGBColorSpace;map.anisotropy=8;cotton.wrapS=cotton.wrapT=T.RepeatWrapping;
  normalMap.anisotropy=8;
  const skin=mat(0xffffff,.642,0,{map,normalMap,normalScale:new T.Vector2(.0575,.0575),vertexColors:true,side:T.DoubleSide});
  skin.userData.kind='skin';skin.userData.translucency=.36;skin.userData.specular=.415;
  skin.color.setRGB(1.20,1.41,1.53);
  const cloth=wool(),make=c=>mat(c,.89,0,{map:cloth,side:T.DoubleSide,vertexColors:true});
  canvas.colorSpace=T.SRGBColorSpace;canvas.anisotropy=8;
  const shell=workJacket(canvas,T.DoubleSide);
  shell.userData.macroMap=workCanvas();
  const cuff=[make(0xb1aca1),shell,mat(0xab8f72,.55,.59,{vertexColors:true,side:T.DoubleSide})];
  cuff[0].userData.specular=.055;
  function place(parent,id){
    const data=poses[id];
    const surface=skin.clone();
    if(id==='card')surface.color.setRGB(1.64,1.95,2.03);
    surface.emissive.setHex(0xfff2ea);surface.emissiveMap=map;surface.emissiveIntensity=0;
    const skinMesh=mesh(parent,'knuckles_'+id,data.g.clone(),surface);
    const arm=sleeve(parent,data,cuff,skinMesh);
    const local=new T.Vector3();
    function reach(target){
      parent.worldToLocal(local.copy(target));arm(local);
    }
    return {skinMesh,reach,bounce(level){surface.emissiveIntensity=level}};
  }
  return {place,poses,cotton,canvas};
}
function cylinder(o,name,r1,r2,y,depth,m,n=48){
  const part=mesh(o,name,new T.CylinderGeometry(r1,r2,depth,n),m);
  part.rotation.x=PI/2;part.position.z=y;return part;
}
export function torch(parent){
  const o=group(parent,'aluminium_torch');
  const black=mat(0x242322,.43,.39),grip=mat(0x181614,.71),grey=mat(0x635f55,.34,.85),brass=mat(0x856538,.38,.66);
  cylinder(o,'barrel',.0175,.0175,.006,.131,black);
  cylinder(o,'rubber_grip',.0176,.0176,.004,.092,grip);
  cylinder(o,'head',.018,.026,-.062,.029,black);
  cylinder(o,'bezel',.0268,.027,-.084,.019,black);
  cylinder(o,'front_ring',.0272,.0271,-.094,.0022,grey);
  cylinder(o,'glass',.024,.024,-.095,.0008,mat(0x858a90,.14,.27,{emissive:0xeadfc5,emissiveIntensity:.72}));
  cylinder(o,'heel',.0188,.0189,.066,.019,black);
  cylinder(o,'butt',.0158,.016,.076,.0036,grip);
  for(const z of [-.091,-.088,-.085,-.082,-.079,.061,.064,.067,.070,.073]){
    const r=z<0?.0274:.0193;cylinder(o,'knurl',r,r,z,.0013,black);
  }
  for(const z of [.053,-.046,-.075]){
    const r=z===-.075?.0261:.0184;cylinder(o,'turned_edge',r,r,z,.0011,z===-.046?brass:grey)
  }
  const switchTab=mesh(o,'slide',new T.BoxGeometry(.012,.005,.018),grip);
  switchTab.position.set(0,.0191,-.053);
  const lens=group(o,'lens');lens.position.z=-.098;
  return {o,lens};
}
function rounded(parent,name,w,h,r,d,m){
  const s=new T.Shape();let a=w/2,b=h/2;
  s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);
  s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
  const geo=d?new T.ExtrudeGeometry(s,{depth:d,bevelSegments:3,bevelThickness:.00065,bevelSize:.0004}):new T.ShapeGeometry(s);
  geo.translate(0,0,-d/2);
  const uv=geo.attributes.uv;
  if(!d)for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)/w+.5,uv.getY(i)/h+.5);
  return mesh(parent,name,geo,m);
}
export function phoneRig(parent){
  const o=group(parent,'handset');
  const frame=rounded(o,'edge',.0712,.1492,.009,.007,mat(0x4c4942,.32,.68));
  const glass=rounded(o,'glass',.071,.149,.0088,0,mat(0x111112,.36,.74));glass.position.z=.00417;
  const live=mat(0,.62,.72,{emissive:0xffffff,emissiveIntensity:.23});
  const screen=rounded(o,'messages',.066,.143,.0072,0,live);
  screen.position.z=.00436;
  const slit=mesh(o,'earpiece',new T.BoxGeometry(.014,.00085,.00027),mat(0x181714));slit.position.set(0,.0729,.00423);
  for(let i=0;i<3;i++){
    const key=mesh(o,'keys',new T.BoxGeometry(.0018,.013,.0033),mat(0x3f3b35,.43,.62));
    key.position.set(i===0?.0357:-.0357,.045-i*.0161,0);
  }
  let black=false;
  return {o,mesh:frame,scr:screen,screen(t){live.emissiveMap=t;live.needsUpdate=true},off(v){black=v;screen.visible=!v},
    show(v){screen.visible=v&&!black}};
}
export function cardRig(parent){
  const o=group(parent,'paper');
  const a=mat(0xfff8ed,.93),b=mat(0xfff8ed,.93);
  const face=mesh(o,'front',new T.PlaneGeometry(.21,.14,20,8),a);
  let which=0;
  const edge=mesh(o,'stock',new T.BoxGeometry(.20997,.13997,.00062),mat(0xac997c));
  face.position.z=.00035;
  const back=mesh(o,'reverse',face.geometry,b);back.rotation.x=PI;back.position.z=-.00035;
  return {o,mesh:face,texture(t,i=0){const m=i?b:a;m.map=t;m.emissiveMap=t;m.emissive.setHex(0xffe6cf);m.emissiveIntensity=.062;m.needsUpdate=true},
    set(v){which=v},
    get which(){return which}};
}
