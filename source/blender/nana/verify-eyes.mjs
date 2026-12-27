// Direct clearance of the player's fingers against the posed eyelids and cheek.
// Only samples within 10 mm of the front of the face can be in contact.
import * as T from 'three';
import {init} from '../../game/src/nana/body_player.js';
import {init as nana} from '../../game/src/nana/body.js';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
globalThis.document={};
T.TextureLoader.prototype.loadAsync=async function(){return new T.Texture()};
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const plan=JSON.parse(await readFile('game/plan.json','utf8')),P=(x,y,z)=>new T.Vector3(x,z,-y);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,1.6,.03,100);scene.add(camera);
camera.position.copy(P(.754,2.312,3.968));camera.rotation.set(-74*Math.PI/180,103*Math.PI/180,0,'YXZ');
const ctx={scene,camera,plan,P,player:{eye:camera.position,torchOn:false,torchLevel:1},flags:{},
  events:{on(){}},engine:{addDynamic(){},removeDynamic(){}},objects:{get(){}}};
const b=ctx.body=nana(ctx);await b.ready;
b.play('lie',{pos:P(1.37,2.35,plan.levels.upper),yaw:Math.PI/2,fade:0});
b.face(1);b.eyes(0);b.update(0);ctx.time={now:1};
const h=await init(ctx);
const v=new T.Vector3(),d=new T.Vector3(),F=b.root.getObjectByName('opal_face');
const range=b.coinAnchor(1).getWorldPosition(v).distanceTo(camera.position);
console.log('Penny camera distance in cm',range*100);
assert(range>.14&&range<.16);
const {position,normal}=F.geometry.attributes;
const size=.010,surface=new Map();
function bucket(x,y,z){return x+64*y+4096*z}
for(let i=0;i<position.count;i++){
  v.fromBufferAttribute(position,i);
  if(v.z<.036||Math.abs(v.x)>.063)continue;
  const key=bucket(...v.clone().divideScalar(size).floor().toArray());
  if(!surface.has(key))surface.set(key,[]);
  surface.get(key).push([v.clone(),new T.Vector3().fromBufferAttribute(normal,i)]);
}
const unit=new T.Vector3();
function clearance(hand){
  const m=F.matrixWorld.clone().invert().multiply(hand.matrixWorld);
  const a=hand.geometry.attributes.position;
  let minimum=size,inside=0;
  for(let i=0;i<a.count;i++){
    v.fromBufferAttribute(a,i).applyMatrix4(m);
    if(v.z>.118||Math.abs(v.x)>.074||Math.abs(v.y)>.105)continue;
    const {x,y,z}=unit.copy(v).divideScalar(size).floor();
    let bound=size*size,point,n;
    for(let u=-1;u<=1;u++)for(let q=-1;q<=1;q++)for(let t=-1;t<=1;t++){
      const patch=surface.get(bucket(x+u,y+q,z+t));
      if(!patch)continue;
      for(const r of patch){
        const sq=v.distanceToSquared(r[0]);
        if(sq<bound){bound=sq;point=r[0];n=r[1]}
      }
    }
    if(point){
      minimum=Math.min(minimum,Math.sqrt(bound));
      inside=Math.min(inside,d.subVectors(v,point).dot(n));
    }
  }
  return [minimum*1000,inside*1000];
}
for(const eye of [1,2]){
  for(const [name,id,samples] of [['penny','penny_'+eye,[.917,.944,.96,.967,.975,.99,1]],['eyelid','eyes',[.365+.5*(eye-1)]]]){
    let minimum=1e3;
    for(const j of samples){
      h.reset();h.act(name,j,{id});h.update(.68);scene.updateMatrixWorld(true);
      const hand=h.root.getObjectByName('knuckles_'+(name==='penny'?'penny':'press'));
      const [distance,inside]=clearance(hand);
      assert(inside>-.10, name+' '+eye+' at '+j+' inside by '+(-inside)+' mm');
      minimum=Math.min(distance,minimum);
    }
    console.log(name,eye,'nearest sample in mm',minimum.toFixed(3));
    assert(minimum<1.4);
  }
}
h.dispose();b.dispose();
