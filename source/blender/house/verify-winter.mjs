// Inspect just the builder's own room export. Verify relative texture references,
// the projected pressure masks, ice and road material assignments and the distant wall.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { MeshoptDecoder } from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js'
const room = new URL('../../game/assets/rooms/', import.meta.url)
const live=process.argv.includes('--live')
const readJSON = u => JSON.parse(fs.readFileSync(u,'utf8').replace(/^\ufeff/,''))
const info=readJSON(new URL(live?'index.json':'index_new.json',room))
const entry=(info.rooms??info).outside
const file=new URL(entry.file,room)
const gltf=u=>{
  const d=fs.readFileSync(u)
  assert.equal(d.toString('ascii',0,4),'glTF')
  return JSON.parse(d.toString('utf8',20,20+d.readUInt32LE(12)))
}
const g=gltf(file)
const seen=new Set()
for(const n of fs.readdirSync(room)) if(n.endsWith('.glb')&&!n.includes('outside')){
  const next=gltf(new URL(n,room))
  for(const i of next.images??[])seen.add(i.uri)
  for(const m of next.materials??[])if(m.extras?.macro)seen.add(m.extras.macro)
}
let size=0
const mat=new Map()
for(const [i,m] of g.materials.entries()){
  mat.set(m.name,m)
  const pics=[m.pbrMetallicRoughness?.baseColorTexture,m.pbrMetallicRoughness?.metallicRoughnessTexture,m.normalTexture].filter(x=>x).map(x=>{
    const t=g.textures[x.index]
    return g.images[t.source??t.extensions.KHR_texture_basisu.source].uri
  })
  if(m.extras?.macro)pics.push(m.extras.macro)
  const faces=g.meshes.flatMap(n=>n.primitives).filter(f=>f.material===i)
  const count=faces.reduce((sum,f)=>sum+g.accessors[f.indices].count/3,0)
  const lengths=pics.map(uri=>{
    assert(!/^(\w+:|[/\\])/.test(uri))
    const p=new URL(uri,file)
    assert(fs.existsSync(p),uri)
    const n=seen.has(uri)?0:fs.statSync(p).size
    seen.add(uri)
    size+=n
    return n
  })
  if(lengths.some(n=>n))console.log(m.name,count,'triangles',lengths.join(' '))
}
for(const key of ['arrival_wet','bare_wet','glaze_wet','crust_wet','slush_wet','maple_wet','sleet_glass','brushmat','autumn']){
  const m=mat.get('house_'+key)
  assert(m,'No '+key)
  assert(m.normalTexture,'Normal on '+key)
  if(key.endsWith('_wet'))assert.equal(m.extras.kind,'wet')
}
console.log(entry.file,entry.state,'unique bytes',size,'plus glb',fs.statSync(file).size)
// Test the actual compressed coordinates that ship. UVs and geometry are
// quantised independently. A toe is only ~14 mm across.
const source=fs.readFileSync(file)
const bin=source.subarray(28+source.readUInt32LE(12))
await MeshoptDecoder.ready
const buffers = new Map()
function floats(i,components){
  const a=g.accessors[i],v=g.bufferViews[a.bufferView]
  assert.equal(a.componentType,5126)
  const c=v.extensions?.EXT_meshopt_compression
  let d=buffers.get(a.bufferView)
  if(!d){
    if(c){
      d=new Uint8Array(v.byteLength)
      MeshoptDecoder.decodeGltfBuffer(d,c.count,c.byteStride,bin.subarray(c.byteOffset,c.byteOffset+c.byteLength),c.mode,c.filter)
    }else d=bin.subarray(v.byteOffset,v.byteOffset+v.byteLength)
    buffers.set(a.bufferView,d)
  }
  assert.equal(v.byteStride??components*4,4*components)
  return new Float32Array(d.buffer,d.byteOffset+(a.byteOffset??0),a.count*components)
}
const frames={'house_bare_wet':[4.34,-10,5,8],'house_arrival_wet':[4.68,-2.27,1.51,2.29]}
for(const [key,[x,y,w,h]] of Object.entries(frames)){
  let count=0,dist=0
  for(const p of g.meshes.flatMap(m=>m.primitives)){
    if(g.materials[p.material].name!==key)continue
    const P=floats(p.attributes.POSITION,3),T=floats(p.attributes.TEXCOORD_0,2)
    for(let i=0;i<P.length/3;i++){
      const dx=P[i*3]-(x+T[i*2]*w),dy=-P[i*3+2]-(y+(1-T[i*2+1])*h)
      dist=Math.max(dist,Math.hypot(dx,dy))
      count++
    }
  }
  console.log(key,count,'positions, max UV mismatch',Math.round(dist*1e6)/1e3,'mm')
  assert(count>1000&&dist<.0015,'print alignment '+key)
}
if(!process.argv.includes('--near')){
  const env=new URL('../env/',room)
  const j=readJSON(new URL('far.json',env))
  assert.deepEqual(j.centre,[5.4,6,3])
  assert.equal(j.low,-22.5);assert.equal(j.high,45)
  // Project the four sides of both visible front doors and porch posts.
  // A ground contact sampled before the cylinder would bend the lower half
  // of the frame sideways, visible every time someone crosses the stairs.
  const [cx,cy,cz]=j.centre
  const facades=[[23.6,5.091,8.36,1.737],[20.8,-6.983,8.66,2.036]]
  const upright=(x,y,z)=>{
    const wall=j.radius/Math.hypot(x-cx,y-cy)
    const ground=(cz-j.ground)/(cz-z)
    return Math.min(wall,ground)
  }
  for(const [x,y,w,porch] of facades){
    const door=y+.151*w
    for(const [X,Y] of [[x-.09,door-.477],[x-.09,door+.477],[x-porch,y-.5*w+.284],[x-porch,y+.5*w-.336]]){
      assert.equal(upright(X,Y,.345),upright(X,Y,2.615),'tilted frame on the east wall')
    }
  }
  assert(j.radius>=14&&j.radius<=27)
  console.log('Projected doors and porch posts stay vertical at',j.radius,'metres')
  let n=0
  for(const id of ['night','arc','dawn','gold']){
    const f=fs.readFileSync(new URL('far_'+id+'.webp',env))
    assert(j.scale[id]>0)
    assert.equal(f.toString('ascii',8,12),'WEBP')
    if(f.toString('ascii',12,16)==='VP8X'){
      assert.equal(f.readUIntLE(24,3)+1,8192);assert.equal(f.readUIntLE(27,3)+1,1536)
    }else{
      assert.equal(f.toString('ascii',12,16),'VP8 ')
      assert.equal(f.readUInt16LE(26)&0x3fff,8192);assert.equal(f.readUInt16LE(28)&0x3fff,1536)
    }
    if(!j.alpha||id===j.alpha)assert(f[20]&16,'missing alpha '+id)
    else assert.equal(f.toString('ascii',12,16),'VP8 ','duplicate alpha '+id)
    n+=f.length
  }
  console.log('Panorama bytes',n)
  assert(n<6000000)
}
