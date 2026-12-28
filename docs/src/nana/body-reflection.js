// The same closed figure, posed once, is visible to all layer-two cameras.
// The view, torch and carried objects stay in their actual room locations.
import * as T from 'three';
import {boot} from './body-boots.js';
import {workJacket} from './body-grips.js';
const {sin,cos,min,max,PI,sqrt,abs}=Math;
const smooth=x=>(x=min(1,max(0,x)),x*x*(3-2*x));
const add=(p,o,name)=>{o.name=name;p.add(o);o.layers.set(2);return o};
const asset=file=>new URL('../../assets/nana/'+file,import.meta.url).href;
const V=(...args)=>new T.Vector3(...args);
async function figure(canvas){
  const [res,map]=await Promise.all([fetch(asset('mourner-coat.bin')),canvas??new T.TextureLoader().loadAsync(asset('mourner.webp'))]);
  if(!res.ok)throw Error('Player reflection '+res.status);
  const b=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [n,k]=new Uint32Array(b,0,2),geo=new T.BufferGeometry();
  geo.setIndex(new T.BufferAttribute(new Uint32Array(b,8,k),1));
  let at=8+k*4;
  function get(type,size){
    const a=new type(b,at,size*n);
    at+=a.byteLength;
    return a;
  }
  function attr(key,data,size,norm=false){geo.setAttribute(key,new T.BufferAttribute(data,size,norm))}
  attr('position',Float32Array.from(get(Int16Array,3),a=>a/16000),3);
  attr('normal',get(Int8Array,3),3,true);
  attr('color',Float32Array.from(get(Uint8Array,3),a=>a/190),3);
  const uv=get(Uint16Array,2);
  for(let j=1;j<uv.length;j+=2)uv[j]=65535-uv[j];
  attr('uv',uv,2,true);
  attr('skinIndex',get(Uint8Array,4),4);
  attr('skinWeight',get(Uint8Array,4),4,true);
  if(b.byteLength!==at)throw Error('Incomplete reflection');
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
  const mat=workJacket(map);
  const skin=new T.SkinnedMesh(geo,mat);
  skin.frustumCulled=false;skin.receiveShadow=true;
  const joints=[];
  function bone(name,index,parent,x,y,z){
    const b=add(parent<0?skin:joints[parent],new T.Bone(),name);
    const pos=V(x,y,z);b.position.copy(pos);
    if(parent>=0)b.position.sub(joints[parent].userData.bind);
    b.userData.bind=pos;joints[index]=b;return b;
  }
  const hip=bone('hips',0,-1,0,.893,.002);
  const chest=bone('ribcage',1,0,0,1.019,0);
  const head=bone('look',2,1,0,1.485,.036);
  const arms=[],legs=[];
  for(const [i,s] of [-1,1].entries()){
    const a=3+2*i,k=7+3*i;
    const thigh=bone('trouser',a,0,.087*s,.89,.004);
    const shin=bone('gaiter',a+1,a,.106*s,.493,.006+.018*s);
    const shoulder=bone('shoulder',k,1,.178*s,1.411,-.033);
    const elbow=bone('elbow',k+1,k,.232*s,1.14+.006*s,-.025-.009*s);
    const hand=bone('hand',k+2,k+1,.257*s,.876+.006*s,.063-.022*s);
    const fore=hand.position.clone(),upper=elbow.position.clone();
    arms.push({s,shoulder,elbow,hand,fore,upper,reach:0});
    legs.push({s,thigh,shin});
  }
  skin.updateMatrixWorld(true);
  skin.bind(new T.Skeleton(joints));
  return {skin,hip,chest,head,arms,legs};
}
// A contact shadow in the reflection pass. The live floor still supplies
// colour, grain, seams, and its own reflection under the moving soles.
function contact(parent,leg){
  const w=96,h=136,W=.54,H=.72,mask=new Uint8Array(w*h*4);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const x=((i+.5)/w-.5)*W,z=((j+.5)/h-.5)*H;
    // Metres outside the sole: dark where it meets the boards, then the wide
    // soft pool of the man standing over them, gone before the edge.
    const d=max(0,Math.hypot(x,max(0,abs(z)-.091))-.068),edge=min(W/2-abs(x),H/2-abs(z));
    mask[(j*w+i)*4+3]=Math.round(255*smooth(edge/.09)*(1-(1-.78*Math.exp(-((d/.027)**2)))*(1-.52*Math.exp(-d/.062))));
  }
  const map=new T.DataTexture(mask,w,h);
  map.magFilter=map.minFilter=T.LinearFilter;map.needsUpdate=true;
  const m=new T.MeshStandardMaterial({map,color:0x090504,transparent:true,depthWrite:false,roughness:1});
  m.userData.kind='decal';
  const o=add(parent,new T.Mesh(new T.PlaneGeometry(W,H),m),'under_boot');
  o.rotation.set(-PI/2,.123*leg.s,0,'YXZ');
  o.position.set(.13*leg.s,.016,.024+.038*leg.s);
  leg.stamp=o;leg.material=m;
}
export async function reflection(ctx,firstPerson,canvas){
  const body=new T.Group(),root=add(body,new T.Group(),'winter_coat');
  body.name='player_reflection';
  const {skin,hip,chest,head,arms,legs}=await figure(canvas);
  add(root,skin,'mourner');
  for(const leg of legs){boot(leg);contact(root,leg)}
  // Mirror the exact first person grip. Locking the figure freezes the
  // transforms through the next story beat, including anything carried.
  const pairs=[],wrists=[];
  function include(src,parent,left=false){
    if(src.name==='storm_cuff')return;
    const dst=src.isMesh?new T.Mesh(src.geometry,src.material):new T.Group();
    add(parent,dst,src.name);
    pairs.push([src,dst]);
    if(src.name==='left'||src.name==='left_grip')left=true;
    if(src.name==='wool_cuff')wrists.push({src,left});
    for(const o of src.children)include(o,dst,left);
    return dst;
  }
  const replica=include(firstPerson,body);
  ctx.scene.add(body);
  ctx.engine.addDynamic?.(body,{probe:true,shadow:false,contact:false});
  let lock=0,yaw=0,turn=0,elapsed=0,duration=0,clock=0,fall=null;
  const e=new T.Euler(0,0,0,'YXZ'),cam=ctx.camera;
  const target=V(),offset=V(),bend=V(),aim=V(),unit=V(),middle=V(),q=new T.Quaternion(),turnArm=new T.Quaternion();
  function poseArm(a,dt,gait){
    const {s,shoulder,elbow,hand,upper,fore}=a;
    const grip=a.grip;
    const k=a.reach=min(1,max(0,a.reach+(grip?1:-1)*dt*11));
    shoulder.rotation.set(-s*gait*.241+.006*sin(clock*1.31),.023*s,.01*s);
    elbow.rotation.set(-.026-s*.043*gait,0,0);
    hand.rotation.set(.028,-.054*s,-.013*s);
    hand.scale.setScalar(1-.965*smooth(1.42*k));
    if(!k)return;
    if(grip){
      grip.getWorldPosition(target);
      root.worldToLocal(target);
      if(!a.last)a.last=V();
      a.last.copy(target);
    }else target.copy(a.last);
    // Two-link IK. A low elbow leaves the collar free, even when the
    // actual grip is fixed to the knob or the edge of the cloth.
    const from=shoulder.userData.bind;
    aim.subVectors(target,from);
    const d=max(.001,aim.length()),u=upper.length(),v=fore.length();
    const stretch=max(1,d/(u+v-.006));
    const len=d/stretch;
    aim.multiplyScalar(1/d);
    const l=min(u,max(.015,(u*u-v*v+len*len)/(2*len)));
    bend.set(.43*s,-1,-.34);
    bend.addScaledVector(aim,-bend.dot(aim)).normalize();
    middle.copy(aim).multiplyScalar(l).addScaledVector(bend,sqrt(max(0,u*u-l*l)));
    turnArm.setFromUnitVectors(unit.copy(upper).normalize(),offset.copy(middle).normalize());
    shoulder.quaternion.slerp(turnArm,k);
    q.setFromUnitVectors(unit.copy(fore).normalize(),offset.copy(aim).multiplyScalar(len).sub(middle).normalize());
    q.premultiply(turnArm.invert());elbow.quaternion.slerp(q,k);
    shoulder.scale.setScalar(1+k*(stretch-1));
  }
  function update(dt,phase=0,speed=0){
    lock=max(0,lock-dt);
    if(lock<=0){
      clock+=dt;
      e.setFromQuaternion(cam.quaternion);
      root.rotation.y=e.y+PI;
      root.position.copy(cam.position);
      const floor=ctx.player.pos?.y,eye=cam.position.y-1.62;
      root.position.y=Number.isFinite(floor)&&abs(floor-eye)<.43?floor:eye;
      root.translateZ(-.117);
      root.updateMatrixWorld(true);
      const breath=.61*sin(clock*1.53)+.39*sin(clock*1.47+.41);
      const pace=min(1,speed*.86),gait=sin(phase*PI)*pace;
      hip.position.x=.014*gait;
      hip.position.y=.893+.005*pace*cos(2*phase*PI);
      chest.rotation.set(.004*breath,.018*gait,.007*gait);
      chest.position.y=.126+.0028*breath;
      chest.scale.z=1+.013*breath;
      head.rotation.set(-e.x*.68,.009*sin(.96*clock),-e.z,'YXZ');
      for(const {s,thigh,shin,stamp,material} of legs){
        const up=max(0,-s*cos(phase*PI))*pace;
        thigh.rotation.x=.37*s*gait-.245*up;
        shin.rotation.x=.504*up;
        stamp.position.z=.024+.038*s-.316*s*gait;
        material.opacity=1-up*.86;
      }
      for(const [src,dst] of pairs){
        dst.visible=src.visible;dst.position.copy(src.position);
        dst.quaternion.copy(src.quaternion);dst.scale.copy(src.scale);
      }
      firstPerson.updateWorldMatrix(true,false);
      firstPerson.matrixWorld.decompose(replica.position,replica.quaternion,replica.scale);
      for(const a of arms){a.grip=null;a.shoulder.scale.setScalar(1)}
      for(const {src,left} of wrists){
        let o=src;
        while(o&&o.visible&&o!==firstPerson)o=o.parent;
        if(o===firstPerson)arms[left?1:0].grip=src;
      }
      for(const a of arms)poseArm(a,dt,gait);
      duration=0;fall=null;
    }else{
      if(fall&&fall.t<fall.d)sink(dt);
      if(duration){elapsed+=dt;head.rotation.y=yaw+(turn-yaw)*smooth(elapsed/duration)}
    }
  }
  // While he is locked, the raised hand comes down to his side by itself. The
  // glove and its cuff stay on the wrist and turn with the forearm.
  function lower(seconds){
    const a=arms[0],src=a.grip;
    if(lock<=0||!src)return;
    let o=pairs.find(p=>p[0]===src)[1];
    while(o.parent.parent!==replica&&o.parent!==replica)o=o.parent;
    root.updateMatrixWorld(true);replica.updateMatrixWorld(true);
    fall={a,o,t:0,d:max(.01,seconds),from:a.last.clone(),wrist:root.localToWorld(a.last.clone()),
      p:o.getWorldPosition(V()),q:o.getWorldQuaternion(new T.Quaternion()),arm:a.elbow.getWorldQuaternion(new T.Quaternion()).invert()};
    a.grip=new T.Object3D();
  }
  function sink(dt){
    const {a,o,from,wrist,p,q:rest,arm}=fall,k=smooth((fall.t+=dt)/fall.d),at=a.grip.position;
    at.lerpVectors(from,a.hand.userData.bind,k);at.z+=.07*sin(k*PI);
    root.localToWorld(at);poseArm(a,0,0);
    a.elbow.getWorldQuaternion(q).multiply(arm);
    o.position.copy(p).sub(wrist).applyQuaternion(q).add(at);o.parent.worldToLocal(o.position);
    o.parent.getWorldQuaternion(o.quaternion).invert().multiply(q).multiply(rest);
  }
  return {root:body,update,
    get visible(){return body.visible},set visible(v){body.visible=!!v},
    detach(seconds){lock=seconds;return ctx.wait?.(seconds)},lower,
    turnHead(side,seconds){yaw=head.rotation.y;turn=min(1,max(-1,side))*(20*PI/180);elapsed=0;duration=max(.001,seconds)},
    reset(){lock=duration=0;fall=null;body.visible=true;for(const a of arms)a.reach=0},
    dispose(){ctx.engine.removeDynamic?.(body);body.removeFromParent();skin.skeleton.dispose()}
  };
}
