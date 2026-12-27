// Exercise live mesh transfer, position decoding, floor contact and cleanup.
import * as T from 'three'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {household} from '../../game/src/nana/household.js'
import {fallenSheet} from '../../game/src/nana/fallen.js'
import {makeProps} from '../../game/src/scares/props.js'
const ctx={flags:{sim:false},plan:JSON.parse(fs.readFileSync('plan.json','utf8').replace(/^\uFEFF/,'')),P:(x,y,z)=>new T.Vector3(x,z,-y),
 camera:new T.PerspectiveCamera(58,16/9,.03,80),scene:new T.Scene(),player:{eye:new T.Vector3(2.8,-1.05,-1.72),room:'basement'},world:{lines:[5.38,3.90,2.42].map(x=>({x}))},
 hands:{},engine:{addDynamic(o){if(!o.parent)ctx.scene.add(o)},removeDynamic(o){o.removeFromParent()}},time:{dt:1/60},report(name,e){throw e}}
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture()
globalThis.fetch=async url=>new Response(fs.readFileSync(new URL(url)))
const api=household(ctx)
await api.ready
const src=api.laundry.root.getObjectByName('wash_2_2')
api.laundry.feet(2)
for(let j=0;j<40;j++)api.laundry.update(.03)
api.laundry.feet(null)
const p=src.geometry.attributes.position,initial=p.array.slice()
for(const dt of [1/24,1/60,1/120]){
 ctx.time.dt=dt
 const fx=process.argv.includes('--direct')?fallenSheet(ctx,src,o=>ctx.scene.add(o),o=>o.removeFromParent()):makeProps(ctx,{}).fall(src)
 const g=fx.mesh.geometry,positions=g.attributes.position
 assert.equal(fx.mesh.material,src.material)
 assert.equal(positions.count,191*113)
 assert.equal(ctx.scene.getObjectByName('fx_fallen'),fx.mesh)
 for(const [i,j] of [[0,0],[187,190],[44*188,112*191],[p.count-1,positions.count-1]])
    assert(new T.Vector3().fromBufferAttribute(p,i).distanceTo(new T.Vector3().fromBufferAttribute(positions,j))<.00001)
 const play=fx.run()
 let frames=0,cost=0,peak=0,floor=ctx.plan.levels.basement
 while(true){
   const t=performance.now(),done=play.next().done
   if(done)break
   cost+=performance.now()-t;frames++
   assert(frames<200)
   for(let i=1;i<positions.array.length;i+=3)assert(positions.array[i]>=floor+.0019)
   if(frames%10===0)assert(g.attributes.normal.array.every(Number.isFinite))
 }
 g.computeBoundingBox()
 const a=g.boundingBox
 let previous=new T.Vector3(),point=new T.Vector3(),onFloor=0
 for(let i=0;i<positions.count;i++){
    point.fromBufferAttribute(positions,i)
    if(point.y<floor+.016)onFloor++
    if(i%191)peak=Math.max(peak,point.distanceTo(previous.fromBufferAttribute(positions,i-1)))
    if(i>=191)peak=Math.max(peak,point.distanceTo(previous.fromBufferAttribute(positions,i-191)))
 }
 console.log('Hz',Math.round(1/dt),'frames',frames,'ms/frame',+(cost/frames).toFixed(3),'max edge',+peak.toFixed(4),'floor contacts',onFloor,'height',+(a.max.y-floor).toFixed(4))
 assert(peak<.04&&onFloor>400)
 assert(a.max.y-floor<.38&&a.max.y-floor>.10&&a.min.x>3.26&&a.max.x<4.45)
 assert.deepEqual(p.array,initial)
 assert(g.attributes.color.array.every(v=>v>=0&&v<=1.001))
 fx.dispose()
 assert(!ctx.scene.getObjectByName('fx_fallen'))
}
api.dispose()
console.log('Fall, contacts, preservation and disposal pass')
