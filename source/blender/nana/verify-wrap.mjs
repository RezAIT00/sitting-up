// Measure tape fit independently on the rendered facial surface.
import * as T from 'three';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {makeHead} from '../../game/src/nana/body-head.js';
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture();
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const q=await makeHead(),skin=q.model.getObjectByName('opal_face'),wrap=q.model.getObjectByName('opal_binding');
const p=wrap.geometry.attributes.position,v=new T.Vector3(),start=new T.Vector3(),dir=new T.Vector3();
const ray=new T.Raycaster();
assert(q.model.getObjectByName('opal_knot')&&q.model.getObjectByName('opal_unravelling'));
assert.equal(wrap.material.userData.specular,0);
assert.equal(wrap.material.roughness,1);
assert.equal(skin.material.userData.specular,.056);
// At the little fold where the jaw meets the throat, a radial ray
// grazes the skin. Check those few rays by true closest distance too.
function closest(v){
  const tri=new T.Triangle(),q=new T.Vector3();
  const p=skin.geometry.attributes.position,idx=skin.geometry.index.array;
  const point=skin.worldToLocal(wrap.localToWorld(v.clone()));
  let d=1;
  for(let i=0;i<idx.length;i+=3){
    tri.a.fromBufferAttribute(p,idx[i]);
    tri.b.fromBufferAttribute(p,idx[i+1]);
    tri.c.fromBufferAttribute(p,idx[i+2]);
    d=Math.min(d,point.distanceToSquared(tri.closestPointToPoint(point,q)));
  }
  return Math.sqrt(d)*1000;
}
for(const jaw of [0,.125,.25,.375,.5,.625,.75,.875,1]){
  q.sample(true,{sit:0,reveal:1,turn:0},{jaw,lidL:.4,lidR:.4});
  q.group.updateMatrixWorld();
  const gaps=[],under=[];
  let longest=0;
  for(let j=0;j<31;j++)for(let i=0;i<256;i++){
    const k=j*257+i;
    longest=Math.max(longest,v.fromBufferAttribute(p,k).distanceTo(dir.fromBufferAttribute(p,k+1)));
    if(j%5||i%5)continue;
    v.fromBufferAttribute(p,k);
    const chin=v.y<-.072;
    if(!chin&&(v.y>.004||Math.abs(v.x)<.033))continue;
    dir.set(-v.x,-.018-v.y,0).normalize();
    start.copy(v).addScaledVector(dir,-.009);
    start.applyMatrix4(wrap.matrixWorld);dir.transformDirection(wrap.matrixWorld);
    ray.set(start,dir);
    const hit=ray.intersectObject(skin,false)[0];
    assert(hit);
    const d=hit.distance*1000-9;
    if(chin)under.push(d>3.3?closest(v):d);
    else gaps.push(d);
  }
  gaps.sort((a,b)=>a-b);
  console.log(jaw,gaps.length,'samples, radial gap in mm (min, median, 95%, max)',...[gaps[0],gaps[gaps.length>>1],gaps[Math.floor(gaps.length*.95)],gaps.at(-1)].map(x=>x.toFixed(3)),'longest edge mm',(longest*1000).toFixed(2));
  const min=Math.min(...under),max=Math.max(...under);
  console.log('Under chin',under.length,'samples, min/max mm',min.toFixed(3),max.toFixed(3));
  assert(under.length>70&&min>0&&max<3.3);
  assert(gaps.length>80&&gaps[0]>-.05&&gaps.at(-1)<3.3&&longest<.007);
}
