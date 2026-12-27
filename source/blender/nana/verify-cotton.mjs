// Evaluate real browser vertex attributes against the triangle winding at 1 m.
import * as T from 'three';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {loadCloth} from '../../game/src/nana/body-cache.js';
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture();
globalThis.fetch=async u=>new Response(await readFile(new URL(u)),{status:200});
const {group,sample}=await loadCloth(),sheet=group.children[0];
const state={turn:0,lean:0,tail:0,reveal:0,blend:0,settle:0,breath:0,walk:0,chair:0,reach:0,stair:0,stairsDir:1,hang:false,phase:Math.PI/2,fast:0};
const g=sheet.geometry,idx=g.index.array,pos=g.attributes.position,normal=g.attributes.normal;
const hole=g.attributes.hollow;
assert(hole&&hole.count===pos.count);
function openAt(x,y){
  let min=.01,id=-1;
  for(let i=0;i<pos.count;i++){
    if(pos.getZ(i)<.13)continue;
    const d=(pos.getX(i)-x)**2+(pos.getY(i)-y)**2;
    if(d<min){min=d;id=i}
  }
  assert(id>=0&&min<.000054);
  return hole.getX(id);
}
for(const breath of [0,1]){
  sample(false,{...state,breath});
  assert(hole.array.every(n=>n>=.2049&&n<=1));
  const eyes=[openAt(-.045,1.464),openAt(.011,1.467)],bridge=openAt(-.017,1.46);
  const nose=openAt(-.017,1.421),mouth=openAt(-.015,1.40);
  console.log('Hollow, breath',breath,{eyes,bridge,nose,mouth});
  assert(Math.max(...eyes)<.42&&bridge>.85&&nose<.8);
  assert(breath?mouth<.5:mouth>.7);
}
const pts=[new T.Vector3(),new T.Vector3(),new T.Vector3()];
const centre=new T.Vector3(),n=new T.Vector3(),v=new T.Vector3(),d=new T.Vector3(),e=new T.Vector3();
const previous=new Float32Array(normal.array.length);
let last=false;
const areas={},reversed=new Map();
for(const key of ['brow','nose','intake','cheeks','shoulder','chest'])areas[key]={minZ:1,maxY:-1,minY:1,minDot:1,minStep:1,tiny:0,back:0,total:0};
function pose(arg){
  sample(false,{...state,...arg});
  for(let i=0;i<idx.length;i+=3){
    const a=idx[i],b=idx[i+1],c=idx[i+2];
    if(pos.getY(a)<.88||pos.getZ(a)<.075)continue;
    pts[0].fromBufferAttribute(pos,a);pts[1].fromBufferAttribute(pos,b);pts[2].fromBufferAttribute(pos,c);
    centre.copy(pts[0]).add(pts[1]).add(pts[2]).multiplyScalar(1/3);
    const x=Math.abs(centre.x+.017),y=centre.y,z=centre.z;
    let area;
    if(y>=1.345&&y<1.532&&x<.068&&z>.133){
      area=x>.052?'cheeks':y>1.48?'brow':y>1.422?'nose':y>1.37?'intake':'cheeks';
    }else if(y<1.32&&x<.148)area='chest';
    else if(y<1.42&&x>.112&&x<.193)area='shoulder';
    else continue;
    const r=areas[area];
    n.subVectors(pts[1],pts[0]).cross(e.subVectors(pts[2],pts[0]));
    const size=n.length();
    if(size<1e-10){r.tiny++;continue}
    n.divideScalar(size);
    v.set(0,1.45,1.18).sub(centre).normalize();
    if(n.dot(v)<0)r.back++;
    r.total++;
    e.fromBufferAttribute(normal,a).add(d.fromBufferAttribute(normal,b)).add(d.fromBufferAttribute(normal,c)).normalize();
    if(e.dot(n)<0){
      const key=(a/160|0)+','+(a%160);
      reversed.set(key,(reversed.get(key)||0)+1)
    }
    r.minDot=Math.min(r.minDot,e.dot(n));r.minZ=Math.min(r.minZ,e.z);
    r.minY=Math.min(r.minY,e.y);r.maxY=Math.max(r.maxY,e.y);
    const t=d.fromBufferAttribute(normal,a);
    if(last)r.minStep=Math.min(r.minStep,t.dot(e.fromArray(previous,3*a)));
    assert(Math.abs(t.length()-1)<.00001);
  }
  last=true;previous.set(normal.array);
}
for(let j=0;j<=64;j++)pose({walk:1,phase:Math.PI/2+Math.PI*2*j/64});
last=false;
for(let j=0;j<=24;j++)pose({breath:j/24});
assert.equal(sheet.material.roughness,1);
assert.equal(sheet.material.specularIntensity,0);
assert.equal(sheet.material.userData.specular,0);
assert.equal(reversed.size,0,'cloth normals opposing their triangles');
console.log('Reversed corners',reversed.size,[...reversed].sort((a,b)=>b[1]-a[1]).slice(0,15));
for(const [area,r] of Object.entries(areas)){
  if(!['chest','shoulder'].includes(area)){
    assert(r.total>1000&&r.back===0&&r.tiny===0,area+' must face the player');
    assert(r.minStep>.99&&r.minDot>.91,area+' fold discontinuity');
  }
  const values=Object.fromEntries(Object.entries(r).map(([k,v])=>[k,Number(v.toFixed(4))]));
  console.log(area,JSON.stringify(values));
}
