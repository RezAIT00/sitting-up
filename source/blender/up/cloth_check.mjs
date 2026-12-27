// Exercise the game module directly, with the real bath pressure field and geometry.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import * as T from 'three'
import {init} from '../../game/src/nana/body_cloth.js'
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
for(const id of ['hall','mantel','bath','vanity','cheval']){
 const veil=obj('veil_'+id)
 cloth.cover(id,.53)
 step(4)
 assert(veil.visible&& !pile.visible,id)
 const hand=cloth.grip(id,.53)
 assert(hand.toArray().every(Number.isFinite),id)
 cloth.cover(id,1)
 step(32)
 if(id==='bath'){const f=cloth.facePress(id);step(115);await f}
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
 const tear=cloth.torn(id)
 step(30);await tear
 assert(!veil.visible)
 await cloth.slide(id,{instant:true})
 assert(veil.visible)
 cloth.uncover(id,1)
 assert(!veil.visible)
 state.mirrors[id]=true
 console.log(id,'grip',hand.toArray().map(v=>v.toFixed(3)).join(' '),'slip, floor, torn, reset pass')
}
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
cloth.dispose()
assert(!scene.getObjectByName('hand_linen'))
console.log('Reset, afghan and disposal pass')
