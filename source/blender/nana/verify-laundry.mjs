// Sight lines to the moving heel from the breaker, including the reverse of the fold.
import * as T from 'three';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {init} from '../../game/src/nana/body_cloth.js';
import {loadCloth} from '../../game/src/nana/body-cache.js';
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture();
globalThis.fetch=async u=>new Response(await readFile(new URL(u)));
const P=(x,y,z)=>new T.Vector3(x,z,-y);
const plan=JSON.parse(await readFile('game/plan.json','utf8'));
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,16/9,.015,100);
const at=P(3.90,1.80,plan.levels.basement);
const ctx={plan,scene,camera,P,flags:{sim:false},story:{state:{chapter:2,mirrors:{},photos:{}}},
 world:{lines:[5.38,3.9,2.42].map(x=>({x}))},player:{eye:camera.position,room:'basement'},
 hands:{held:null},objects:new Map(),engine:{addDynamic(o){if(!o.parent)scene.add(o)},removeDynamic(o){o.removeFromParent()}},report(e){throw e}};
const cloth=init(ctx);await cloth.ready;
const {group,sample}=await loadCloth();
group.position.copy(at);group.rotation.y=-38*Math.PI/180;
scene.add(group);sample(false,{turn:0,lean:0,tail:0,reveal:0,blend:0,settle:0,breath:0,walk:0,chair:0,reach:0,stair:0,stairsDir:1,hang:true,phase:Math.PI/2,fast:0});
const sheet=scene.getObjectByName('wash_2_2'),back=scene.getObjectByName('linen_return');
const feet=['R','L'].map(s=>group.getObjectByName('opal_foot_'+s));
const pivot=new T.Group();group.add(pivot);pivot.add(feet[1]);
const z=feet[1].position.z+.14;
const ray=new T.Raycaster(),dir=new T.Vector3(),target=new T.Vector3();
function visible(foot,x,y,z){
  target.set(x,y,z);foot.localToWorld(target);
  dir.subVectors(target,camera.position);ray.far=dir.length();
  ray.set(camera.position,dir.normalize());
  return !ray.intersectObjects([sheet,back],false).length;
}
cloth.laundry.feet(2);assert(back.visible);
let cap=0,count=0,good=0,total=0;
let worst=1,reverse=1,nverts=0,atRisk;
const point=new T.Vector3();
// Interpolate X in the middle of the pleat from each underlying triangle.
function depthAt(pos,pt,stride,baseRow,col,row){
  while(col>0&&pos.getZ(col+row*stride)<pt.z)col--;
  while(col<61&&pos.getZ(col+row*stride+1)>pt.z)col++;
  let k=col+row*stride;
  while(row>baseRow&&pos.getY(k)<pt.y){k-=stride;row--}
  while(row<baseRow+22&&pos.getY(k+stride)>pt.y){k+=stride;row++}
  const uv=(a,b,c)=>{
    const dy=pt.y-pos.getY(a),dz=pt.z-pos.getZ(a);
    const ay=pos.getY(b)-pos.getY(a),az=pos.getZ(b)-pos.getZ(a);
    const by=pos.getY(c)-pos.getY(a),bz=pos.getZ(c)-pos.getZ(a);
    const u=(dy*bz-dz*by)/(ay*bz-az*by),v=(ay*dz-az*dy)/(ay*bz-az*by);
    if(u<-.00001||v<-.00001||u+v>1.00001)return undefined;
    return (1-u-v)*pos.getX(a)+u*pos.getX(b)+v*pos.getX(c);
  }
  for(const shift of [0,1,-1,stride,-stride,stride+1,stride-1,-stride+1,-stride-1]){
    const a=k+shift,b=a+stride;
    const x=uv(a,b,a+1)??uv(b+1,a+1,b);
    if(Number.isFinite(x))return x;
  }
  throw Error('Missing triangle at '+pt.toArray());
}
function checkFit(foot){
  const p=foot.geometry.attributes.position,front=sheet.geometry.attributes.position,behind=back.geometry.attributes.position;
  for(let i=0;i<p.count;i++){
    point.fromBufferAttribute(p,i).applyMatrix4(foot.matrixWorld);
    const y=point.y-at.y;
    if(y<.182)continue;
    const row=Math.min(22,Math.max(1,Math.floor(23-(y-.159)*44/1.82))),col=Math.floor((-point.z-1.283)*64);
    const first=depthAt(front,point,front.count/45,21,col,row+21),second=depthAt(behind,point,63,0,col,row);
    const dist=point.x-first;
    if(dist<worst){worst=dist;atRisk=[i,foot.name,...point.toArray()]}
    reverse=Math.min(reverse,second-point.x);nverts++;
  }
}
for(const deg of [-38,-62,-15,0,45,86,132,179,-141,-90]){
 let v=[0,0],w=[0,0],heel=0;
 const angle=deg*Math.PI/180;
 for(const height of [.42,1.62]){
  camera.position.set(.62*Math.sin(angle),height,.62*Math.cos(angle)).add(at);
  for(const frame of [0,1,2,3]){
    const a=frame*Math.PI/27;
    pivot.rotation.x=a;pivot.position.set(0,z*Math.sin(a),z*(1-Math.cos(a)));
    cloth.update(.249);scene.updateMatrixWorld();
    for(let i=0;i<2;i++){
      const foot=feet[i];checkFit(foot);
      for(const x of [-.038,0,.038])for(const dy of [.245,.321]){
        cap+=+visible(foot,x,dy,-.015);count++;
      }
      if(height>.5)continue;
      v[i]+=+visible(foot,0,.065,0);
      for(const x of [-.028,0,.028]){
        w[i]+=+visible(foot,x,.018,.152);
        if(deg===-38){total++;good+=+visible(foot,x,.018,.152)}
      }
      if(i)heel+=+visible(foot,0,.02,-.046);
    }
  }
 }
 console.log(deg,'exposed cut',cap,'instep / 4',v,'toes / 12',w,'heel',heel);
}
cloth.laundry.feet(null);assert(!back.visible);
console.log('Exposed calf ends',cap,'/',count,'visible toe rays at the breaker',good,'/',total);
console.log('Front/rear clearance in mm',worst*1000,reverse*1000,'at',JSON.stringify(atRisk),'across',nverts,'points');
assert(!cap&&good>=22&&worst>0&&reverse>0);cloth.dispose();
