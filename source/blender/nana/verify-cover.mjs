// Exercise the game module directly, with the real bath pressure field and geometry.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import * as T from 'three'
import {init} from '../../game/src/nana/body_cloth.js'
import {reaches} from '../../game/src/nana/body-reach.js'
import {handsModel} from '../../game/src/nana/body-grips.js'
const P=(x,y,z)=>new T.Vector3(x,z,-y)
const plan=JSON.parse(fs.readFileSync('plan.json','utf8').replace(/^\uFEFF/,'')),scene=new T.Scene()
const camera=new T.PerspectiveCamera(58,16/9,.03,80)
camera.layers.enable(1)
scene.add(camera)
T.TextureLoader.prototype.loadAsync = async()=>new T.Texture()
globalThis.fetch=async url=>new Response(fs.readFileSync(new URL(url)))
const state={chapter:2,mirrors:{},photos:{}}
const ctx={plan,scene,camera,P,flags:{sim:false},story:{state},world:{lines:[5.38,3.90,2.42].map(x=>({x}))},
  player:{eye:P(6.42,1.63,1.57),room:'hall'},hands:{held:'sheets'},objects:new Map(),
  engine:{addDynamic(o){if(!o.parent)scene.add(o)},removeDynamic(o){o.removeFromParent()}},
  report(e){throw Error(e)}}
const cloth=init(ctx);await cloth.ready
const obj=s=>{const x=scene.getObjectByName(s);assert(x,s);return x}
const finite=o=>o.traverse(m=>{if(m.isMesh) for(const a of Object.values(m.geometry.attributes))assert(a.array.every(Number.isFinite),m.name)})
function step(t){for(let j=0;j<t;j++)cloth.update(1/60)}
step(2)
// Check the visible join between the hem and the separate moving hand mesh.
const contact=new T.Group()
camera.add(contact)
ctx.cloth=cloth;ctx.body={}
const arms=reaches(ctx,contact,await handsModel())
const held=obj('carried_fold'),main=obj('household_hall')
const pt=new T.Vector3(),vp=new T.Matrix4()
function limits(part,lo){
 const p=part.geometry.attributes.position
 const columns=new Float32Array(21).fill(lo?10:-10)
 vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(part.matrixWorld)
 for(let i=0;i<p.count;i++){
  pt.fromBufferAttribute(p,i).applyMatrix4(vp)
  const col=Math.round(10+pt.x*60)
  if(pt.z<1&&col>=0&&col<21)columns[col]=lo?Math.min(columns[col],pt.y):Math.max(columns[col],pt.y)
 }
 return columns
}
for(const distance of [.91,1.16]){
 camera.position.copy(P(6.48,.27+distance,1.61))
 for(const value of [.19,.34,.47,.6,.72,.84,.93]){
  cloth.cover('hall',value)
  const grip=cloth.grip('hall',value)
  camera.rotation.set(value===.34?-31*Math.PI/180:Math.atan2(grip.y-camera.position.y,grip.z-camera.position.z),Math.PI,0,'YXZ')
  arms.step({name:'cover',options:{id:'mirror_hall'},time:.64,value},.64,0)
  scene.updateMatrixWorld(true)
  // Trace the centre 36 cm of the gripped cloth against the falling cover.
  const ray=new T.Raycaster(),p=held.geometry.attributes.position;
  let seen=0,examined=0,depth=-5000;
  for(let i=56;i<197;i+=3){
   pt.fromBufferAttribute(p,i).applyMatrix4(held.matrixWorld);
   const dist=pt.distanceTo(camera.position);
   ray.set(camera.position,pt.sub(camera.position).normalize());
   const hit=ray.intersectObject(main,false)[0];
   if(!hit)continue;
   examined++;
   const dz=(hit.distance-dist)*1000;
   if(dz>0)seen++;
   depth=Math.max(depth,dz);
  }
  assert(examined===47&&seen===0&&depth<0,'exposed cut edge of gripped cloth');
  console.log('Upper edge',value,seen,examined,'nearest mm',Math.round(depth));
  const above=limits(main,true),below=limits(held,false)
  const gap=Math.max(...above.map((y,j)=>y-below[j]))*450
  assert(gap<0,'daylight visible between the hand cloth and the mirror cover')
  console.log('Hall',distance,value,'largest opening in the join at 900p',Math.round(gap*10)/10,'px (negative means overlap)')
 }
}
