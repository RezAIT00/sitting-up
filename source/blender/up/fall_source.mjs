// Export only the sheet on the middle washing line, in Blender coordinates.
import * as T from 'three'
import fs from 'node:fs'
import {household} from '../../game/src/nana/household.js'
const ctx={flags:{sim:true},plan:JSON.parse(fs.readFileSync('plan.json','utf8').replace(/^\uFEFF/,'')),P:(x,y,z)=>new T.Vector3(x,z,-y),
 camera:new T.PerspectiveCamera(58,16/9,.03,80),player:{eye:new T.Vector3(2.8,-1.05,-1.72),room:'basement'},world:{lines:[5.38,3.90,2.42].map(x=>({x}))},hands:{},engine:{}}
const {laundry}=household(ctx)
const o=laundry.root.children.find(o=>o.name.startsWith('wash_2_'))
const p=o.geometry.attributes.position,a=new Float32Array(p.count*3)
console.log(o.name,o.geometry.parameters,p.count,ctx.plan.levels.basement)
for(let i=0;i<p.count;i++){
  a[3*i]=p.getX(i)-3.9
  a[3*i+1]=-p.getZ(i)-1.283
  a[3*i+2]=p.getY(i)-ctx.plan.levels.basement
}
fs.writeFileSync('tmp/up/fall_source.raw',a)
