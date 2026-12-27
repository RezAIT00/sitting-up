// Temporary UV + material transfer for the frozen 08:51 room. No geometry,
// remeshing, lighting, scene, or texture changes. Writes a private copy only.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { MeshoptDecoder } from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js'
const folder = new URL('../../game/assets/rooms/', import.meta.url)
const out = new URL('./doortry/',import.meta.url)
fs.mkdirSync(out,{recursive:true})
const read=(p)=>{
  const b=fs.readFileSync(p),n=b.readUInt32LE(12)
  assert.equal(b.readUInt32LE(8),b.length)
  const g=JSON.parse(b.toString('utf8',20,20+n)), body=b.subarray(28+n)
  assert.equal(g.buffers[0].byteLength,body.length)
  return [g,body]
}
const [g,old]=read(new URL('hall.glb',folder))
const [latest]=read(new URL('hall_new.glb',folder))
const before=structuredClone(g)
const target=g.nodes.find(n=>n.name==='dy_front').mesh
const p=g.meshes[target].primitives.find(f=>g.materials[f.material].name==='house_obscure_frost')
const accessor=g.accessors[p.attributes.POSITION]
assert.equal(accessor.componentType,5126)
assert.equal(accessor.count,224)
const view=g.bufferViews[accessor.bufferView],c=view.extensions.EXT_meshopt_compression
assert.equal(c.byteStride,12)
const raw=new Uint8Array(view.byteLength)
await MeshoptDecoder.ready
MeshoptDecoder.decodeGltfBuffer(raw,c.count,c.byteStride,old.subarray(c.byteOffset,c.byteOffset+c.byteLength),c.mode,c.filter)
const position=new Float32Array(raw.buffer,accessor.byteOffset,accessor.count*3)
const uv=new Float32Array(accessor.count*2)
for(let i=0;i<accessor.count;i++){
  uv[2*i]=.5-(position[3*i]-.475)/.54116
  uv[2*i+1]=.5-(position[3*i+1]-1.4895)/.784845
}
assert(Math.min(...uv)>-.001 && Math.max(...uv)<1.001)
const glass=structuredClone(latest.materials.find(m=>m.name==='house_iris_frost'))
assert(glass && !g.materials.some(m=>m.name===glass.name))
assert.deepEqual(g.samplers,latest.samplers)
const pb=glass.pbrMetallicRoughness
let bytes=0
for(const a of [pb.baseColorTexture,pb.metallicRoughnessTexture,glass.normalTexture]){
  const t=structuredClone(latest.textures[a.index])
  const ext=t.extensions.KHR_texture_basisu
  const image=latest.images[ext.source]
  assert(image.uri.startsWith('tex/')&&image.uri.endsWith('.ktx2'))
  bytes+=fs.statSync(new URL(image.uri,folder)).size
  ext.source=g.images.push(image)-1
  a.index=g.textures.push(t)-1
}
const k=g.bufferViews.push({buffer:0,byteOffset:old.length,byteLength:uv.byteLength,target:34962})-1
p.attributes.TEXCOORD_0=g.accessors.push({bufferView:k,componentType:5126,type:'VEC2',count:accessor.count})-1
p.material=g.materials.push(glass)-1
const body=Buffer.concat([old,Buffer.from(uv.buffer)])
g.buffers[0].byteLength=body.length
const json=Buffer.from(JSON.stringify(g))
const offset=20+json.length+(4-json.length%4)%4
const buf=Buffer.alloc(offset+8+body.length,32)
buf.write('glTF');buf.writeUInt32LE(2,4);buf.writeUInt32LE(buf.length,8)
buf.writeUInt32LE(offset-20,12);buf.write('JSON',16);json.copy(buf,20)
buf.writeUInt32LE(body.length,offset);buf.write('BIN\0',offset+4);body.copy(buf,offset+8)
const path=new URL('hall.glb',out)
fs.writeFileSync(path,buf)
// Undo the three additions in memory and demand the entire original GLB back.
const [after,binary]=read(path)
assert(binary.subarray(0,old.length).equals(old))
assert.equal(binary.length-old.length,1792)
const i=g.meshes[target].primitives.indexOf(p)
const poly=after.meshes[target].primitives[i],original=before.meshes[target].primitives[i]
poly.attributes.TEXCOORD_0=original.attributes.TEXCOORD_0
poly.material=original.material
after.materials.pop();after.accessors.pop();after.bufferViews.pop()
after.textures.splice(-3);after.images.splice(-3);after.buffers[0].byteLength=old.length
assert.deepEqual(after,before)
console.log('PASS',old.length,'original bytes unchanged,',uv.byteLength,'new UV bytes,',bytes,'KTX bytes')
console.log(path.pathname)
