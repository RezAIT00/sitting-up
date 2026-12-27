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
const pile=obj('hand_linen')
assert(pile.visible)
scene.updateMatrixWorld(true)
console.log('Bundle',pile.children.length,pile.position.toArray())
const highest=pile.children.at(-1)
let ymax=-1e3
for(let i=0;i<highest.geometry.attributes.position.count;i++){
 const q=highest.localToWorld(new T.Vector3().fromBufferAttribute(highest.geometry.attributes.position,i)).project(camera)
 ymax=Math.max(ymax,q.y)
}
assert(ymax>-.93&&ymax<0,String(ymax))
console.log('Top fold at',Math.round(100*(1-ymax)/2),'% of frame height')
let remaining=5
for(const id of ['hall','mantel','bath','vanity','cheval']){
 assert.equal(pile.children.filter(o=>o.visible).length,remaining--,id+' bundle size')
 const veil=obj('veil_'+id)
 if(id!=='bath'){
  // The hand animator holds the middle of the lower hem. Check it throughout
  // the lift, when the excess cloth curls under and then unrolls.
  const fabric=obj('household_'+id)
  const pos=fabric.geometry.attributes.position
  const mid=pos.count-1-fabric.geometry.parameters.widthSegments/2
  let prev=null,maxJump=0
  for(let step=1;step<=75;step++){
   const t=step/75
   cloth.cover(id,t)
   const v=cloth.grip(id,t)
   const displayed=fabric.localToWorld(new T.Vector3().fromBufferAttribute(pos,mid))
   assert(v.distanceTo(displayed)<.0001,id+' detached grip')
   if(prev)maxJump=Math.max(maxJump,prev.distanceTo(v))
   prev=v
  }
  console.log(id,'maximum grip travel per 1/30 s',maxJump)
  assert(maxJump<.065,id+' abrupt hem motion')
 }
 cloth.cover(id,.53)
 step(4)
 assert(veil.visible&& !pile.visible,id)
 const hand=cloth.grip(id,.53)
 assert(hand.toArray().every(Number.isFinite),id)
 cloth.cover(id,1)
 step(32)
 if(id==='bath'){
   const rig=obj('opal_cabinet')
   const positions=rig.geometry.getAttribute('position')
   assert.equal(positions.count,47817)
   const n=positions.count,mid=(n-1)/2,top=(rig.geometry.parameters.widthSegments/2)
   const pin=new T.Vector3().fromBufferAttribute(positions,top)
   const depth=(x,y)=>{let d=1,z=0;for(let i=0;i<n;i++){
     const dx=positions.getX(i)-x,dy=positions.getY(i)-y
     if(dx*dx+dy*dy<d){d=dx*dx+dy*dy;z=positions.getZ(i)}
   }return z}
   const pose=(press,mouth,hollow=0)=>{
     cloth.pressPose(id,{press,mouth,hollow})
     finite(rig)
     assert(new T.Vector3().fromBufferAttribute(positions,top).distanceTo(pin)<.001)
     return [depth(-.006,.01),depth(-.003,-.049),positions.getZ(mid)]
   }
   const start=pose(0,0),hit=pose(.35,0),shut=pose(1,0),jaw=pose(1,1),hollow=pose(0,0,1)
   console.log('Nose at rest, first hit, hold. Mouth closed and open. Return depth.',start[0],hit[0],shut[0],shut[1],jaw[1],hollow[2])
   assert(hit[0]>.10&&shut[0]>.25&&shut[0]<.30&&jaw[0]>.25&&jaw[0]<.30&&shut[1]-jaw[1]>.012&&hollow[2]<-.022)
   // Test the full eye-height range that the bath scene can supply.
   const row=rig.geometry.parameters.widthSegments+1
   for(const dy of [-.16,.2])for(const mouth of [0,1]){
     cloth.pressPose(id,{press:1,mouth,dy})
     for(let k=row;k<n;k++)
       assert(positions.getY(k-row)>positions.getY(k),'cloth inverted at eye offset '+dy)
   }
   const f=cloth.facePress(id);step(115);await f
 }
 finite(veil)
 const fall=cloth.slide(id)
 step(57);await fall
 finite(veil)
 const mesh=obj('household_'+id)
 scene.updateMatrixWorld(true)
 const box=new T.Box3().setFromObject(mesh,true)
 console.log(id,box.min.y,box.max.y)
 assert(box.min.y>=plan.rooms[plan.mirrors.find(m=>m.id===id).room].z-.002,id)
 assert(box.max.y<plan.rooms[plan.mirrors.find(m=>m.id===id).room].z+.18,id)
 assert(box.min.y-plan.rooms[plan.mirrors.find(m=>m.id===id).room].z<.002,id+' edge floats')
 const tear=cloth.torn(id)
 step(30);await tear
 assert(!veil.visible)
 await cloth.slide(id,{instant:true})
 assert(veil.visible)
 cloth.uncover(id,1)
 assert(!veil.visible)
 state.mirrors[id]=true
 step(1)
 console.log(id,'grip',hand.toArray().map(v=>v.toFixed(3)).join(' '),'slip, floor, torn, reset pass')
}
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
  const above=limits(main,true),below=limits(held,false)
  const gap=Math.max(...above.map((y,j)=>y-below[j]))*450
  assert(gap<0,'daylight visible between the hand cloth and the mirror cover')
  console.log('Hall',distance,value,'largest opening in the join at 900p',Math.round(gap*10)/10,'px (negative means overlap)')
 }
}
contact.removeFromParent()
cloth.cover('hall',0,{instant:true})
state.chapter=5
ctx.objects.set('dy_recliner',new T.Group())
ctx.objects.set('dy_recliner_blanket',new T.Group())
ctx.hands.held=null
ctx.player.room='basement';ctx.player.eye=P(4.83,2.7,-1.15)
step(3)
const wash=obj('laundry'),sheets=wash.children.filter(o=>o.name.startsWith('wash_'))
assert.equal(sheets.length,5);assert(obj('after_the_creak').visible)
const middle=sheets[2].geometry.attributes.position.array,rest=middle.slice()
cloth.laundry.feet(2);cloth.laundry.push(P(3.73,1.81,-1.36),1)
step(9);finite(wash)
const displacement=Math.max(...middle.map((v,i)=>i%3===0?v-rest[i]:0))
assert(displacement>.25)
console.log('Laundry',sheets.length,'translucency',sheets[0].material.userData.translucency,'max push with feet',displacement)
cloth.laundry.visible=false;assert(!wash.visible)
state.photos.p3=true;step(57)
finite(obj('after_the_creak'))
state.chapter=1;cloth.reset();step(3)
assert(!obj('after_the_creak').visible&&ctx.objects.get('dy_recliner_blanket').visible)
assert(!pile.visible&&wash.visible)
// Walk through both panels and a gap. The surface should part before it reaches the eye.
let nearest=Infinity
for(const y of [1.86,2.65,3.21])for(const direction of [-1,1]){
 for(let frame=0;frame<128;frame++){
  const eye=ctx.player.eye=P(3.9+direction*(2.14-frame*.0375),y,plan.levels.basement+1.62)
  step(1)
  for(const part of sheets){
   const a=part.geometry.attributes.position.array
   for(let i=0;i<a.length;i+=3){
    if(Math.abs(a[i]-eye.x)>.4)continue
    nearest=Math.min(nearest,Math.hypot(a[i]-eye.x,a[i+1]-eye.y,a[i+2]-eye.z))
   }
  }
 }
}
console.log('Minimum laundry clearance at eye level',nearest)
assert(nearest>.06)
cloth.dispose()
assert(!scene.getObjectByName('hand_linen'))
console.log('Reset, afghan and disposal pass')
